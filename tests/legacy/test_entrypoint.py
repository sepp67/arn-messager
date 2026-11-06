"""Garde du point d'entrée du script historique (E2, L2-AM-003).

Chargement contrôlé plutôt que ``spec.loader.exec_module(module)`` :
``exec_module`` réutilise ``__pycache__/*.pyc`` s'il est à jour. Le
``SyntaxWarning`` connu de la ligne 263 n'est alors émis que si le cache est
absent, et ``pytest -W error`` le transformerait en ``SyntaxError`` : le
résultat dépendrait de l'état du cache. Ici, la source est compilée en mémoire
(aucun ``.pyc`` lu ni écrit), seul l'avertissement connu est accepté pendant la
compilation, puis le code est exécuté dans l'espace de noms du module sans
aucun filtre d'avertissement.
"""

import ast
import asyncio
import importlib.util
import inspect
import sys
import types
import warnings

KNOWN_ESCAPE_WARNING_LINE = 263
LEGACY_ENTRY_CALL = "asyncio.get_event_loop().run_until_complete(main())"

# Seuls les symboles importés par le script, sans aucun comportement : la
# compilation de PyYAML 6.0 échoue sur ce poste et matrix-nio 0.20.1 importe
# `cgi` (DeprecationWarning en 3.12, module retiré en 3.13).
FAKE_NIO_NAMES = (
    "AsyncClient",
    "LoginResponse",
    "RoomMessageText",
    "InviteMemberEvent",
    "JoinError",
    "RoomInviteError",
)


class EntryPointCalled(AssertionError):
    pass


def _compile_with_known_warning_only(source, filename, compiler):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        result = compiler(source, filename)

    found = [(w.category, w.lineno, str(w.message)) for w in caught]
    assert len(found) == 1, found
    category, lineno, message = found[0]
    assert category is SyntaxWarning, found
    assert lineno == KNOWN_ESCAPE_WARNING_LINE, found
    assert "invalid escape sequence" in message and "\\." in message, found
    return result


def _install_fake_modules(monkeypatch):
    fake_yaml = types.ModuleType("yaml")
    fake_dns = types.ModuleType("dns")
    fake_dns_resolver = types.ModuleType("dns.resolver")
    fake_dns.resolver = fake_dns_resolver
    fake_nio = types.ModuleType("nio")
    for name in FAKE_NIO_NAMES:
        setattr(fake_nio, name, type(name, (), {}))

    monkeypatch.setitem(sys.modules, "yaml", fake_yaml)
    monkeypatch.setitem(sys.modules, "dns", fake_dns)
    monkeypatch.setitem(sys.modules, "dns.resolver", fake_dns_resolver)
    monkeypatch.setitem(sys.modules, "nio", fake_nio)


def test_entry_call_is_guarded_by_main_check(legacy_script):
    source = legacy_script.read_text(encoding="utf-8")
    tree = _compile_with_known_warning_only(
        source, str(legacy_script), lambda s, f: ast.parse(s, f)
    )
    expected_call = ast.dump(ast.parse(LEGACY_ENTRY_CALL).body[0])

    last = tree.body[-1]
    assert isinstance(last, ast.If), ast.unparse(last)
    assert ast.unparse(last.test) == "__name__ == '__main__'"
    assert [ast.dump(stmt) for stmt in last.body] == [expected_call]
    assert last.orelse == []

    unguarded = [ast.dump(stmt) for stmt in tree.body[:-1]]
    assert expected_call not in unguarded


def test_loading_module_does_not_run_entry_point(legacy_script, monkeypatch):
    calls = []

    def probe(*args, **kwargs):
        calls.append((args, kwargs))
        raise EntryPointCalled("asyncio.get_event_loop() appelé au chargement")

    _install_fake_modules(monkeypatch)
    monkeypatch.setattr(asyncio, "get_event_loop", probe)

    spec = importlib.util.spec_from_file_location(
        "arn_messager_legacy", legacy_script
    )
    module = importlib.util.module_from_spec(spec)
    assert module.__name__ != "__main__"

    source = legacy_script.read_text(encoding="utf-8")
    code = _compile_with_known_warning_only(
        source, str(legacy_script), lambda s, f: compile(s, f, "exec")
    )
    exec(code, module.__dict__)

    assert calls == []
    assert callable(module.main)
    assert inspect.iscoroutinefunction(module.main)
