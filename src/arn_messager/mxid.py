"""Analyse des identifiants Matrix (MXID) et autorisation par domaine.

Module pur : aucune dépendance Matrix, aucun accès réseau.

Grammaire acceptée (spécification Matrix, annexe « Identifier Grammar ») :

    mxid        = "@" localpart ":" server_name
    localpart   = 1*( %x61-7A / DIGIT / "." / "_" / "=" / "-" / "/" / "+" )
    server_name = hostname [ ":" port ]
    hostname    = IPv4address / "[" IPv6address "]" / dns-name
    port        = 1 à 5 chiffres sans zéro initial, valeur 1 à 65535

Politique et limites :

- Localpart : seuls les caractères de la grammaire actuelle sont acceptés.
  Les identifiants « historiques » autorisés par la spécification (majuscules
  notamment) sont **rejetés**, jamais normalisés en minuscules : un
  ``@Alice:example.org`` lève ``MxidError``.
- Nom d'hôte DNS : étiquettes de 1 à 63 caractères ``[A-Za-z0-9-]`` sans
  tiret initial ou final, 255 caractères au plus. C'est plus strict que la
  grammaire de la spécification (qui accepte toute suite de ``[A-Za-z0-9.-]``).
- Une suite de quatre groupes numériques séparés par des points est traitée
  comme une adresse IPv4 et doit être valide.
- IPv6 : validée par ``ipaddress``, toujours entre crochets ; zone (``%eth0``)
  refusée.
- MXID complet : 255 caractères au plus ; ASCII uniquement ; aucun espace.
- Aucune valeur n'est normalisée : ``server_name`` est conservé tel qu'il est
  écrit.
"""

import ipaddress
import re
from dataclasses import dataclass

__all__ = ["Mxid", "MxidError", "is_allowed", "parse_mxid",
           "validate_server_name"]

MAX_MXID_LENGTH = 255
MAX_DNS_NAME_LENGTH = 255

_LOCALPART_RE = re.compile(r"[a-z0-9._=\-/+]+", re.ASCII)
_DNS_LABEL_RE = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?",
                           re.ASCII)
_IPV4_LIKE_RE = re.compile(r"[0-9]+(?:\.[0-9]+){3}", re.ASCII)
_PORT_RE = re.compile(r"[1-9][0-9]{0,4}", re.ASCII)


class MxidError(ValueError):
    """Identifiant Matrix ou nom de serveur invalide."""


@dataclass(frozen=True)
class Mxid:
    localpart: str
    server_name: str

    def __str__(self):
        return f"@{self.localpart}:{self.server_name}"


def parse_mxid(s):
    """Analyse un MXID complet ``@localpart:server_name``.

    Lève ``MxidError`` si la chaîne ne respecte pas la grammaire du module.
    """
    if not isinstance(s, str):
        raise TypeError(f"MXID attendu sous forme de chaîne, reçu {type(s).__name__}")
    if not s:
        raise MxidError("MXID vide")
    if not s.isascii():
        raise MxidError("MXID contenant des caractères non ASCII")
    if len(s) > MAX_MXID_LENGTH:
        raise MxidError(f"MXID de plus de {MAX_MXID_LENGTH} caractères")
    if not s.startswith("@"):
        raise MxidError("MXID sans « @ » initial")

    localpart, separator, server_name = s[1:].partition(":")
    if not separator:
        raise MxidError("MXID sans séparateur « : »")
    if not _LOCALPART_RE.fullmatch(localpart):
        raise MxidError("localpart vide ou contenant des caractères interdits")
    _split_server_name(server_name)
    return Mxid(localpart, server_name)


def is_allowed(mxid, allowed_domains):
    """Indique si le nom de serveur de ``mxid`` figure dans ``allowed_domains``.

    Égalité exacte du nom de serveur, jamais par suffixe :
    - nom d'hôte comparé sans tenir compte de la casse (ASCII) ;
    - port comparé exactement : ``example.org`` n'autorise pas
      ``example.org:8448``, et inversement ;
    - IPv6 comparée sous sa forme écrite, sans tenir compte de la casse :
      ``[::1]`` et ``[0:0::1]`` sont différentes.

    Chaque entrée de ``allowed_domains`` doit être un nom de serveur valide ;
    une entrée invalide lève ``MxidError`` plutôt que d'être ignorée.
    """
    if not isinstance(mxid, Mxid):
        raise TypeError(f"Mxid attendu, reçu {type(mxid).__name__}")
    if isinstance(allowed_domains, (str, bytes)):
        raise TypeError("allowed_domains doit être une collection de noms de "
                        "serveur, pas une chaîne")

    key = _comparison_key(mxid.server_name)
    allowed = [_comparison_key(domain) for domain in allowed_domains]
    return key in allowed


def validate_server_name(server_name):
    """Valide un nom de serveur ``hôte[:port]`` selon la grammaire du module.

    Lève ``MxidError`` s'il est invalide, ``TypeError`` si ce n'est pas une
    chaîne.
    """
    _split_server_name(server_name)


def _comparison_key(server_name):
    host, port = _split_server_name(server_name)
    return host.lower(), port


def _split_server_name(server_name):
    """Renvoie ``(hôte, port)`` après validation ; ``port`` vaut ``None``."""
    if not isinstance(server_name, str):
        raise TypeError(f"nom de serveur attendu sous forme de chaîne, reçu "
                        f"{type(server_name).__name__}")
    if not server_name:
        raise MxidError("nom de serveur vide")

    if server_name.startswith("["):
        end = server_name.find("]")
        if end == -1:
            raise MxidError("adresse IPv6 sans « ] » fermant")
        host, rest = server_name[:end + 1], server_name[end + 1:]
        _validate_ipv6(host[1:-1])
        if rest and not rest.startswith(":"):
            raise MxidError("caractères inattendus après l'adresse IPv6")
        port = rest[1:] if rest else None
    else:
        host, separator, port = server_name.partition(":")
        if not separator:
            port = None
        _validate_hostname(host)

    if port is not None:
        port = _validate_port(port)
    return host, port


def _validate_ipv6(address):
    if "%" in address:
        raise MxidError("zone IPv6 non autorisée")
    try:
        ipaddress.IPv6Address(address)
    except ValueError:
        raise MxidError("adresse IPv6 invalide") from None


def _validate_hostname(host):
    if not host:
        raise MxidError("nom d'hôte vide")
    if _IPV4_LIKE_RE.fullmatch(host):
        try:
            ipaddress.IPv4Address(host)
        except ValueError:
            raise MxidError("adresse IPv4 invalide") from None
        return
    if len(host) > MAX_DNS_NAME_LENGTH:
        raise MxidError(f"nom d'hôte de plus de {MAX_DNS_NAME_LENGTH} caractères")
    if not all(_DNS_LABEL_RE.fullmatch(label) for label in host.split(".")):
        raise MxidError("nom d'hôte invalide")


def _validate_port(port):
    if not _PORT_RE.fullmatch(port) or not 1 <= int(port) <= 65535:
        raise MxidError("port invalide")
    return int(port)
