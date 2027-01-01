"""Tests unitaires de arn_messager.i18n (E8, L2-AM-023, L2-AM-034).

Nommé test_i18n_translator.py : tests/legacy/test_i18n.py existe déjà et
pytest refuse deux modules de test de même nom de base. Le domaine
historique n'est jamais écrit en clair ici (critère S-02) : il provient de
conftest.DOMAIN et du source du script historique.
"""

import ast
import importlib
import importlib.util
import sys
import warnings
from pathlib import Path

import pytest

from conftest import DOMAIN, KNOWN_ESCAPE_WARNING_LINE
from arn_messager import i18n
from arn_messager.i18n import (
    DEFAULT_LANG,
    TRANSLATIONS,
    Translator,
    format_allowed_domains,
)

KEPT_KEYS = ("ask_portal_admin", "ask_im", "signal_missing_bridge", "invited",
             "permission_denied")
NEW_KEY = "not_sole_allowed_member"
# E10 (ARB-E10-02, plan §10.7.5) ; adaptation de test_catalog_keys
# explicitement autorisée par le plan (DOC-E10-04).
BRIDGE_DISABLED_KEY = "bridge_disabled"


def historical_refusal(legacy_script):
    """Message de refus codé en dur dans Callbacks.invite (historique)."""
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        tree = ast.parse(legacy_script.read_text(encoding="utf-8"))
    # Seul avertissement admis : le défaut historique déjà caractérisé en E1.
    assert [(w.category, w.lineno) for w in caught] == [
        (SyntaxWarning, KNOWN_ESCAPE_WARNING_LINE)]
    texts = [node.value for node in ast.walk(tree)
             if isinstance(node, ast.Constant) and isinstance(node.value, str)
             and node.value.startswith("Seul l'admin du salon")]
    assert len(texts) == 1
    return texts[0]


# ── A. Traductions nominales et catalogue historique ────────────────────────
def test_languages_are_the_historical_ones(legacy):
    assert set(TRANSLATIONS) == set(legacy.module.TRANSLATIONS) == {
        "en_US", "fr_FR"}


@pytest.mark.parametrize("lang", ["en_US", "fr_FR"])
@pytest.mark.parametrize("key", KEPT_KEYS)
def test_kept_translations_are_identical_to_historical(legacy, lang, key):
    assert TRANSLATIONS[lang][key] == legacy.module.TRANSLATIONS[lang][key]


@pytest.mark.parametrize("lang", ["en_US", "fr_FR"])
def test_catalog_keys(legacy, lang):
    historical = set(legacy.module.TRANSLATIONS[lang])
    assert historical - set(TRANSLATIONS[lang]) == {"help"}
    assert set(TRANSLATIONS[lang]) - historical == {NEW_KEY,
                                                    BRIDGE_DISABLED_KEY}


@pytest.mark.parametrize("lang, expected", [
    ("en_US", "@alice:example.org has been invited."),
    ("fr_FR", "@alice:example.org a été invité."),
])
def test_parameterised_translation(lang, expected):
    assert Translator(lang).translate("invited",
                                      user="@alice:example.org") == expected


def test_multiline_translation_is_preserved():
    text = Translator("fr_FR").translate("ask_im")

    assert text.startswith("Liste des commandes pour relayer votre salon:\n")
    assert text.endswith("Ne plus relayer le salon vers Signal\n")
    assert text.count("\n") == 6


@pytest.mark.parametrize("lang", ["en_US", "fr_FR"])
@pytest.mark.parametrize("key, params", [
    ("ask_portal_admin", {"example_instance": "example.org"}),
    ("signal_missing_bridge", {"bot_number": "+33 0 00 00 00 00"}),
    ("invited", {"user": "@alice:example.org"}),
    ("ask_im", {}),
    ("permission_denied", {}),
])
def test_same_output_as_historical_function(legacy, lang, key, params):
    assert Translator(lang).translate(key, **params) == legacy.module._(
        key, lang=lang, **params)


# ── B. Repli ────────────────────────────────────────────────────────────────
def test_translation_available_in_requested_language():
    assert Translator("fr_FR").translate("permission_denied") == (
        "Seuls les administrateurs de salon peuvent m'inviter")


