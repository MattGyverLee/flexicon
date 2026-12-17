"""
MergeOperations records ExampleOperations translation Guid remaps (#1012).
"""

import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from flexicon.sync.merge_ops import MergeOperations


class _FakeExampleApplyOps:
    def __init__(self, replacements):
        self._last_translation_guid_replacements = dict(replacements)
        self.applied = []

    def GetSyncableProperties(self, obj):
        return {}

    def ApplySyncableProperties(self, item, props, ws_map=None, fill_gaps=False):
        self.applied.append((item, props, ws_map, fill_gaps))

    def GetLastTranslationGuidReplacements(self):
        return dict(self._last_translation_guid_replacements)

    def TakeLastTranslationGuidReplacements(self):
        out = dict(self._last_translation_guid_replacements)
        self._last_translation_guid_replacements = {}
        return out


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
        self.assertEqual(
            merger.GetLastUpdateTranslationGuidReplacements(),
            {
                "aaaaaaaa-1111-1111-1111-111111111111": "bbbbbbbb-2222-2222-2222-222222222222",
            },
        )
        self.assertEqual(target_ops.GetLastTranslationGuidReplacements(), {})

    def test_update_object_discards_stale_ops_remap_after_direct_apply(self):
        project = Mock(writeEnabled=True)
        merger = MergeOperations(project)
        stale_map = {
            "aaaaaaaa-1111-1111-1111-111111111111": "bbbbbbbb-2222-2222-2222-222222222222",
        }
        target_ops = _FakeExampleApplyOps(stale_map)
        source_ops = SimpleNamespace(
            CompareTo=lambda *a, **k: (False, {}),
        )
        merger._last_update_translation_guid_replacements = {"stale": "stale"}

        changed = merger.update_object(Mock(), Mock(), source_ops, target_ops)

        self.assertFalse(changed)
        self.assertEqual(merger.GetLastUpdateTranslationGuidReplacements(), {})
        self.assertEqual(target_ops.GetLastTranslationGuidReplacements(), {})

    def test_update_object_clears_last_update_when_unchanged(self):
        project = Mock(writeEnabled=True)
        merger = MergeOperations(project)
        target_ops = _FakeExampleApplyOps(
            {"aaaaaaaa-1111-1111-1111-111111111111": "bbbbbbbb-2222-2222-2222-222222222222"}
        )
        source_ops = SimpleNamespace(
            CompareTo=lambda *a, **k: (False, {}),
        )
        merger._last_update_translation_guid_replacements = {"stale": "stale"}

        changed = merger.update_object(Mock(), Mock(), source_ops, target_ops)

        self.assertFalse(changed)
        self.assertEqual(merger.GetLastUpdateTranslationGuidReplacements(), {})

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
