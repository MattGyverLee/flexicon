#
#   test_issue1068_c4a_emit_spec_guid_offline.py
#
#   #1068: C4a Features list export must include SpecGuid per closed spec.
#
#   Platform: Python 3
#   Copyright 2026
#

from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent.parent
NATURAL = REPO / "flexicon" / "code" / "Grammar" / "NaturalClassOperations.py"
PHONEME = REPO / "flexicon" / "code" / "Grammar" / "PhonemeOperations.py"

EMIT_SNIPPET = '"SpecGuid": str(cv.Guid)'


class TestIssue1068C4aEmitSpecGuidRatchet:
    @pytest.mark.parametrize("path", [NATURAL, PHONEME])
    def test_features_row_includes_spec_guid_in_source(self, path):
        source = path.read_text(encoding="utf-8")
        assert EMIT_SNIPPET in source, f"{path.name} missing C4a SpecGuid emit"

    def test_docstring_mentions_spec_guid(self):
        for path in (NATURAL, PHONEME):
            text = path.read_text(encoding="utf-8")
            assert "SpecGuid" in text
            assert "1068" in text