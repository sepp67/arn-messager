"""Caractérisation de la fonction i18n _() au commit 8705fa8 (+E2).

Tests de soutien aux scénarios C-03, C-13 et C-17, qui utilisent _() ;
aucun scénario C-xx du plan n'est dédié à l'i18n.
"""

import pytest

from conftest import ALICE


def test_default_language_is_en_us(legacy):
    assert legacy.module._.lang == "en_US"
    assert legacy.module._("invited", user=ALICE) == f"{ALICE} has been invited."


def test_explicit_language(legacy):
    assert legacy.module._("invited", lang="fr_FR", user=ALICE) == (
        f"{ALICE} a été invité.")


def test_global_language_is_module_state(legacy, monkeypatch):
    monkeypatch.setattr(legacy.module._, "lang", "fr_FR")

    assert legacy.module._("invited", user=ALICE) == f"{ALICE} a été invité."


def test_unknown_language_falls_back_to_en_us(legacy):
    assert legacy.module._("invited", lang="de_DE", user=ALICE) == (
        f"{ALICE} has been invited.")


def test_unknown_message_id_is_formatted_as_is(legacy):
    assert legacy.module._("Bonjour {nom}", nom="Alice") == "Bonjour Alice"


def test_missing_parameter_raises_key_error(legacy):
    with pytest.raises(KeyError):
        legacy.module._("invited")


@pytest.mark.legacy_defect
def test_ext_to_lang_used_by_main_is_undefined(legacy):
    """Défaut historique (L2-AM-023) : main() lit EXT_TO_LANG
    (arn-messager.py:435) alors que seul EXT_TO_LOCALE est défini ; la
    branche n'est pas atteinte car « lang » a toujours une valeur par défaut.
    Après correction : branche et table supprimées."""
    assert not hasattr(legacy.module, "EXT_TO_LANG")
    assert hasattr(legacy.module, "EXT_TO_LOCALE")
    assert "EXT_TO_LANG" in legacy.module.main.__code__.co_names
