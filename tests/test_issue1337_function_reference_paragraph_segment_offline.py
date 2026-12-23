#
#   test_issue1337_function_reference_paragraph_segment_offline.py
#
#   Pins ParagraphOperations / SegmentOperations catalog entries in
#   docs/FUNCTION_REFERENCE.md (issue #1337).
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "### ParagraphOperations"
_SECTION_END = "### WordformOperations"

_REQUIRED_FRAGMENTS = (
    ("ParagraphOperations heading", "### ParagraphOperations"),
    ("Paragraph Create #242", "issue **#242**"),
    ("Paragraph Create API", "project.Paragraphs.Create("),
    ("Paragraph Duplicate", "project.Paragraphs.Duplicate("),
    ("Paragraph sync GetSyncable", "project.Paragraphs.GetSyncableProperties("),
    ("Paragraph sync CompareTo", "project.Paragraphs.CompareTo("),
    ("SegmentOperations heading", "### SegmentOperations"),
    ("AppendSentence", "project.Segments.AppendSentence("),
    ("SplitSegment", "project.Segments.SplitSegment("),
    ("MergeSegments", "project.Segments.MergeSegments("),
    ("Segment sync GetSyncable", "project.Segments.GetSyncableProperties("),
    ("Segment sync CompareTo", "project.Segments.CompareTo("),
    ("ValidateSegments", "project.Segments.ValidateSegments("),
)


def _paragraph_segment_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    return text[start:end]


def test_function_reference_paragraph_segment_operations_catalog():
    text = _REFERENCE.read_text(encoding="utf-8")
    section = _paragraph_segment_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md Paragraph/Segment section is missing "
        f"required #1337 fragments: {missing}"
    )