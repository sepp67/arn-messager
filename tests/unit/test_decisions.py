"""Unit tests of arn_messager.decisions and arn_messager.actions (E10).

Historical equivalence (C-01 to C-23) is checked differentially: each
scenario is run through the historical callbacks (fake matrix-nio objects of
E3) and through the decision engine, with a context derived by the same
historical checks as ``arn-messager.py``; the action lists are then compared
with the recorded historical sequence. For scenarios whose continuation
depends on an execution result (C-07, C-09, C-17, C-22), only the statically
representable part is qualified here (Q-E10-01); the execution part belongs
to E12.

The historical domain is never written literally (criterion S-02): it comes
from ``conftest.DOMAIN``.
"""

import ast
import asyncio
import copy
import re
import socket
import subprocess
import sys
import time
import typing
from dataclasses import FrozenInstanceError, fields
from pathlib import Path

import pytest

from conftest import (
    ADMIN,
    ALICE,
    BOB,
    BOT,
    DOMAIN,
    ROOM_ID,
    SIGNAL_BOT,
    WHATSAPP_BOT,
    WHATSAPP_PUPPET,
    JoinError,
    RoomInviteError,
    invite_event,
    make_room,
    message_event,
)
from arn_messager import actions, decisions
from arn_messager.actions import (
    Forget,
    Invite,
    Join,
    Leave,
    SendBridgeCommand,
    SendText,
    Wait,
)
from arn_messager.config import Config, parse_config
from arn_messager.decisions import (
    LEGACY_PROMOTION_LEVEL,
    NETWORK_DISPLAY_NAMES,
    InviteContext,
    MessageContext,
    on_invite,
    on_message,
)
from arn_messager.i18n import Translator, format_allowed_domains
from arn_messager.mautrix import BridgeCommands

SOURCE = Path(decisions.__file__)
SHARED_NUMBER = "+33 0 00 00 00 00"
EVIL = f"@x:evil{DOMAIN}"

WHATSAPP_ENABLED = f"""
  whatsapp:
    enabled: true
    bot: "{WHATSAPP_BOT}"
    command_prefix: "{{wa}}"
    puppet_regex: "whatsapp_.+"
"""
SIGNAL_ENABLED = f"""
  signal:
    enabled: true
    bot: "{SIGNAL_BOT}"
    command_prefix: "{{sg}}"
    puppet_regex: "signal_.+"
    shared_number: "{SHARED_NUMBER}"
"""
WHATSAPP_DISABLED_BARE = """
  whatsapp:
    enabled: false
"""
SIGNAL_DISABLED_BARE = """
  signal:
    enabled: false
"""
WHATSAPP_DISABLED_FULL = WHATSAPP_ENABLED.replace("enabled: true",
                                                  "enabled: false")
SIGNAL_DISABLED_FULL = SIGNAL_ENABLED.replace("enabled: true",
                                              "enabled: false")


def make_config(networks=WHATSAPP_ENABLED + SIGNAL_ENABLED, lang="en_US",
                wa="!wa", sg="!sg", admins=(ADMIN,)):
    """Contract configuration equivalent to the historical test
    configuration (conftest.make_legacy_config)."""
    admin_lines = "".join(f'\n    - "{a}"' for a in admins) or " []"
    text = f"""
runtime_contract_version: 1
matrix:
  mxid: "{BOT}"
  homeserver_url: "https://matrix.{DOMAIN}"
  allowed_domains:
    - "{DOMAIN}"
  admins:{admin_lines}
secrets:
  matrix_password_file: "/run/secrets/matrix_password"
  postgresql_password_file: "/run/secrets/postgres_password"
networks:{networks.replace("{wa}", wa).replace("{sg}", sg)}
claims:
  identifier_length: 6
  code_length: 6
  code_ttl_seconds: 86400
  pending_room_ttl_seconds: 1800
  max_code_attempts: 3
  max_unknown_identifier_attempts: 3
power_levels:
  owner: 50
  technical: 100
postgresql:
  host: "postgresql.example.org"
  port: 5432
  database: "arn_messager"
  user: "arn_messager"
  sslmode: "disable"
bot:
  lang: "{lang}"
"""
    return parse_config(text)


MIXED = make_config()
WHATSAPP_ONLY = make_config(WHATSAPP_ENABLED + SIGNAL_DISABLED_BARE)
WHATSAPP_ONLY_FULL = make_config(WHATSAPP_ENABLED + SIGNAL_DISABLED_FULL)
SIGNAL_ONLY = make_config(WHATSAPP_DISABLED_BARE + SIGNAL_ENABLED)
SIGNAL_ONLY_FULL = make_config(WHATSAPP_DISABLED_FULL + SIGNAL_ENABLED)
CONFIGS = {
    "mixed": MIXED,
    "whatsapp-only": WHATSAPP_ONLY,
    "whatsapp-only-full": WHATSAPP_ONLY_FULL,
    "signal-only": SIGNAL_ONLY,
    "signal-only-full": SIGNAL_ONLY_FULL,
}
EN = Translator("en_US")


