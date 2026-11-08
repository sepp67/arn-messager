"""Caractérisation de load_config au commit 8705fa8 (+E2) : C-24.

yaml est un faux module : load() renvoie la valeur fixée par chaque test.
Pour un fichier vide, PyYAML renvoie None (vérifié avec PyYAML 6.0.3,
yaml.load("", Loader=yaml.FullLoader)). search_matrix_server est remplacé,
aucune résolution DNS n'a lieu.
"""

from unittest.mock import Mock

import pytest

from conftest import BOT, DOMAIN


def default_config():
    return {"bot_name": "ARN-Messager", "lang": "en_US",
            "supervisor_botadmin": BOT}


@pytest.fixture
def dns_lookup(legacy, monkeypatch):
    lookup = Mock(return_value=f"matrix.{DOMAIN}")
    monkeypatch.setattr(legacy.module, "search_matrix_server", lookup)
    return lookup


def test_c24_missing_file_uses_defaults(legacy, dns_lookup, tmp_path):
    defaults = default_config()

    config = legacy.module.load_config(str(tmp_path / "absent.yml"), defaults)

    assert config is defaults
    assert config == {
        "bot_name": "ARN-Messager",
        "lang": "en_US",
        "supervisor_botadmin": BOT,
        "server": f"https://matrix.{DOMAIN}",
        "botusers": [DOMAIN],
    }
    dns_lookup.assert_called_once_with(BOT)
    legacy.yaml.load.assert_not_called()


def test_c24_empty_file_raises_attribute_error(legacy, dns_lookup, tmp_path):
    path = tmp_path / "vide.yml"
    path.write_text("", encoding="utf-8")
    legacy.yaml.load.return_value = None

    with pytest.raises(AttributeError):
        legacy.module.load_config(str(path), default_config())

    assert legacy.yaml.load.call_args.kwargs == {
        "Loader": legacy.yaml.FullLoader}
    dns_lookup.assert_not_called()


def test_c24_missing_server_is_resolved_by_dns(legacy, dns_lookup, tmp_path):
    path = tmp_path / "config.yml"
    path.write_text("contenu remplacé par le faux yaml\n", encoding="utf-8")
    legacy.yaml.load.return_value = {"admins": []}

    config = legacy.module.load_config(str(path), default_config())

    dns_lookup.assert_called_once_with(BOT)
    assert config["server"] == f"https://matrix.{DOMAIN}"
    assert config["admins"] == []
    assert config["botusers"] == [DOMAIN]


def test_c24_server_without_scheme_gets_https(legacy, dns_lookup, tmp_path):
    path = tmp_path / "config.yml"
    path.write_text("contenu remplacé par le faux yaml\n", encoding="utf-8")
    legacy.yaml.load.return_value = {"server": f"matrix.{DOMAIN}"}

    config = legacy.module.load_config(str(path), default_config())

    assert config["server"] == f"https://matrix.{DOMAIN}"
    dns_lookup.assert_not_called()


def test_c24_missing_bot_account_is_an_error(legacy, dns_lookup, tmp_path):
    defaults = default_config()
    defaults["supervisor_botadmin"] = None

    with pytest.raises(legacy.module.ARNMessagerError):
        legacy.module.load_config(str(tmp_path / "absent.yml"), defaults)
