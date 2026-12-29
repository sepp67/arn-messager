"""Tests unitaires de arn_messager.config (E6, contrat runtime §3.1).

Valeurs factices uniquement ; domaines neutres (critère S-02).
"""

import builtins
import copy
import re
import socket
from pathlib import Path

import pytest
import yaml

from arn_messager.config import (
    BotConfig,
    ConfigError,
    load_config,
    parse_config,
    validate_config,
)
from arn_messager.mxid import parse_mxid

TESTS_DIR = Path(__file__).resolve().parent.parent
MINIMAL = TESTS_DIR / "fixtures" / "config-minimal.yml"
EXAMPLE = TESTS_DIR.parent / "config.example.yml"
SENSITIVE = "syt_FAUX_TOKEN_SENSIBLE"


def minimal():
    return copy.deepcopy(yaml.safe_load(MINIMAL.read_text(encoding="utf-8")))


def errors_of(data):
    with pytest.raises(ConfigError) as info:
        validate_config(data)
    return list(info.value.errors)


def assert_not_leaked(error, *secrets):
    exposed = [str(error), repr(error), *error.errors, *map(str, error.args)]
    for secret in secrets:
        assert all(secret not in text for text in exposed), exposed
    assert error.__context__ is None
    assert error.__cause__ is None


# ── Cas positifs ─────────────────────────────────────────────────────────────
def test_minimal_config_is_valid_and_defaults_are_applied():
    config = validate_config(minimal())

    assert config.runtime_contract_version == 1
    assert config.matrix.mxid == parse_mxid("@arnmessager:bridges.example.org")
    assert config.matrix.homeserver_url == "https://bridges.example.org"
    assert config.matrix.allowed_domains == ("users.example.org",)
    assert config.matrix.admins == ()
    assert config.matrix.technical_accounts == ()
    assert config.secrets.matrix_password_file == "/run/secrets/matrix_password"
    assert config.claims.identifier_alphabet == "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
    assert config.claims.code_ttl_seconds == 86400
    assert config.power_levels.owner == 50
    assert config.power_levels.technical == 100
    assert config.postgresql.port == 5432
    assert config.bot == BotConfig("ARN-Messager", "en_US", "ARN-Messager")
    assert list(config.networks) == ["whatsapp"]
    whatsapp = config.networks["whatsapp"]
    assert whatsapp.enabled is True
    assert whatsapp.bot == parse_mxid("@whatsappbot:bridges.example.org")
    assert whatsapp.command_prefix == "!wa"
    assert whatsapp.puppet_regex == re.compile("whatsapp_.+")
    assert whatsapp.shared_number is None


def test_contract_example_file_loads():
    config = load_config(EXAMPLE)

    assert sorted(config.networks) == ["signal", "whatsapp"]
    assert all(network.enabled for network in config.networks.values())
    assert config.networks["signal"].shared_number == ""
    assert config.networks["signal"].puppet_regex.fullmatch("signal_123")
    assert config.claims.identifier_alphabet == "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
    assert config.matrix.allowed_domains == ("matrix-users.example.com",)
    assert config.bot == BotConfig()


def test_full_config_with_all_optional_fields():
    data = minimal()
    data["matrix"]["admins"] = ["@admin:users.example.org"]
    data["matrix"]["technical_accounts"] = ["@tech:bridges.example.org"]
    data["matrix"]["allowed_domains"] = ["users.example.org",
                                         "other.example.net:8448",
                                         "[2001:db8::1]"]
    data["networks"]["whatsapp"]["shared_number"] = "+33 0 00 00 00 00"
    data["networks"]["signal"] = {"enabled": True,
                                  "bot": "@signalbot:bridges.example.org",
                                  "command_prefix": "!sg",
                                  "puppet_regex": "signal_.+",
                                  "shared_number": ""}
    data["claims"]["identifier_alphabet"] = "0123456789"
    data["bot"] = {"display_name": "Bot", "lang": "fr_FR",
                   "device_name": "appareil"}

    config = validate_config(data)

    assert config.matrix.admins == (parse_mxid("@admin:users.example.org"),)
    assert config.matrix.technical_accounts == (
        parse_mxid("@tech:bridges.example.org"),)
    assert len(config.matrix.allowed_domains) == 3
    assert config.networks["whatsapp"].shared_number == "+33 0 00 00 00 00"
    assert config.networks["signal"].shared_number == ""
    assert config.claims.identifier_alphabet == "0123456789"
    assert config.bot == BotConfig("Bot", "fr_FR", "appareil")


