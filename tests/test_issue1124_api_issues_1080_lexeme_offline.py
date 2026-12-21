"""Offline ratchet for #1124: API_ISSUES #941 section documents #1080 lexeme-form bucket."""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
DOC = REPO_ROOT / "docs" / "API_ISSUES_CATEGORIZED.md"
SECTION_MARKER = "## Issues #941 / #952:"
REQUIRED = (
    "#1080",
    "begin_per_object_translation_guid_capture",
    "lexeme-form",
)


class TestIssue1124ApiIssues1080LexemeOffline(unittest.TestCase):
    """Cloud-safe ratchet scoped to the #941 / #952 section."""

    def test_section_documents_lexeme_form_guid_bucket_reset(self):
        text = DOC.read_text(encoding="utf-8")
        start = text.index(SECTION_MARKER)
        end = text.index("\n## ", start + 1)
        section = text[start:end]
        for phrase in REQUIRED:
            self.assertIn(phrase, section, msg=f"missing {phrase!r} in #941 / #952")


if __name__ == "__main__":
    unittest.main()