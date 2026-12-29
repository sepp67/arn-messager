"""Chargement strict de la configuration (E6).

Schéma normatif : contrat runtime, §3.1
(``CONTRACT-ARN-MESSAGER-RUNTIME-ANSIBLE-v3.md``, décisions D-01 à D-13).

- Aucun accès réseau, aucune lecture de secret : les chemins ``secrets.*``
  sont validés syntaxiquement seulement (D-02).
- Clés inconnues refusées à tous les niveaux (A-08) ; ``null`` refusé sur
  toute clé présente ; booléens refusés comme entiers.
- Toutes les erreurs sont agrégées dans une seule ``ConfigError``. Chaque
  message cite le chemin YAML et la contrainte attendue, **jamais la valeur
  fournie** ; les exceptions du parseur YAML ne sont pas propagées (D-13).
- Seules les valeurs par défaut du contrat sont appliquées : ``admins`` et
  ``technical_accounts`` vides, ``claims.identifier_alphabet`` et ``bot.*``.
  ``shared_number`` absent reste absent (``None``).
- Préfixes de commande (E9bis, ARB-E10-08, E9bis-D01 à D04) : tout préfixe
  renseigné est une chaîne non vide, sans caractère d'espacement au sens de
  ``str.isspace()``, différente du préfixe réservé ; les préfixes présents et
  individuellement valides sont distincts entre réseaux (une seule erreur sur
  ``networks``). Aucune normalisation.
"""

import re
from dataclasses import dataclass
from types import MappingProxyType
from urllib.parse import urlsplit

import yaml

from arn_messager.mxid import MxidError, parse_mxid, validate_server_name

__all__ = [
    "BotConfig", "ClaimsConfig", "Config", "ConfigError", "MatrixConfig",
    "NetworkConfig", "PostgresConfig", "PowerLevelsConfig", "SecretsConfig",
    "load_config", "parse_config", "validate_config",
]

RUNTIME_CONTRACT_VERSION = 1
NETWORK_NAMES = ("whatsapp", "signal")
LANGUAGES = ("en_US", "fr_FR")
SSLMODES = ("disable", "allow", "prefer", "require", "verify-ca", "verify-full")
DEFAULT_IDENTIFIER_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
DEFAULT_DISPLAY_NAME = "ARN-Messager"
DEFAULT_LANG = "en_US"
DEFAULT_DEVICE_NAME = "ARN-Messager"
# Préfixe des commandes d'ARN-Messager, interdit aux bridges (ARB-E10-08).
RESERVED_COMMAND_PREFIX = "!am"

# Une clé inconnue n'est citée que si son nom est inoffensif.
_DISPLAYABLE_KEY_RE = re.compile(r"[A-Za-z0-9_.-]{1,64}", re.ASCII)
_HIDDEN_KEY = "<clé non affichable>"


class ConfigError(ValueError):
    """Configuration invalide ; ``errors`` contient un message par problème."""

    def __init__(self, errors):
        self.errors = tuple(errors)
        lines = "\n".join(f"- {error}" for error in self.errors)
        super().__init__(f"configuration invalide :\n{lines}")


@dataclass(frozen=True)
class MatrixConfig:
    mxid: object
    homeserver_url: str
    allowed_domains: tuple
    admins: tuple
    technical_accounts: tuple


@dataclass(frozen=True)
class SecretsConfig:
    matrix_password_file: str
    postgresql_password_file: str


@dataclass(frozen=True)
class NetworkConfig:
    name: str
    enabled: bool
    bot: object = None
    command_prefix: str = None
    puppet_regex: re.Pattern = None
    shared_number: str = None


@dataclass(frozen=True)
class ClaimsConfig:
    identifier_length: int
    identifier_alphabet: str
    code_length: int
    code_ttl_seconds: int
    pending_room_ttl_seconds: int
    max_code_attempts: int
    max_unknown_identifier_attempts: int