@pytest.mark.parametrize("bot, expected", [
    ({}, BotConfig()),
    ({"lang": "fr_FR"}, BotConfig(lang="fr_FR")),
    ({"display_name": "X"}, BotConfig(display_name="X")),
    ({"device_name": "Y"}, BotConfig(device_name="Y")),
])
def test_bot_defaults_apply_per_field(bot, expected):
    data = minimal()
    data["bot"] = bot

    assert validate_config(data).bot == expected


def test_config_is_immutable():
    config = validate_config(minimal())

    with pytest.raises(AttributeError):
        config.matrix.homeserver_url = "https://autre.example.org"
    with pytest.raises(TypeError):
        config.networks["signal"] = None


@pytest.mark.parametrize("url", [
    "https://bridges.example.org",
    "http://bridges.example.org:8008",
    "HTTPS://bridges.example.org",
    "https://bridges.example.org/prefixe",
    "http://192.168.122.10:8008",
    "https://[2001:db8::1]:8448",
])
def test_valid_homeserver_urls(url):
    data = minimal()
    data["matrix"]["homeserver_url"] = url

    assert validate_config(data).matrix.homeserver_url == url


@pytest.mark.parametrize("owner, technical", [
    (50, 100), (0, 1), (-10, 0), (10, 99),
])
def test_power_levels_respecting_order_are_valid(owner, technical):
    data = minimal()
    data["power_levels"] = {"owner": owner, "technical": technical}

    levels = validate_config(data).power_levels
    assert (levels.owner, levels.technical) == (owner, technical)


@pytest.mark.parametrize("alphabet", ["AB", "0123456789", "ab-_"])
def test_valid_custom_alphabets(alphabet):
    data = minimal()
    data["claims"]["identifier_alphabet"] = alphabet

    assert validate_config(data).claims.identifier_alphabet == alphabet


@pytest.mark.parametrize("sslmode", ["disable", "allow", "prefer", "require",
                                     "verify-ca", "verify-full"])
def test_valid_sslmodes(sslmode):
    data = minimal()
    data["postgresql"]["sslmode"] = sslmode

    assert validate_config(data).postgresql.sslmode == sslmode


# ── Réseaux (plan E6, D-05) ──────────────────────────────────────────────────
ENABLED_SIGNAL = {"enabled": True, "bot": "@signalbot:bridges.example.org",
                  "command_prefix": "!sg", "puppet_regex": "signal_.+"}


def with_signal(signal, whatsapp_enabled=True):
    data = minimal()
    data["networks"]["whatsapp"]["enabled"] = whatsapp_enabled
    data["networks"]["signal"] = signal
    return data


@pytest.mark.parametrize("signal", [
    ENABLED_SIGNAL,
    {"enabled": False},
    {"enabled": False, "bot": "@signalbot:bridges.example.org"},
    {"enabled": False, "shared_number": ""},
    {"enabled": False, "command_prefix": "!sg", "puppet_regex": "signal_.+",
     "shared_number": "+33 0 00 00 00 00"},
])
def test_network_cases_accepted(signal):
    config = validate_config(with_signal(signal))

    assert config.networks["signal"].enabled is signal["enabled"]


def test_disabled_network_keeps_absent_fields_absent():
    network = validate_config(with_signal({"enabled": False})).networks["signal"]

    assert (network.bot, network.command_prefix, network.puppet_regex,
            network.shared_number) == (None, None, None, None)


def test_two_enabled_networks():
    config = validate_config(with_signal(ENABLED_SIGNAL))

    assert [n.enabled for n in config.networks.values()] == [True, True]


def test_only_second_network_enabled():
    data = with_signal(ENABLED_SIGNAL, whatsapp_enabled=False)
    del data["networks"]["whatsapp"]["bot"]

    config = validate_config(data)
    assert config.networks["whatsapp"].enabled is False
    assert config.networks["signal"].enabled is True


@pytest.mark.parametrize("field", ["bot", "command_prefix", "puppet_regex"])
def test_enabled_network_requires_field(field):
    data = minimal()
    del data["networks"]["whatsapp"][field]

    assert errors_of(data) == [
        f"networks.whatsapp.{field} : champ obligatoire absent"]


@pytest.mark.parametrize("field, value, message", [
    ("bot", "whatsappbot", "MXID invalide"),
    ("bot", 5, "MXID attendu (chaîne)"),
    ("command_prefix", "", "chaîne non vide attendue"),
    ("puppet_regex", "whatsapp_(", "expression régulière invalide"),
    ("puppet_regex", ["x"], "expression régulière attendue (chaîne)"),
    ("shared_number", 33600000000, "chaîne attendue"),
    ("shared_number", None, "valeur null non admise"),
])
def test_disabled_network_with_invalid_present_field_is_refused(
        field, value, message):
    data = with_signal({"enabled": False, field: value})

    assert errors_of(data) == [f"networks.signal.{field} : {message}"]


