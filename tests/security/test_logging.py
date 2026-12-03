"""Tests de arn_messager.logs (E7) : niveaux, plafonnement des dépendances,
rédaction des secrets et robustesse. Valeurs factices du plan §7.5."""

import importlib
import io
import logging

import pytest

from conftest import FAKE_PASSWORD, FAKE_TOKEN
from arn_messager import logs
from arn_messager.logs import (
    LOG_FORMAT,
    MASK,
    UNFORMATTABLE,
    RedactingFilter,
    redact,
    setup_logging,
)

APP = "arn_messager.test"


@pytest.fixture(autouse=True)
def restore_logging():
    """Restaure l'état global modifié par setup_logging."""
    root = logging.getLogger()
    factory = logging.getLogRecordFactory()
    handlers = list(root.handlers)
    level = root.level
    capped = {name: logging.getLogger(name).level
              for name in ("nio", "aiohttp", "peewee", "nio.client",
                           "aiohttp.access", "peewee.sub")}
    yield
    logging.setLogRecordFactory(factory)
    for handler in list(root.handlers):
        if handler not in handlers:
            root.removeHandler(handler)
    root.setLevel(level)
    for name, value in capped.items():
        logging.getLogger(name).setLevel(value)


@pytest.fixture
def output():
    return io.StringIO()


def lines(stream):
    return stream.getvalue().splitlines()


# ── A. Niveaux ───────────────────────────────────────────────────────────────
@pytest.mark.parametrize("verbosity, expected", [
    (0, logging.WARNING), (1, logging.INFO), (2, logging.DEBUG),
    (3, logging.DEBUG),
])
def test_verbosity_sets_historical_root_level(verbosity, expected, output):
    setup_logging(verbosity, stream=output)

    assert logging.getLogger().level == expected


def test_without_v_only_warning_and_above(output):
    setup_logging(0, stream=output)
    logger = logging.getLogger(APP)
    logger.info("info-0")
    logger.warning("warning-0")

    text = output.getvalue()
    assert "warning-0" in text and "info-0" not in text


def test_v_shows_info_not_debug(output):
    setup_logging(1, stream=output)
    logger = logging.getLogger(APP)
    logger.debug("debug-1")
    logger.info("info-1")

    text = output.getvalue()
    assert "info-1" in text and "debug-1" not in text


def test_vv_shows_application_debug(output):
    setup_logging(2, stream=output)
    logging.getLogger(APP).debug("debug-2")

    assert "debug-2" in output.getvalue()


@pytest.mark.parametrize("name", ["nio", "nio.client.async_client",
                                  "aiohttp", "aiohttp.client", "peewee"])
def test_vv_caps_dependencies_at_info(name, output):
    setup_logging(2, stream=output)
    logger = logging.getLogger(name)
    logger.debug("debug-dependance")
    logger.info("info-dependance")

    assert not logger.isEnabledFor(logging.DEBUG)
    text = output.getvalue()
    assert "debug-dependance" not in text
    assert "info-dependance" in text


def test_dependency_child_with_explicit_debug_before_setup_is_capped(output):
    logging.getLogger("aiohttp.access").setLevel(logging.DEBUG)

    setup_logging(2, stream=output)
    logging.getLogger("aiohttp.access").debug("debug-acces")

    assert logging.getLogger("aiohttp.access").level == logging.INFO
    assert "debug-acces" not in output.getvalue()


def test_dependency_child_with_explicit_debug_after_setup_is_dropped(output):
    setup_logging(2, stream=output)
    logging.getLogger("peewee.sub").setLevel(logging.DEBUG)
    logging.getLogger("peewee.sub").debug("debug-peewee")
    logging.getLogger("nio.client").setLevel(logging.DEBUG)
    logging.getLogger("nio.client").debug("debug-nio")

    assert output.getvalue() == ""


def test_dependency_already_stricter_is_kept(output):
    logging.getLogger("nio").setLevel(logging.ERROR)

    setup_logging(2, stream=output)

    assert logging.getLogger("nio").level == logging.ERROR