@dataclass(frozen=True)
class PowerLevelsConfig:
    owner: int
    technical: int


@dataclass(frozen=True)
class PostgresConfig:
    host: str
    port: int
    database: str
    user: str
    sslmode: str


@dataclass(frozen=True)
class BotConfig:
    display_name: str = DEFAULT_DISPLAY_NAME
    lang: str = DEFAULT_LANG
    device_name: str = DEFAULT_DEVICE_NAME


@dataclass(frozen=True)
class Config:
    runtime_contract_version: int
    matrix: MatrixConfig
    secrets: SecretsConfig
    networks: MappingProxyType
    claims: ClaimsConfig
    power_levels: PowerLevelsConfig
    postgresql: PostgresConfig
    bot: BotConfig


# ── Lecture ──────────────────────────────────────────────────────────────────
def load_config(path):
    """Lit et valide le fichier de configuration ``path``."""
    try:
        with open(path, encoding="utf-8") as stream:
            text = stream.read()
    except (OSError, UnicodeDecodeError):
        text = None
    # Levée hors du bloc except : aucune exception interne en __context__.
    if text is None:
        raise ConfigError(["fichier de configuration : absent, illisible ou "
                           "non encodé en UTF-8"])
    return parse_config(text)


def parse_config(text):
    """Analyse un texte YAML (chargeur sûr) puis le valide."""
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        message = _yaml_error_message(exc)
    else:
        message = None
    if message is not None:
        raise ConfigError([message])
    return validate_config(data)


def _yaml_error_message(exc):
    mark = getattr(exc, "problem_mark", None)
    if mark is None:
        return "YAML invalide"
    return f"YAML invalide (ligne {mark.line + 1}, colonne {mark.column + 1})"


# ── Validation ───────────────────────────────────────────────────────────────
_INVALID = object()
_ROOT_KEYS = ("runtime_contract_version", "matrix", "secrets", "networks",
              "claims", "power_levels", "postgresql", "bot")


def validate_config(data):
    """Valide un document YAML déjà chargé et renvoie une ``Config``."""
    if not isinstance(data, dict):
        raise ConfigError(["racine : mapping attendu"])

    errors = []
    _reject_unknown(errors, data, _ROOT_KEYS, "")
    values = {
        "runtime_contract_version": _field(errors, data,
                                           "runtime_contract_version", "",
                                           _check_version),
        "matrix": _matrix(errors, data),
        "secrets": _secrets(errors, data),
        "networks": _networks(errors, data),
        "claims": _claims(errors, data),
        "power_levels": _power_levels(errors, data),
        "postgresql": _postgresql(errors, data),
        "bot": _bot(errors, data),
    }
    if errors:
        raise ConfigError(errors)
    return Config(**values)


def _matrix(errors, data):
    section = _section(errors, data, "matrix")
    if section is None:
        return _INVALID
    _reject_unknown(errors, section, ("mxid", "homeserver_url",
                                      "allowed_domains", "admins",
                                      "technical_accounts"), "matrix")
    values = {
        "mxid": _field(errors, section, "mxid", "matrix", _check_mxid),
        "homeserver_url": _field(errors, section, "homeserver_url", "matrix",
                                 _check_url),
        "allowed_domains": _field(errors, section, "allowed_domains", "matrix",
                                  _list_of(_check_server_name, nonempty=True)),
        "admins": _field(errors, section, "admins", "matrix",
                         _list_of(_check_mxid), required=False, default=()),
        "technical_accounts": _field(errors, section, "technical_accounts",
                                     "matrix", _list_of(_check_mxid),
                                     required=False, default=()),
    }
    return _build(MatrixConfig, values)


def _secrets(errors, data):
    section = _section(errors, data, "secrets")
    if section is None:
        return _INVALID
    keys = ("matrix_password_file", "postgresql_password_file")
    _reject_unknown(errors, section, keys, "secrets")
    values = {key: _field(errors, section, key, "secrets", _check_secret_path)
              for key in keys}
    return _build(SecretsConfig, values)


