"""Offline ratchet for #1130: MIGRATION_GUIDE documents #1080 lexeme-form bucket."""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
DOC = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"
SECTION_MARKER = "## Behaviour change: lexeme-form import translation Guid bucket (4.14.0)"
REQUIRED = (
    "#1080",
    "#1071",
    "begin_per_object_translation_guid_capture",
    "HierarchicalImporter",
    "LexemeFormOA",
    "GetLastUpdateTranslationGuidReplacements",
    "translation_guid_replacements",
)


class TestIssue1130Migration1080LexemeOffline(unittest.TestCase):
    """Cloud-safe ratchet scoped to the 4.14.0 lexeme-form remap section."""

    def test_section_documents_lexeme_form_translation_guid_bucket(self):
        text = DOC.read_text(encoding="utf-8")
        start = text.index(SECTION_MARKER)
        tail = text[start + len(SECTION_MARKER) :]
        next_heading = tail.find("\n## ")
        section = (
            text[start:]
            if next_heading < 0
            else text[start : start + len(SECTION_MARKER) + next_heading]
        )
        for phrase in REQUIRED:
            self.assertIn(
                phrase,
                section,
                msg=f"missing {phrase!r} in lexeme-form Guid bucket migration section",
            )


if __name__ == "__main__":
    unittest.main()