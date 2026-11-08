"""Caractérisation de ask_password au commit 8705fa8 (+E2) : C-25.

Mot de passe, jeton et identifiant d'appareil sont factices.
"""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from conftest import (
    BOT,
    FAKE_DEVICE_ID,
    FAKE_PASSWORD,
    FAKE_TOKEN,
    LoginError,
    LoginResponse,
)

pytestmark = pytest.mark.asyncio


@pytest.mark.legacy_defect
async def test_c25_login_retries_then_rewrites_config_with_token(
        legacy, legacy_config, monkeypatch, tmp_path, capsys):
    """Défaut historique (L2-AM-016, L2-AM-017) : login interactif répété
    sans limite, puis réécriture de tout le fichier de configuration avec
    access_token et device_id en clair. Après correction : login non
    interactif, session dans /data/session/, configuration jamais écrite."""
    getpass = Mock(return_value=FAKE_PASSWORD)
    monkeypatch.setattr(legacy.module, "getpass",
                        SimpleNamespace(getpass=getpass))
    client = legacy.fake.client
    client.user_id = BOT
    legacy.fake.results["login"] = [
        LoginError("Invalid password"),
        LoginResponse(BOT, FAKE_DEVICE_ID, FAKE_TOKEN),
    ]
    config_path = tmp_path / "arnmessager_sans-nuage.fr.yml"

    await legacy.module.ask_password(client, legacy_config, str(config_path))

    assert getpass.call_count == 2
    assert legacy.fake.log == [
        ("login", FAKE_PASSWORD),
        ("login", FAKE_PASSWORD),
    ]
    assert [call.kwargs for call in client.login.call_args_list] == [
        {"device_name": "TESTDEVIC"},
        {"device_name": "TESTDEVIC"},
    ]
    assert legacy_config["access_token"] == FAKE_TOKEN
    assert legacy_config["device_id"] == FAKE_DEVICE_ID

    legacy.yaml.dump.assert_called_once()
    dumped, stream = legacy.yaml.dump.call_args.args
    assert dumped is legacy_config
    assert stream.name == str(config_path)
    assert stream.mode == "w"
    assert config_path.exists()

    assert capsys.readouterr().out == f"Please enter the password of {BOT}.\n"
