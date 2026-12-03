"""Journalisation sans secrets (E7, L2-AM-018, L2-AM-019, L2-AM-027).

Protections, de la plus importante à la défense supplémentaire :

1. **À la source** (règle de code, pas de ce module) : ne jamais journaliser
   de mot de passe, de token d'authentification, de code de revendication
   complet, de corps de message Matrix (``event.body``) ni d'objet de réponse
   brut susceptible de contenir un secret. Cette règle est la protection
   principale et s'impose aux étapes suivantes du Lot 2.
2. **À la création de l'enregistrement** : après ``setup_logging``, la
   fabrique d'enregistrements masque les motifs connus avant toute
   transmission aux handlers.
3. **Sur le handler ARN-Messager** : ``RedactingFilter`` contrôle à nouveau
   le contenu courant de l'enregistrement (modifications intermédiaires du
   message, des arguments ou de l'exception comprises). Cette garantie vaut
   pour la sortie ARN-Messager ; elle ne couvre pas un handler externe ayant
   déjà reçu un enregistrement modifié.

Le masquage par expressions régulières n'est **pas** un mécanisme universel
de protection des secrets : il ne reconnaît que les motifs connus (tokens
``syt_…``, ``Bearer …``, valeurs d'en-tête ``Authorization``, champs
``password`` et ``access_token``) et ne remplace pas la règle 1. Limite
acceptée (E7-A01-b) : une valeur ``Authorization`` non entre guillemets est
masquée jusqu'au premier délimiteur (``,`` ``;`` ``&`` ``}`` ``]``, guillemet
ou fin de ligne) ; un schéma dont les paramètres contiennent ces caractères,
comme ``Digest username="…", response="…"``, n'est masqué que partiellement.
Toute utilisation future de ``Authorization: Digest`` impose de réévaluer ce
masquage avant intégration.

L'import du module ne modifie aucune configuration. ``setup_logging`` doit
être appelé explicitement ; il peut l'être plusieurs fois sans dupliquer les
handlers. Format provisoire : RT-AM-064 (format des journaux) reste
``TO_VALIDATE`` dans le contrat runtime.
"""

import logging
import re
import traceback

__all__ = ["CAPPED_LOGGERS", "LOG_FORMAT", "RedactingFilter", "redact",
           "setup_logging"]

LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s %(message)s"
# Dépendances dont le DEBUG peut contenir requêtes et réponses : plafonnées à
# INFO quelle que soit la verbosité, (1) par les niveaux des loggers et de
# leurs descendants existants au moment de setup_logging, (2) par le filtre
# du handler ARN-Messager, y compris pour un descendant reconfiguré en DEBUG
# ensuite. Les handlers externes ne sont pas modifiés : un descendant passé
# en DEBUG après setup_logging peut leur transmettre du DEBUG (limite
# acceptée, E7-A02 option A).
CAPPED_LOGGERS = ("nio", "aiohttp", "peewee")
CAP_LEVEL = logging.INFO

MASK = "***"
UNFORMATTABLE = "<message de journal non formatable>"

_TOKEN_RE = re.compile(r"syt_[A-Za-z0-9_]+")
# En-tête Authorization (et Proxy-Authorization), clé éventuellement entre
# guillemets (repr Python, JSON) : valeur entre guillemets masquée en entier,
# ou valeur nue masquée jusqu'au prochain délimiteur (schéma et jeton
# compris pour Basic, Bearer et les schémas à jeton unique). Masquage
# partiel pour un schéma à paramètres comme Digest (E7-A01-b, voir la
# docstring du module).
_AUTHORIZATION_RE = re.compile(
    r"(?P<prefix>[\"']?\b(?:proxy-)?authorization\b[\"']?\s*[:=]\s*)"
    r"(?P<value>\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*'"
    r"|[^\n\r\"',;&}\]]*[^\s\"',;&}\]])", re.IGNORECASE)
_BEARER_RE = re.compile(r"(?P<prefix>\bBearer\s+)(?P<value>[^\s\"',;}]+)",
                        re.IGNORECASE)
_KEY_VALUE_RE = re.compile(
    r"(?P<prefix>[\"']?\b(?:password|access_token)\b[\"']?\s*[:=]\s*)"
    r"(?P<value>\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*'|[^\s,;&}\]]+)",
    re.IGNORECASE)

_HANDLER_MARK = "_arn_messager_handler"
_FACTORY_MARK = "_arn_messager_redacting"


def redact(text):
    """Masque les motifs sensibles connus dans ``text``."""
    text = _KEY_VALUE_RE.sub(_mask_value, text)
    text = _AUTHORIZATION_RE.sub(_mask_value, text)
    text = _BEARER_RE.sub(lambda m: m.group("prefix") + MASK, text)
    return _TOKEN_RE.sub("syt_" + MASK, text)


