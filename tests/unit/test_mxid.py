"""Tests unitaires de arn_messager.mxid (E5, L2-AM-008, 009, 010).

Domaines neutres uniquement (critère S-02 : aucune valeur de l'installation
d'origine dans tests/unit) ; « evilexample.org » joue le rôle du
contournement par suffixe caractérisé en C-20/C-21.
"""

import dataclasses

import pytest

from arn_messager.mxid import (
    Mxid,
    MxidError,
    is_allowed,
    parse_mxid,
    validate_server_name,
)


# ── parse_mxid : cas valides ─────────────────────────────────────────────────
@pytest.mark.parametrize("raw, localpart, server_name", [
    ("@alice:example.org", "alice", "example.org"),
    ("@a.b_c=d-e/f+g:example.org", "a.b_c=d-e/f+g", "example.org"),
    ("@0123456789:example.org", "0123456789", "example.org"),
    ("@bot:hote:8448", "bot", "hote:8448"),
    ("@bot:matrix.example.org:65535", "bot", "matrix.example.org:65535"),
    ("@bot:localhost", "bot", "localhost"),
    ("@bot:Example.ORG", "bot", "Example.ORG"),
    ("@bot:x-1.example.org", "bot", "x-1.example.org"),
    ("@bot:192.168.1.10", "bot", "192.168.1.10"),
    ("@bot:192.168.1.10:8008", "bot", "192.168.1.10:8008"),
    ("@bot:[::1]", "bot", "[::1]"),
    ("@bot:[2001:db8::1]:8448", "bot", "[2001:db8::1]:8448"),
    ("@bot:[2001:DB8::1]", "bot", "[2001:DB8::1]"),
])
def test_parse_valid_mxid(raw, localpart, server_name):
    mxid = parse_mxid(raw)

    assert mxid == Mxid(localpart, server_name)
    assert str(mxid) == raw


def test_parse_accepts_maximum_length():
    raw = "@" + "a" * (255 - len("@:example.org")) + ":example.org"

    assert len(raw) == 255
    assert str(parse_mxid(raw)) == raw


def test_parse_accepts_63_character_dns_label():
    raw = "@bot:" + "a" * 63 + ".example.org"

    assert parse_mxid(raw).server_name == "a" * 63 + ".example.org"


def test_mxid_is_immutable():
    mxid = parse_mxid("@alice:example.org")

    with pytest.raises(dataclasses.FrozenInstanceError):
        mxid.localpart = "eve"


# ── parse_mxid : cas invalides ───────────────────────────────────────────────
@pytest.mark.parametrize("raw, message", [
    ("", "MXID vide"),
    ("alice:example.org", "sans « @ » initial"),
    ("#salon:example.org", "sans « @ » initial"),
    ("@alice", "sans séparateur"),
    ("@alice.example.org", "sans séparateur"),
    ("@:example.org", "localpart"),
    ("@alice:", "nom de serveur vide"),
    ("@a:b:domaine", "port invalide"),
    ("@x:evil.example.org:example.org", "port invalide"),
    (" @alice:example.org", "sans « @ » initial"),
    ("@alice:example.org ", "nom d'hôte invalide"),
    ("@ali ce:example.org", "localpart"),
    ("@alice:exa mple.org", "nom d'hôte invalide"),
    ("@alice:example.org\n", "nom d'hôte invalide"),
    ("@alice\t:example.org", "localpart"),
    ("@Alice:example.org", "localpart"),
    ("@ALICE:example.org", "localpart"),
    ("@élise:example.org", "non ASCII"),
    ("@alice:exämple.org", "non ASCII"),
    ("@alice:example.org​", "non ASCII"),
    ("@ａlice:example.org", "non ASCII"),
    ("@al!ce:example.org", "localpart"),
    ("@alice@example.org", "sans séparateur"),
    ("@alice:example.org:", "port invalide"),
    ("@alice:example.org:0", "port invalide"),
    ("@alice:example.org:65536", "port invalide"),
    ("@alice:example.org:08448", "port invalide"),
    ("@alice:example.org:123456", "port invalide"),
    ("@alice:example.org:84a8", "port invalide"),
    ("@alice:example.org:-1", "port invalide"),
    ("@alice:-example.org", "nom d'hôte invalide"),
    ("@alice:example-.org", "nom d'hôte invalide"),
    ("@alice:example..org", "nom d'hôte invalide"),
    ("@alice:example.org.", "nom d'hôte invalide"),
    ("@alice:exa_mple.org", "nom d'hôte invalide"),
    ("@alice::8448", "nom d'hôte vide"),
    ("@bot:" + "a" * 64 + ".example.org", "nom d'hôte invalide"),
    ("@bot:999.168.1.10", "IPv4 invalide"),
    ("@bot:[::1", "sans « ] »"),
    ("@bot:[]", "IPv6 invalide"),
    ("@bot:[::g]", "IPv6 invalide"),
    ("@bot:[192.168.1.10]", "IPv6 invalide"),
    ("@bot:[fe80::1%eth0]", "zone IPv6"),
    ("@bot:[::1]8448", "après l'adresse IPv6"),
    ("@bot:[::1]:", "port invalide"),
    ("@bot:[::1]:70000", "port invalide"),
    ("@bot:::1", "nom d'hôte vide"),
])
def test_parse_invalid_mxid(raw, message):
    with pytest.raises(MxidError, match=message):
        parse_mxid(raw)


