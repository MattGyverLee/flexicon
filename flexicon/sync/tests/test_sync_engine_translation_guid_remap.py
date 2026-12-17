"""
SyncEngine wires translation Guid remaps through sync() and compare() (#1012).
"""

import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from flexicon.sync.engine import SyncEngine
from flexicon.sync import HierarchicalImporter


class TestSyncEngineTranslationGuidRemap(unittest.TestCase):
    def _empty_diff(self, modified=None):
        return SimpleNamespace(
            num_new=0,
            num_modified=len(modified or []),
            num_deleted=0,
            num_conflicts=0,
            new_changes=[],
            modified_changes=modified or [],
        )

    def test_compare_uses_engine_accumulated_replacements_by_default(self):
        source, target = Mock(), Mock(writeEnabled=True)
        engine = SyncEngine(source, target)
        engine.translation_guid_replacements = {
            "aaaaaaaa-1111-1111-1111-111111111111": "bbbbbbbb-2222-2222-2222-222222222222",
        }
        captured = {}

        def _recording_compare(*_args, **kwargs):
            captured["replacements"] = kwargs.get("translation_guid_replacements")
            return self._empty_diff()

        with patch.object(engine.diff_engine, "compare", side_effect=_recording_compare), patch.object(
            engine, "_get_operations", return_value=Mock()
        ):
            engine.compare(object_type="Example")

        self.assertEqual(captured["replacements"], engine.translation_guid_replacements)

    def test_sync_passes_accumulated_replacements_to_compare_and_updates_engine(self):
        source, target = Mock(writeEnabled=True), Mock(writeEnabled=True)
        engine = SyncEngine(source, target)
        engine.translation_guid_replacements = {
            "aaaaaaaa-1111-1111-1111-111111111111": "bbbbbbbb-2222-2222-2222-222222222222",
        }
        compare_kwargs = []
        diff = self._empty_diff(
            modified=[SimpleNamespace(source_guid="s", target_guid="t", details={})]
        )

        merger = Mock()
        merger.update_object.return_value = False
        merger.GetTranslationGuidReplacements.return_value = {
            "cccccccc-3333-3333-3333-333333333333": "dddddddd-4444-4444-4444-444444444444",
        }
        merger.GetLastUpdateTranslationGuidReplacements.return_value = {}
        resolver = Mock()
        resolver.resolve.side_effect = lambda s, t, sp, tp: s

        def _capture_compare(*_args, **kwargs):
            compare_kwargs.append(kwargs.get("translation_guid_replacements"))
            return diff

        source.Object = Mock(return_value=Mock())
        target.Object = Mock(return_value=Mock())

        with patch.object(engine.diff_engine, "compare", side_effect=_capture_compare), patch.object(
            engine, "_get_operations", return_value=Mock()
        ), patch("flexicon.sync.merge_ops.MergeOperations", return_value=merger), patch.object(
            engine, "_resolve_resolver", return_value=resolver
        ):
            result = engine.sync("Example")

        self.assertEqual(compare_kwargs[0], engine.translation_guid_replacements)
        self.assertEqual(
            engine.translation_guid_replacements["cccccccc-3333-3333-3333-333333333333"],
            "dddddddd-4444-4444-4444-444444444444",
        )
        self.assertEqual(
            result.translation_guid_replacements,
            merger.GetTranslationGuidReplacements.return_value,
        )

    def test_sync_no_replacement_leaves_engine_unchanged(self):
        source, target = Mock(writeEnabled=True), Mock(writeEnabled=True)
        engine = SyncEngine(source, target)
        prior = {"aaaaaaaa-1111-1111-1111-111111111111": "bbbbbbbb-2222-2222-2222-222222222222"}
        engine.translation_guid_replacements = dict(prior)
        diff = self._empty_diff()
        merger = Mock()
        merger.GetTranslationGuidReplacements.return_value = {}

        with patch.object(engine.diff_engine, "compare", return_value=diff), patch.object(
            engine, "_get_operations", return_value=Mock()
        ), patch("flexicon.sync.merge_ops.MergeOperations", return_value=merger):
            result = engine.sync("Example")

        self.assertEqual(engine.translation_guid_replacements, prior)
        self.assertEqual(result.translation_guid_replacements, {})

    def test_sync_update_details_include_per_object_replacements(self):
        source, target = Mock(writeEnabled=True), Mock(writeEnabled=True)
        engine = SyncEngine(source, target)
        diff = self._empty_diff(
            modified=[SimpleNamespace(source_guid="s", target_guid="t", details={})]
        )
        merger = Mock()
        merger.update_object.return_value = True
        merger.GetLastUpdateTranslationGuidReplacements.return_value = {
            "aaaaaaaa-1111-1111-1111-111111111111": "bbbbbbbb-2222-2222-2222-222222222222",
        }
        merger.GetTranslationGuidReplacements.return_value = (
            merger.GetLastUpdateTranslationGuidReplacements.return_value
        )
        resolver = Mock()
        resolver.resolve.side_effect = lambda s, t, sp, tp: s
        source.Object = Mock(return_value=Mock())
        target.Object = Mock(return_value=Mock())

        with patch.object(engine.diff_engine, "compare", return_value=diff), patch.object(
            engine, "_get_operations", return_value=Mock()
        ), patch("flexicon.sync.merge_ops.MergeOperations", return_value=merger), patch.object(
            engine, "_resolve_resolver", return_value=resolver
        ):
            result = engine.sync("Example")

        update = [c for c in result.changes if c.operation == "update"][0]
        self.assertEqual(
            update.details["translation_guid_replacements"],
            merger.GetLastUpdateTranslationGuidReplacements.return_value,
        )


class TestHierarchicalImporterTranslationGuidRemap(unittest.TestCase):
    def test_import_with_dependencies_surfaces_merger_replacements(self):
        source, target = Mock(), Mock(writeEnabled=True)
        importer = HierarchicalImporter(source, target)
        importer.merger = Mock()
        importer.merger.GetTranslationGuidReplacements.return_value = {
            "aaaaaaaa-1111-1111-1111-111111111111": "bbbbbbbb-2222-2222-2222-222222222222",
        }
        importer.resolver = Mock()
        importer.resolver.clear_cache = Mock()
        importer.resolver.resolve_dependencies = Mock(return_value=Mock(nodes={}, edges=[]))
        importer._lookup = Mock(return_value=Mock(Guid="abc"))
        importer._merge_graphs = Mock()
        importer._plan_import = Mock(return_value=[])
        importer._import_objects = Mock(return_value=0)

        result = importer.import_with_dependencies("LexEntry", ["abc"])

        self.assertEqual(
            result.translation_guid_replacements,
            importer.merger.GetTranslationGuidReplacements.return_value,
        )


if __name__ == "__main__":
    unittest.main()