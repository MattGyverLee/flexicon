"""
#1012: SyncEngine.sync forwards translation_guid_replacements to compare.

Platform: offline (no FieldWorks / LCM required).
Copyright: Flexicon contributors.
"""

import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from flexicon.sync.engine import SyncEngine


class TestSyncCompareTranslationGuidRemap(unittest.TestCase):
    def test_sync_passes_translation_guid_replacements_to_compare(self):
        source, target = Mock(writeEnabled=True), Mock(writeEnabled=True)
        engine = SyncEngine(source, target)
        diff = SimpleNamespace(
            num_new=0,
            num_modified=0,
            num_deleted=0,
            new_changes=[],
            modified_changes=[],
        )
        merger = Mock()
        merger.GetTranslationGuidReplacements.return_value = {}

        replacement_map = {
            "aaaaaaaa-1111-1111-1111-111111111111": "bbbbbbbb-2222-2222-2222-222222222222",
        }

        with patch.object(engine, "compare", return_value=diff) as compare_mock, \
                patch.object(engine, "_get_operations", return_value=Mock()), \
                patch("flexicon.sync.merge_ops.MergeOperations", return_value=merger):
            engine.sync(
                "LexExampleSentence",
                dry_run=True,
                translation_guid_replacements=replacement_map,
            )

        compare_mock.assert_called_once()
        self.assertIs(
            compare_mock.call_args.kwargs.get("translation_guid_replacements"),
            replacement_map,
        )


if __name__ == "__main__":
    unittest.main()