def test_all_networks_disabled_is_refused():
    data = with_signal({"enabled": False}, whatsapp_enabled=False)

    assert errors_of(data) == ["networks : au moins un réseau activé attendu"]


def test_empty_networks_is_refused():
    data = minimal()
    data["networks"] = {}

    assert errors_of(data) == ["networks : au moins un réseau activé attendu"]


def test_unknown_network_is_refused():
    data = minimal()
    data["networks"]["telegram"] = {"enabled": False}

    assert errors_of(data) == ["networks.telegram : clé inconnue"]


@pytest.mark.parametrize("network, message", [
    ({"enabled": "yes"}, "networks.signal.enabled : booléen attendu"),
    ({"enabled": 1}, "networks.signal.enabled : booléen attendu"),
    ({}, "networks.signal.enabled : champ obligatoire absent"),
    (None, "networks.signal : valeur null non admise"),
    ("off", "networks.signal : mapping attendu"),
])
def test_invalid_network_enabled_or_shape(network, message):
    assert errors_of(with_signal(network)) == [message]


# ── Cas négatifs généraux ────────────────────────────────────────────────────
@pytest.mark.parametrize("value", [None, [], "texte", 1])
def test_root_must_be_a_mapping(value):
    assert errors_of(value) == ["racine : mapping attendu"]


@pytest.mark.parametrize("value, message", [
    (2, "entier égal à 1 attendu"),
    (0, "entier égal à 1 attendu"),
    (True, "entier égal à 1 attendu"),
    ("1", "entier égal à 1 attendu"),
    (1.0, "entier égal à 1 attendu"),
    (None, "valeur null non admise"),
])
def test_runtime_contract_version_invalid(value, message):
    data = minimal()
    data["runtime_contract_version"] = value

    assert errors_of(data) == [f"runtime_contract_version : {message}"]


def test_runtime_contract_version_missing():
    data = minimal()
    del data["runtime_contract_version"]

    assert errors_of(data) == [
        "runtime_contract_version : champ obligatoire absent"]


@pytest.mark.parametrize("section", ["matrix", "secrets", "networks", "claims",
                                     "power_levels", "postgresql"])
def test_required_section_missing_null_or_wrong_type(section):
    data = minimal()
    del data[section]
    assert errors_of(data) == [f"{section} : section obligatoire absente"]

    data[section] = None
    assert errors_of(data) == [f"{section} : valeur null non admise"]

    data[section] = ["liste"]
    assert errors_of(data) == [f"{section} : mapping attendu"]


@pytest.mark.parametrize("value, message", [
    (None, "bot : valeur null non admise"),
    ("ARN", "bot : mapping attendu"),
])
def test_bot_section_null_or_wrong_type(value, message):
    data = minimal()
    data["bot"] = value

    assert errors_of(data) == [message]


@pytest.mark.parametrize("path", [
    ("unknown",),
    ("matrix", "password"),
    ("secrets", "token"),
    ("networks", "whatsapp", "puppet_domain"),
    ("claims", "secret"),
    ("power_levels", "admin"),
    ("postgresql", "password"),
])
def test_unknown_key_at_each_level(path):
    data = minimal()
    target = data
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = "x"

    assert errors_of(data) == [".".join(path) + " : clé inconnue"]


def test_unknown_key_in_bot():
    data = minimal()
    data["bot"] = {"avatar": "x"}

    assert errors_of(data) == ["bot.avatar : clé inconnue"]


@pytest.mark.parametrize("key", ["clé avec espace", 12, "x" * 65, "a:b"])
def test_unsafe_unknown_key_names_are_hidden(key):
    data = minimal()
    data["matrix"][key] = "x"

    assert errors_of(data) == ["matrix.<clé non affichable> : clé inconnue"]


@pytest.mark.parametrize("path", [
    ("matrix", "mxid"), ("matrix", "homeserver_url"),
    ("matrix", "allowed_domains"), ("secrets", "matrix_password_file"),
    ("secrets", "postgresql_password_file"), ("claims", "code_length"),
    ("power_levels", "owner"), ("power_levels", "technical"),
    ("postgresql", "host"), ("postgresql", "port"), ("postgresql", "sslmode"),
])
def test_required_field_missing_or_null(path):
    section, key = path
    data = minimal()
    del data[section][key]
    assert errors_of(data) == [f"{section}.{key} : champ obligatoire absent"]

    data[section][key] = None
    assert errors_of(data) == [f"{section}.{key} : valeur null non admise"]


