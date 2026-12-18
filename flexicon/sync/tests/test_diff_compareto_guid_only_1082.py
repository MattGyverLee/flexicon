"""
DiffEngine must ignore CompareTo guid_only_keys when no remap map applies (#1082).
"""

import unittest
from unittest.mock import Mock

from flexicon.code.Shared.compare_to import CompareToDifferences
from flexicon.sync.diff import DiffEngine


class TestDiffCompareToGuidOnly1082(unittest.TestCase):
    def test_guid_only_translations_oc_reports_unchanged_without_remap_map(self):
        source_rows = [
            {"Guid": "aaaaaaaa-1111-1111-1111-111111111111", "Translation": {"en": "t"}}
        ]
        target_rows = [
            {"Guid": "bbbbbbbb-2222-2222-2222-222222222222", "Translation": {"en": "t"}}
        ]

        class _Ops:
            def CompareTo(self, item1, item2, ops1=None, ops2=None):
                diff = CompareToDifferences()
                diff["TranslationsOC"] = (source_rows, target_rows)
                diff.guid_only_keys = ("TranslationsOC",)
                return True, diff

        engine = DiffEngine()
        modified, details = engine._compare_objects(
            Mock(),
            Mock(),
            _Ops(),
            _Ops(),
            Mock(),
            Mock(),
        )
        self.assertFalse(modified)
        self.assertEqual(details, {})


if __name__ == "__main__":
    unittest.main()