# ── Historical checks (oracle reproducing arn-messager.py) ──────────────────
def historical_invite_context(legacy_config, room, event):
    """Context computed exactly as Callbacks.invite (:119-162)."""
    cfg = legacy_config
    bridge = None
    if event.sender == cfg["whatsapp"]["bot"]:
        bridge = "whatsapp"
    elif event.sender == cfg["signal"]["bot"]:
        bridge = "signal"
    return InviteContext(
        sender_passes_filter=any(event.sender.endswith(b)
                                 for b in cfg["botusers"]),
        invite_is_for_bot=event.state_key == cfg["supervisor_botadmin"],
        sender_bridge=bridge,
        sender_is_sole_allowed_member=_sole_member(cfg, room, event.sender),
    )


def historical_message_context(legacy_config, room, event):
    """Context computed exactly as Callbacks.message (:179-275)."""
    cfg = legacy_config
    msg = event.body.strip()
    admins = {u for u, level in room.power_levels.users.items()
              if level >= 100}
    return MessageContext(
        sender_is_bot=event.sender == cfg["supervisor_botadmin"],
        text=msg,
        sender_passes_filter=any(event.sender.endswith(b)
                                 for b in cfg["botusers"]),
        sender_allowed=_sole_member(cfg, room, event.sender),
        sender_is_admin=event.sender in cfg["admins"],
        signal_bot_is_room_admin=cfg["signal"]["bot"] in admins,
        invite_target=_historical_target(cfg, msg),
    )


def _sole_member(cfg, room, sender):
    # The historical hard-coded technical account (L2-AM-004) is not
    # reproduced here (S-02): no scenario includes it, and every oracle
    # result is compared with the historical callbacks, which apply it.
    suffix = f":{DOMAIN}"
    bots = [cfg["supervisor_botadmin"], cfg["whatsapp"]["bot"],
            cfg["signal"]["bot"]]
    humans = [u for u in room.users
              if u.endswith(suffix)
              and not (re.match(cfg["whatsapp"]["puppet"], u)
                       or re.match(cfg["signal"]["puppet"], u)
                       or u in bots)]
    return sender.endswith(suffix) and len(humans) == 1


def _historical_target(cfg, msg):
    for allowed in cfg["botusers"]:
        allowed = allowed.replace(".", "\\.")
        if re.compile(f"!am @?[^ ]+[:@]{allowed} *$").match(msg):
            break
    else:
        return None
    user_id = msg.replace("!am ", "").strip()
    if not user_id.startswith("@"):
        user_id = "@" + user_id.replace("@", ":")
    return user_id


def as_log(action_list):
    """Action list → entries of the historical FakeMatrix log."""
    log = []
    for action in action_list:
        if isinstance(action, Join):
            log.append(("join", ROOM_ID))
        elif isinstance(action, (SendText, SendBridgeCommand)):
            log.append(("send", ROOM_ID, action.body))
        elif isinstance(action, Wait):
            log.append(("sleep", action.seconds))
        elif isinstance(action, Invite):
            log.append(("room_invite", ROOM_ID, action.user_id))
        elif isinstance(action, Leave):
            log.append(("room_leave", ROOM_ID))
        elif isinstance(action, Forget):
            log.append(("room_forget", ROOM_ID))
        else:  # pragma: no cover - would reveal an unknown action type
            raise AssertionError(action)
    return log


async def run_invite(legacy, callbacks, legacy_config, room, event,
                     config=MIXED):
    await callbacks.invite(room, event)
    context = historical_invite_context(legacy_config, room, event)
    return legacy.fake.log, on_invite(config, context)


async def run_message(legacy, callbacks, legacy_config, room, event,
                      config=MIXED):
    await callbacks.message(room, event)
    context = historical_message_context(legacy_config, room, event)
    return legacy.fake.log, on_message(config, context)


def single_human_room(**kwargs):
    return make_room([BOT, ALICE, WHATSAPP_BOT, WHATSAPP_PUPPET], **kwargs)


def two_humans_room():
    return make_room([BOT, ALICE, BOB, WHATSAPP_BOT])


