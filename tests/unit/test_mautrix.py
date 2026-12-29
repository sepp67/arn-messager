"""Tests unitaires de arn_messager.mautrix (E9, L2-AM-007, L2-AM-030).

La conformité historique est vérifiée en exécutant les callbacks du script
historique (faux objets E3) et en comparant chaque commande envoyée à celle
produite par BridgeCommands avec les préfixes historiques.
"""

import ast
import asyncio
import importlib
import re
import sys
import time
import warnings
from pathlib import Path

import pytest
import yaml

from conftest import (
    ALICE,
    BOT,
    KNOWN_ESCAPE_WARNING_LINE,
    ROOM_ID,
    SIGNAL_BOT,
    WHATSAPP_BOT,
    WHATSAPP_PUPPET,
    RoomInviteError,
    invite_event,
    make_room,
    message_event,
)
from arn_messager import mautrix
from arn_messager.config import NetworkConfig, validate_config
from arn_messager.mautrix import BridgeCommands
from arn_messager.mxid import parse_mxid

FIXTURE = Path(__file__).resolve().parent.parent / "fixtures" / "config-minimal.yml"


def network(name, prefix, enabled=True):
    return NetworkConfig(name=name, enabled=enabled,
                         bot=parse_mxid(f"@{name}bot:bridges.example.org"),
                         command_prefix=prefix,
                         puppet_regex=re.compile(f"{name}_.+"))


@pytest.fixture
def wa():
    return BridgeCommands(network("whatsapp", "!wa"))


@pytest.fixture
def sg():
    return BridgeCommands(network("signal", "!sg"))


SIMPLE = [("set_relay", "set-relay"), ("create", "create"),
          ("invite_link", "invite-link"), ("delete_portal", "delete-portal"),
          ("ping", "ping"), ("unbridge", "unbridge"), ("sync", "sync"),
          ("reconnect", "reconnect")]


# ── A. Commandes nominales ──────────────────────────────────────────────────
@pytest.mark.parametrize("method, verb", SIMPLE)
@pytest.mark.parametrize("name, prefix", [("whatsapp", "!wa"),
                                          ("signal", "!sg")])
def test_simple_commands_with_historical_prefixes(method, verb, name, prefix):
    result = getattr(BridgeCommands(network(name, prefix)), method)()

    assert result == f"{prefix} {verb}"
    assert isinstance(result, str)


@pytest.mark.parametrize("cmds, expected", [
    ("wa", "!wa set-pl @alice:example.org 100"),
    ("sg", "!sg set-pl @alice:example.org 100"),
])
def test_set_power_level_example(cmds, expected, request):
    assert request.getfixturevalue(cmds).set_power_level(
        "@alice:example.org", 100) == expected


def test_prefix_property_and_repr(wa):
    assert wa.prefix == "!wa"
    assert repr(wa) == "BridgeCommands(prefix='!wa')"
    with pytest.raises(AttributeError):
        wa.prefix = "!sg"
    with pytest.raises(AttributeError):
        wa.other = 1


def test_works_with_config_loaded_by_e6():
    config = validate_config(
        yaml.safe_load(FIXTURE.read_text(encoding="utf-8")))

    assert BridgeCommands(config.networks["whatsapp"]).create() == "!wa create"


# ── B. Préfixes personnalisés ───────────────────────────────────────────────
@pytest.mark.parametrize("method, verb", SIMPLE)
@pytest.mark.parametrize("prefix", ["!whatsapp", "?w", "!signal-bridge",
                                    "§é", "!wa2"])
def test_custom_prefix_is_used_exactly(method, verb, prefix):
    result = getattr(BridgeCommands(network("whatsapp", prefix)), method)()

    assert result == f"{prefix} {verb}"
    assert not result.startswith(("!wa ", "!sg "))


def test_independent_instances_with_different_prefixes():
    whatsapp = BridgeCommands(network("whatsapp", "!w"))
    signal = BridgeCommands(network("signal", "!s"))

    for _ in range(3):
        assert whatsapp.create() == "!w create"
        assert signal.sync() == "!s sync"
        assert whatsapp.raw("x") == "!w x"
        assert signal.set_power_level("@a:example.org", 50) == (
            "!s set-pl @a:example.org 50")


def test_prefix_is_not_normalised():
    # Le chargeur de configuration applique les restrictions d'E9bis
    # (ARB-E10-08) ; ce test construit directement un NetworkConfig, sans
    # chargeur, pour vérifier que BridgeCommands reprend le préfixe fourni
    # tel quel, sans le normaliser.
    assert BridgeCommands(network("whatsapp", "!wa ")).ping() == "!wa  ping"
    assert BridgeCommands(network("whatsapp", "!WA")).ping() == "!WA ping"


def test_disabled_network_without_prefix_is_refused():
    cfg = NetworkConfig(name="signal", enabled=False)

    with pytest.raises(ValueError, match="networks.signal.command_prefix"):
        BridgeCommands(cfg)


