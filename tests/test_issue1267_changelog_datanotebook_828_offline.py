#
#   test_issue1267_changelog_datanotebook_828_offline.py
#
#   Offline ratchet for #1267: CHANGELOG 4.13.1 documents DataNotebook #828
#   ICmMedia media linking (#1259), not pronunciation only.
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
CHANGELOG = REPO_ROOT / "CHANGELOG.md"


def _section_4_13_1(text: str) -> str:
    marker = "## [4.13.1]"
    start = text.find(marker)
    assert start != -1, "CHANGELOG missing 4.13.1 section"
    rest = text[start + len(marker) :]
    end = rest.find("\n## [")
    return rest if end == -1 else rest[:end]


class TestIssue1267ChangelogDataNotebook828Offline(unittest.TestCase):
    def test_4_13_1_fixed_bullet_documents_datanotebook_media(self):
        section = _section_4_13_1(CHANGELOG.read_text(encoding="utf-8"))
        self.assertIn("DataNotebookOperations", section)
        self.assertIn("ICmMedia", section)
        self.assertIn("#1259", section)
        self.assertIn("#828", section)
        pron_idx = section.find("Pronunciation media now uses")
        dn_idx = section.find("DataNotebook record media uses")
        self.assertGreater(pron_idx, 0)
        self.assertGreater(dn_idx, pron_idx)

    def test_4_13_1_breaking_callout_mentions_datanotebook(self):
        section = _section_4_13_1(CHANGELOG.read_text(encoding="utf-8"))
        callout_start = section.find("> **Contains breaking changes**")
        self.assertGreater(callout_start, 0)
        callout = section[callout_start : callout_start + 800]
        self.assertIn("DataNotebookOperations", callout)
        self.assertIn("#1259", callout)


if __name__ == "__main__":
    unittest.main()