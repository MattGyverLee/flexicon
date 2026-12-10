#
#   test_issue924_media_isvalid_filesize_live.py
#
#   Live gate for issue #924: MediaOperations.IsValid / GetFileSize on a
#   real ICmFile in a sandbox copy of the Target project. Nothing leaks
#   into a real project.
#
#   Platform: Python.NET, FieldWorks 9+
#   Copyright 2026
#

from unittest.mock import MagicMock

import pytest

from flexicon.code.FLExProject import FP_NullParameterError, FP_ParameterError

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_924_"


@pytest.mark.requires_live_project
class TestIssue924MediaIsValidFileSizeLive:
    @pytest.mark.live_phase("MediaOperations", "read")
    def test_missing_file_reads_back_false_and_minus_one(self, target_sandbox):
        media_ops = target_sandbox.Media
        media = media_ops.Create(f"LinkedFiles/AudioVisual/{TEST_PREFIX}missing.wav")
        try:
            path = media_ops.GetExternalPath(media)
            print(f"[EVIDENCE-924] pre-state external_path={path!r}")
            valid = media_ops.IsValid(media)
            size = media_ops.GetFileSize(media)
            print(f"[EVIDENCE-924] post-state IsValid={valid} GetFileSize={size}")
            assert valid is False
            assert size == -1
        finally:
            media_ops.Delete(media)

    @pytest.mark.live_phase("MediaOperations", "read")
    @pytest.mark.parametrize("exc_cls", [FP_NullParameterError, FP_ParameterError, OSError])
    def test_lookup_raising_on_live_ops_gives_false_and_minus_one(
        self, target_sandbox, monkeypatch, exc_cls
    ):
        media_ops = target_sandbox.Media
        media = media_ops.Create(f"LinkedFiles/AudioVisual/{TEST_PREFIX}raise.wav")
        try:
            monkeypatch.setattr(
                media_ops, "GetExternalPath", MagicMock(side_effect=_make(exc_cls))
            )
            assert media_ops.IsValid(media) is False
            assert media_ops.GetFileSize(media) == -1
            print(f"[EVIDENCE-924] {exc_cls.__name__}: IsValid=False GetFileSize=-1")
        finally:
            monkeypatch.undo()
            media_ops.Delete(media)


def _make(exc_cls):
    return exc_cls("x") if exc_cls is not FP_NullParameterError else exc_cls()