def test_disabled_network_with_prefix_is_accepted():
    assert BridgeCommands(network("signal", "!sg", enabled=False)).sync() == (
        "!sg sync")


@pytest.mark.parametrize("value", [None, {"command_prefix": "!wa"}, "!wa"])
def test_requires_network_config(value):
    with pytest.raises(TypeError):
        BridgeCommands(value)


# ── C. Niveaux de pouvoir ───────────────────────────────────────────────────
@pytest.mark.parametrize("mxid, level, expected", [
    ("@alice:example.org", 100, "!wa set-pl @alice:example.org 100"),
    ("@alice:example.org", 50, "!wa set-pl @alice:example.org 50"),
    ("@bot:hote:8448", 100, "!wa set-pl @bot:hote:8448 100"),
    ("@a:[2001:db8::1]:8448", 0, "!wa set-pl @a:[2001:db8::1]:8448 0"),
])
def test_set_power_level_uses_given_values(wa, mxid, level, expected):
    assert wa.set_power_level(mxid, level) == expected
    assert wa.set_power_level(parse_mxid(mxid), level) == expected


def test_set_power_level_never_uses_configured_owner_level(wa):
    data = yaml.safe_load(FIXTURE.read_text(encoding="utf-8"))
    data["power_levels"] = {"owner": 42, "technical": 99}
    config = validate_config(data)
    cmds = BridgeCommands(config.networks["whatsapp"])

    assert cmds.set_power_level("@a:example.org", 100).endswith(" 100")
    assert cmds.set_power_level("@a:example.org", 50).endswith(" 50")
    assert " 42" not in cmds.set_power_level("@a:example.org", 100)


# ── D. raw() : préfixe ajouté (arbitrage E9, option A) ──────────────────────
@pytest.mark.parametrize("text, expected", [
    ("list", "!wa list"),
    ("@x:example.org is not in the room.", "!wa @x:example.org is not in the room."),
    ("invitation refusée — réessayez", "!wa invitation refusée — réessayez"),
    ("deux  espaces ", "!wa deux  espaces "),
    ("!wa list", "!wa !wa list"),
])
def test_raw_prefixes_text_unchanged(wa, text, expected):
    assert wa.raw(text) == expected


def test_raw_with_signal_prefix(sg):
    assert sg.raw("erreur") == "!sg erreur"


# ── E. Délais historiques ───────────────────────────────────────────────────
EXPECTED_DELAYS = {  # ligne du script historique → constante
    138: "LEGACY_DELAY_AFTER_RECONNECT",
    173: "LEGACY_DELAY_AFTER_REFUSAL",
    206: "LEGACY_DELAY_AFTER_WHATSAPP_BOT_INVITE",
    212: "LEGACY_DELAY_AFTER_INVITE_ERROR",
    214: "LEGACY_DELAY_AFTER_CREATE",
    216: "LEGACY_DELAY_AFTER_SET_RELAY",
    285: "LEGACY_DELAY_AFTER_SELF_PROMOTION",
}


def legacy_sleeps(legacy_script):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        tree = ast.parse(legacy_script.read_text(encoding="utf-8"))
    assert [(w.category, w.lineno) for w in caught] == [
        (SyntaxWarning, KNOWN_ESCAPE_WARNING_LINE)]
    return {node.lineno: node.args[0].value for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            and getattr(node.func, "id", None) == "sleep"}


def test_delay_constants_match_historical_sleeps(legacy_script):
    sleeps = legacy_sleeps(legacy_script)

    assert set(sleeps) == set(EXPECTED_DELAYS)
    assert {line: getattr(mautrix, name)
            for line, name in EXPECTED_DELAYS.items()} == sleeps


def test_delay_values():
    assert [getattr(mautrix, name) for name in EXPECTED_DELAYS.values()] == [
        3, 3, 3, 3, 3, 7, 3]
    assert sorted(n for n in mautrix.__all__ if n.startswith("LEGACY_DELAY")) == (
        sorted(EXPECTED_DELAYS.values()))