def test_similar_names_are_not_capped(output):
    setup_logging(2, stream=output)
    logging.getLogger("nioxyz").debug("debug-voisin")

    assert "debug-voisin" in output.getvalue()


def test_format_and_no_file(output, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    handler = setup_logging(1, stream=output)
    logging.getLogger(APP).info("format")

    assert handler.formatter._fmt == LOG_FORMAT
    assert lines(output)[0].split(" ")[2:] == ["INFO", APP, "format"]
    assert list(tmp_path.iterdir()) == []


def test_default_stream_is_stderr(capsys):
    setup_logging(0)
    logging.getLogger(APP).warning("vers-stderr")

    captured = capsys.readouterr()
    assert "vers-stderr" in captured.err and captured.out == ""


@pytest.mark.parametrize("value", ["2", 1.0, None, True])
def test_verbosity_must_be_an_integer(value):
    with pytest.raises(TypeError):
        setup_logging(value)


# ── B. Rédaction ─────────────────────────────────────────────────────────────
@pytest.mark.parametrize("raw, expected", [
    (f"token {FAKE_TOKEN} fin", f"token syt_{MASK} fin"),
    (f"Authorization: Bearer {FAKE_TOKEN}", f"Authorization: {MASK}"),
    ("authorization=Basic dXNlcjpwYXNz", f"authorization={MASK}"),
    (f"header Bearer abc.def-ghi", f"header Bearer {MASK}"),
    (f'{{"password": "{FAKE_PASSWORD}"}}', f'{{"password": "{MASK}"}}'),
    (f'{{"access_token": "{FAKE_TOKEN}", "x": 1}}',
     f'{{"access_token": "{MASK}", "x": 1}}'),
    (f"{{'password': '{FAKE_PASSWORD}'}}", f"{{'password': '{MASK}'}}"),
    (f"password={FAKE_PASSWORD}&user=bob", f"password={MASK}&user=bob"),
    (f'{{"Password": "a\\"b{FAKE_PASSWORD}"}}', f'{{"Password": "{MASK}"}}'),
    ("aucun secret ici", "aucun secret ici"),
])
def test_redact_known_patterns(raw, expected):
    assert redact(raw) == expected


def test_redact_several_secrets_in_one_message():
    raw = (f'login {{"password": "{FAKE_PASSWORD}"}} -> '
           f'{{"access_token": "{FAKE_TOKEN}"}} Bearer {FAKE_TOKEN} {FAKE_TOKEN}')

    result = redact(raw)
    assert FAKE_PASSWORD not in result and FAKE_TOKEN not in result
    assert result.count(MASK) == 4


@pytest.mark.parametrize("emit", [
    lambda log: log.warning(f"token {FAKE_TOKEN}"),
    lambda log: log.warning("token=%s", FAKE_TOKEN),
    lambda log: log.warning("réponse %s", {"access_token": FAKE_TOKEN}),
    lambda log: log.warning("login %r", {"password": FAKE_PASSWORD}),
    lambda log: log.warning("%(a)s %(b)s", {"a": FAKE_TOKEN, "b": "x"}),
    lambda log: log.warning("a %s b %s", FAKE_TOKEN,
                            f'"password": "{FAKE_PASSWORD}"'),
])
def test_logged_secrets_are_masked_in_formatted_output(emit, output, caplog):
    setup_logging(0, stream=output)
    emit(logging.getLogger(APP))

    text = output.getvalue()
    assert text and FAKE_TOKEN not in text and FAKE_PASSWORD not in text
    # Les autres handlers (ici celui de pytest) reçoivent aussi le message
    # masqué : la rédaction a lieu à la création de l'enregistrement.
    record = caplog.records[-1]
    assert record.args is None
    assert FAKE_TOKEN not in record.getMessage()
    assert FAKE_PASSWORD not in record.getMessage()
    assert FAKE_TOKEN not in caplog.text and FAKE_PASSWORD not in caplog.text


def test_child_logger_message_is_masked(output):
    setup_logging(0, stream=output)
    logging.getLogger("arn_messager.module.enfant").error("t=%s", FAKE_TOKEN)

    assert f"t=syt_{MASK}" in output.getvalue()


def test_dependency_message_is_masked(output):
    setup_logging(0, stream=output)
    logging.getLogger("nio.client").warning("Bearer %s", FAKE_TOKEN)

    assert FAKE_TOKEN not in output.getvalue()


def test_exception_traceback_is_masked(output, caplog):
    setup_logging(0, stream=output)
    try:
        raise RuntimeError(f"refus pour {FAKE_TOKEN}")
    except RuntimeError:
        logging.getLogger(APP).exception("échec")

    text = output.getvalue()
    assert "Traceback" in text and "RuntimeError" in text
    assert FAKE_TOKEN not in text
    # L'exception brute n'est plus accessible aux autres handlers.
    record = caplog.records[-1]
    assert record.exc_info is None
    assert FAKE_TOKEN not in record.exc_text


def test_stack_info_is_masked():
    record = logging.LogRecord(APP, logging.WARNING, __file__, 1, "m", None,
                               None, sinfo=f"Stack (pile) {FAKE_TOKEN}")
    RedactingFilter().filter(record)

    assert FAKE_TOKEN not in record.stack_info


def test_existing_exc_text_is_masked():
    record = logging.LogRecord(APP, logging.ERROR, __file__, 1, "m", None,
                               None)
    record.exc_text = f"Traceback ... {FAKE_TOKEN}\n"
    RedactingFilter().filter(record)

    assert record.exc_text == f"Traceback ... syt_{MASK}"


def test_filter_on_raw_record_flattens_args():
    record = logging.LogRecord(APP, logging.INFO, __file__, 1, "x=%s y=%d",
                               (FAKE_TOKEN, 3), None)

    assert RedactingFilter().filter(record) is True
    assert record.args is None
    assert record.getMessage() == f"x=syt_{MASK} y=3"
    assert logging.Formatter(LOG_FORMAT).format(record).endswith(
        f"x=syt_{MASK} y=3")


def test_filter_is_idempotent_and_rechecks_current_content():
    record = logging.LogRecord(APP, logging.INFO, __file__, 1, "%s",
                               (FAKE_TOKEN,), None)
    RedactingFilter().filter(record)
    first = record.getMessage()
    RedactingFilter().filter(record)
    assert record.getMessage() == first == f"syt_{MASK}"

    # E7-A04 : un contenu modifié après un premier passage est repris.
    record.msg = f"modifié après coup {FAKE_TOKEN}"
    RedactingFilter().filter(record)
    assert record.getMessage() == f"modifié après coup syt_{MASK}"


# ── E7-A01 : en-têtes Authorization (repr Python et JSON) ───────────────────
@pytest.mark.parametrize("raw, expected", [
    ("{'Authorization': 'Basic ZmFrZTpzZWNyZXQ='}",
     f"{{'Authorization': '{MASK}'}}"),
    ('{"Authorization": "Basic ZmFrZTpzZWNyZXQ="}',
     f'{{"Authorization": "{MASK}"}}'),
    (f"{{'authorization': 'Bearer {FAKE_TOKEN}'}}",
     f"{{'authorization': '{MASK}'}}"),
    (f'{{"AUTHORIZATION": "Bearer {FAKE_TOKEN}"}}',
     f'{{"AUTHORIZATION": "{MASK}"}}'),
    ("{'Proxy-Authorization': 'Basic ZmFrZTpzZWNyZXQ='}",
     f"{{'Proxy-Authorization': '{MASK}'}}"),
    ("{'Accept': 'json', 'Authorization': 'Basic ZmFrZTpzZWNyZXQ=', "
     "'User-Agent': 'nio'}",
     f"{{'Accept': 'json', 'Authorization': '{MASK}', 'User-Agent': 'nio'}}"),
    ("Authorization: Negotiate abc def, X-Other: 1",
     f"Authorization: {MASK}, X-Other: 1"),
])
def test_redact_authorization_headers(raw, expected):
    assert redact(raw) == expected
    assert redact(expected) == expected


@pytest.mark.parametrize("fmt", ["en-têtes %s", "en-têtes %r"])
@pytest.mark.parametrize("value", ["Basic ZmFrZTpzZWNyZXQ=",
                                   f"Bearer {FAKE_TOKEN}"])
def test_authorization_header_in_logged_dict(fmt, value, output):
    setup_logging(0, stream=output)
    headers = {"Accept": "json", "Authorization": value, "X-Id": "42"}
    logging.getLogger(APP).warning(fmt, headers)

    text = output.getvalue()
    assert "ZmFrZTpzZWNyZXQ=" not in text and FAKE_TOKEN not in text
    assert "'Accept': 'json'" in text and "'X-Id': '42'" in text
    assert f"'Authorization': '{MASK}'" in text


# ── E7-A03 : la verbosité s'applique aussi au handler ───────────────────────
@pytest.mark.parametrize("verbosity, emitted", [
    (0, {"warning"}),
    (1, {"warning", "info"}),
    (2, {"warning", "info", "debug"}),
])
@pytest.mark.parametrize("name", [APP, f"{APP}.enfant"])
def test_handler_level_overrides_explicit_child_level(verbosity, emitted,
                                                      name, output):
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    try:
        setup_logging(verbosity, stream=output)
        logger.debug("debug")
        logger.info("info")
        logger.warning("warning")
    finally:
        logger.setLevel(logging.NOTSET)

    assert {line.split(" ")[-1] for line in lines(output)} == emitted


# ── E7-A04 : modifications intermédiaires de l'enregistrement ───────────────
@pytest.fixture
def without_sentinel():
    """La sentinelle de conftest est un handler externe : placée avant le
    nôtre, elle voit le contenu injecté avant notre filtre. Ces tests
    vérifient uniquement la sortie ARN-Messager."""
    from conftest import _SENTINEL
    root = logging.getLogger()
    root.removeHandler(_SENTINEL)
    yield
    root.addHandler(_SENTINEL)


class _Injecting(logging.Filter):
    def __init__(self, change):
        super().__init__()
        self.change = change

    def filter(self, record):
        self.change(record)
        return True


def _raw_exc_info():
    try:
        raise RuntimeError(f"brut {FAKE_TOKEN}")
    except RuntimeError:
        import sys
        return sys.exc_info()


@pytest.mark.parametrize("change", [
    lambda r: setattr(r, "msg", FAKE_TOKEN),
    lambda r: (setattr(r, "msg", "jeton=%s"), setattr(r, "args", (FAKE_TOKEN,))),
    lambda r: (setattr(r, "msg", "données %s"),
               setattr(r, "args", ({"password": FAKE_PASSWORD},))),
    lambda r: setattr(r, "exc_info", _raw_exc_info()),
    lambda r: setattr(r, "exc_text", f"Traceback ... {FAKE_TOKEN}"),
    lambda r: setattr(r, "stack_info", f"Stack {FAKE_TOKEN}"),
])
def test_intermediate_filter_cannot_reintroduce_secret(change, output,
                                                       without_sentinel):
    setup_logging(0, stream=output)
    child = logging.getLogger(f"{APP}.injection")
    injecting = _Injecting(change)
    child.addFilter(injecting)
    try:
        child.warning("message anodin %s", "x")
    finally:
        child.removeFilter(injecting)

    text = output.getvalue()
    assert text
    assert FAKE_TOKEN not in text and FAKE_PASSWORD not in text


def test_sanitized_traceback_is_kept_and_not_reraised(output, caplog):
    setup_logging(0, stream=output)
    try:
        raise RuntimeError(f"refus {FAKE_TOKEN}")
    except RuntimeError:
        logging.getLogger(APP).exception("échec")

    text = output.getvalue()
    assert f"RuntimeError: refus syt_{MASK}" in text
    record = caplog.records[-1]
    assert record.exc_info is None
    assert record.exc_text.endswith(f"RuntimeError: refus syt_{MASK}")


# ── E7-A02 : limite acceptée (arbitrage option A) ───────────────────────────
def test_external_handler_is_not_capped_documented_limit(output):
    """Caractérisation du comportement validé (E7-A02, option A) : le
    plafonnement des dépendances est garanti pour le handler ARN-Messager et,
    au moment de setup_logging, par les niveaux des loggers. Un descendant
    passé en DEBUG après coup atteint encore un handler externe ; cette
    limite est acceptée et les handlers externes ne sont pas modifiés. À
    revérifier lors de l'intégration du runtime (E14)."""
    external_output = io.StringIO()
    external = logging.StreamHandler(external_output)
    root = logging.getLogger()
    root.addHandler(external)
    try:
        setup_logging(2, stream=output)
        child = logging.getLogger("nio.child")
        child.setLevel(logging.DEBUG)
        child.debug("debug externe")
    finally:
        root.removeHandler(external)
        logging.getLogger("nio.child").setLevel(logging.NOTSET)

    assert output.getvalue() == ""
    assert "debug externe" in external_output.getvalue()


# ── C. Robustesse ────────────────────────────────────────────────────────────
def test_repeated_setup_keeps_a_single_handler(output, caplog):
    root = logging.getLogger()
    others = [h for h in root.handlers
              if not getattr(h, "_arn_messager_handler", False)]
    for verbosity in (0, 2, 1):
        handler = setup_logging(verbosity, stream=output)

    ours = [h for h in root.handlers
            if getattr(h, "_arn_messager_handler", False)]
    assert ours == [handler]
    assert [h for h in root.handlers if h is not handler] == others
    assert root.level == logging.INFO

    logging.getLogger(APP).warning("une seule fois %s", FAKE_TOKEN)
    assert len(lines(output)) == 1
    assert lines(output)[0].endswith(f"une seule fois syt_{MASK}")


def test_repeated_setup_does_not_stack_record_factories(output):
    setup_logging(0, stream=output)
    first = logging.getLogRecordFactory()
    setup_logging(1, stream=output)

    assert logging.getLogRecordFactory() is first


@pytest.mark.parametrize("emit, forbidden", [
    (lambda log: log.warning("%d", FAKE_TOKEN), FAKE_TOKEN),
    (lambda log: log.warning("%s %s", FAKE_TOKEN), FAKE_TOKEN),
    (lambda log: log.warning("%(a)s", {"b": FAKE_PASSWORD}), FAKE_PASSWORD),
])
def test_unformattable_message_is_replaced_without_leak(emit, forbidden,
                                                        output, capsys):
    setup_logging(0, stream=output)
    emit(logging.getLogger(APP))

    text = output.getvalue()
    assert text.rstrip().endswith(UNFORMATTABLE)
    assert forbidden not in text
    err = capsys.readouterr().err
    assert "Logging error" not in err and forbidden not in err


class _BrokenStr:
    def __str__(self):
        raise ValueError(f"str impossible {FAKE_TOKEN}")


@pytest.mark.parametrize("message, expected", [
    ({"password": FAKE_PASSWORD}, f"{{'password': '{MASK}'}}"),
    (12345, "12345"),
    (b"octets " + FAKE_TOKEN.encode(), f"b'octets syt_{MASK}'"),
    (None, "None"),
    (_BrokenStr(), UNFORMATTABLE),
])
def test_non_text_messages(message, expected, output):
    setup_logging(0, stream=output)
    logging.getLogger(APP).warning(message)

    assert lines(output)[-1].endswith(expected)
    assert FAKE_TOKEN not in output.getvalue()


def test_import_has_no_side_effect():
    root = logging.getLogger()
    before = (list(root.handlers), root.level,
              logging.getLogRecordFactory(),
              logging.getLogger("nio").level)

    importlib.reload(logs)

    assert (list(root.handlers), root.level, logging.getLogRecordFactory(),
            logging.getLogger("nio").level) == before
