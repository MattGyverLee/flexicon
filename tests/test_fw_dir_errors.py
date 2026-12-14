#
#   test_fw_dir_errors.py
#
#   Class: TestFwDirOverrideErrors, TestImportWithBadFwDir
#          A missing, wrong or unreadable FieldWorks directory raises the one
#          named FP_FieldWorksNotFoundError, carrying the path tried and a
#          fix hint. Offline: no LCM project is opened.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import os
import subprocess
import sys
import types
from pathlib import Path

import pytest

from flexicon.code.exceptions import FP_FieldWorksNotFoundError, FP_ProjectError
from flexicon.code import FLExGlobals


class TestFwDirOverrideErrors:
    def test_nonexistent_dir_names_path_and_hint(self, monkeypatch, tmp_path):
        bad = str(tmp_path / "no_such_fieldworks")
        monkeypatch.setenv("FLEXICON_FW_DIR", bad)

        with pytest.raises(FP_FieldWorksNotFoundError) as info:
            FLExGlobals.GetFWDirOverride()

        err = info.value
        assert err.path == bad
        assert err.source == "FLEXICON_FW_DIR"
        assert bad in str(err)
        assert "does not exist" in str(err)
        assert "FLEXICON_FW_DIR" in str(err)

    def test_dir_without_lcm_assemblies_lists_missing_dlls(self, monkeypatch, tmp_path):
        monkeypatch.setenv("FLEXICON_FW_DIR", str(tmp_path))

        with pytest.raises(FP_FieldWorksNotFoundError) as info:
            FLExGlobals.GetFWDirOverride()

        assert str(tmp_path) in str(info.value)
        for dll in FLExGlobals.FW_REQUIRED_DLLS:
            assert dll in str(info.value)

    def test_unreadable_dir_is_reported_as_unreadable(self, monkeypatch, tmp_path):
        monkeypatch.setenv("FLEXICON_FW_DIR", str(tmp_path))
        # os.access is the readability probe; chmod does not restrict a
        # Windows directory, so make the probe itself report no access.
        # Patch a copy of `os` on FLExGlobals so the global module is untouched.
        no_access_os = types.SimpleNamespace(**vars(os))
        no_access_os.access = lambda *a, **k: False
        monkeypatch.setattr(FLExGlobals, "os", no_access_os)

        with pytest.raises(FP_FieldWorksNotFoundError) as info:
            FLExGlobals.GetFWDirOverride()

        assert "cannot be read" in str(info.value)
        assert info.value.path == str(tmp_path)

    def test_unset_override_returns_none(self, monkeypatch):
        monkeypatch.delenv("FLEXICON_FW_DIR", raising=False)
        assert FLExGlobals.GetFWDirOverride() is None

    def test_error_is_a_project_error(self):
        # Callers that already catch FP_ProjectError / Exception keep working.
        assert issubclass(FP_FieldWorksNotFoundError, FP_ProjectError)

    def test_default_hint_names_the_env_var(self):
        err = FP_FieldWorksNotFoundError("FieldWorks 9 not found.")
        assert err.path is None
        assert "FLEXICON_FW_DIR" in str(err)

    def test_exported_at_package_top_level(self):
        import flexicon

        assert flexicon.FP_FieldWorksNotFoundError is FP_FieldWorksNotFoundError


class TestImportWithBadFwDir:
    def test_import_flexicon_with_bad_fw_dir_raises_named_error(self, tmp_path):
        bad = str(tmp_path / "wrong_fw_dir")
        # Import this checkout's flexicon, not whatever copy is installed:
        # PYTHONPATH puts the repo root ahead of site-packages. (No -I: it
        # would ignore PYTHONPATH and fall back to the installed package.)
        repo_root = str(Path(__file__).resolve().parents[1])
        env = dict(os.environ, FLEXICON_FW_DIR=bad, PYTHONPATH=repo_root)

        proc = subprocess.run(
            [sys.executable, "-c", "import flexicon"],
            env=env,
            capture_output=True,
            text=True,
            cwd=str(tmp_path),
        )

        assert proc.returncode != 0
        # The traceback must come from this checkout's code.
        assert os.path.normcase(repo_root) in os.path.normcase(proc.stderr)
        assert "FP_FieldWorksNotFoundError" in proc.stderr
        assert bad in proc.stderr
        assert "FLEXICON_FW_DIR" in proc.stderr
