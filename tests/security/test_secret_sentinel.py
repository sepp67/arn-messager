"""Contre-épreuve de la sentinelle globale (plan §7.5, E7-A05).

Lance un pytest séparé, avec une copie de tests/conftest.py, sur des tests
qui journalisent volontairement un secret factice : chacun doit être signalé
en erreur, le test propre doit passer.
"""

import shutil
import subprocess
import sys
from pathlib import Path

CONFTEST = Path(__file__).resolve().parent.parent / "conftest.py"

INNER_TESTS = '''
import logging

import pytest

from conftest import FAKE_PASSWORD, FAKE_TOKEN


def test_secret_dans_le_message():
    logging.getLogger("interne").debug("jeton %s", FAKE_TOKEN)


def test_secret_dans_une_exception_sans_exc_text():
    try:
        raise ValueError(FAKE_PASSWORD)
    except ValueError:
        logging.getLogger("interne").error("échec", exc_info=True)


@pytest.fixture
def nettoyage_bavard():
    yield
    logging.getLogger("interne").debug("nettoyage %s", FAKE_TOKEN)


def test_secret_pendant_le_nettoyage(nettoyage_bavard):
    pass


def test_propre():
    logging.getLogger("interne").debug("rien de sensible")
'''


def test_sentinel_detects_leaks_in_message_exception_and_teardown(tmp_path):
    shutil.copy(CONFTEST, tmp_path / "conftest.py")
    (tmp_path / "test_interne.py").write_text(INNER_TESTS, encoding="utf-8")
    (tmp_path / "pytest.ini").write_text(
        "[pytest]\nasyncio_default_fixture_loop_scope = function\n",
        encoding="utf-8")

    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-rE", "-p", "no:cacheprovider"],
        cwd=tmp_path, capture_output=True, text=True, timeout=120)
    output = result.stdout + result.stderr

    assert result.returncode == 1, output
    assert output.splitlines()[-1].startswith("4 passed, 3 errors"), output
    for name in ("test_secret_dans_le_message",
                 "test_secret_dans_une_exception_sans_exc_text",
                 "test_secret_pendant_le_nettoyage"):
        assert f"ERROR test_interne.py::{name}" in output, output
    assert "ERROR test_interne.py::test_propre" not in output
    assert "contenant un secret factice" in output
    # Le message de la sentinelle ne recopie pas le secret.
    assert "MOT-DE-PASSE-TEST" not in output.split("short test summary")[-1]