@pytest.mark.parametrize("path", [
    ("matrix", "admins"), ("matrix", "technical_accounts"),
    ("claims", "identifier_alphabet"),
])
def test_optional_field_present_with_null_is_refused(path):
    section, key = path
    data = minimal()
    data[section][key] = None

    assert errors_of(data) == [f"{section}.{key} : valeur null non admise"]


@pytest.mark.parametrize("key", ["display_name", "lang", "device_name"])
def test_bot_field_null_or_empty_is_refused(key):
    data = minimal()
    data["bot"] = {key: None}
    assert errors_of(data) == [f"bot.{key} : valeur null non admise"]

    data["bot"] = {key: ""}
    assert len(errors_of(data)) == 1


@pytest.mark.parametrize("path, value, message", [
    (("claims", "code_length"), True, "entier supérieur ou égal à 1 attendu"),
    (("claims", "code_length"), 0, "entier supérieur ou égal à 1 attendu"),
    (("claims", "code_ttl_seconds"), -1, "entier supérieur ou égal à 1 attendu"),
    (("claims", "pending_room_ttl_seconds"), 0,
     "entier supérieur ou égal à 1 attendu"),
    (("claims", "max_code_attempts"), "3",
     "entier supérieur ou égal à 1 attendu"),
    (("claims", "identifier_length"), 6.0,
     "entier supérieur ou égal à 1 attendu"),
    (("claims", "max_unknown_identifier_attempts"), False,
     "entier supérieur ou égal à 1 attendu"),
    (("power_levels", "owner"), True, "entier attendu"),
    (("power_levels", "technical"), "100", "entier attendu"),
    (("postgresql", "port"), True, "entier de 1 à 65535 attendu"),
    (("postgresql", "port"), 0, "entier de 1 à 65535 attendu"),
    (("postgresql", "port"), 65536, "entier de 1 à 65535 attendu"),
    (("postgresql", "host"), "", "chaîne non vide attendue"),
    (("postgresql", "database"), 5, "chaîne non vide attendue"),
    (("postgresql", "user"), "", "chaîne non vide attendue"),
])
def test_invalid_types_and_bounds(path, value, message):
    section, key = path
    data = minimal()
    data[section][key] = value

    assert errors_of(data) == [f"{section}.{key} : {message}"]


@pytest.mark.parametrize("owner, technical", [(100, 100), (100, 50), (0, 0)])
def test_power_levels_order_violation(owner, technical):
    data = minimal()
    data["power_levels"] = {"owner": owner, "technical": technical}

    assert errors_of(data) == [
        "power_levels : owner strictement inférieur à technical attendu"]


@pytest.mark.parametrize("alphabet", ["A", "AA", "ABCA", "ÀB", "", 123])
def test_invalid_alphabets(alphabet):
    data = minimal()
    data["claims"]["identifier_alphabet"] = alphabet

    assert errors_of(data) == [
        "claims.identifier_alphabet : au moins 2 caractères ASCII distincts "
        "attendus"]


@pytest.mark.parametrize("sslmode", ["DISABLE", "verify_full", "", 1, True])
def test_invalid_sslmode(sslmode):
    data = minimal()
    data["postgresql"]["sslmode"] = sslmode

    assert errors_of(data) == [
        "postgresql.sslmode : une des valeurs disable, allow, prefer, require, "
        "verify-ca, verify-full attendue"]


@pytest.mark.parametrize("lang", ["fr", "de_DE", "", "EN_US", 1])
def test_invalid_lang(lang):
    data = minimal()
    data["bot"] = {"lang": lang}

    assert errors_of(data) == [
        "bot.lang : une des valeurs en_US, fr_FR attendue"]


@pytest.mark.parametrize("mxid", ["arnmessager:bridges.example.org",
                                  "@ArnMessager:bridges.example.org",
                                  "@arn:bridges.example.org:0", "", 7])
def test_invalid_bot_account_mxid(mxid):
    data = minimal()
    data["matrix"]["mxid"] = mxid

    assert len(errors_of(data)) == 1
    assert errors_of(data)[0].startswith("matrix.mxid : MXID")


@pytest.mark.parametrize("key", ["admins", "technical_accounts"])
def test_invalid_mxid_in_lists(key):
    data = minimal()
    data["matrix"][key] = ["@ok:users.example.org", "pas-un-mxid"]

    assert errors_of(data) == [
        f"matrix.{key} : élément [1] : MXID invalide"]