def test_fallback_to_en_us_when_key_missing_in_language(monkeypatch):
    catalog = {"en_US": TRANSLATIONS["en_US"],
               "fr_FR": {k: v for k, v in TRANSLATIONS["fr_FR"].items()
                         if k != "invited"}}
    monkeypatch.setattr(i18n, "TRANSLATIONS", catalog)

    assert Translator("fr_FR").translate("invited", user="@a:example.org") == (
        "@a:example.org has been invited.")


def test_fallback_to_identifier_when_missing_everywhere():
    assert Translator("fr_FR").translate("message inconnu") == "message inconnu"
    assert Translator("fr_FR").translate("Bonjour {nom}", nom="Élise") == (
        "Bonjour Élise")


@pytest.mark.parametrize("lang", ["de_DE", "fr", "", "EN_US"])
def test_unknown_language_falls_back_to_en_us(legacy, lang):
    assert Translator(lang).translate("invited", user="@a:example.org") == (
        "@a:example.org has been invited.")
    assert legacy.module._("invited", lang=lang, user="@a:example.org") == (
        "@a:example.org has been invited.")


def test_default_language_constant():
    assert DEFAULT_LANG == "en_US"


@pytest.mark.parametrize("lang", [None, 1, b"fr_FR"])
def test_language_must_be_a_string(lang):
    with pytest.raises(TypeError):
        Translator(lang)


# ── C. Isolation des instances ──────────────────────────────────────────────
def test_instances_with_different_languages_do_not_interfere():
    french, english = Translator("fr_FR"), Translator("en_US")

    for _ in range(3):
        assert french.translate("invited", user="x") == "x a été invité."
        assert english.translate("invited", user="x") == "x has been invited."
    assert (french.lang, english.lang) == ("fr_FR", "en_US")


def test_language_is_read_only():
    translator = Translator("fr_FR")

    with pytest.raises(AttributeError):
        translator.lang = "en_US"
    with pytest.raises(AttributeError):
        translator.other = 1
    assert repr(translator) == "Translator('fr_FR')"


def test_no_global_language_state():
    before = dict(vars(i18n))
    Translator("fr_FR").translate("invited", user="x")
    Translator("en_US").translate("invited", user="x")

    assert dict(vars(i18n)) == before
    assert not hasattr(i18n, "lang")
    assert not hasattr(Translator.translate, "lang")


def test_catalog_is_read_only():
    with pytest.raises(TypeError):
        TRANSLATIONS["en_US"]["invited"] = "modifié"
    with pytest.raises(TypeError):
        TRANSLATIONS["de_DE"] = {}


# ── D. Paramètres ───────────────────────────────────────────────────────────
def test_several_parameters():
    assert Translator("en_US").translate("{a} et {b}", a="1", b="2") == "1 et 2"


@pytest.mark.parametrize("key", ["invited", "signal_missing_bridge",
                                 "ask_portal_admin", NEW_KEY])
def test_missing_parameter_raises_key_error_like_historical(legacy, key):
    with pytest.raises(KeyError):
        Translator("fr_FR").translate(key)
    if key != NEW_KEY:
        with pytest.raises(KeyError):
            legacy.module._(key, lang="fr_FR")


def test_unicode_parameter_values():
    assert Translator("fr_FR").translate("invited", user="@élise:exämple.org") == (
        "@élise:exämple.org a été invité.")


def test_parameter_values_with_braces_are_not_reinterpreted():
    assert Translator("en_US").translate("invited", user="{user} {0} {}") == (
        "{user} {0} {} has been invited.")


def test_extra_parameters_are_ignored():
    assert Translator("en_US").translate("permission_denied", inutile="x") == (
        "Only room admins can invite me")


# ── E. Message de refus (L2-AM-034) ─────────────────────────────────────────
def test_refusal_reproduces_historical_text_for_original_domain(legacy_script):
    text = Translator("fr_FR").translate(
        NEW_KEY, allowed_domains=format_allowed_domains([DOMAIN]))

    assert text == historical_refusal(legacy_script)


