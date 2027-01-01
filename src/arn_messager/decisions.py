"""Pure business decision engine (E10, L2-AM-022, L2-AM-036).

``on_invite`` and ``on_message`` take the validated configuration
(``config.Config``, E6) and a business context, and return a static,
ordered ``list`` of actions (``actions.py``, E10-ARCH-01). They perform no
network, Matrix, file, clock or logging operation, do not depend on
matrix-nio and never modify their inputs.

Boundaries (E10-ARCH-04, Q-E10-02):

- The context carries the results of the historical identification,
  authorization and parsing checks of ``arn-messager.py`` (commit
  ``8705fa8``), computed outside the engine. The engine introduces no new
  domain, technical account, ghost puppet or parsing rule; those belong to
  E11, as does the resolution of R-01.
- The returned list is the sequence of the successful path. Join retries,
  invitation failures and their effect on the rest of the sequence are
  execution concerns: the historical mechanisms are kept until the gateway
  of E12 (Q-E10-01); the engine neither simulates execution results nor
  produces conditional actions.

Approved differences from the historical sequences (plan §10.7, E10-ARCH-03):
bridge commands use the configured prefixes through ``BridgeCommands``
(E9); no command and no delay exclusively tied to it is produced for a
disabled network (ARB-E10-01, ARB-E10-03), without rerouting to the other
network; an authorized explicit request for a disabled network is refused
with ``bridge_disabled`` and nothing else (ARB-E10-02); a failed invitation
is reported with the WhatsApp prefix only when WhatsApp is enabled
(ARB-E10-04); administrators' bridge commands are recognized by the
configured prefixes followed by a space (ARB-E10-05); invitations by a
configured bot of a disabled network follow the historical bridge path
(ARB-E10-06); help messages are unchanged (ARB-E10-07).
"""

from dataclasses import dataclass

from arn_messager.actions import (
    Action,
    Forget,
    Invite,
    Join,
    Leave,
    SendBridgeCommand,
    SendText,
    Wait,
)
from arn_messager.config import Config
from arn_messager.i18n import Translator, format_allowed_domains
from arn_messager.mautrix import (
    LEGACY_DELAY_AFTER_CREATE,
    LEGACY_DELAY_AFTER_RECONNECT,
    LEGACY_DELAY_AFTER_REFUSAL,
    LEGACY_DELAY_AFTER_SELF_PROMOTION,
    LEGACY_DELAY_AFTER_SET_RELAY,
    LEGACY_DELAY_AFTER_WHATSAPP_BOT_INVITE,
    BridgeCommands,
)

__all__ = [
    "LEGACY_PROMOTION_LEVEL",
    "NETWORK_DISPLAY_NAMES",
    "InviteContext",
    "MessageContext",
    "on_invite",
    "on_message",
]

# Historical power level given by ``set-pl`` (arn-messager.py:285, 299-300).
# Lot 2 keeps it and does not use ``power_levels.owner`` (D-01).
LEGACY_PROMOTION_LEVEL = 100

# Network names shown to users in ``bridge_disabled`` (plan §10.7.5).
NETWORK_DISPLAY_NAMES = {"whatsapp": "WhatsApp", "signal": "Signal"}


@dataclass(frozen=True)
class InviteContext:
    """Results of the historical checks of ``Callbacks.invite``.

    - ``sender_passes_filter``: the sender passes the initial filter
      (``botusers``, arn-messager.py:119);
    - ``invite_is_for_bot``: the invited account is the bot (``state_key``,
      :122);
    - ``sender_bridge``: name of the network whose configured bot sent the
      invitation, ``None`` otherwise (:142); the network may be disabled
      (ARB-E10-06);
    - ``sender_is_sole_allowed_member``: the sender belongs to the allowed
      domain and is its only human member of the room (:156-162).
    """

    sender_passes_filter: bool
    invite_is_for_bot: bool
    sender_bridge: str | None
    sender_is_sole_allowed_member: bool


@dataclass(frozen=True)
class MessageContext:
    """Results of the historical checks of ``Callbacks.message``.

    - ``sender_is_bot``: the message comes from the bot itself (:179);
    - ``text``: the message body after the historical ``strip()`` (:182);
    - ``sender_passes_filter``: the sender passes the ``botusers`` filter
      (:192);
    - ``sender_allowed``: the historical ``allowed`` condition (:191);
    - ``sender_is_admin``: the sender is listed in ``admins`` (:253);
    - ``signal_bot_is_room_admin``: the Signal bot has power level 100 or
      more in the room (:231);
    - ``invite_target``: MXID extracted by the historical ``!am <mxid>``
      parsing (:262-275), ``None`` when the message does not match it.
    """

    sender_is_bot: bool
    text: str
    sender_passes_filter: bool
    sender_allowed: bool
    sender_is_admin: bool
    signal_bot_is_room_admin: bool
    invite_target: str | None


def on_invite(config: Config, context: InviteContext) -> list[Action]:
    """Actions for an invitation received by the bot (``Callbacks.invite``)."""
    if not context.sender_passes_filter or not context.invite_is_for_bot:
        return []
    translator = Translator(config.bot.lang)
    actions = [Join()]
    whatsapp = _commands(config, "whatsapp")
    if whatsapp is not None:
        actions += [SendBridgeCommand("whatsapp", whatsapp.reconnect()),
                    Wait(LEGACY_DELAY_AFTER_RECONNECT)]
    if context.sender_bridge is not None:
        bridge = _commands(config, context.sender_bridge)
        if bridge is not None:
            actions.append(SendBridgeCommand(context.sender_bridge,
                                             bridge.set_relay()))
        actions.append(SendText(translator.translate(
            "ask_portal_admin",
            example_instance=config.matrix.allowed_domains[0])))
    elif context.sender_is_sole_allowed_member:
        actions.append(SendText(translator.translate("ask_im")))
    else:
        actions += [
            SendText(translator.translate(
                "not_sole_allowed_member",
                allowed_domains=format_allowed_domains(
                    config.matrix.allowed_domains))),
            Wait(LEGACY_DELAY_AFTER_REFUSAL),
            Leave(),
            Forget(),
        ]
    return actions