@pytest.mark.parametrize("value, message", [
    ([], "liste non vide attendue"),
    ("users.example.org", "liste attendue"),
    (["users.example.org", "*.example.org"],
     "élément [1] : nom de serveur invalide"),
    (["evil.example.org "], "élément [0] : nom de serveur invalide"),
    (["@alice:users.example.org"], "élément [0] : nom de serveur invalide"),
    (["users.example.org:0"], "élément [0] : nom de serveur invalide"),
    ([None], "élément [0] : valeur null non admise"),
    ([5], "élément [0] : nom de serveur attendu (chaîne)"),
])
def test_invalid_allowed_domains(value, message):
    data = minimal()
    data["matrix"]["allowed_domains"] = value

    assert errors_of(data) == [f"matrix.allowed_domains : {message}"]


@pytest.mark.parametrize("url, message", [
    ("", "URL non vide attendue"),
    (42, "URL non vide attendue"),
    ("bridges.example.org", "schéma http:// ou https:// explicite attendu"),
    ("bridges.example.org:8008", "schéma http:// ou https:// explicite attendu"),
    ("ftp://bridges.example.org", "schéma http:// ou https:// explicite attendu"),
    ("https:bridges.example.org", "schéma http:// ou https:// explicite attendu"),
    ("//bridges.example.org", "schéma http:// ou https:// explicite attendu"),
    ("https://user:pw@bridges.example.org",
     "identifiants intégrés à l'URL interdits"),
    ("https://bridges.example.org?x=1", "paramètres de requête interdits"),
    ("https://bridges.example.org/?", "paramètres de requête interdits"),
    ("https://bridges.example.org#f", "fragment interdit"),
    ("https://", "hôte ou port invalide"),
    ("https://bridges.example.org:0", "hôte ou port invalide"),
    ("https://bridges.example.org:99999", "hôte ou port invalide"),
    ("https://bridges_example.org", "hôte ou port invalide"),
    # urlsplit lève ValueError sur ces formes (audit E6, A-01).
    ("https://[::1", "hôte ou port invalide"),
    ("https://[oops]", "hôte ou port invalide"),
    ("https://]bridges.example.org", "hôte ou port invalide"),
    ("https://bridges.example.org]", "hôte ou port invalide"),
    ("https://[::1]x", "hôte ou port invalide"),
    ("https://[::1]:8448x", "hôte ou port invalide"),
    ("ftp://[::1", "hôte ou port invalide"),
    ("https://bridges.example.org\n",
     "URL ASCII sans espace ni caractère de contrôle attendue"),
    ("https://bridges example.org",
     "URL ASCII sans espace ni caractère de contrôle attendue"),
    ("https://exämple.org",
     "URL ASCII sans espace ni caractère de contrôle attendue"),
])
def test_invalid_homeserver_urls(url, message):
    data = minimal()
    data["matrix"]["homeserver_url"] = url

    assert errors_of(data) == [f"matrix.homeserver_url : {message}"]


@pytest.mark.parametrize("path", ["", "run/secrets/x", "./x", "~/x", 5,
                                  ["/run/secrets/x"]])
def test_invalid_secret_paths(path):
    data = minimal()
    data["secrets"]["matrix_password_file"] = path

    assert errors_of(data) == [
        "secrets.matrix_password_file : chemin absolu non vide attendu"]


def test_secret_paths_are_not_opened_or_checked(monkeypatch):
    def forbidden_open(*args, **kwargs):
        raise AssertionError("aucun fichier ne doit être ouvert")

    data = minimal()
    data["secrets"]["matrix_password_file"] = "/inexistant/matrix_password"
    data["secrets"]["postgresql_password_file"] = "/inexistant/postgres"
    monkeypatch.setattr(builtins, "open", forbidden_open)

    config = validate_config(data)
    assert config.secrets.matrix_password_file == "/inexistant/matrix_password"


def test_errors_are_aggregated_in_deterministic_order():
    data = minimal()
    data["runtime_contract_version"] = 2
    data["unknown"] = 1
    data["matrix"]["allowed_domains"] = []
    data["power_levels"]["owner"] = 100
    data["postgresql"]["sslmode"] = "bad"

    expected = [
        "unknown : clé inconnue",
        "runtime_contract_version : entier égal à 1 attendu",
        "matrix.allowed_domains : liste non vide attendue",
        "power_levels : owner strictement inférieur à technical attendu",
        "postgresql.sslmode : une des valeurs disable, allow, prefer, require, "
        "verify-ca, verify-full attendue",
    ]
    assert errors_of(data) == expected
    assert errors_of(copy.deepcopy(data)) == expected


