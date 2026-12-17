"""
DiffEngine treats TranslationsOC guid-only drift as unchanged when explained
by a replacement map (#1012).
"""

import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from flexicon.code.Shared.compare_to import CompareToDifferences
from flexicon.sync.diff import DiffEngine


class TestDiffTranslationGuidRemap(unittest.TestCase):
    def test_compare_objects_ignores_explained_guid_drift(self):
        source_rows = [
            {"Guid": "aaaaaaaa-1111-1111-1111-111111111111", "Translation": {"en": "t"}, "TypeRA": "x"}
        ]
        target_rows = [
            {"Guid": "bbbbbbbb-2222-2222-2222-222222222222", "Translation": {"en": "t"}, "TypeRA": "x"}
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
            translation_guid_replacements={
                "aaaaaaaa-1111-1111-1111-111111111111": "bbbbbbbb-2222-2222-2222-222222222222",
            },
        )
        self.assertFalse(modified)
        self.assertEqual(details, {})
