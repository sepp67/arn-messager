"""Compatibilité de la version de matrix-nio retenue (E4).

Vérifie les classes utilisées par le bot et confronte les faux objets de
tests/conftest.py à l'API réelle, pour que les tests de caractérisation
restent représentatifs.
"""

import dataclasses
import importlib.metadata
import importlib.util
import inspect

import nio
import pytest

import conftest

EXPECTED_MODULES = {
    "AsyncClient": "nio.client.async_client",
    "LoginResponse": "nio.responses",
    "RoomMessageText": "nio.events.room_events",
    "InviteMemberEvent": "nio.events.invite_events",
    "JoinError": "nio.responses",
    "RoomInviteError": "nio.responses",
    "MegolmEvent": "nio.events.room_events",
}

# Méthodes de nio.AsyncClient appelées par arn-messager.py, hors faux client.
OTHER_CLIENT_METHODS = ("set_displayname", "sync_forever", "add_event_callback")


def field_names(cls):
    return {field.name for field in dataclasses.fields(cls)}


def parameters(function):
    return [(name, param.default)
            for name, param in inspect.signature(function).parameters.items()
            if name != "self"]


def test_installed_version_is_the_selected_one():
    assert importlib.metadata.version("matrix-nio").startswith("0.26.")


@pytest.mark.parametrize("name, module", EXPECTED_MODULES.items())
def test_class_is_exported_by_nio(name, module):
    cls = getattr(nio, name)

    assert inspect.isclass(cls)
    assert cls.__module__ == module


@pytest.mark.parametrize("method", [
    name for name, value in vars(conftest.AsyncClientSpec).items()
    if inspect.iscoroutinefunction(value)
])
def test_fake_client_signatures_match_nio(method):
    assert parameters(getattr(conftest.AsyncClientSpec, method)) == (
        parameters(getattr(nio.AsyncClient, method)))


@pytest.mark.parametrize("method", OTHER_CLIENT_METHODS)
def test_other_client_methods_exist(method):
    assert callable(getattr(nio.AsyncClient, method))


def test_responses_have_attributes_used_by_bot_and_fakes():
    for error in (nio.JoinError, nio.RoomInviteError, nio.LoginError):
        assert {"message", "status_code"} <= field_names(error)
    assert {"user_id", "device_id", "access_token"} <= field_names(
        nio.LoginResponse)


def test_events_have_attributes_used_by_bot_and_fakes():
    assert {"sender", "state_key", "membership"} <= field_names(
        nio.InviteMemberEvent)
    assert {"sender", "body"} <= field_names(nio.RoomMessageText)


def test_room_has_attributes_used_by_bot_and_fakes():
    room = nio.MatrixRoom("!salon:example.org", "@bot:example.org")

    assert room.room_id == "!salon:example.org"
    assert isinstance(room.users, dict)
    assert isinstance(room.power_levels.users, dict)


def test_no_e2ee_dependency_is_installed():
    installed = {dist.metadata["Name"].lower()
                 for dist in importlib.metadata.distributions()}

    assert not installed & {"python-olm", "vodozemac", "peewee"}
    assert importlib.util.find_spec("olm") is None
