"""
Offline ratchet for #1150: MIGRATION_GUIDE documents 4.14.0
ExampleOperations translation type handling (#986).
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = (
    "example translation rows keep untyped text (#986, 4.14.0)"
)


class TestIssue1150Migration986TranslationTypeOffline(unittest.TestCase):
    def test_migration_guide_documents_translation_type_handling(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 4500]
        self.assertIn("strict_translation_types", tail)
        self.assertIn("TypeRA", tail)
        self.assertIn("FP_ParameterError", tail)


if __name__ == "__main__":
    unittest.main()