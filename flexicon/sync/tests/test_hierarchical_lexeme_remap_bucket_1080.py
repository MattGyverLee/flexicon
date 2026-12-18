"""Offline tests: per-object translation Guid capture prelude (#1080)."""

import unittest
from unittest.mock import Mock

from flexicon.sync.merge_ops import MergeOperations

PRIOR = {
    "aaaaaaaa-1111-1111-1111-111111111111": "bbbbbbbb-2222-2222-2222-222222222222",
}


class TestBeginPerObjectTranslationGuidCapture1080(unittest.TestCase):
    def test_begin_capture_clears_stale_last_update_bucket(self):
        project = Mock()
        merger = MergeOperations(project)
        merger._last_update_translation_guid_replacements = dict(PRIOR)

        target_ops = Mock()
        target_ops.TakeLastTranslationGuidReplacements = Mock(return_value={})

        merger.begin_per_object_translation_guid_capture(target_ops)

        self.assertEqual(merger.GetLastUpdateTranslationGuidReplacements(), {})
        target_ops.TakeLastTranslationGuidReplacements.assert_called_once()

    def test_no_op_copy_after_begin_capture_does_not_restore_prior_bucket(self):
        project = Mock()
        merger = MergeOperations(project)
        merger._last_update_translation_guid_replacements = dict(PRIOR)

        source_ops = Mock()
        source_ops.GetSyncableProperties = Mock(return_value={"Gloss": {"en": "same"}})
        target_ops = Mock()
        target_ops.TakeLastTranslationGuidReplacements = Mock(return_value={})
        target_ops.GetSyncableProperties = Mock(return_value={"Gloss": {"en": "same"}})
        target_ops.ApplySyncableProperties = Mock()
        target_ops.transactions = None

        merger.begin_per_object_translation_guid_capture(target_ops)
        changed = merger.copy_properties(object(), object(), source_ops, target_ops)

        self.assertFalse(changed)
        self.assertEqual(merger.GetLastUpdateTranslationGuidReplacements(), {})