"""
Offline ratchet for #1138: MIGRATION_GUIDE documents #922 _Resolve migration.
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = (
    "Behaviour change: object-or-HVO parameters use `_Resolve` (issue #922, 4.14.0)"
)


class TestIssue1138Migration922ResolveOffline(unittest.TestCase):
    def test_migration_guide_documents_922_resolve(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 4500]
        self.assertIn("#922", tail)
        self.assertIn("_Resolve", tail)
        self.assertIn("FP_ParameterError", tail)
        self.assertIn("GUID", tail)
        self.assertIn("GetOwningText", tail)


if __name__ == "__main__":
    unittest.main()