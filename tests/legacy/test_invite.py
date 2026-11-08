"""Caractérisation de Callbacks.invite au commit 8705fa8 (+E2) : C-01 à C-07.

Les séquences attendues mêlent les appels Matrix et les attentes demandées
(sleep), dans l'ordre exact où le script les effectue.
"""

import logging

import pytest

from conftest import (
    ALICE,
    BOB,
    BOT,
    ROOM_ID,
    SIGNAL_BOT,
    WHATSAPP_BOT,
    WHATSAPP_PUPPET,
    JoinError,
    invite_event,
    make_room,
)

pytestmark = pytest.mark.asyncio

ASK_PORTAL_ADMIN = (
    "To add your contact, type '!am' followed by its matrix user ID, "
    "e.g. !am @johndoe:sans-nuage.fr . Type help for details"
)
REFUSAL_FR = (
    "Seul l'admin du salon est autorisé.e à lancer des commandes pour bridger "
    "le salon, lorsqu'il n'y a pas d'autres membres @sans-nuage.fr"
)


def ask_im(legacy):
    return legacy.module.TRANSLATIONS["en_US"]["ask_im"]


async def test_c01_sender_outside_botusers_is_ignored(legacy, callbacks, caplog):
    caplog.set_level(logging.DEBUG, logger="arn-messager")
    room = make_room([BOT, "@eve:example.org"])

    await callbacks.invite(room, invite_event("@eve:example.org"))

    assert legacy.fake.log == []
    assert ("arn-messager", logging.WARNING,
            "@eve:example.org is not an authorized bot user.") in caplog.record_tuples


async def test_c02_invite_for_another_user_is_ignored(legacy, callbacks):
    room = make_room([BOT, ALICE])

    await callbacks.invite(room, invite_event(ALICE, state_key=BOB))

    assert legacy.fake.log == []


async def test_c03_invite_by_whatsapp_bot(legacy, callbacks):
    room = make_room([BOT, WHATSAPP_BOT, WHATSAPP_PUPPET])

    await callbacks.invite(room, invite_event(WHATSAPP_BOT))

    assert legacy.fake.log == [
        ("join", ROOM_ID),
        ("send", ROOM_ID, "!wa reconnect"),
        ("sleep", 3),
        ("send", ROOM_ID, "!wa set-relay"),
        ("send", ROOM_ID, ASK_PORTAL_ADMIN),
    ]


@pytest.mark.legacy_defect
async def test_c04_invite_by_signal_bot(legacy, callbacks):
    """Défaut historique (L2-AM-007) : « !wa reconnect » (préfixe WhatsApp
    codé en dur, arn-messager.py:137) est envoyé dans un salon Signal. Après
    correction : aucune commande WhatsApp dans un salon Signal."""
    room = make_room([BOT, SIGNAL_BOT])

    await callbacks.invite(room, invite_event(SIGNAL_BOT))

    assert legacy.fake.log == [
        ("join", ROOM_ID),
        ("send", ROOM_ID, "!wa reconnect"),
        ("sleep", 3),
        ("send", ROOM_ID, "!sg set-relay"),
        ("send", ROOM_ID, ASK_PORTAL_ADMIN),
    ]


async def test_c05_invite_by_single_allowed_human(legacy, callbacks):
    # Bots et puppets ne comptent pas comme humains (arn-messager.py:158-160).
    room = make_room([BOT, ALICE, WHATSAPP_BOT, WHATSAPP_PUPPET])

    await callbacks.invite(room, invite_event(ALICE))

    assert legacy.fake.log == [
        ("join", ROOM_ID),
        ("send", ROOM_ID, "!wa reconnect"),
        ("sleep", 3),
        ("send", ROOM_ID, ask_im(legacy)),
    ]


@pytest.mark.legacy_defect
async def test_c06_invite_with_second_human_present_is_refused(legacy, callbacks):
    """Défaut historique (L2-AM-034) : message de refus en français codé en
    dur, hors i18n, mentionnant @sans-nuage.fr (arn-messager.py:171). Après
    correction : clé de traduction paramétrée par les domaines autorisés."""
    room = make_room([BOT, ALICE, BOB])

    await callbacks.invite(room, invite_event(ALICE))

    assert legacy.fake.log == [
        ("join", ROOM_ID),
        ("send", ROOM_ID, "!wa reconnect"),
        ("sleep", 3),
        ("send", ROOM_ID, REFUSAL_FR),
        ("sleep", 3),
        ("room_leave", ROOM_ID),
        ("room_forget", ROOM_ID),
    ]


@pytest.mark.legacy_defect
async def test_c07_join_failing_three_times_still_sends_messages(
        legacy, callbacks, caplog):
    """Défaut historique (L2-AM-020) : après trois échecs de join, l'erreur
    est journalisée mais la séquence continue et envoie des messages dans un
    salon non rejoint. Après correction : aucune action après l'échec."""
    caplog.set_level(logging.DEBUG, logger="arn-messager")
    legacy.fake.results["join"] = [JoinError("refusé")] * 3
    room = make_room([BOT, ALICE])

    await callbacks.invite(room, invite_event(ALICE))

    assert legacy.fake.log == [
        ("join", ROOM_ID),
        ("join", ROOM_ID),
        ("join", ROOM_ID),
        ("send", ROOM_ID, "!wa reconnect"),
        ("sleep", 3),
        ("send", ROOM_ID, ask_im(legacy)),
    ]
    assert ("arn-messager", logging.ERROR,
            f"Unable to join the room {ROOM_ID}") in caplog.record_tuples
