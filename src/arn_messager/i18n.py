"""Traductions sans état global (E8, L2-AM-023, L2-AM-034).

Remplace la fonction historique ``_()`` et son attribut global ``_.lang`` :
la langue est fixée à la création d'un ``Translator`` ; plusieurs instances
de langues différentes coexistent sans s'influencer.

Repli (identique à l'historique) : langue demandée → ``en_US`` →
identifiant du message, lui-même formaté avec les paramètres. Une langue
inconnue se replie donc sur ``en_US``. Un paramètre manquant lève
``KeyError`` (comportement de ``str.format``, comme l'historique).

Les textes historiques conservés sont repris à l'identique ; la clé ``help``
inutilisée et la table ``EXT_TO_LOCALE`` (détection de la langue par
extension de domaine) ne sont pas reprises. Le module ne fait que présenter
les messages : il ne lit pas la configuration et ne décide d'aucune
autorisation.
"""

from types import MappingProxyType

__all__ = ["DEFAULT_LANG", "TRANSLATIONS", "Translator",
           "format_allowed_domains"]

DEFAULT_LANG = "en_US"

_CATALOG = {
    "en_US": {
        "ask_portal_admin": "To add your contact, type '!am' followed by its matrix user ID, e.g. !am @johndoe:{example_instance} . Type help for details",
        "ask_im": """List of commands to bridge your room:
- '!am whatsapp' : Get the invite link of the whatsapp group
- '!am ciao whatsapp' : Unbridge your room from whatsapp and delete the portal
- '!am signal' : Get the invite link of the Signal group
- '!am ciao signal' : Unbridge your room from signal and delete the portal
- '!am unbridge signal' : Unbridge your room from signal
""",
        "signal_missing_bridge": "An existing room cannot be bridged with Signal. In an existing Signal room, invite: {bot_number}",
        "invited": "{user} has been invited.",
        "permission_denied": "Only room admins can invite me",
        # Nouvelle clé (L2-AM-034) : remplace le message français codé en
        # dur de arn-messager.py:171.
        "not_sole_allowed_member": "Only the room admin is allowed to run commands to bridge this room, when there are no other members {allowed_domains}",
        # New key (E10, ARB-E10-02, plan §10.7.5): refusal of an explicit
        # request for a disabled bridge.
        "bridge_disabled": "The {network} bridge is disabled. Please contact your administrator.",
    },
    "fr_FR": {
        "ask_portal_admin": "Pour ajouter votre contact à ce groupe, tapez '!am' suivi de son identifiant Matrix. Exemple: !am @libremax:{example_instance} . Tapez help pour plus d'info",
        "ask_im": """Liste des commandes pour relayer votre salon:
- '!am whatsapp' : Obtenir un lien d'invitation au groupe WhatsApp
- '!am ciao whatsapp' :  Ne plus relayer le salon vers WhatsApp et effacer le salon
- '!am signal' : Obtenir un lien d'invitation au groupe Signal
- '!am ciao signal'  : Ne plus relayer le salon vers Signal et effacer le salon
- '!am unbridge signal' : Ne plus relayer le salon vers Signal
""",
        "signal_missing_bridge": "Un salon existant ne peut être bridgé avec Signal. Dans un groupe Signal existant, invitez : {bot_number}",
        "invited": "{user} a été invité.",
        "permission_denied": "Seuls les administrateurs de salon peuvent m'inviter",
        "not_sole_allowed_member": "Seul l'admin du salon est autorisé.e à lancer des commandes pour bridger le salon, lorsqu'il n'y a pas d'autres membres {allowed_domains}",
        "bridge_disabled": "Le bridge {network} est désactivé. Consultez votre administrateur.",
    },
}

# Catalogue en lecture seule : aucune modification partagée possible.
TRANSLATIONS = MappingProxyType({lang: MappingProxyType(dict(messages))
                                 for lang, messages in _CATALOG.items()})
del _CATALOG


def format_allowed_domains(domains):
    """Présente des domaines autorisés pour ``not_sole_allowed_member`` :
    ``["a.org", "b.net"]`` → ``"@a.org, @b.net"``.

    Les domaines sont fournis par l'appelant (configuration déjà validée) ;
    aucune validation ni décision d'autorisation n'est faite ici.
    """
    if isinstance(domains, (str, bytes)):
        raise TypeError("domains doit être une collection de domaines, pas "
                        "une chaîne")
    return ", ".join(f"@{domain}" for domain in domains)


class Translator:
    """Traducteur lié à une langue fixée à la création."""

    __slots__ = ("_lang",)

    def __init__(self, lang):
        if not isinstance(lang, str):
            raise TypeError("lang doit être une chaîne")
        self._lang = lang

    @property
    def lang(self):
        return self._lang

    def translate(self, message_id, **params):
        """Renvoie le message ``message_id`` formaté avec ``params``."""
        for lang in (self._lang, DEFAULT_LANG):
            messages = TRANSLATIONS.get(lang)
            if messages is not None and message_id in messages:
                return messages[message_id].format(**params)
        return message_id.format(**params)

    def __repr__(self):
        return f"Translator({self._lang!r})"
