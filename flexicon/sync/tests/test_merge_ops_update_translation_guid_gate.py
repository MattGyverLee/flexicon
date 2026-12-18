"""
MergeOperations.update_object honouurs translation_guid_replacements on CompareTo gate (#1084).

Platform: offline behavioural (requires flexicon import / FieldWorks mocks).
Copyright: Flexicon contributors.
"""

import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from flexicon.code.Shared.compare_to import CompareToDifferences
from flexicon.sync.merge_ops import MergeOperations

_SOURCE_ROWS = [
    {"Guid": "aaaaaaaa-1111-1111-1111-111111111111", "Translation": {"en": "t"}, "TypeRA": "x"}
]
_TARGET_ROWS = [
    {"Guid": "bbbbbbbb-2222-2222-2222-222222222222", "Translation": {"en": "t"}, "TypeRA": "x"}
]
_REPLACEMENTS = {
    "aaaaaaaa-1111-1111-1111-111111111111": "bbbbbbbb-2222-2222-2222-222222222222",
}


class _CompareOps:
    def CompareTo(self, item1, item2, ops1=None, ops2=None):
        diff = CompareToDifferences()
        diff["TranslationsOC"] = (_SOURCE_ROWS, _TARGET_ROWS)
        diff.guid_only_keys = ("TranslationsOC",)
        return True, diff


class TestMergeUpdateTranslationGuidGate(unittest.TestCase):
    def test_update_skips_copy_when_map_explains_translationsoc_drift(self):
        project = Mock(writeEnabled=True)
        merger = MergeOperations(project)
        target_ops = SimpleNamespace(
            GetSyncableProperties=lambda obj: {},
            TakeLastTranslationGuidReplacements=lambda: {},
        )
        source_ops = _CompareOps()

        with patch.object(merger, "copy_properties") as copy_mock:
            changed = merger.update_object(
                Mock(),
                Mock(),
                source_ops,
                target_ops,
                translation_guid_replacements=_REPLACEMENTS,
            )

        self.assertFalse(changed)
        copy_mock.assert_not_called()

    def test_update_still_copies_when_map_does_not_explain_drift(self):
        project = Mock(writeEnabled=True)
        merger = MergeOperations(project)
        target_ops = SimpleNamespace(
            GetSyncableProperties=lambda obj: {},
            TakeLastTranslationGuidReplacements=lambda: {},
        )
        source_ops = _CompareOps()

        with patch.object(merger, "copy_properties", return_value=True) as copy_mock:
            changed = merger.update_object(
                Mock(),
                Mock(),
                source_ops,
                target_ops,
                translation_guid_replacements={},
            )

        self.assertTrue(changed)
        copy_mock.assert_called_once()


if __name__ == "__main__":
    unittest.main()