# ── A. Historical scenarios, mixed configuration (C-01 to C-23) ─────────────
@pytest.mark.asyncio
@pytest.mark.parametrize("name, room, event", [
    ("C-01", make_room([BOT, "@eve:example.org"]),
     invite_event("@eve:example.org")),
    ("C-02", make_room([BOT, ALICE]), invite_event(ALICE, state_key=BOB)),
    ("C-03", make_room([BOT, WHATSAPP_BOT, WHATSAPP_PUPPET]),
     invite_event(WHATSAPP_BOT)),
    ("C-04", make_room([BOT, SIGNAL_BOT]), invite_event(SIGNAL_BOT)),
    ("C-05", make_room([BOT, ALICE, WHATSAPP_BOT, WHATSAPP_PUPPET]),
     invite_event(ALICE)),
])
async def test_invite_scenarios_match_history(legacy, callbacks,
                                              legacy_config, name, room,
                                              event):
    history, decided = await run_invite(legacy, callbacks, legacy_config,
                                        room, event)
    assert as_log(decided) == history


@pytest.mark.asyncio
async def test_c06_refusal_sequence(legacy, callbacks, legacy_config):
    """Same sequence; the refusal text comes from the ``not_sole_allowed_member``
    key introduced in E8 (L2-AM-034): identical to the historical text in
    French, translated in English."""
    room = make_room([BOT, ALICE, BOB])
    event = invite_event(ALICE)
    history, decided = await run_invite(legacy, callbacks, legacy_config,
                                        room, event)
    refusal_fr = history[3][2]
    english = EN.translate("not_sole_allowed_member",
                           allowed_domains=f"@{DOMAIN}")
    assert as_log(decided) == [*history[:3], ("send", ROOM_ID, english),
                               *history[4:]]

    context = historical_invite_context(legacy_config, room, event)
    french = on_invite(make_config(lang="fr_FR"), context)
    assert french[3] == SendText(refusal_fr)
    assert as_log(french)[4:] == history[4:]


@pytest.mark.asyncio
async def test_c07_static_part_join_retries_are_execution(legacy, callbacks,
                                                          legacy_config):
    """C-07: the three historical join attempts are an execution mechanism
    (E12); the decided sequence is the historical one with a single Join."""
    legacy.fake.results["join"] = [JoinError("refused")] * 3
    room = make_room([BOT, ALICE])
    history, decided = await run_invite(legacy, callbacks, legacy_config,
                                        room, invite_event(ALICE))
    assert history[:3] == [("join", ROOM_ID)] * 3
    assert as_log(decided) == history[2:]
    assert decided.count(Join()) == 1


@pytest.mark.asyncio
@pytest.mark.parametrize("command", [
    "!am whatsapp", "!am ciao whatsapp", "!am ping whatsapp",
    "!am unbridge signal", "!am ciao signal", "!am sync signal",
])
async def test_allowed_bridge_commands_match_history(
        legacy, callbacks, legacy_config, command):
    """C-08, C-11, C-14."""
    history, decided = await run_message(
        legacy, callbacks, legacy_config, single_human_room(),
        message_event(ALICE, command))
    assert history
    assert as_log(decided) == history


@pytest.mark.asyncio
async def test_c09_static_part_invite_error_is_execution(legacy, callbacks,
                                                         legacy_config):
    """C-09: the error message and its delay are produced only on failure
    (execution, E12). The decided sequence is the historical one without
    them, and the Invite carries the historical error prefix."""
    legacy.fake.results["room_invite"] = [RoomInviteError("refused")]
    history, decided = await run_message(
        legacy, callbacks, legacy_config, single_human_room(),
        message_event(ALICE, "!am whatsapp"))
    assert history[2:4] == [("send", ROOM_ID, "!wa refused"), ("sleep", 3)]
    assert as_log(decided) == history[:2] + history[4:]
    assert decided[0] == Invite(WHATSAPP_BOT, error_prefix="!wa")
    assert f"{decided[0].error_prefix} refused" == history[2][2]


@pytest.mark.asyncio
@pytest.mark.parametrize("name, room, event", [
    ("C-10", two_humans_room(), message_event(ALICE, "!am whatsapp")),
    ("C-12", single_human_room(power_levels={SIGNAL_BOT: 100}),
     message_event(ALICE, "!am signal")),
    ("C-13", single_human_room(power_levels={SIGNAL_BOT: 50}),
     message_event(ALICE, "!am signal")),
    ("C-15", two_humans_room(), message_event(ALICE, "!am reset")),
    ("C-16 admin", two_humans_room(), message_event(ADMIN, "!wa list")),
    ("C-16 admin signal", two_humans_room(), message_event(ADMIN, "!sg list")),
    ("C-16 non-admin", single_human_room(), message_event(ALICE, "!wa list")),
    ("C-17", single_human_room(), message_event(WHATSAPP_PUPPET,
                                                f"!am {ALICE}")),
    ("C-18", single_human_room(), message_event(WHATSAPP_PUPPET,
                                                f"!am alice@{DOMAIN}")),
    ("C-19", single_human_room(), message_event(WHATSAPP_PUPPET,
                                                f"!am {BOT}")),
    ("C-20 suffix", single_human_room(),
     message_event(WHATSAPP_PUPPET, f"!am @x:evil{DOMAIN}")),
    ("C-20 colon", single_human_room(),
     message_event(WHATSAPP_PUPPET, f"!am @a:b:{DOMAIN}")),
    ("C-21 reset", single_human_room(), message_event(EVIL, "!am reset")),
    ("C-21 whatsapp", single_human_room(), message_event(EVIL,
                                                         "!am whatsapp")),
    ("C-23", single_human_room(), message_event(BOT, f"!am {ALICE}")),
    ("spaces", single_human_room(), message_event(ALICE, "  !am ciao signal ")),
])
async def test_message_scenarios_match_history(legacy, callbacks,
                                               legacy_config, name, room,
                                               event):
    history, decided = await run_message(legacy, callbacks, legacy_config,
                                         room, event)
    assert as_log(decided) == history