# ── Non-divulgation (D-13) ───────────────────────────────────────────────────
@pytest.mark.parametrize("mutate", [
    lambda d: d["matrix"].update(password=SENSITIVE),
    lambda d: d.update(access_token=SENSITIVE),
    lambda d: d["matrix"].update(homeserver_url=f"https://u:{SENSITIVE}@h.org"),
    lambda d: d["matrix"].update(homeserver_url=f"https://h.org/?t={SENSITIVE}"),
    lambda d: d["matrix"].update(mxid=SENSITIVE),
    lambda d: d["secrets"].update(matrix_password_file=SENSITIVE),
    lambda d: d["networks"]["whatsapp"].update(puppet_regex=f"({SENSITIVE}"),
    lambda d: d["postgresql"].update(sslmode=SENSITIVE),
    lambda d: d["matrix"].update(allowed_domains=[SENSITIVE + " x"]),
    lambda d: d["matrix"].update(homeserver_url=f"https://[{SENSITIVE}"),
    lambda d: d["matrix"].update(homeserver_url=f"https://[{SENSITIVE}]"),
    lambda d: d["matrix"].update(homeserver_url=f"https://u:{SENSITIVE}@[::1"),
])
def test_errors_never_contain_provided_values(mutate):
    data = minimal()
    mutate(data)

    with pytest.raises(ConfigError) as info:
        validate_config(data)
    assert_not_leaked(info.value, SENSITIVE)


def test_yaml_syntax_error_is_sanitized():
    text = MINIMAL.read_text(encoding="utf-8") + f'\nbad: "{SENSITIVE}\n'

    with pytest.raises(ConfigError) as info:
        parse_config(text)
    assert len(info.value.errors) == 1
    assert info.value.errors[0].startswith("YAML invalide (ligne ")
    assert_not_leaked(info.value, SENSITIVE)


@pytest.mark.parametrize("text", [
    "matrix: [unclosed",
    "a: b\n  c: d\n",
    f"!!python/object:os.system {SENSITIVE}",
    "\t- tab",
])
def test_malformed_yaml_documents(text):
    with pytest.raises(ConfigError) as info:
        parse_config(text)
    assert info.value.errors[0].startswith("YAML invalide")
    assert_not_leaked(info.value, SENSITIVE)


def test_yaml_error_without_position():
    class NoMark(yaml.YAMLError):
        pass

    from arn_messager.config import _yaml_error_message
    assert _yaml_error_message(NoMark("détail")) == "YAML invalide"


# ── Lecture de fichier ───────────────────────────────────────────────────────
def test_load_config_reads_file(tmp_path):
    path = tmp_path / "config.yml"
    path.write_text(MINIMAL.read_text(encoding="utf-8"), encoding="utf-8")

    assert load_config(path) == validate_config(minimal())
    assert load_config(str(path)) == validate_config(minimal())


@pytest.mark.parametrize("kind", ["absent", "directory", "not-utf8"])
def test_load_config_unreadable_file(tmp_path, kind):
    path = tmp_path / "config.yml"
    if kind == "directory":
        path.mkdir()
    elif kind == "not-utf8":
        path.write_bytes(b"matrix: \xff\xfe")

    with pytest.raises(ConfigError) as info:
        load_config(path)
    assert info.value.errors == (
        "fichier de configuration : absent, illisible ou non encodé en UTF-8",)
    assert_not_leaked(info.value, str(tmp_path))


def test_load_config_empty_file(tmp_path):
    path = tmp_path / "config.yml"
    path.write_text("", encoding="utf-8")

    with pytest.raises(ConfigError) as info:
        load_config(path)
    assert info.value.errors == ("racine : mapping attendu",)


def test_loading_needs_no_network(monkeypatch, tmp_path):
    def forbidden(*args, **kwargs):
        raise AssertionError("aucun accès réseau attendu")

    monkeypatch.setattr(socket.socket, "connect", forbidden)
    monkeypatch.setattr(socket, "getaddrinfo", forbidden)
    monkeypatch.setattr(socket, "create_connection", forbidden)

    assert load_config(EXAMPLE).matrix.homeserver_url == (
        "https://matrix-bridges.example.com")


def test_config_error_is_a_value_error():
    assert issubclass(ConfigError, ValueError)
    error = ConfigError(["a : b", "c : d"])
    assert error.errors == ("a : b", "c : d")
    assert str(error) == "configuration invalide :\n- a : b\n- c : d"


@pytest.mark.parametrize("url", [f"https://[{SENSITIVE}",
                                 f"https://[::1]{SENSITIVE}"])
def test_malformed_ipv6_url_from_yaml_text_is_sanitized(url):
    # Chemin complet texte YAML → ConfigError (audit E6, A-01).
    text = MINIMAL.read_text(encoding="utf-8").replace(
        '"https://bridges.example.org"', f'"{url}"')

    with pytest.raises(ConfigError) as info:
        parse_config(text)
    assert info.value.errors == (
        "matrix.homeserver_url : hôte ou port invalide",)
    assert_not_leaked(info.value, SENSITIVE)


