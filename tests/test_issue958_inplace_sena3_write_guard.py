#
#   test_issue958_inplace_sena3_write_guard.py
#
#   Offline regressions for issue #958: sync live modules must not open
#   the in-place Sena 3 project for writing; pytest must refuse that path.
#
#   Platform: Python (no FieldWorks required for most tests)
#
#   Copyright 2026
#

import ast
import pathlib

import pytest

from flexicon.code.FLExProject import _pytest_blocks_inplace_sena3_write

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent


def _iter_sync_live_test_modules():
    sync_tests = REPO_ROOT / "flexicon" / "sync" / "tests"
    for path in sorted(sync_tests.glob("test_*.py")):
        yield path


def _openproject_writes_sena3_in_place(tree):
    """Executable OpenProject('Sena 3', writeEnabled=True) calls."""
    hits = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        name = (
            func.attr
            if isinstance(func, ast.Attribute)
            else func.id if isinstance(func, ast.Name)
            else None
        )
        if name != "OpenProject":
            continue
        if not node.args:
            continue
        first = node.args[0]
        if not (isinstance(first, ast.Constant) and first.value == "Sena 3"):
            continue
        write_kw = next((kw for kw in node.keywords if kw.arg == "writeEnabled"), None)
        if write_kw is None:
            continue
        if isinstance(write_kw.value, ast.Constant) and write_kw.value.value is True:
            hits.append(node.lineno)
    return hits


class TestIssue958NoInPlaceSena3WriteInSyncTests:
    def test_sync_live_modules_do_not_open_inplace_sena3_for_write(self):
        offenders = []
        for path in _iter_sync_live_test_modules():
            source = path.read_text(encoding="utf-8", errors="replace")
            if "OpenProject" not in source or "Sena 3" not in source:
                continue
            tree = ast.parse(source, filename=str(path))
            for lineno in _openproject_writes_sena3_in_place(tree):
                offenders.append(f"{path.relative_to(REPO_ROOT)}:{lineno}")

        assert not offenders, (
            "These lines call OpenProject('Sena 3', writeEnabled=True) "
            "against the in-place fixture. Use sena3_sandbox / "
            "sena3_sandbox_module instead:\n  " + "\n  ".join(offenders)
        )


class TestIssue958PytestWriteGuard:
    def test_guard_blocks_short_name(self, monkeypatch):
        monkeypatch.setenv("PYTEST_CURRENT_TEST", "test_guard (setup)")
        assert _pytest_blocks_inplace_sena3_write("Sena 3", True) is True
        assert _pytest_blocks_inplace_sena3_write("Sena 3", False) is False

    def test_guard_allows_sandbox_path_under_temp(self, monkeypatch, tmp_path):
        monkeypatch.setenv("PYTEST_CURRENT_TEST", "test_guard (setup)")
        fwdata = tmp_path / "Sena 3.fwdata"
        fwdata.write_text("x", encoding="utf-8")
        assert _pytest_blocks_inplace_sena3_write(str(fwdata), True) is False

    def test_guard_blocks_non_temp_fwdata_path(self, monkeypatch):
        monkeypatch.setenv("PYTEST_CURRENT_TEST", "test_guard (setup)")
        path = r"C:\FieldWorks\Projects\Sena 3\Sena 3.fwdata"
        assert _pytest_blocks_inplace_sena3_write(path, True) is True

    def test_openproject_raises_under_pytest(self, monkeypatch):
        monkeypatch.setenv("PYTEST_CURRENT_TEST", "test_open (call)")
        from flexicon.code.FLExProject import FLExProject, FP_RuntimeError

        project = FLExProject()
        with pytest.raises(FP_RuntimeError, match="issue #958"):
            project.OpenProject("Sena 3", writeEnabled=True)