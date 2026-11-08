"""Caractérisation de Callbacks.message au commit 8705fa8 (+E2) : C-08 à C-23.

« allowed » (arn-messager.py:191) : expéditeur en ":sans-nuage.fr" et seul
humain sans-nuage du salon (bots et puppets exclus).
"""

import pytest

from conftest import (
    ADMIN,
    ALICE,
    BOB,
    BOT,
    ROOM_ID,
    SIGNAL_BOT,
    WHATSAPP_BOT,
    WHATSAPP_PUPPET,
    RoomInviteError,
    make_room,
    message_event,
)

pytestmark = pytest.mark.asyncio

EVIL = "@x:evilsans-nuage.fr"


def single_human_room(**kwargs):
    return make_room([BOT, ALICE, WHATSAPP_BOT, WHATSAPP_PUPPET], **kwargs)


def two_humans_room():
    return make_room([BOT, ALICE, BOB, WHATSAPP_BOT])


def invite_sequence(user_id):
    """Séquence !am <mxid> réussie (arn-messager.py:284-300)."""
    return [
        ("send", ROOM_ID, f"!wa set-pl {BOT} 100"),
        ("sleep", 3),
        ("room_invite", ROOM_ID, user_id),
        ("send", ROOM_ID, f"{user_id} has been invited."),
        ("send", ROOM_ID, f"!wa set-pl {user_id} 100"),
        ("send", ROOM_ID, f"!sg set-pl {user_id} 100"),
    ]


async def test_c08_whatsapp_bridging_when_allowed(legacy, callbacks):
    await callbacks.message(single_human_room(),
                            message_event(ALICE, "!am whatsapp"))

    assert legacy.fake.log == [
        ("room_invite", ROOM_ID, WHATSAPP_BOT),
        ("sleep", 3),
        ("send", ROOM_ID, "!wa create"),
        ("sleep", 3),
        ("send", ROOM_ID, "!wa set-relay"),
        ("sleep", 7),
        ("send", ROOM_ID, "!wa invite-link"),
    ]


@pytest.mark.legacy_defect
async def test_c09_whatsapp_bridging_continues_after_invite_error(
        legacy, callbacks):
    """Défaut historique (L2-AM-020) : l'échec de l'invitation du bot
    WhatsApp est signalé, mais create, set-relay et invite-link sont envoyés
    quand même. Après correction : la séquence s'arrête après le message
    d'erreur."""
    legacy.fake.results["room_invite"] = [RoomInviteError("invitation refusée")]

    await callbacks.message(single_human_room(),
                            message_event(ALICE, "!am whatsapp"))

    assert legacy.fake.log == [
        ("room_invite", ROOM_ID, WHATSAPP_BOT),
        ("sleep", 3),
        ("send", ROOM_ID, "!wa invitation refusée"),
        ("sleep", 3),
        ("send", ROOM_ID, "!wa create"),
        ("sleep", 3),
        ("send", ROOM_ID, "!wa set-relay"),
        ("sleep", 7),
        ("send", ROOM_ID, "!wa invite-link"),
    ]


async def test_c10_whatsapp_bridging_not_allowed_with_two_humans(
        legacy, callbacks):
    # Retombe dans le parsing !am <mxid>, sans correspondance : aucune action.
    await callbacks.message(two_humans_room(),
                            message_event(ALICE, "!am whatsapp"))

    assert legacy.fake.log == []


@pytest.mark.parametrize("command, bridge_command", [
    ("!am ciao whatsapp", "!wa delete-portal"),
    ("!am ping whatsapp", "!wa ping"),
])
async def test_c11_whatsapp_ciao_and_ping(legacy, callbacks, command,
                                          bridge_command):
    await callbacks.message(single_human_room(), message_event(ALICE, command))

    assert legacy.fake.log == [("send", ROOM_ID, bridge_command)]


async def test_c12_signal_invite_link_when_bridge_bot_is_admin(
        legacy, callbacks):
    room = single_human_room(power_levels={SIGNAL_BOT: 100})

    await callbacks.message(room, message_event(ALICE, "!am signal"))

    assert legacy.fake.log == [("send", ROOM_ID, "!sg invite-link")]


async def test_c13_signal_missing_bridge_when_bridge_bot_not_admin(
        legacy, callbacks):
    room = single_human_room(power_levels={SIGNAL_BOT: 50})

    await callbacks.message(room, message_event(ALICE, "!am signal"))

    assert legacy.fake.log == [(
        "send", ROOM_ID,
        "An existing room cannot be bridged with Signal. In an existing "
        "Signal room, invite: +33 0 00 00 00 00",
    )]


@pytest.mark.parametrize("command, bridge_command", [
    ("!am unbridge signal", "!sg unbridge"),
    ("!am ciao signal", "!sg delete-portal"),
    ("!am sync signal", "!sg sync"),
])
async def test_c14_signal_unbridge_ciao_sync(legacy, callbacks, command,
                                             bridge_command):
    await callbacks.message(single_human_room(), message_event(ALICE, command))

    assert legacy.fake.log == [("send", ROOM_ID, bridge_command)]