def test_building_commands_never_waits(wa, monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("aucune attente attendue")

    monkeypatch.setattr(time, "sleep", forbidden)
    monkeypatch.setattr(asyncio, "sleep", forbidden)
    for method, _ in SIMPLE:
        getattr(wa, method)()
    wa.set_power_level("@a:example.org", 100)
    wa.raw("x")


# ── F. Conformité historique (callbacks de 8705fa8 + E2) ────────────────────
def sent(legacy):
    return [entry[2] for entry in legacy.fake.log if entry[0] == "send"]


def single_human_room(**kwargs):
    return make_room([BOT, ALICE, WHATSAPP_BOT, WHATSAPP_PUPPET], **kwargs)


@pytest.mark.asyncio
async def test_invite_by_whatsapp_bot(legacy, callbacks, wa):
    await callbacks.invite(make_room([BOT, WHATSAPP_BOT]),
                           invite_event(WHATSAPP_BOT))

    assert sent(legacy)[:2] == [wa.reconnect(), wa.set_relay()]


@pytest.mark.asyncio
async def test_invite_by_signal_bot_keeps_whatsapp_reconnect(
        legacy, callbacks, wa, sg):
    # Historique (L2-AM-007, legacy_defect C-04) : reconnect préfixé !wa
    # même pour Signal ; le choix du réseau relève d'E10.
    await callbacks.invite(make_room([BOT, SIGNAL_BOT]),
                           invite_event(SIGNAL_BOT))

    assert sent(legacy)[:2] == [wa.reconnect(), sg.set_relay()]


@pytest.mark.asyncio
async def test_whatsapp_bridging_sequence(legacy, callbacks, wa):
    await callbacks.message(single_human_room(),
                            message_event(ALICE, "!am whatsapp"))

    assert sent(legacy) == [wa.create(), wa.set_relay(), wa.invite_link()]


@pytest.mark.asyncio
async def test_whatsapp_bridging_error_is_raw_prefixed(legacy, callbacks, wa):
    legacy.fake.results["room_invite"] = [RoomInviteError("invitation refusée")]
    await callbacks.message(single_human_room(),
                            message_event(ALICE, "!am whatsapp"))

    assert sent(legacy)[0] == wa.raw("invitation refusée")


@pytest.mark.asyncio
@pytest.mark.parametrize("command, method", [
    ("!am ciao whatsapp", "delete_portal"), ("!am ping whatsapp", "ping"),
    ("!am reset", "set_relay"),
])
async def test_whatsapp_commands(legacy, callbacks, wa, command, method):
    await callbacks.message(single_human_room(), message_event(ALICE, command))

    assert sent(legacy) == [getattr(wa, method)()]


@pytest.mark.asyncio
@pytest.mark.parametrize("command, method", [
    ("!am unbridge signal", "unbridge"), ("!am ciao signal", "delete_portal"),
    ("!am sync signal", "sync"), ("!am signal", "invite_link"),
])
async def test_signal_commands(legacy, callbacks, sg, command, method):
    room = single_human_room(power_levels={SIGNAL_BOT: 100})
    await callbacks.message(room, message_event(ALICE, command))

    assert sent(legacy) == [getattr(sg, method)()]


@pytest.mark.asyncio
async def test_invite_sequence_power_levels(legacy, callbacks, wa, sg):
    await callbacks.message(single_human_room(),
                            message_event(WHATSAPP_PUPPET, f"!am {ALICE}"))

    assert sent(legacy) == [
        wa.set_power_level(BOT, 100),
        f"{ALICE} has been invited.",
        wa.set_power_level(ALICE, 100),
        sg.set_power_level(ALICE, 100),
    ]


@pytest.mark.asyncio
async def test_failed_invite_error_is_raw_prefixed(legacy, callbacks, wa):
    legacy.fake.results["room_invite"] = [RoomInviteError("not allowed")]
    await callbacks.message(single_human_room(),
                            message_event(WHATSAPP_PUPPET, f"!am {ALICE}"))

    assert sent(legacy)[-1] == wa.raw("not allowed")
    assert legacy.fake.log[-2] == ("room_invite", ROOM_ID, ALICE)


def test_historical_verbs_only(legacy_script):
    source = legacy_script.read_text(encoding="utf-8")
    for _, verb in SIMPLE + [("set_power_level", "set-pl")]:
        assert f" {verb}" in source
    module = Path(mautrix.__file__).read_text(encoding="utf-8")
    for newer in ("create-group", "sync-portal", "sync group"):
        assert newer not in module


# ── G. Indépendance du module ───────────────────────────────────────────────
def test_no_hardcoded_prefix_and_no_matrix_dependency():
    tree = ast.parse(Path(mautrix.__file__).read_text(encoding="utf-8"))
    strings = [node.value for node in ast.walk(tree)
               if isinstance(node, ast.Constant) and isinstance(node.value, str)]
    assert not any("!wa" in s or "!sg" in s for s in strings)
    imported = {node.module for node in ast.walk(tree)
                if isinstance(node, ast.ImportFrom)}
    imported |= {alias.name for node in ast.walk(tree)
                 if isinstance(node, ast.Import) for alias in node.names}
    assert imported == {"arn_messager.config"}


def test_import_has_no_side_effect():
    before = set(sys.modules)
    importlib.reload(mautrix)

    assert not {name for name in set(sys.modules) - before
                if name.split(".")[0] in {"nio", "aiohttp", "socket"}}


def test_configuration_is_not_modified(wa):
    cfg = network("whatsapp", "!wa")
    snapshot = (cfg.name, cfg.enabled, cfg.bot, cfg.command_prefix,
                cfg.puppet_regex, cfg.shared_number)
    cmds = BridgeCommands(cfg)
    for method, _ in SIMPLE:
        getattr(cmds, method)()
    cmds.set_power_level("@a:example.org", 1)
    cmds.raw("x")

    assert (cfg.name, cfg.enabled, cfg.bot, cfg.command_prefix,
            cfg.puppet_regex, cfg.shared_number) == snapshot