def _networks(errors, data):
    section = _section(errors, data, "networks")
    if section is None:
        return _INVALID
    _reject_unknown(errors, section, NETWORK_NAMES, "networks")
    networks = {name: _network(errors, section[name], name)
                for name in NETWORK_NAMES if name in section}
    if not any(isinstance(network, dict) and network.get("enabled") is True
               for network in section.values()):
        errors.append("networks : au moins un réseau activé attendu")
    _check_distinct_prefixes(errors, section)
    if _INVALID in networks.values():
        return _INVALID
    return MappingProxyType(networks)


def _network(errors, value, name):
    path = f"networks.{name}"
    if value is None:
        errors.append(f"{path} : valeur null non admise")
        return _INVALID
    if not isinstance(value, dict):
        errors.append(f"{path} : mapping attendu")
        return _INVALID
    _reject_unknown(errors, value, ("enabled", "bot", "command_prefix",
                                    "puppet_regex", "shared_number"), path)
    enabled = _field(errors, value, "enabled", path, _check_bool)
    # Champs exigés seulement si le réseau est activé ; validés s'ils sont
    # présents sur un réseau désactivé (D-05).
    required = enabled is True
    values = {
        "name": name,
        "enabled": enabled,
        "bot": _field(errors, value, "bot", path, _check_mxid,
                      required=required, default=None),
        "command_prefix": _field(errors, value, "command_prefix", path,
                                 _check_command_prefix, required=required,
                                 default=None),
        "puppet_regex": _field(errors, value, "puppet_regex", path,
                               _check_regex, required=required, default=None),
        "shared_number": _field(errors, value, "shared_number", path,
                                _check_str, required=False, default=None),
    }
    return _build(NetworkConfig, values)


def _check_distinct_prefixes(errors, section):
    """Unicité des préfixes entre réseaux, désactivés compris (ARB-E10-08).

    Seuls les préfixes présents et individuellement valides sont comparés
    (E9bis-D04), à partir des valeurs fournies : la comparaison ne dépend pas
    de la validité des autres champs des réseaux. Un doublon produit une
    seule erreur, sur ``networks``, sans valeur (E9bis-D03).
    """
    prefixes = []
    for name in NETWORK_NAMES:
        network = section.get(name)
        if not isinstance(network, dict):
            continue
        prefix = network.get("command_prefix")
        if prefix is None or isinstance(_check_command_prefix(prefix),
                                        _Rejected):
            continue
        prefixes.append(prefix)
    if len(set(prefixes)) != len(prefixes):
        errors.append("networks : préfixes de commande distincts attendus")


def _claims(errors, data):
    section = _section(errors, data, "claims")
    if section is None:
        return _INVALID
    counters = ("identifier_length", "code_length", "code_ttl_seconds",
                "pending_room_ttl_seconds", "max_code_attempts",
                "max_unknown_identifier_attempts")
    _reject_unknown(errors, section, counters + ("identifier_alphabet",),
                    "claims")
    values = {key: _field(errors, section, key, "claims", _check_positive_int)
              for key in counters}
    values["identifier_alphabet"] = _field(
        errors, section, "identifier_alphabet", "claims", _check_alphabet,
        required=False, default=DEFAULT_IDENTIFIER_ALPHABET)
    return _build(ClaimsConfig, values)


def _power_levels(errors, data):
    section = _section(errors, data, "power_levels")
    if section is None:
        return _INVALID
    _reject_unknown(errors, section, ("owner", "technical"), "power_levels")
    owner = _field(errors, section, "owner", "power_levels", _check_int)
    technical = _field(errors, section, "technical", "power_levels",
                       _check_int)
    if _INVALID in (owner, technical):
        return _INVALID
    if not owner < technical:
        errors.append("power_levels : owner strictement inférieur à "
                      "technical attendu")
        return _INVALID
    return PowerLevelsConfig(owner, technical)