@pytest.mark.asyncio
async def test_c17_success_path_is_static(legacy, callbacks, legacy_config):
    """C-17 (success): invited message and promotions follow the Invite; on
    failure they are not executed (C-22, E12)."""
    history, decided = await run_message(
        legacy, callbacks, legacy_config, single_human_room(),
        message_event(WHATSAPP_PUPPET, f"!am {ALICE}"))
    assert decided == [
        SendBridgeCommand("whatsapp", f"!wa set-pl {BOT} 100"),
        Wait(3),
        Invite(ALICE, error_prefix="!wa"),
        SendText(f"{ALICE} has been invited."),
        SendBridgeCommand("whatsapp", f"!wa set-pl {ALICE} 100"),
        SendBridgeCommand("signal", f"!sg set-pl {ALICE} 100"),
    ]
    assert as_log(decided) == history


@pytest.mark.asyncio
async def test_c22_static_part_failed_invite(legacy, callbacks, legacy_config):
    """C-22: identical up to the Invite; the prefixed error message is the
    failure path, built from ``error_prefix`` (execution, E12)."""
    ghost = f"@ghost:{DOMAIN}"
    legacy.fake.results["room_invite"] = [RoomInviteError(f"{ghost} denied")]
    history, decided = await run_message(
        legacy, callbacks, legacy_config, single_human_room(),
        message_event(WHATSAPP_PUPPET, f"!am {ghost}"))
    assert as_log(decided)[:3] == history[:3]
    assert decided[2] == Invite(ghost, error_prefix="!wa")
    assert history[3:] == [("send", ROOM_ID,
                            f"{decided[2].error_prefix} {ghost} denied")]


# ── B. Actions and static list (E10-CA-01, E10-ARCH-01) ─────────────────────
ACTION_TYPES = (Forget, Invite, Join, Leave, SendBridgeCommand, SendText, Wait)


def all_decisions():
    """Representative decisions over every configuration."""
    invite_contexts = [
        InviteContext(True, True, bridge, sole)
        for bridge in (None, "whatsapp", "signal") for sole in (True, False)
    ]
    texts = ["!am reset", "!am whatsapp", "!am ciao whatsapp",
             "!am ping whatsapp", "!am signal", "!am unbridge signal",
             "!am ciao signal", "!am sync signal", "!wa list", "!sg list",
             "hello"]
    message_contexts = [
        MessageContext(False, text, True, True, True, admin_signal, None)
        for text in texts for admin_signal in (True, False)
    ] + [MessageContext(False, "!am x", False, False, False, False, ALICE)]
    for config in CONFIGS.values():
        for context in invite_contexts:
            yield config, context, on_invite(config, context)
        for context in message_contexts:
            yield config, context, on_message(config, context)


def test_decisions_are_static_lists_of_actions():
    for _, _, decided in all_decisions():
        assert type(decided) is list
        assert all(isinstance(a, ACTION_TYPES) for a in decided)


def test_decisions_are_deterministic():
    for config, context, decided in all_decisions():
        decide = (on_invite if isinstance(context, InviteContext)
                  else on_message)
        assert decide(config, context) == decided


@pytest.mark.parametrize("action", [
    Join(), Leave(), Forget(), SendText("x"), SendBridgeCommand("signal", "x"),
    Wait(3), Invite(ALICE), Invite(ALICE, error_prefix="!wa"),
])
def test_actions_are_immutable(action):
    for field in fields(action) or [None]:
        with pytest.raises(FrozenInstanceError):
            setattr(action, field.name if field else "extra", "changed")


def test_actions_module_exports_only_action_types():
    assert set(actions.__all__) == ({t.__name__ for t in ACTION_TYPES}
                                    | {"Action"})