# ── Préfixes de commande (E9bis, ARB-E10-08, E9bis-D01 à D04) ────────────────
# Matrice P01 à P21 du plan (étape E9bis) ; P02, P11, P17 et P18 sont aussi
# couverts par les tests de réseaux d'E6 ci-dessus.
DUPLICATE = "networks : préfixes de commande distincts attendus"
EMPTY = "chaîne non vide attendue"
SPACE = "préfixe sans caractère d'espacement attendu"
RESERVED = "préfixe différent du préfixe réservé d'ARN-Messager attendu"
PREFIX_SENTINEL = "PREFIXE_SENTINELLE_E9BIS"
# Caractères d'espacement au sens de D01, pour l'interpréteur exécutant.
SPACE_CHARS = [chr(code) for code in range(0x110000) if chr(code).isspace()]


def prefix_error(network, message):
    return f"networks.{network}.command_prefix : {message}"


def with_prefixes(whatsapp, signal, *, signal_enabled=True):
    """WhatsApp activé ; Signal activé (champs complets) ou désactivé
    (préfixe seul). ``None`` : préfixe absent."""
    data = minimal()
    whatsapp_network = data["networks"]["whatsapp"]
    if whatsapp is None:
        del whatsapp_network["command_prefix"]
    else:
        whatsapp_network["command_prefix"] = whatsapp
    signal_network = (dict(ENABLED_SIGNAL) if signal_enabled
                      else {"enabled": False})
    if signal is None:
        signal_network.pop("command_prefix", None)
    else:
        signal_network["command_prefix"] = signal
    data["networks"]["signal"] = signal_network
    return data


@pytest.mark.parametrize("whatsapp, signal", [
    ("!wa", "!sg"),                 # P01
    ("!wa", "!wa2"),                # P06 : début commun
    ("!wa", "!WA"),                 # P07 : casse
    ("wa", "sg"),                   # P08 : pas de « ! » initial
    ("?w", "!sg"),                  # P08
    ("!AM", "!sg"),                 # P10 : casse du préfixe réservé
    ("!am2", "!AmX"),               # préfixe réservé comparé exactement
    ("!wa\u200b", "!sg"),           # U+200B : non visé par D01
    ("!wa\ufeff", "!wa"),           # U+FEFF : non visé par D01
])
def test_valid_distinct_prefixes_are_accepted_unchanged(whatsapp, signal):
    networks = validate_config(with_prefixes(whatsapp, signal)).networks

    assert networks["whatsapp"].command_prefix == whatsapp
    assert networks["signal"].command_prefix == signal


def test_whatsapp_only_with_signal_disabled_without_prefix():   # P02
    networks = validate_config(
        with_prefixes("!wa", None, signal_enabled=False)).networks

    assert networks["whatsapp"].command_prefix == "!wa"
    assert networks["signal"].command_prefix is None


def test_signal_only_with_whatsapp_disabled_without_prefix():   # P03
    data = with_prefixes(None, "!sg")
    data["networks"]["whatsapp"] = {"enabled": False}

    networks = validate_config(data).networks
    assert networks["whatsapp"].enabled is False
    assert networks["whatsapp"].command_prefix is None
    assert networks["signal"].command_prefix == "!sg"


def test_valid_prefix_on_disabled_network_is_kept():           # P18
    networks = validate_config(
        with_prefixes("!wa", "!sg", signal_enabled=False)).networks

    assert networks["signal"].enabled is False
    assert networks["signal"].command_prefix == "!sg"


@pytest.mark.parametrize("prefix", ["!wa", "§é", "!am2"])
def test_duplicate_prefixes_on_enabled_networks(prefix):        # P04
    assert errors_of(with_prefixes(prefix, prefix)) == [DUPLICATE]


def test_duplicate_prefix_on_disabled_signal():                 # P05
    data = with_prefixes("!wa", "!wa", signal_enabled=False)

    assert errors_of(data) == [DUPLICATE]


def test_duplicate_prefix_on_disabled_whatsapp():               # P05
    data = with_prefixes("!sg", "!sg")
    data["networks"]["whatsapp"] = {"enabled": False, "command_prefix": "!sg"}

    assert errors_of(data) == [DUPLICATE]


INVALID_PREFIXES = [
    ("", EMPTY),                    # P11
    (" !wa", SPACE),                # P12 : initial
    ("!w a", SPACE),                # P12 : interne
    ("!wa ", SPACE),                # P12 : final
    ("!w\ta", SPACE),               # P13
    ("!w\na", SPACE),               # P14
    ("!w\u00a0a", SPACE),           # P15
    (" ", SPACE),                   # P16
    (" \t\n\u00a0", SPACE),         # P16
    ("!am", RESERVED),              # P09
]