def on_message(config: Config, context: MessageContext) -> list[Action]:
    """Actions for a text message received in a room (``Callbacks.message``)."""
    if context.sender_is_bot:
        return []
    translator = Translator(config.bot.lang)
    if context.sender_passes_filter:
        actions = _bridge_request(config, context, translator)
        if actions is not None:
            return actions
    return _invite_request(config, context, translator)


# ── Requests reserved to senders passing the historical filter ──────────────
def _bridge_request(config, context, translator):
    """Historical branches of arn-messager.py:194-255; ``None`` when no
    branch applies and the historical processing continues."""
    text = context.text
    if text == "!am reset":
        # Historical: no « allowed » condition, always WhatsApp (L2-AM-033).
        return _on_network(config, "whatsapp", translator,
                           lambda c: [c.set_relay()])
    if context.sender_allowed and text in _ALLOWED_REQUESTS:
        network, build = _ALLOWED_REQUESTS[text]
        return _on_network(config, network, translator,
                           lambda c: build(config, context, translator, c))
    if context.sender_is_admin:
        return _admin_relay(config, text, translator)
    return None


def _whatsapp_bridging(config, context, translator, commands):
    bot = str(config.networks["whatsapp"].bot)
    return [
        Invite(bot, error_prefix=commands.prefix),
        Wait(LEGACY_DELAY_AFTER_WHATSAPP_BOT_INVITE),
        commands.create(),
        Wait(LEGACY_DELAY_AFTER_CREATE),
        commands.set_relay(),
        Wait(LEGACY_DELAY_AFTER_SET_RELAY),
        commands.invite_link(),
    ]


def _signal_link(config, context, translator, commands):
    if context.signal_bot_is_room_admin:
        return [commands.invite_link()]
    number = config.networks["signal"].shared_number
    return [SendText(translator.translate(
        "signal_missing_bridge", bot_number=number if number is not None
        else ""))]


def _single(verb):
    return lambda config, context, translator, commands: [
        getattr(commands, verb)()]


# Commands requiring the historical « allowed » condition, in their
# historical order (arn-messager.py:200-251).
_ALLOWED_REQUESTS = {
    "!am whatsapp": ("whatsapp", _whatsapp_bridging),
    "!am ciao whatsapp": ("whatsapp", _single("delete_portal")),
    "!am ping whatsapp": ("whatsapp", _single("ping")),
    "!am signal": ("signal", _signal_link),
    "!am unbridge signal": ("signal", _single("unbridge")),
    "!am ciao signal": ("signal", _single("delete_portal")),
    "!am sync signal": ("signal", _single("sync")),
}


def _admin_relay(config, text, translator):
    """ARB-E10-05: configured prefix followed by a space; enabled network:
    historical relay; disabled network with a prefix: refusal; no matching
    prefix: not recognized (``None``)."""
    for name, network in config.networks.items():
        prefix = network.command_prefix
        if prefix is None or not text.startswith(prefix + " "):
            continue
        if network.enabled:
            return [SendBridgeCommand(name, text)]
        return [_refusal(name, translator)]
    return None


def _on_network(config, name, translator, build):
    """Actions built by ``build`` for an enabled network; otherwise the
    ``bridge_disabled`` refusal alone (ARB-E10-02). Strings returned by
    ``build`` are commands for this network's bridge."""
    commands = _commands(config, name)
    if commands is None:
        return [_refusal(name, translator)]
    return [SendBridgeCommand(name, item) if isinstance(item, str) else item
            for item in build(commands)]


# ── !am <mxid> (any sender, arn-messager.py:258-300) ─────────────────────────
def _invite_request(config, context, translator):
    target = context.invite_target
    if target is None or target == str(config.matrix.mxid):
        return []
    whatsapp = _commands(config, "whatsapp")
    signal = _commands(config, "signal")
    actions = []
    if whatsapp is not None:
        # Omitted with its delay when WhatsApp is disabled, without a Signal
        # substitute (ARB-E10-01, ARB-E10-03, E10-ARCH-03).
        actions += [
            SendBridgeCommand("whatsapp", whatsapp.set_power_level(
                config.matrix.mxid, LEGACY_PROMOTION_LEVEL)),
            Wait(LEGACY_DELAY_AFTER_SELF_PROMOTION),
        ]
    actions.append(Invite(target, error_prefix=whatsapp.prefix
                          if whatsapp is not None else None))
    actions.append(SendText(translator.translate("invited", user=target)))
    for name, commands in (("whatsapp", whatsapp), ("signal", signal)):
        if commands is not None:
            actions.append(SendBridgeCommand(name, commands.set_power_level(
                target, LEGACY_PROMOTION_LEVEL)))
    return actions


# ── Helpers ──────────────────────────────────────────────────────────────────
def _commands(config, name):
    """``BridgeCommands`` of an enabled network, ``None`` otherwise; never
    instantiated for a disabled network (plan §10.7.3)."""
    network = config.networks.get(name)
    if network is None or not network.enabled:
        return None
    return BridgeCommands(network)


def _refusal(name, translator):
    return SendText(translator.translate(
        "bridge_disabled", network=NETWORK_DISPLAY_NAMES[name]))
