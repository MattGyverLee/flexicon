#
#   test_phoneme_default_code_offline.py
#
#   Offline (mocked LCM) coverage for Phonemes.Create()'s default code and for
#   ImportCatalog() reaching phonemes through Create(), so catalog-imported
#   phonemes carry one code equal to their representation.
#
#   Copyright 2026
#

import ast
import pathlib
from contextlib import nullcontext
from unittest.mock import MagicMock

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
PHONEME_OPS_PY = REPO_ROOT / "flexicon" / "code" / "Grammar" / "PhonemeOperations.py"


def _method(class_node, name):
    for node in class_node.body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return node
    raise AssertionError(f"{name} not found")


def test_import_catalog_creates_phonemes_through_create():
    """
    ImportCatalog must build each phoneme with self.Create(...): that is the
    one place a phoneme gets its default code, so a bypass would silently
    produce code-less phonemes again.
    """
    tree = ast.parse(PHONEME_OPS_PY.read_text(encoding="utf-8"))
    cls = next(
        n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "PhonemeOperations"
    )
    calls = [
        n
        for n in ast.walk(_method(cls, "ImportCatalog"))
        if isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute)
        and n.func.attr == "Create"
        and isinstance(n.func.value, ast.Name)
        and n.func.value.id == "self"
    ]
    assert calls, "ImportCatalog no longer calls self.Create(); catalog phonemes lose their default code"


class TestCreateAddsDefaultCode:
    def _ops(self):
        try:
            from flexicon.code.Grammar.PhonemeOperations import PhonemeOperations
        except Exception as exc:  # pragma: no cover - environment-dependent
            pytest.skip(f"PhonemeOperations not importable: {exc}")

        ops = PhonemeOperations.__new__(PhonemeOperations)
        ops.project = MagicMock()
        ops._EnsureWriteEnabled = MagicMock()
        ops._ValidateParam = MagicMock()
        ops.Exists = MagicMock(return_value=False)
        ops._TransactionCM = lambda label: nullcontext()
        ops._PhonemeOperations__WSHandle = MagicMock(return_value=1)
        ops._PhonemeOperations__is_placeholder_code = MagicMock(return_value=True)
        ops._Members = MagicMock()
        return ops

    def test_create_removes_placeholder_then_adds_one_code_with_representation(self):
        ops = self._ops()
        placeholder = MagicMock(name="placeholder")
        new_code = MagicMock(name="new_code")
        new_phoneme = MagicMock(name="phoneme")
        new_phoneme.CodesOS = MagicMock()
        new_phoneme.CodesOS.__iter__.return_value = iter([placeholder])

        phon_set = MagicMock()
        ops.project.lp.PhonologicalDataOA.PhonemeSetsOS.Count = 1
        ops.project.lp.PhonologicalDataOA.PhonemeSetsOS.__getitem__.return_value = phon_set

        factories = {}

        def get_service(iface):
            return factories.setdefault(iface, MagicMock(name=str(iface)))

        ops.project.project.ServiceLocator.GetService.side_effect = get_service
        from flexicon.code.Grammar.PhonemeOperations import IPhCodeFactory, IPhPhonemeFactory

        get_service(IPhPhonemeFactory).Create.return_value = new_phoneme
        get_service(IPhCodeFactory).Create.return_value = new_code

        result = ops.Create("t")

        assert result is new_phoneme
        # Placeholder removed first, then exactly one default code appended
        # and given the representation string.
        ops._Members.return_value.remove.assert_called_once_with(placeholder)
        new_phoneme.CodesOS.Add.assert_called_once_with(new_code)
        new_code.Representation.set_String.assert_called_once()
        assert new_code.Representation.set_String.call_args[0][0] == 1
        get_service(IPhCodeFactory).Create.assert_called_once_with()