def _postgresql(errors, data):
    section = _section(errors, data, "postgresql")
    if section is None:
        return _INVALID
    _reject_unknown(errors, section, ("host", "port", "database", "user",
                                      "sslmode"), "postgresql")
    values = {
        "host": _field(errors, section, "host", "postgresql",
                       _check_nonempty_str),
        "port": _field(errors, section, "port", "postgresql", _check_port),
        "database": _field(errors, section, "database", "postgresql",
                           _check_nonempty_str),
        "user": _field(errors, section, "user", "postgresql",
                       _check_nonempty_str),
        "sslmode": _field(errors, section, "sslmode", "postgresql",
                          _choice(SSLMODES)),
    }
    return _build(PostgresConfig, values)


def _bot(errors, data):
    if "bot" not in data:
        return BotConfig()
    section = _section(errors, data, "bot")
    if section is None:
        return _INVALID
    _reject_unknown(errors, section, ("display_name", "lang", "device_name"),
                    "bot")
    values = {
        "display_name": _field(errors, section, "display_name", "bot",
                               _check_nonempty_str, required=False,
                               default=DEFAULT_DISPLAY_NAME),
        "lang": _field(errors, section, "lang", "bot", _choice(LANGUAGES),
                       required=False, default=DEFAULT_LANG),
        "device_name": _field(errors, section, "device_name", "bot",
                              _check_nonempty_str, required=False,
                              default=DEFAULT_DEVICE_NAME),
    }
    return _build(BotConfig, values)


# ── Outils de validation ─────────────────────────────────────────────────────
def _build(cls, values):
    if _INVALID in values.values():
        return _INVALID
    return cls(**values)


def _join(path, key):
    if not (isinstance(key, str) and _DISPLAYABLE_KEY_RE.fullmatch(key)):
        key = _HIDDEN_KEY
    return f"{path}.{key}" if path else key


def _reject_unknown(errors, mapping, allowed, path):
    for key in mapping:
        if key not in allowed:
            errors.append(f"{_join(path, key)} : clé inconnue")


def _section(errors, data, key):
    """Renvoie la section ``key`` si c'est un mapping, sinon ``None``."""
    if key not in data:
        errors.append(f"{key} : section obligatoire absente")
        return None
    value = data[key]
    if value is None:
        errors.append(f"{key} : valeur null non admise")
        return None
    if not isinstance(value, dict):
        errors.append(f"{key} : mapping attendu")
        return None
    return value


def _field(errors, mapping, key, path, check, *, required=True,
           default=_INVALID):
    """Valide ``mapping[key]`` avec ``check`` ; absence et ``null`` traités
    selon le contrat (absence → défaut ou erreur, ``null`` → erreur)."""
    field_path = _join(path, key)
    if key not in mapping:
        if required:
            errors.append(f"{field_path} : champ obligatoire absent")
            return _INVALID
        return default
    value = mapping[key]
    if value is None:
        errors.append(f"{field_path} : valeur null non admise")
        return _INVALID
    constraint = check(value)
    if isinstance(constraint, _Rejected):
        errors.append(f"{field_path} : {constraint.message}")
        return _INVALID
    return constraint


class _Rejected:
    def __init__(self, message):
        self.message = message


def _check_version(value):
    if type(value) is not int or value != RUNTIME_CONTRACT_VERSION:
        return _Rejected(f"entier égal à {RUNTIME_CONTRACT_VERSION} attendu")
    return value


def _check_int(value):
    if type(value) is not int:
        return _Rejected("entier attendu")
    return value


def _check_positive_int(value):
    if type(value) is not int or value < 1:
        return _Rejected("entier supérieur ou égal à 1 attendu")
    return value


def _check_port(value):
    if type(value) is not int or not 1 <= value <= 65535:
        return _Rejected("entier de 1 à 65535 attendu")
    return value