@pytest.mark.legacy_defect
async def test_c15_reset_by_user_not_allowed_still_sends_set_relay(
        legacy, callbacks):
    """Défaut historique (L2-AM-033) : !am reset n'exige pas « allowed » et
    vise toujours WhatsApp. Après correction : aucune commande envoyée par un
    utilisateur non autorisé."""
    await callbacks.message(two_humans_room(),
                            message_event(ALICE, "!am reset"))

    assert legacy.fake.log == [("send", ROOM_ID, "!wa set-relay")]


async def test_c16_raw_relay_by_admin(legacy, callbacks):
    await callbacks.message(two_humans_room(),
                            message_event(ADMIN, "!wa list"))

    assert legacy.fake.log == [("send", ROOM_ID, "!wa list")]


async def test_c16_raw_relay_by_non_admin_is_ignored(legacy, callbacks):
    await callbacks.message(single_human_room(),
                            message_event(ALICE, "!wa list"))

    assert legacy.fake.log == []


@pytest.mark.legacy_defect
async def test_c17_invite_requested_by_whatsapp_puppet(legacy, callbacks):
    """Défaut historique (L2-AM-031) : tout expéditeur, puppet WhatsApp
    compris, déclenche l'invitation d'un MXID et l'émission des commandes
    « set-pl … 100 ». Le test vérifie l'émission de ces commandes, pas leur
    application par Mautrix. Après correction (Lot 3) : remplacé par le
    parcours identifiant + code."""
    await callbacks.message(single_human_room(),
                            message_event(WHATSAPP_PUPPET, f"!am {ALICE}"))

    assert legacy.fake.log == invite_sequence(ALICE)


async def test_c18_email_form_is_converted_to_mxid(legacy, callbacks):
    await callbacks.message(single_human_room(),
                            message_event(WHATSAPP_PUPPET,
                                          "!am alice@sans-nuage.fr"))

    assert legacy.fake.log == invite_sequence(ALICE)


async def test_c19_bot_itself_is_never_invited(legacy, callbacks):
    await callbacks.message(single_human_room(),
                            message_event(WHATSAPP_PUPPET, f"!am {BOT}"))

    assert legacy.fake.log == []


async def test_c20_suffix_domain_is_refused_by_regex(legacy, callbacks):
    await callbacks.message(single_human_room(),
                            message_event(WHATSAPP_PUPPET,
                                          "!am @x:evilsans-nuage.fr"))

    assert legacy.fake.log == []


@pytest.mark.legacy_defect
async def test_c20_extra_colon_mxid_is_accepted_and_invited(legacy, callbacks):
    """Défaut historique (L2-AM-009) : la regex accepte « : » dans la partie
    locale, donc @a:b:sans-nuage.fr est invité tel quel. Après correction
    (parse_mxid) : refusé, aucune invitation."""
    await callbacks.message(single_human_room(),
                            message_event(WHATSAPP_PUPPET,
                                          "!am @a:b:sans-nuage.fr"))

    assert legacy.fake.log == invite_sequence("@a:b:sans-nuage.fr")


@pytest.mark.legacy_defect
async def test_c21_suffix_sender_passes_botusers_filter(legacy, callbacks):
    """Défaut historique (L2-AM-008) : le filtre botusers utilise endswith
    (arn-messager.py:192), donc @x:evilsans-nuage.fr y passe et peut lancer
    !am reset, qui n'exige pas « allowed ». Après correction : ignoré."""
    await callbacks.message(single_human_room(), message_event(EVIL, "!am reset"))

    assert legacy.fake.log == [("send", ROOM_ID, "!wa set-relay")]


async def test_c21_suffix_sender_cannot_bridge_whatsapp(legacy, callbacks):
    # Écart avec le plan (7.1) : « allowed » exige ":sans-nuage.fr"
    # (arn-messager.py:191), que @x:evilsans-nuage.fr ne vérifie pas ; la
    # commande !am whatsapp n'a donc aucun effet malgré le filtre endswith.
    await callbacks.message(single_human_room(),
                            message_event(EVIL, "!am whatsapp"))

    assert legacy.fake.log == []


async def test_c22_failed_invite_reports_prefixed_error(legacy, callbacks):
    legacy.fake.results["room_invite"] = [
        RoomInviteError("@ghost:sans-nuage.fr is not allowed"),
    ]

    await callbacks.message(single_human_room(),
                            message_event(WHATSAPP_PUPPET,
                                          "!am @ghost:sans-nuage.fr"))

    assert legacy.fake.log == [
        ("send", ROOM_ID, f"!wa set-pl {BOT} 100"),
        ("sleep", 3),
        ("room_invite", ROOM_ID, "@ghost:sans-nuage.fr"),
        ("send", ROOM_ID, "!wa @ghost:sans-nuage.fr is not allowed"),
    ]


async def test_c23_message_from_bot_itself_is_ignored(legacy, callbacks):
    await callbacks.message(single_human_room(),
                            message_event(BOT, f"!am {ALICE}"))

    assert legacy.fake.log == []