@pytest.mark.parametrize("domains, expected", [
    (["example.org"], "@example.org"),
    (["example.org", "autre.example.net:8448"],
     "@example.org, @autre.example.net:8448"),
    (("a.org", "b.org", "c.org"), "@a.org, @b.org, @c.org"),
    ([], ""),
])
def test_format_allowed_domains(domains, expected):
    assert format_allowed_domains(domains) == expected


def test_refusal_with_several_domains():
    domains = format_allowed_domains(["example.org", "example.net"])

    assert Translator("fr_FR").translate(NEW_KEY, allowed_domains=domains) == (
        "Seul l'admin du salon est autorisé.e à lancer des commandes pour "
        "bridger le salon, lorsqu'il n'y a pas d'autres membres "
        "@example.org, @example.net")
    assert Translator("en_US").translate(NEW_KEY, allowed_domains=domains) == (
        "Only the room admin is allowed to run commands to bridge this room, "
        "when there are no other members @example.org, @example.net")


@pytest.mark.parametrize("value", ["example.org", b"example.org"])
def test_format_allowed_domains_rejects_a_single_string(value):
    with pytest.raises(TypeError):
        format_allowed_domains(value)


def module_source():
    return Path(importlib.util.find_spec("arn_messager.i18n").origin).read_text(
        encoding="utf-8")


def test_no_hardcoded_historical_domain():
    assert DOMAIN not in module_source()
    for messages in TRANSLATIONS.values():
        assert all(DOMAIN not in text for text in messages.values())


# ── F. Robustesse ───────────────────────────────────────────────────────────
def test_dead_code_is_not_carried_over(legacy):
    assert hasattr(legacy.module, "EXT_TO_LOCALE")
    assert not hasattr(i18n, "EXT_TO_LOCALE")
    assert not hasattr(i18n, "EXT_TO_LANG")
    assert all("help" not in messages for messages in TRANSLATIONS.values())


def test_import_has_no_side_effect_and_no_runtime_dependency():
    modules_before = set(sys.modules)
    importlib.reload(i18n)

    new_modules = set(sys.modules) - modules_before
    assert not {name for name in new_modules
                if name.split(".")[0] in {"nio", "yaml", "aiohttp",
                                          "socket", "logging"}}
    imported = {node.names[0].name.split(".")[0]
                if isinstance(node, ast.Import) else node.module.split(".")[0]
                for node in ast.walk(ast.parse(module_source()))
                if isinstance(node, (ast.Import, ast.ImportFrom))}
    assert imported == {"types"}


# ── E10. Refus d'un bridge désactivé (ARB-E10-02, plan §10.7.5) ─────────────
@pytest.mark.parametrize("lang, network, expected", [
    ("fr_FR", "WhatsApp",
     "Le bridge WhatsApp est désactivé. Consultez votre administrateur."),
    ("fr_FR", "Signal",
     "Le bridge Signal est désactivé. Consultez votre administrateur."),
    ("en_US", "WhatsApp",
     "The WhatsApp bridge is disabled. Please contact your administrator."),
    ("en_US", "Signal",
     "The Signal bridge is disabled. Please contact your administrator."),
])
def test_bridge_disabled_reference_messages(lang, network, expected):
    assert Translator(lang).translate(BRIDGE_DISABLED_KEY,
                                      network=network) == expected


def test_bridge_disabled_catalog_texts():
    assert TRANSLATIONS["fr_FR"][BRIDGE_DISABLED_KEY] == (
        "Le bridge {network} est désactivé. Consultez votre administrateur.")
    assert TRANSLATIONS["en_US"][BRIDGE_DISABLED_KEY] == (
        "The {network} bridge is disabled. Please contact your "
        "administrator.")


def test_bridge_disabled_requires_network_parameter():
    with pytest.raises(KeyError):
        Translator("fr_FR").translate(BRIDGE_DISABLED_KEY)


def test_bridge_disabled_unknown_language_falls_back_to_en_us():
    assert Translator("de_DE").translate(BRIDGE_DISABLED_KEY,
                                         network="Signal") == (
        "The Signal bridge is disabled. Please contact your administrator.")
