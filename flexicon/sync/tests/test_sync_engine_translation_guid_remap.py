"""
SyncEngine wires translation Guid remaps through sync() and compare() (#1012).
"""

import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from flexicon.sync.engine import SyncEngine
from flexicon.sync import HierarchicalImporter
from flexicon.sync.merge_ops import MergeOperations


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

    def test_sync_create_details_include_per_object_replacements(self):
        source, target = Mock(writeEnabled=True), Mock(writeEnabled=True)
        engine = SyncEngine(source, target)
        diff = SimpleNamespace(
            num_new=1,
            num_modified=0,
            num_deleted=0,
            num_conflicts=0,
            new_changes=[SimpleNamespace(source_guid="new-s")],
            modified_changes=[],
        )
        merger = Mock()
        merger.create_object.return_value = Mock()
        merger.GetLastUpdateTranslationGuidReplacements.return_value = {
            "aaaaaaaa-1111-1111-1111-111111111111": "bbbbbbbb-2222-2222-2222-222222222222",
        }
        merger.GetTranslationGuidReplacements.return_value = (
            merger.GetLastUpdateTranslationGuidReplacements.return_value
        )

        source.Object = Mock(return_value=Mock())

        with patch.object(engine.diff_engine, "compare", return_value=diff), patch.object(
            engine, "_get_operations", return_value=Mock()
        ), patch("flexicon.sync.merge_ops.MergeOperations", return_value=merger), patch.object(
            engine, "_resolve_resolver", return_value=Mock(resolve=lambda s, t, sp, tp: s)
        ):
            result = engine.sync("Example")

        create = [c for c in result.changes if c.operation == "create"][0]
        self.assertEqual(
            create.details["translation_guid_replacements"],
            merger.GetLastUpdateTranslationGuidReplacements.return_value,
        )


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


class TestHierarchicalImporterTranslationGuidRemap(unittest.TestCase):
    def test_import_with_dependencies_updates_sync_engine_via_real_merger(self):
        source, target = Mock(), Mock(writeEnabled=True)
        engine = SyncEngine(source, target)
        importer = HierarchicalImporter(source, target, sync_engine=engine)
        target_ops = _FakeExampleApplyOps(
            {"aaaaaaaa-1111-1111-1111-111111111111": "bbbbbbbb-2222-2222-2222-222222222222"}
        )

        def _import_objects(*_args, **_kwargs):
            importer.merger._apply_syncable(
                {
                    "TranslationsOC": [
                        {"Guid": "a", "Translation": {"en": "x"}, "TypeRA": None}
                    ]
                },
                Mock(),
                target_ops,
                None,
            )
            return 1

        importer.resolver = Mock()
        importer.resolver.clear_cache = Mock()
        importer.resolver.resolve_dependencies = Mock(return_value=Mock(nodes={}, edges=[]))
        importer._lookup = Mock(return_value=Mock(Guid="abc"))
        importer._merge_graphs = Mock()
        importer._plan_import = Mock(return_value=[])
        importer._import_objects = Mock(side_effect=_import_objects)

        result = importer.import_with_dependencies("LexEntry", ["abc"])

        expected = {
            "aaaaaaaa-1111-1111-1111-111111111111": "bbbbbbbb-2222-2222-2222-222222222222",
        }
        self.assertEqual(result.translation_guid_replacements, expected)
        self.assertEqual(engine.translation_guid_replacements, expected)
        self.assertIsInstance(importer.merger, MergeOperations)

    def test_import_without_explicit_sync_engine_updates_owned_engine(self):
        """#1051: omitting sync_engine still feeds a dedicated SyncEngine."""
        source, target = Mock(), Mock(writeEnabled=True)
        importer = HierarchicalImporter(source, target)
        self.assertIsNotNone(importer.sync_engine)
        self.assertTrue(importer._sync_engine_owned)

        target_ops = _FakeExampleApplyOps(
            {"aaaaaaaa-1111-1111-1111-111111111111": "bbbbbbbb-2222-2222-2222-222222222222"}
        )

        def _import_objects(*_args, **_kwargs):
            importer.merger._apply_syncable(
                {
                    "TranslationsOC": [
                        {"Guid": "a", "Translation": {"en": "x"}, "TypeRA": None}
                    ]
                },
                Mock(),
                target_ops,
                None,
            )
            return 1

        importer.resolver = Mock()
        importer.resolver.clear_cache = Mock()
        importer.resolver.resolve_dependencies = Mock(return_value=Mock(nodes={}, edges=[]))
        importer._lookup = Mock(return_value=Mock(Guid="abc"))
        importer._merge_graphs = Mock()
        importer._plan_import = Mock(return_value=[])
        importer._import_objects = Mock(side_effect=_import_objects)

        result = importer.import_with_dependencies("LexEntry", ["abc"])

        expected = {
            "aaaaaaaa-1111-1111-1111-111111111111": "bbbbbbbb-2222-2222-2222-222222222222",
        }
        self.assertEqual(result.translation_guid_replacements, expected)
        self.assertEqual(importer.sync_engine.translation_guid_replacements, expected)


if __name__ == "__main__":
    unittest.main()