@pytest.mark.parametrize("prefix, message", INVALID_PREFIXES)
def test_invalid_prefix_on_enabled_network(prefix, message):
    data = minimal()
    data["networks"]["whatsapp"]["command_prefix"] = prefix

    assert errors_of(data) == [prefix_error("whatsapp", message)]


@pytest.mark.parametrize("prefix, message", INVALID_PREFIXES)
def test_invalid_prefix_on_disabled_network(prefix, message):   # P17
    data = with_prefixes("!wa", prefix, signal_enabled=False)

    assert errors_of(data) == [prefix_error("signal", message)]


@pytest.mark.parametrize("char", SPACE_CHARS,
                         ids=[f"U+{ord(c):04X}" for c in SPACE_CHARS])
def test_every_space_character_is_rejected(char):               # D01
    data = minimal()
    data["networks"]["whatsapp"]["command_prefix"] = f"!w{char}a"

    assert errors_of(data) == [prefix_error("whatsapp", SPACE)]


def test_space_characters_include_explicit_consequences_of_d01():
    # U+001C à U+001F et U+0085 sont des espacements pour Python ; U+200B
    # n'en est pas un.
    assert {"\x1c", "\x1d", "\x1e", "\x1f", "\x85", "\u00a0"} <= set(
        SPACE_CHARS)
    assert "\u200b" not in SPACE_CHARS


def test_reserved_prefix_with_distinct_other_prefix():         # P09
    assert errors_of(with_prefixes("!am", "!sg")) == [
        prefix_error("whatsapp", RESERVED)]


@pytest.mark.parametrize("prefix, message", [
    ("!am", RESERVED),
    ("!w a", SPACE),
    ("", EMPTY),
])
def test_identical_invalid_prefixes_give_no_duplicate_error(    # P20
        prefix, message):
    assert errors_of(with_prefixes(prefix, prefix)) == [
        prefix_error("whatsapp", message), prefix_error("signal", message)]


def test_duplicate_detected_with_invalid_field_on_same_network():   # P21
    data = with_prefixes("!wa", "!wa")
    data["networks"]["signal"]["bot"] = "signalbot"

    assert errors_of(data) == ["networks.signal.bot : MXID invalide",
                               DUPLICATE]


def test_duplicate_detected_with_invalid_enabled_flag():       # P21
    data = with_prefixes("!wa", "!wa")
    data["networks"]["signal"]["enabled"] = "yes"

    assert errors_of(data) == ["networks.signal.enabled : booléen attendu",
                               DUPLICATE]


def test_duplicate_detected_with_independent_error_elsewhere():     # P21
    data = with_prefixes("!wa", "!wa")
    data["postgresql"]["port"] = 0

    assert errors_of(data) == [
        DUPLICATE, "postgresql.port : entier de 1 à 65535 attendu"]


def test_prefix_errors_are_aggregated_with_other_errors():     # P19
    data = with_prefixes(f"!{PREFIX_SENTINEL}", f"!{PREFIX_SENTINEL}")
    data["runtime_contract_version"] = 2
    data["postgresql"]["sslmode"] = PREFIX_SENTINEL

    expected = [
        "runtime_contract_version : entier égal à 1 attendu",
        DUPLICATE,
        "postgresql.sslmode : une des valeurs disable, allow, prefer, require, "
        "verify-ca, verify-full attendue",
    ]
    assert errors_of(data) == expected
    assert errors_of(copy.deepcopy(data)) == expected


@pytest.mark.parametrize("whatsapp, signal", [
    (f"!{PREFIX_SENTINEL}", f"!{PREFIX_SENTINEL}"),             # doublon
    (f"!{PREFIX_SENTINEL} x", f"!{PREFIX_SENTINEL} x"),         # espacements
    (f"{PREFIX_SENTINEL}\t", "!sg"),
    ("!wa", f"\u00a0{PREFIX_SENTINEL}"),
])
def test_prefix_errors_never_contain_provided_values(whatsapp, signal):   # P19
    with pytest.raises(ConfigError) as info:
        validate_config(with_prefixes(whatsapp, signal))
    assert_not_leaked(info.value, PREFIX_SENTINEL)


def test_duplicate_prefixes_rejected_from_yaml_text():
    # Chemin complet texte YAML → ConfigError (S-16).
    text = MINIMAL.read_text(encoding="utf-8").replace(
        "\nclaims:",
        '  signal:\n    enabled: false\n    command_prefix: "!wa"\n\nclaims:', 1)

    with pytest.raises(ConfigError) as info:
        parse_config(text)
    assert info.value.errors == (DUPLICATE,)
