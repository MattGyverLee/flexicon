"""
MergeOperations records ExampleOperations translation Guid remaps (#1012).
"""

import unittest
from unittest.mock import Mock

from flexicon.sync.merge_ops import MergeOperations


class _FakeExampleApplyOps:
    def __init__(self, replacements):
        self._replacements = replacements
        self.applied = []

    def GetSyncableProperties(self, obj):
        return {}

    def ApplySyncableProperties(self, item, props, ws_map=None, fill_gaps=False):
        self.applied.append((item, props, ws_map, fill_gaps))

    def GetLastTranslationGuidReplacements(self):
        return dict(self._replacements)


class TestMergeOpsTranslationGuidRemap(unittest.TestCase):
    def test_apply_syncable_accumulates_replacements(self):
        project = Mock(writeEnabled=True)
        merger = MergeOperations(project)
        target_ops = _FakeExampleApplyOps(
            {"aaaaaaaa-1111-1111-1111-111111111111": "bbbbbbbb-2222-2222-2222-222222222222"}
        )
        source_ops = target_ops

        merger._apply_syncable(
            {"TranslationsOC": [{"Guid": "a", "Translation": {"en": "x"}, "TypeRA": None}]},
            Mock(),
            target_ops,
            None,
        )

        self.assertEqual(
            merger.GetTranslationGuidReplacements(),
            {
                "aaaaaaaa-1111-1111-1111-111111111111": "bbbbbbbb-2222-2222-2222-222222222222",
            },
        )

    def test_remap_rows_no_op_without_replacements(self):
        rows = [{"Guid": "a", "Translation": {"en": "t"}}]
        self.assertIs(MergeOperations.remap_translation_guid_rows(rows, {}), rows)

    def test_remap_rows_rewrites_guid(self):
        rows = [{"Guid": "AAAAAAAA-1111-1111-1111-111111111111", "Translation": {"en": "t"}}]
        out = MergeOperations.remap_translation_guid_rows(
            rows,
            {"aaaaaaaa-1111-1111-1111-111111111111": "bbbbbbbb-2222-2222-2222-222222222222"},
        )
        self.assertEqual(out[0]["Guid"], "bbbbbbbb-2222-2222-2222-222222222222")