def _check_bool(value):
    if type(value) is not bool:
        return _Rejected("booléen attendu")
    return value


def _check_str(value):
    if not isinstance(value, str):
        return _Rejected("chaîne attendue")
    return value


def _check_nonempty_str(value):
    if not isinstance(value, str) or not value:
        return _Rejected("chaîne non vide attendue")
    return value


def _check_command_prefix(value):
    """Préfixe de commande d'un réseau (E6, ARB-E10-08, E9bis-D01).

    Comparaisons exactes, sensibles à la casse ; aucune normalisation.
    """
    if not isinstance(value, str) or not value:
        return _Rejected("chaîne non vide attendue")
    if any(char.isspace() for char in value):
        return _Rejected("préfixe sans caractère d'espacement attendu")
    if value == RESERVED_COMMAND_PREFIX:
        return _Rejected("préfixe différent du préfixe réservé d'ARN-Messager "
                         "attendu")
    return value


def _choice(allowed):
    message = "une des valeurs " + ", ".join(allowed) + " attendue"

    def check(value):
        if not isinstance(value, str) or value not in allowed:
            return _Rejected(message)
        return value
    return check


def _check_mxid(value):
    if not isinstance(value, str):
        return _Rejected("MXID attendu (chaîne)")
    try:
        return parse_mxid(value)
    except MxidError:
        return _Rejected("MXID invalide")


def _check_server_name(value):
    if not isinstance(value, str):
        return _Rejected("nom de serveur attendu (chaîne)")
    try:
        validate_server_name(value)
    except MxidError:
        return _Rejected("nom de serveur invalide")
    return value


def _check_secret_path(value):
    if not isinstance(value, str) or not value.startswith("/"):
        return _Rejected("chemin absolu non vide attendu")
    return value


def _check_regex(value):
    if not isinstance(value, str):
        return _Rejected("expression régulière attendue (chaîne)")
    try:
        return re.compile(value)
    except re.error:
        return _Rejected("expression régulière invalide")


def _check_alphabet(value):
    if (not isinstance(value, str) or not value.isascii() or len(value) < 2
            or len(set(value)) != len(value)):
        return _Rejected("au moins 2 caractères ASCII distincts attendus")
    return value


def _check_url(value):
    if not isinstance(value, str) or not value:
        return _Rejected("URL non vide attendue")
    if not value.isascii() or any(c.isspace() or not c.isprintable()
                                  for c in value):
        return _Rejected("URL ASCII sans espace ni caractère de contrôle "
                         "attendue")
    try:
        parts = urlsplit(value)
    except ValueError:
        # Crochets IPv6 malformés ou non appariés, entre autres. Message
        # fixe : le texte de l'exception n'est pas repris.
        return _Rejected("hôte ou port invalide")
    if (parts.scheme not in ("http", "https")
            or not value.lower().startswith(f"{parts.scheme}://")):
        return _Rejected("schéma http:// ou https:// explicite attendu")
    if "@" in parts.netloc:
        return _Rejected("identifiants intégrés à l'URL interdits")
    if "?" in value:
        return _Rejected("paramètres de requête interdits")
    if "#" in value:
        return _Rejected("fragment interdit")
    try:
        validate_server_name(parts.netloc)
    except MxidError:
        return _Rejected("hôte ou port invalide")
    return value


def _list_of(check, *, nonempty=False):
    def check_list(value):
        if not isinstance(value, list):
            return _Rejected("liste attendue")
        if nonempty and not value:
            return _Rejected("liste non vide attendue")
        items = []
        for index, item in enumerate(value):
            if item is None:
                return _Rejected(f"élément [{index}] : valeur null non admise")
            checked = check(item)
            if isinstance(checked, _Rejected):
                return _Rejected(f"élément [{index}] : {checked.message}")
            items.append(checked)
        return tuple(items)
    return check_list
