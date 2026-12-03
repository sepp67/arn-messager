"""Configuration commune des tests.

Faux objets matrix-nio (E3) : seuls les attributs et signatures réellement
utilisés par arn-messager.py sont reproduits, d'après matrix-nio 0.20.1
(nio/client/async_client.py, nio/responses.py, nio/rooms.py,
nio/events/*.py), inchangés en 0.26.0 : tests/test_nio_compat.py les
confronte à la version installée. Aucun comportement Matrix n'est simulé.
"""

import importlib.util
import logging
import socket
import sys
import time
import traceback
import types
import warnings
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, create_autospec

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
LEGACY_SCRIPT = REPO_ROOT / "arn-messager.py"

# Défaut historique déjà caractérisé en E1 (tests/test_collect.py).
KNOWN_ESCAPE_WARNING_LINE = 263

# ── Configuration représentative de l'installation d'origine ────────────────
# Valeurs factices : aucun compte, numéro ni secret réel.
DOMAIN = "sans-nuage.fr"
BOT = f"@arnmessager:{DOMAIN}"
WHATSAPP_BOT = f"@whatsappbot:{DOMAIN}"
SIGNAL_BOT = f"@signalbot:{DOMAIN}"
WHATSAPP_PUPPET = f"@whatsapp_33600000000:{DOMAIN}"
ALICE = f"@alice:{DOMAIN}"
BOB = f"@bob:{DOMAIN}"
ADMIN = f"@admin:{DOMAIN}"
ROOM_ID = f"!portail:{DOMAIN}"
FAKE_PASSWORD = "MOT-DE-PASSE-TEST"
FAKE_TOKEN = "syt_FAUX_TOKEN_TEST"
FAKE_DEVICE_ID = "FAUXDEVICE"


def make_legacy_config():
    """Configuration telle que la renvoie load_config() pour sans-nuage.fr."""
    return {
        "bot_name": "ARN-Messager",
        "im_bridged": ["Whatsapp"],
        "ask_portal_admin": "ask_portal_admin",
        "device_name": "TESTDEVIC",
        "lang": "en_US",
        "supervisor_botadmin": BOT,
        "server": f"https://matrix.{DOMAIN}",
        "botusers": [DOMAIN],
        "whatsapp": {
            "bot": WHATSAPP_BOT,
            "command_prefix": "!wa",
            "puppet": "@whatsapp_[0-9]+",
        },
        "signal": {
            "bot": SIGNAL_BOT,
            "command_prefix": "!sg",
            "puppet": "@signal_[0-9a-f-]+",
        },
        "admins": [ADMIN],
        "bot_number": "+33 0 00 00 00 00",
    }


# ── Faux matrix-nio ──────────────────────────────────────────────────────────
class _FakeErrorResponse:
    """nio.responses.ErrorResponse : attributs message et status_code."""

    def __init__(self, message, status_code=None):
        self.message = message
        self.status_code = status_code

    def __repr__(self):
        return f"{type(self).__name__}({self.message!r})"


class JoinError(_FakeErrorResponse):
    pass


class RoomInviteError(_FakeErrorResponse):
    pass


class LoginError(_FakeErrorResponse):
    pass


class LoginResponse:
    """nio.responses.LoginResponse(user_id, device_id, access_token)."""

    def __init__(self, user_id, device_id, access_token):
        self.user_id = user_id
        self.device_id = device_id
        self.access_token = access_token


class JoinResponse:
    def __init__(self, room_id):
        self.room_id = room_id


class RoomInviteResponse:
    pass


class AsyncClientSpec:
    """Signatures de nio.AsyncClient 0.20.1 utilisées par le script."""

    user_id = None
    access_token = None
    device_id = None

    async def join(self, room_id): ...

    async def room_send(self, room_id, message_type, content, tx_id=None,
                        ignore_unverified_devices=False): ...

    async def room_invite(self, room_id, user_id): ...

    async def room_leave(self, room_id): ...

    async def room_forget(self, room_id): ...

    async def login(self, password=None, device_name="", token=None): ...


def make_room(users, power_levels=None, room_id=ROOM_ID):
    """nio.rooms.MatrixRoom : room_id, users (dict), power_levels.users."""
    return SimpleNamespace(
        room_id=room_id,
        users={user: SimpleNamespace(user_id=user) for user in users},
        power_levels=SimpleNamespace(users=dict(power_levels or {})),
    )


def invite_event(sender, state_key=BOT):
    """nio.events.InviteMemberEvent : sender, state_key, membership."""
    return SimpleNamespace(sender=sender, state_key=state_key,
                           membership="invite")


def message_event(sender, body):
    """nio.events.RoomMessageText : sender, body."""
    return SimpleNamespace(sender=sender, body=body)


class FakeMatrix:
    """Client autospécifié qui journalise, dans un ordre unique, les appels
    Matrix et les attentes demandées au module (sleep)."""

    _DEFAULT_RESULTS = {
        "join": lambda args: JoinResponse(args[0]),
        "room_invite": lambda args: RoomInviteResponse(),
    }

    def __init__(self):
        self.log = []
        self.results = {"join": [], "room_invite": [], "login": []}
        self.client = create_autospec(AsyncClientSpec, instance=True)
        for name in ("join", "room_send", "room_invite", "room_leave",
                     "room_forget", "login"):
            getattr(self.client, name).side_effect = self._recorder(name)
        self.sleep = Mock(side_effect=lambda seconds: self.log.append(
            ("sleep", seconds)))

    def _recorder(self, name):
        def record(*args, **kwargs):
            if name == "room_send":
                assert kwargs["message_type"] == "m.room.message"
                assert kwargs["content"]["msgtype"] == "m.text"
                self.log.append(("send", args[0], kwargs["content"]["body"]))
                return None
            self.log.append((name, *args))
            queued = self.results.get(name)
            if queued:
                return queued.pop(0)
            default = self._DEFAULT_RESULTS.get(name)
            return default(args) if default else None
        return record