def test_parse_rejects_too_long_mxid():
    raw = "@" + "a" * (256 - len("@:example.org")) + ":example.org"

    with pytest.raises(MxidError, match="plus de 255"):
        parse_mxid(raw)


def test_parse_rejects_too_long_dns_name():
    # Contrôle propre au nom d'hôte, atteignable seulement par is_allowed :
    # un MXID complet serait refusé avant par sa longueur.
    host = ".".join(["a" * 63] * 5)
    assert len(host) == 319

    with pytest.raises(MxidError, match="plus de 255"):
        is_allowed(parse_mxid("@bot:example.org"), [host])


@pytest.mark.parametrize("value", [None, b"@alice:example.org", 42])
def test_parse_rejects_non_string(value):
    with pytest.raises(TypeError):
        parse_mxid(value)


def test_parse_does_not_normalize():
    mxid = parse_mxid("@bot:Matrix.Example.ORG:8448")

    assert mxid.server_name == "Matrix.Example.ORG:8448"


# ── is_allowed ───────────────────────────────────────────────────────────────
ALLOWED = ["example.org", "other.example.net"]


@pytest.mark.parametrize("raw, expected", [
    ("@alice:example.org", True),
    ("@alice:other.example.net", True),
    ("@alice:Example.ORG", True),
    ("@alice:OTHER.example.NET", True),
    ("@x:evilexample.org", False),
    ("@x:example.org.evil.net", False),
    ("@x:sub.example.org", False),
    ("@x:example.net", False),
    ("@x:example.org:8448", False),
    ("@x:[::1]", False),
])
def test_is_allowed_exact_server_name(raw, expected):
    assert is_allowed(parse_mxid(raw), ALLOWED) is expected


@pytest.mark.parametrize("raw, allowed, expected", [
    ("@x:example.org:8448", ["example.org:8448"], True),
    ("@x:EXAMPLE.org:8448", ["example.org:8448"], True),
    ("@x:example.org", ["example.org:8448"], False),
    ("@x:example.org:8449", ["example.org:8448"], False),
    ("@x:example.org:443", ["example.org"], False),
])
def test_is_allowed_compares_ports_exactly(raw, allowed, expected):
    assert is_allowed(parse_mxid(raw), allowed) is expected


@pytest.mark.parametrize("raw, allowed, expected", [
    ("@x:[2001:db8::1]", ["[2001:db8::1]"], True),
    ("@x:[2001:DB8::1]", ["[2001:db8::1]"], True),
    ("@x:[2001:db8::1]:8448", ["[2001:db8::1]:8448"], True),
    ("@x:[2001:db8::1]:8448", ["[2001:db8::1]"], False),
    ("@x:[2001:db8:0:0::1]", ["[2001:db8::1]"], False),
    ("@x:192.168.1.10", ["192.168.1.10"], True),
    ("@x:192.168.1.10:8008", ["192.168.1.10"], False),
])
def test_is_allowed_ip_literals(raw, allowed, expected):
    assert is_allowed(parse_mxid(raw), allowed) is expected


def test_is_allowed_empty_list_denies():
    assert is_allowed(parse_mxid("@alice:example.org"), []) is False


def test_is_allowed_accepts_any_iterable():
    allowed = frozenset({"example.org"})

    assert is_allowed(parse_mxid("@alice:example.org"), allowed) is True
    assert is_allowed(parse_mxid("@alice:example.org"),
                      (domain for domain in allowed)) is True


def test_is_allowed_rejects_string_instead_of_list():
    # Une chaîne serait parcourue caractère par caractère : refus explicite.
    with pytest.raises(TypeError, match="pas une chaîne"):
        is_allowed(parse_mxid("@alice:example.org"), "example.org")


@pytest.mark.parametrize("entry", [
    "", "evil.org ", "@alice:example.org", ".example.org", "*.example.org",
    "example.org:0", "[::1", "exämple.org",
])
def test_is_allowed_rejects_invalid_allowed_entry(entry):
    with pytest.raises(MxidError):
        is_allowed(parse_mxid("@alice:example.org"), ["example.org", entry])


def test_is_allowed_rejects_non_string_allowed_entry():
    with pytest.raises(TypeError):
        is_allowed(parse_mxid("@alice:example.org"), ["example.org", None])


@pytest.mark.parametrize("value", ["@alice:example.org", None])
def test_is_allowed_requires_parsed_mxid(value):
    with pytest.raises(TypeError, match="Mxid attendu"):
        is_allowed(value, ALLOWED)


# ── validate_server_name ─────────────────────────────────────────────────────
@pytest.mark.parametrize("server_name", [
    "example.org", "example.org:8448", "192.168.1.10", "[2001:db8::1]:8448",
])
def test_validate_server_name_accepts_valid(server_name):
    assert validate_server_name(server_name) is None


@pytest.mark.parametrize("server_name", [
    "", "*.example.org", "example.org:0", "[::1", "exa mple.org",
])
def test_validate_server_name_rejects_invalid(server_name):
    with pytest.raises(MxidError):
        validate_server_name(server_name)


def test_validate_server_name_rejects_non_string():
    with pytest.raises(TypeError):
        validate_server_name(None)
