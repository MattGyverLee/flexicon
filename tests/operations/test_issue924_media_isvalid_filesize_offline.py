#
#   test_issue924_media_isvalid_filesize_offline.py
#
#   Offline checks for issue #924: MediaOperations.IsValid / GetFileSize
#   named FP_NullParameterError in an except tuple without importing it,
#   so any exception from the path lookup raised NameError.
#
#   Copyright 2026
#

from unittest.mock import MagicMock

import pytest

from flexicon.code.FLExProject import FP_NullParameterError, FP_ParameterError
from flexicon.code.Shared import MediaOperations as media_module
from flexicon.code.Shared.MediaOperations import MediaOperations


@pytest.fixture
def ops(monkeypatch):
    project = MagicMock()
    project.writeEnabled = True
    o = MediaOperations(project)
    monkeypatch.setattr(o, "_ValidateParam", lambda *a, **k: None)
    return o


def test_module_imports_null_parameter_error():
    assert media_module.FP_NullParameterError is FP_NullParameterError


@pytest.mark.parametrize(
    "exc", [FP_NullParameterError(), FP_ParameterError("x"), OSError("x")]
)
def test_is_valid_returns_false_when_lookup_raises(ops, monkeypatch, exc):
    monkeypatch.setattr(ops, "GetExternalPath", MagicMock(side_effect=exc))
    assert ops.IsValid(MagicMock()) is False


@pytest.mark.parametrize(
    "exc", [FP_NullParameterError(), FP_ParameterError("x"), OSError("x")]
)
def test_get_file_size_returns_minus_one_when_lookup_raises(ops, monkeypatch, exc):
    monkeypatch.setattr(ops, "GetExternalPath", MagicMock(side_effect=exc))
    assert ops.GetFileSize(MagicMock()) == -1
