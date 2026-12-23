#
#   test_issue1279_text_tags_offline.py
#
#   Offline ratchet for issue #1279 TextOperations text-markup tag APIs.
#
#   Copyright 2026
#

import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
TEXT_OPS = REPO_ROOT / "flexicon" / "code" / "TextsWords" / "TextOperations.py"
LIVE_GATE = REPO_ROOT / "tests" / "operations" / "test_issue1279_text_tags_live.py"


def test_issue1279_text_tag_surface_pinned():
    text = TEXT_OPS.read_text(encoding="utf-8")
    for frag in (
        "def GetTags(self, text_or_hvo):",
        "def GetTagDescriptor(self, tag_or_hvo):",
        "def GetTagDescriptors(self, text_or_hvo):",
        "def AddTag(",
        "ITextTagFactory",
        "AnalysisOccurrence",
        "CreateOnText",
        "def CreateTag(",
        "TagsOC",
    ):
        assert frag in text, f"TextOperations missing #1279 fragment: {frag!r}"


def test_issue1279_live_gate_module_exists():
    assert LIVE_GATE.is_file(), "missing live gate module for #1279"
    body = LIVE_GATE.read_text(encoding="utf-8")
    assert "AddTag" in body
    assert "GetTags" in body
    assert "requires_live_project" in body