def _mask_value(match):
    value = match.group("value")
    quote = value[0] if value[0] in "\"'" else ""
    return f"{match.group('prefix')}{quote}{MASK}{quote}"


class RedactingFilter(logging.Filter):
    """Réécrit l'enregistrement pour que tout rendu ultérieur soit masqué.

    Le message est formaté ici (``msg % args``), puis masqué ; ``args`` est
    vidé pour qu'aucun formateur ne réinjecte les valeurs d'origine. La trace
    d'exception et ``stack_info`` sont rendus en texte puis masqués ;
    ``exc_info`` est retiré pour qu'aucun formateur ne la réaffiche brute.
    Un message non formatable est remplacé par un texte fixe, sans reprendre
    ses arguments. Les attributs passés par ``extra=`` ne sont pas traités
    (le format par défaut ne les affiche pas).

    Le traitement est appliqué à **chaque** passage, sur le contenu courant
    de l'enregistrement : un filtre intermédiaire qui modifie le message, les
    arguments ou l'exception après la création est donc repris par le filtre
    du handler. Le masquage est idempotent (un texte déjà masqué est
    inchangé). Posé sur le handler ARN-Messager, il ne protège pas un handler
    externe qui aurait reçu l'enregistrement avant lui.
    """

    def filter(self, record):
        _redact_record(record)
        return True


def _redact_record(record):
    try:
        message = record.getMessage()
    except Exception:
        message = UNFORMATTABLE
    record.msg = redact(message)
    record.args = None
    if record.exc_info:
        record.exc_text = "".join(traceback.format_exception(*record.exc_info))
        record.exc_info = None
    if record.exc_text:
        record.exc_text = redact(record.exc_text.rstrip("\n"))
    if record.stack_info:
        record.stack_info = redact(record.stack_info)


class _DependencyCapFilter(logging.Filter):
    """Écarte, sur le handler ARN-Messager, les enregistrements des
    dépendances sous le niveau plafond, y compris ceux d'un descendant ayant
    son propre niveau DEBUG. N'agit pas sur les handlers externes."""

    def filter(self, record):
        if record.levelno >= CAP_LEVEL:
            return True
        return not any(record.name == name or record.name.startswith(name + ".")
                       for name in CAPPED_LOGGERS)


def _level_for(verbosity):
    if type(verbosity) is not int:
        raise TypeError("verbosity doit être un entier")
    if verbosity >= 2:
        return logging.DEBUG
    if verbosity == 1:
        return logging.INFO
    return logging.WARNING


def _cap_dependency_loggers():
    manager = logging.Logger.manager
    names = [name for name in list(manager.loggerDict)
             if any(name == cap or name.startswith(cap + ".")
                    for cap in CAPPED_LOGGERS)]
    for name in set(names) | set(CAPPED_LOGGERS):
        logger = logging.getLogger(name)
        if logger.level == logging.NOTSET and name not in CAPPED_LOGGERS:
            continue  # hérite du plafond de son ancêtre
        if logger.level < CAP_LEVEL:
            logger.setLevel(CAP_LEVEL)


def _install_record_factory():
    current = logging.getLogRecordFactory()
    if getattr(current, _FACTORY_MARK, False):
        return

    def factory(*args, **kwargs):
        record = current(*args, **kwargs)
        _redact_record(record)
        return record

    setattr(factory, _FACTORY_MARK, True)
    logging.setLogRecordFactory(factory)


def setup_logging(verbosity, stream=None):
    """Configure la journalisation du processus.

    ``verbosity`` : 0 → WARNING, 1 → INFO, 2 ou plus → DEBUG (comportement
    historique ``-v``/``-vv``). Sortie sur ``stream`` (stderr par défaut,
    RT-AM-062), aucun fichier. Les dépendances ``nio``, ``aiohttp`` et
    ``peewee`` sont plafonnées à INFO dans la sortie ARN-Messager ; pour les
    handlers externes, seul le réglage des niveaux fait au moment de l'appel
    s'applique (voir ``CAPPED_LOGGERS``). Un appel répété remplace le handler
    installé précédemment, sans toucher aux autres handlers.
    """
    level = _level_for(verbosity)
    root = logging.getLogger()

    _install_record_factory()

    handler = logging.StreamHandler(stream)
    # Niveau aussi sur le handler : un logger réglé explicitement plus bas
    # que la verbosité ne peut pas forcer la sortie (E7-A03).
    handler.setLevel(level)
    handler.setFormatter(logging.Formatter(LOG_FORMAT))
    handler.addFilter(RedactingFilter())
    handler.addFilter(_DependencyCapFilter())
    setattr(handler, _HANDLER_MARK, True)

    for previous in [h for h in root.handlers if getattr(h, _HANDLER_MARK, False)]:
        root.removeHandler(previous)
        previous.close()
    root.addHandler(handler)
    root.setLevel(level)
    _cap_dependency_loggers()
    return handler
