"""
DiffEngine CompareTo() path must honour ws_map on multistring properties (#1074).
"""

import unittest
from unittest.mock import Mock

from flexicon.code.Shared.compare_to import CompareToDifferences
from flexicon.sync.diff import DiffEngine


class TestDiffCompareToWsMap1074(unittest.TestCase):
    def test_multistring_difference_suppressed_under_ws_map(self):
        class _Ops:
            def CompareTo(self, item1, item2, ops1=None, ops2=None):
                diff = CompareToDifferences()
                diff["Gloss"] = ({"en-GB": "colour"}, {"en": "colour"})
                return True, diff

        engine = DiffEngine()
        modified, details = engine._compare_objects(
            Mock(),
            Mock(),
            _Ops(),
            _Ops(),
            Mock(),
            Mock(),
            ws_map={"en-GB": "en"},
        )
        self.assertFalse(modified)
        self.assertEqual(details, {})

    def test_real_multistring_difference_still_modified(self):
        class _Ops:
            def CompareTo(self, item1, item2, ops1=None, ops2=None):
                diff = CompareToDifferences()
                diff["Gloss"] = ({"en": "one"}, {"en": "two"})
                return True, diff

        engine = DiffEngine()
        modified, details = engine._compare_objects(
            Mock(),
            Mock(),
            _Ops(),
            _Ops(),
            Mock(),
            Mock(),
            ws_map={"en-GB": "en"},
        )
        self.assertTrue(modified)
        self.assertIn("Gloss", details)

    def test_translations_oc_translation_dict_honours_ws_map(self):
        source_rows = [
            {
                "Guid": "aaaaaaaa-1111-1111-1111-111111111111",
                "Translation": {"en-GB": "hello"},
                "TypeRA": None,
            }
        ]
        target_rows = [
            {
                "Guid": "aaaaaaaa-1111-1111-1111-111111111111",
                "Translation": {"en": "hello"},
                "TypeRA": None,
            }
        ]

        class _Ops:
            def CompareTo(self, item1, item2, ops1=None, ops2=None):
                diff = CompareToDifferences()
                diff["TranslationsOC"] = (source_rows, target_rows)
                return True, diff

        engine = DiffEngine()
        modified, details = engine._compare_objects(
            Mock(),
            Mock(),
            _Ops(),
            _Ops(),
            Mock(),
            Mock(),
            ws_map={"en-GB": "en"},
        )
        self.assertFalse(modified)
        self.assertEqual(details, {})


if __name__ == "__main__":
    unittest.main()