def test_invite_default_error_prefix_is_none():
    assert Invite(ALICE).error_prefix is None


def test_contexts_are_immutable():
    context = MessageContext(False, "x", True, True, True, True, None)
    with pytest.raises(FrozenInstanceError):
        context.text = "y"


# ── C. Purity and dependency isolation (E10-CA-02, E10-CA-09) ───────────────
# ``arn_messager.config`` provides the ``Config`` annotation (E10-R1,
# AUD-E10-TYPE); ``test_engine_does_not_load_nio_transitively`` checks that
# no imported module brings matrix-nio in.
ALLOWED_IMPORTS = {"dataclasses", "arn_messager.actions", "arn_messager.i18n",
                   "arn_messager.mautrix", "arn_messager.config"}


@pytest.mark.parametrize("module", [decisions, actions])
def test_imports_are_restricted(module):
    tree = ast.parse(Path(module.__file__).read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            imported.add(node.module)
    assert imported <= ALLOWED_IMPORTS
    assert not any(name.split(".")[0] == "nio" for name in imported)


def test_engine_does_not_load_nio_transitively():
    src = Path(decisions.__file__).resolve().parents[1]
    code = ("import sys, arn_messager.decisions; "
            "sys.exit(any(m == 'nio' or m.startswith('nio.') "
            "for m in sys.modules))")
    result = subprocess.run([sys.executable, "-I", "-c",
                             f"import sys; sys.path.insert(0, {str(src)!r}); "
                             + code], check=False)
    assert result.returncode == 0


def test_no_side_effect_during_decisions(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("side effect during a decision")

    monkeypatch.setattr(socket.socket, "connect", forbidden)
    monkeypatch.setattr(socket, "create_connection", forbidden)
    monkeypatch.setattr(time, "sleep", forbidden)
    monkeypatch.setattr(asyncio, "sleep", forbidden)
    monkeypatch.setattr(subprocess, "Popen", forbidden)
    monkeypatch.setattr("builtins.open", forbidden)
    assert sum(1 for _ in all_decisions()) > 0


def test_decisions_do_not_log(caplog):
    caplog.clear()
    list(all_decisions())
    assert caplog.records == []


def test_inputs_are_not_mutated():
    for config, context, _ in all_decisions():
        before = (copy.deepcopy(context), repr(config))
        decide = (on_invite if isinstance(context, InviteContext)
                  else on_message)
        decide(config, context)
        assert (context, repr(config)) == before


def test_no_coroutine_in_engine():
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    assert not [n for n in ast.walk(tree)
                if isinstance(n, (ast.AsyncFunctionDef, ast.Await))]


# ── D. Configured prefixes and E9 commands (E10-CA-04, S-03) ────────────────
def test_configured_prefixes_are_used():
    config = make_config(wa="?whats", sg="+sig")
    context = MessageContext(False, f"!am {ALICE}", False, False, False,
                             False, ALICE)
    wa = BridgeCommands(config.networks["whatsapp"])
    sg = BridgeCommands(config.networks["signal"])
    assert on_message(config, context) == [
        SendBridgeCommand("whatsapp", wa.set_power_level(BOT, 100)),
        Wait(3),
        Invite(ALICE, error_prefix="?whats"),
        SendText(f"{ALICE} has been invited."),
        SendBridgeCommand("whatsapp", wa.set_power_level(ALICE, 100)),
        SendBridgeCommand("signal", sg.set_power_level(ALICE, 100)),
    ]
    invite = on_invite(config, InviteContext(True, True, "signal", False))
    assert invite[1:4] == [SendBridgeCommand("whatsapp", "?whats reconnect"),
                           Wait(3),
                           SendBridgeCommand("signal", "+sig set-relay")]


def test_admin_relay_uses_configured_prefixes():
    config = make_config(wa="?whats", sg="+sig")
    relay = MessageContext(False, "+sig list", True, False, True, False, None)
    assert on_message(config, relay) == [
        SendBridgeCommand("signal", "+sig list")]
    historical = MessageContext(False, "!wa list", True, False, True, False,
                                None)
    assert on_message(config, historical) == []


def test_admin_relay_requires_space_after_prefix():
    context = MessageContext(False, "!walist", True, False, True, False, None)
    assert on_message(MIXED, context) == []


def test_no_hardcoded_bridge_prefix_or_domain_in_engine():
    text = SOURCE.read_text(encoding="utf-8")
    assert "!wa" not in text and "!sg" not in text
    assert DOMAIN not in text


def test_promotion_level_is_the_named_legacy_constant():
    assert LEGACY_PROMOTION_LEVEL == 100


# ── E. Single-bridge configurations (§10.7.6, §10.7.8, E10-CA-05 to 08) ─────
SIGNAL_CONFIGS = ["signal-only", "signal-only-full"]
WHATSAPP_CONFIGS = ["whatsapp-only", "whatsapp-only-full"]


def bridge_commands_for(decided, network):
    return [a for a in decided
            if isinstance(a, SendBridgeCommand) and a.network == network]


def refusal(network, translator=EN):
    return [SendText(translator.translate(
        "bridge_disabled", network=NETWORK_DISPLAY_NAMES[network]))]


def test_no_command_ever_targets_a_disabled_network():
    """E10-CA-05, ARB-E10-01: over every configuration and context."""
    for config, _, decided in all_decisions():
        for action in decided:
            if isinstance(action, SendBridgeCommand):
                assert config.networks[action.network].enabled
                prefix = config.networks[action.network].command_prefix
                assert action.body.startswith(prefix + " ")


def test_no_rerouting_between_networks():
    """No WhatsApp operation is replaced by a Signal one, or conversely."""
    for config, context, decided in all_decisions():
        if isinstance(context, MessageContext) and "whatsapp" in context.text:
            assert not bridge_commands_for(decided, "signal")
        if isinstance(context, MessageContext) and "signal" in context.text:
            assert not bridge_commands_for(decided, "whatsapp")


@pytest.mark.parametrize("name", SIGNAL_CONFIGS)
def test_signal_only_invite_request_omits_whatsapp_promotion(name):
    """E10-ARCH-03, E10-CA-06: no WhatsApp promotion, no associated delay,
    no Signal substitute; direct invitation; independent actions kept."""
    config = CONFIGS[name]
    context = MessageContext(False, f"!am {ALICE}", False, False, False,
                             False, ALICE)
    assert on_message(config, context) == [
        Invite(ALICE, error_prefix=None),
        SendText(f"{ALICE} has been invited."),
        SendBridgeCommand("signal", f"!sg set-pl {ALICE} 100"),
    ]


@pytest.mark.parametrize("name", WHATSAPP_CONFIGS)
def test_whatsapp_only_invite_request(name):
    context = MessageContext(False, f"!am {ALICE}", False, False, False,
                             False, ALICE)
    assert on_message(CONFIGS[name], context) == [
        SendBridgeCommand("whatsapp", f"!wa set-pl {BOT} 100"),
        Wait(3),
        Invite(ALICE, error_prefix="!wa"),
        SendText(f"{ALICE} has been invited."),
        SendBridgeCommand("whatsapp", f"!wa set-pl {ALICE} 100"),
    ]


@pytest.mark.parametrize("name", SIGNAL_CONFIGS)
@pytest.mark.parametrize("sender_bridge", [None, "whatsapp", "signal"])
@pytest.mark.parametrize("sole", [True, False])
def test_signal_only_invitation_has_no_reconnect_nor_its_delay(
        name, sender_bridge, sole):
    """ARB-E10-01, ARB-E10-03, ARB-E10-06: no WhatsApp reconnect and no
    3-second delay; the remaining historical actions keep their order."""
    config = CONFIGS[name]
    context = InviteContext(True, True, sender_bridge, sole)
    decided = on_invite(config, context)
    mixed = on_invite(MIXED, context)
    removed = [SendBridgeCommand("whatsapp", "!wa reconnect"), Wait(3)]
    assert mixed[1:3] == removed
    expected = [mixed[0], *mixed[3:]]
    if sender_bridge == "whatsapp":
        expected.remove(SendBridgeCommand("whatsapp", "!wa set-relay"))
    assert decided == expected


@pytest.mark.parametrize("name", WHATSAPP_CONFIGS)
def test_whatsapp_only_invitation_by_configured_signal_bot(name):
    """§10.7.6: join; WhatsApp reconnect and delay; no Signal set-relay;
    ask_portal_admin kept (ARB-E10-06, ARB-E10-07)."""
    decided = on_invite(CONFIGS[name],
                            InviteContext(True, True, "signal", False))
    assert decided == [
        Join(),
        SendBridgeCommand("whatsapp", "!wa reconnect"),
        Wait(3),
        SendText(EN.translate("ask_portal_admin", example_instance=DOMAIN)),
    ]


@pytest.mark.parametrize("name", ["signal-only"])
def test_invitation_by_disabled_bridge_without_configured_bot(name):
    """ARB-E10-06: MXID not configured → path of the other invitations,
    under the historical conditions (context without sender_bridge)."""
    config = CONFIGS[name]
    assert config.networks["whatsapp"].bot is None
    sole = on_invite(config, InviteContext(True, True, None, True))
    assert sole == [Join(), SendText(EN.translate("ask_im"))]
    refused = on_invite(config, InviteContext(True, True, None, False))
    assert refused[1:] == [
        SendText(EN.translate("not_sole_allowed_member",
                              allowed_domains=f"@{DOMAIN}")),
        Wait(3), Leave(), Forget()]


@pytest.mark.parametrize("name, command, network", [
    (n, c, "whatsapp") for n in SIGNAL_CONFIGS
    for c in ("!am whatsapp", "!am ciao whatsapp", "!am ping whatsapp")
] + [
    (n, c, "signal") for n in WHATSAPP_CONFIGS
    for c in ("!am signal", "!am unbridge signal", "!am ciao signal",
              "!am sync signal")
])
@pytest.mark.parametrize("signal_admin", [True, False])
def test_allowed_request_for_disabled_bridge_is_refused(name, command,
                                                         network,
                                                         signal_admin):
    """ARB-E10-02, E10-CA-08: refusal message only, no other effect."""
    context = MessageContext(False, command, True, True, False, signal_admin,
                             None)
    assert on_message(CONFIGS[name], context) == refusal(network)


@pytest.mark.parametrize("name", SIGNAL_CONFIGS)
def test_reset_with_whatsapp_disabled_is_refused(name):
    """§10.7.6: « !am reset » satisfying the historical conditions."""
    context = MessageContext(False, "!am reset", True, False, False, False,
                             None)
    assert on_message(CONFIGS[name], context) == refusal("whatsapp")


def test_reset_without_historical_condition_is_ignored():
    context = MessageContext(False, "!am reset", False, True, False, False,
                             None)
    assert on_message(SIGNAL_ONLY, context) == []


@pytest.mark.parametrize("name", SIGNAL_CONFIGS)
def test_not_allowed_request_for_disabled_bridge_is_not_refused(name):
    """Historical conditions unchanged: without « allowed », no refusal and
    the historical processing continues (no !am <mxid> match)."""
    context = MessageContext(False, "!am whatsapp", True, False, False,
                             False, None)
    assert on_message(CONFIGS[name], context) == []


def test_refusal_follows_the_configured_language():
    config = make_config(WHATSAPP_DISABLED_BARE + SIGNAL_ENABLED,
                         lang="fr_FR")
    context = MessageContext(False, "!am whatsapp", True, True, False, False,
                             None)
    assert on_message(config, context) == [SendText(
        "Le bridge WhatsApp est désactivé. Consultez votre administrateur.")]


@pytest.mark.parametrize("networks, text, expected", [
    # ARB-E10-05: disabled network with a configured prefix → refusal.
    (WHATSAPP_ENABLED + SIGNAL_DISABLED_FULL, "!sg list", "refusal-signal"),
    (WHATSAPP_DISABLED_FULL + SIGNAL_ENABLED, "!wa list", "refusal-whatsapp"),
    # Disabled network without prefix → not recognized, processing continues.
    (WHATSAPP_ENABLED + SIGNAL_DISABLED_BARE, "!sg list", "nothing"),
    (WHATSAPP_DISABLED_BARE + SIGNAL_ENABLED, "!wa list", "nothing"),
    # Enabled network → historical relay.
    (WHATSAPP_ENABLED + SIGNAL_DISABLED_FULL, "!wa list", "relay-whatsapp"),
    (WHATSAPP_DISABLED_FULL + SIGNAL_ENABLED, "!sg list", "relay-signal"),
])
def test_admin_relay_single_bridge(networks, text, expected):
    context = MessageContext(False, text, True, False, True, False, None)
    decided = on_message(make_config(networks), context)
    kind, _, network = expected.partition("-")
    if kind == "refusal":
        assert decided == refusal(network)
    elif kind == "relay":
        assert decided == [SendBridgeCommand(network, text)]
    else:
        assert decided == []


def test_disabled_prefix_without_space_falls_through_to_invite_request():
    """Unrecognized relay: the historical processing continues to
    ``!am <mxid>`` (here: a matching target)."""
    context = MessageContext(False, "!sg list", True, False, True, False,
                             ALICE)
    decided = on_message(make_config(WHATSAPP_ENABLED
                                         + SIGNAL_DISABLED_BARE), context)
    assert Invite(ALICE, error_prefix="!wa") in decided


@pytest.mark.parametrize("name", SIGNAL_CONFIGS)
def test_signal_only_invite_failure_reporting_is_silent(name):
    """ARB-E10-04 (E10 part): no prefix available → no message on failure;
    the failure is only logged by the executor (E12)."""
    context = MessageContext(False, f"!am {ALICE}", False, False, False,
                             False, ALICE)
    invites = [a for a in on_message(CONFIGS[name], context)
               if isinstance(a, Invite)]
    assert invites == [Invite(ALICE, error_prefix=None)]


def test_signal_link_with_absent_shared_number():
    config = make_config(WHATSAPP_ENABLED + SIGNAL_ENABLED.replace(
        f'    shared_number: "{SHARED_NUMBER}"\n', ""))
    assert config.networks["signal"].shared_number is None
    context = MessageContext(False, "!am signal", True, True, False, False,
                             None)
    assert on_message(config, context) == [SendText(EN.translate(
        "signal_missing_bridge", bot_number=""))]


def test_missing_network_section_is_treated_as_disabled():
    """D-05 allows a configuration that only declares WhatsApp."""
    config = make_config(WHATSAPP_ENABLED)
    assert "signal" not in config.networks
    context = MessageContext(False, f"!am {ALICE}", False, False, False,
                             False, ALICE)
    assert not bridge_commands_for(on_message(config, context), "signal")
    signal = MessageContext(False, "!am signal", True, True, False, True,
                            None)
    assert on_message(config, signal) == refusal("signal")


def test_disabled_networks_never_instantiate_bridge_commands(monkeypatch):
    """§10.7.3: no ``BridgeCommands`` for a disabled network."""
    created = []
    original = decisions.BridgeCommands

    def tracking(network):
        created.append(network)
        return original(network)

    monkeypatch.setattr(decisions, "BridgeCommands", tracking)
    for config, _, _ in all_decisions():
        pass
    assert created and all(network.enabled for network in created)


# ── F. Help messages, decision order and historical authorizations ──────────
def test_help_messages_are_unchanged_in_every_configuration():
    """ARB-E10-07."""
    for config in CONFIGS.values():
        sole = on_invite(config, InviteContext(True, True, None, True))
        assert sole[-1] == SendText(EN.translate("ask_im"))
        bridge = on_invite(config, InviteContext(True, True, "whatsapp",
                                                     False))
        assert bridge[-1] == SendText(EN.translate(
            "ask_portal_admin", example_instance=DOMAIN))


@pytest.mark.parametrize("context", [
    InviteContext(False, True, "whatsapp", True),
    InviteContext(True, False, "whatsapp", True),
])
def test_invitations_failing_historical_checks_produce_nothing(context):
    for config in CONFIGS.values():
        assert on_invite(config, context) == []


def test_bot_itself_and_own_messages_produce_nothing():
    for config in CONFIGS.values():
        own = MessageContext(True, f"!am {ALICE}", True, True, True, True,
                             ALICE)
        assert on_message(config, own) == []
        self_target = MessageContext(False, f"!am {BOT}", False, False,
                                     False, False, BOT)
        assert on_message(config, self_target) == []


def test_reset_takes_precedence_and_needs_no_allowed_condition():
    context = MessageContext(False, "!am reset", True, False, True, False,
                             None)
    assert on_message(MIXED, context) == [
        SendBridgeCommand("whatsapp", "!wa set-relay")]


def test_unknown_am_command_without_target_is_ignored():
    context = MessageContext(False, "!am foo", True, True, True, True, None)
    for config in CONFIGS.values():
        assert on_message(config, context) == []


def test_refusal_message_lists_all_allowed_domains():
    config = parse_config(
        repr_config_with_domains(["a.example.org", "b.example.org"]))
    decided = on_invite(config, InviteContext(True, True, None, False))
    assert decided[-4] == SendText(EN.translate(
        "not_sole_allowed_member",
        allowed_domains=format_allowed_domains(["a.example.org",
                                                "b.example.org"])))


def repr_config_with_domains(domains):
    base = Path(__file__).resolve().parent.parent / "fixtures" \
        / "config-minimal.yml"
    text = base.read_text(encoding="utf-8")
    lines = "".join(f'\n    - "{d}"' for d in domains)
    return text.replace('  allowed_domains:\n    - "users.example.org"',
                        f"  allowed_domains:{lines}")


# ── G. Type annotations (E10-R1, AUD-E10-TYPE) ─────────────────────────────
def test_action_union_lists_the_seven_action_types():
    assert set(typing.get_args(actions.Action)) == set(ACTION_TYPES)
    assert all(cls.__bases__ == (object,) for cls in ACTION_TYPES)


@pytest.mark.parametrize("cls, field", [
    (Invite, "error_prefix"),
    (InviteContext, "sender_bridge"),
    (MessageContext, "invite_target"),
])
def test_optional_fields_are_annotated_as_optional(cls, field):
    assert typing.get_type_hints(cls)[field] == (str | None)


def test_invite_error_prefix_default_is_unchanged():
    assert {f.name: f.default for f in fields(Invite)}["error_prefix"] is None


@pytest.mark.parametrize("function, context", [
    (on_invite, InviteContext),
    (on_message, MessageContext),
])
def test_public_functions_are_annotated(function, context):
    assert typing.get_type_hints(function) == {
        "config": Config, "context": context, "return": list[actions.Action]}