# ── Chargement contrôlé du script historique ────────────────────────────────
def _fake_modules():
    fake_yaml = types.ModuleType("yaml")
    fake_yaml.FullLoader = object()
    fake_yaml.load = Mock(name="yaml.load")
    fake_yaml.dump = Mock(name="yaml.dump")

    fake_dns = types.ModuleType("dns")
    fake_dns.resolver = types.ModuleType("dns.resolver")

    fake_nio = types.ModuleType("nio")
    fake_nio.AsyncClient = type("AsyncClient", (), {})
    fake_nio.RoomMessageText = type("RoomMessageText", (), {})
    fake_nio.InviteMemberEvent = type("InviteMemberEvent", (), {})
    fake_nio.LoginResponse = LoginResponse
    fake_nio.JoinError = JoinError
    fake_nio.RoomInviteError = RoomInviteError
    return {"yaml": fake_yaml, "dns": fake_dns,
            "dns.resolver": fake_dns.resolver, "nio": fake_nio}


def _forbidden(what):
    def guard(*args, **kwargs):
        raise AssertionError(f"{what} interdit pendant les tests legacy")
    return guard


def _compile_legacy(path):
    source = path.read_text(encoding="utf-8")
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        code = compile(source, str(path), "exec")
    found = [(w.category, w.lineno, str(w.message)) for w in caught]
    assert len(found) == 1, found
    category, lineno, message = found[0]
    assert category is SyntaxWarning, found
    assert lineno == KNOWN_ESCAPE_WARNING_LINE, found
    assert "invalid escape sequence" in message and "\\." in message, found
    return code


# ── Plan §7.5 : aucun secret factice dans les journaux, sur toute la suite ──
class _SecretSentinel(logging.Handler):
    """Handler attaché au logger racine pendant toute la session : relève
    tout enregistrement contenant un des deux secrets factices du plan §7.5
    (message formaté, exception même sans ``exc_text``, ``stack_info``).

    Ce n'est pas une preuve universelle d'absence de secrets. Limites : les
    loggers qui ne propagent pas vers la racine (``propagate=False``) lui
    échappent ; un message DEBUG non créé faute de niveau effectif suffisant
    n'est pas vu ; les tests d'injection de ``tests/security/test_logging.py``
    la retirent temporairement et explicitement pour ne vérifier que le
    handler ARN-Messager."""

    def __init__(self):
        super().__init__(logging.NOTSET)
        self.leaks = 0

    def emit(self, record):
        texts = [record.exc_text or "", record.stack_info or ""]
        try:
            texts.append(record.getMessage())
        except Exception:
            texts.append(f"{record.msg!s} {record.args!r}")
        if record.exc_info:
            texts.append("".join(traceback.format_exception(*record.exc_info)))
        if any(secret in text for text in texts
               for secret in (FAKE_PASSWORD, FAKE_TOKEN)):
            self.leaks += 1


_SENTINEL = _SecretSentinel()


def pytest_configure(config):
    logging.getLogger().addHandler(_SENTINEL)


def pytest_unconfigure(config):
    logging.getLogger().removeHandler(_SENTINEL)


@pytest.hookimpl(wrapper=True)
def pytest_runtest_setup(item):
    _SENTINEL.leaks = 0
    return (yield)


@pytest.hookimpl(wrapper=True)
def pytest_runtest_teardown(item, nextitem):
    # Après le démontage complet : couvre setup, call et teardown.
    result = yield
    leaks, _SENTINEL.leaks = _SENTINEL.leaks, 0
    if leaks:
        raise AssertionError(
            f"{leaks} enregistrement(s) de journal contenant un secret factice")
    return result


@pytest.fixture(autouse=True)
def capture_debug_logs(caplog):
    """Abaisse le niveau racine à DEBUG pendant le test pour que la sentinelle
    voie aussi les enregistrements DEBUG."""
    caplog.set_level(logging.DEBUG)


@pytest.fixture
def legacy_script() -> Path:
    """Chemin du script historique (jamais importé : l'import lance le bot)."""
    return LEGACY_SCRIPT


@pytest.fixture
def legacy(legacy_script, monkeypatch):
    """Module historique chargé avec de faux yaml/dns/nio, sans réseau ni
    attente réelle. Voir tests/legacy/test_entrypoint.py pour la raison de la
    compilation en mémoire plutôt que spec.loader.exec_module()."""
    fakes = _fake_modules()
    for name, module in fakes.items():
        monkeypatch.setitem(sys.modules, name, module)

    monkeypatch.setattr(socket.socket, "connect", _forbidden("socket.connect"))
    monkeypatch.setattr(socket, "create_connection",
                        _forbidden("socket.create_connection"))
    monkeypatch.setattr(socket, "getaddrinfo", _forbidden("socket.getaddrinfo"))
    monkeypatch.setattr(time, "sleep", _forbidden("time.sleep"))

    spec = importlib.util.spec_from_file_location("arn_messager_legacy",
                                                  legacy_script)
    module = importlib.util.module_from_spec(spec)
    exec(_compile_legacy(legacy_script), module.__dict__)

    fake = FakeMatrix()
    monkeypatch.setattr(module, "sleep", fake.sleep)
    return SimpleNamespace(module=module, yaml=fakes["yaml"], fake=fake)


@pytest.fixture
def legacy_config():
    return make_legacy_config()


@pytest.fixture
def callbacks(legacy, legacy_config):
    return legacy.module.Callbacks(legacy.fake.client, legacy_config,
                                   "config.yml")
