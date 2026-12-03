"""Commandes Mautrix centralisées (E9, L2-AM-007, L2-AM-030).

``BridgeCommands`` construit les chaînes de commandes d'un bridge à partir
de la configuration validée de son réseau (``config.NetworkConfig``, E6) :
préfixe ``networks.<réseau>.command_prefix`` suivi du verbe historique.

Les verbes sont **identiques** au script historique (commit ``8705fa8``) ;
leur compatibilité avec les versions de bridges déployées n'est pas établie
ici (Lot 3, PF-AM-007). La classe ne fait que construire des chaînes : pas
d'envoi, pas de client Matrix, pas d'attente, pas de décision d'autorisation
ni de choix de niveau de pouvoir (D-01 : le niveau est toujours fourni par
l'appelant). Aucune commande n'est journalisée.

Les délais historiques des callbacks sont conservés ici comme constantes
nommées, sans être appliqués : leur orchestration relève d'E10.
"""

from arn_messager.config import NetworkConfig

__all__ = [
    "BridgeCommands",
    "LEGACY_DELAY_AFTER_CREATE",
    "LEGACY_DELAY_AFTER_INVITE_ERROR",
    "LEGACY_DELAY_AFTER_RECONNECT",
    "LEGACY_DELAY_AFTER_REFUSAL",
    "LEGACY_DELAY_AFTER_SELF_PROMOTION",
    "LEGACY_DELAY_AFTER_SET_RELAY",
    "LEGACY_DELAY_AFTER_WHATSAPP_BOT_INVITE",
]

# Délais historiques en secondes, un par appel à sleep() du script
# historique ; les noms décrivent leur position dans la séquence, pas une
# justification technique (aucune n'est démontrée).
LEGACY_DELAY_AFTER_RECONNECT = 3            # invite:138, après « reconnect »
LEGACY_DELAY_AFTER_REFUSAL = 3              # invite:173, avant leave/forget
LEGACY_DELAY_AFTER_WHATSAPP_BOT_INVITE = 3  # message:206
LEGACY_DELAY_AFTER_INVITE_ERROR = 3         # message:212
LEGACY_DELAY_AFTER_CREATE = 3               # message:214
LEGACY_DELAY_AFTER_SET_RELAY = 7            # message:216, avant invite-link
LEGACY_DELAY_AFTER_SELF_PROMOTION = 3       # message:285, après set-pl du bot


class BridgeCommands:
    """Construit les commandes d'un bridge avec le préfixe de son réseau.

    Le préfixe est utilisé tel qu'il est configuré, sans normalisation.
    """

    __slots__ = ("_prefix",)

    def __init__(self, network_cfg):
        if not isinstance(network_cfg, NetworkConfig):
            raise TypeError("NetworkConfig attendu")
        if network_cfg.command_prefix is None:
            # Possible pour un réseau désactivé (D-05) : aucune commande ne
            # peut être construite sans préfixe.
            raise ValueError(f"networks.{network_cfg.name}.command_prefix "
                             "absent")
        self._prefix = network_cfg.command_prefix

    @property
    def prefix(self):
        return self._prefix

    def _command(self, *parts):
        return " ".join((self._prefix, *parts))

    def set_relay(self):
        return self._command("set-relay")

    def create(self):
        return self._command("create")

    def invite_link(self):
        return self._command("invite-link")

    def delete_portal(self):
        return self._command("delete-portal")

    def ping(self):
        return self._command("ping")

    def unbridge(self):
        return self._command("unbridge")

    def sync(self):
        return self._command("sync")

    def reconnect(self):
        return self._command("reconnect")

    def set_power_level(self, mxid, level):
        """``set-pl <mxid> <level>`` ; ``mxid`` est un ``Mxid`` (E5) ou une
        chaîne, ``level`` est fourni par l'appelant et n'est jamais choisi
        ici (D-01)."""
        return self._command("set-pl", str(mxid), str(level))

    def raw(self, text):
        """Préfixe un texte quelconque (arbitrage E9, option A), comme les
        messages d'erreur historiques envoyés au bridge (lignes 211 et 291).
        Le relais d'un message déjà préfixé n'utilise pas cette méthode."""
        return self._command(text)

    def __repr__(self):
        return f"BridgeCommands(prefix={self._prefix!r})"
