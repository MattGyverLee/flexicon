#
#   test_issue1046_1047_translation_guid_live.py
#
#   Live #1046 / #1047: importer merger remaps reach SyncEngine; merge
#   update does not attach a stale ops remap after a direct apply.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pathlib

import pytest

from flexicon.sync import HierarchicalImporter
from flexicon.sync.dependency_resolver import DependencyConfig
from flexicon.sync.engine import SyncEngine
from flexicon.sync.merge_ops import MergeOperations
from tests.flex_plugin import _FwBackupSandbox

pytestmark = pytest.mark.requires_live_project

G_OWNER = "a0981046-0000-4000-8000-000000000001"
G_CLASH = "a0981046-0000-4000-8000-000000000002"
G_OTHER = "a0981046-0000-4000-8000-000000000003"


def _target_backup_path():
    repo_root = pathlib.Path(__file__).resolve().parents[2]
    fixtures_dir = repo_root / "tests" / "fixtures"
    backups = sorted(fixtures_dir.glob("Target*.fwbackup"))
    if not backups:
        pytest.fail(f"No Target .fwbackup under {fixtures_dir}")
    return backups[-1]


def _row(guid, text, type_guid, ws_id):
    return {"Guid": guid, "Translation": {ws_id: text}, "TypeRA": type_guid}


def _translation_guids(example):
    from SIL.LCModel import ICmTranslation

    return [str(ICmTranslation(trans).Guid) for trans in example.TranslationsOC]


def _example_ws_id(project):
    return next(
        w.Id
        for w in project.WritingSystems.GetAll()
        if w.Handle == project.project.DefaultAnalWs
    )


def _translation_type_guid(project):
    return str(list(project.lp.TranslationTagsOA.PossibilitiesOS)[0].Guid)


@pytest.mark.live_phase("HierarchicalImporter", "add")
@pytest.mark.live_phase("LexExampleSentenceOperations", "modify")
def test_importer_merger_remap_reaches_sync_engine_lcm_readback(target_sandbox):
    from flexicon.code.FLExProject import FLExProject

    target = target_sandbox
    target_entry = None
    source_entry = None
    backup = _target_backup_path()

    with _FwBackupSandbox(backup, prefix="source_sandbox_1046_") as fwdata_path:
        source = FLExProject()
        try:
            source.OpenProject(str(fwdata_path), writeEnabled=True, undoable=False)
        except Exception as exc:
            pytest.fail(f"Could not open source sandbox: {exc}")

        try:
            src_ops = source.Examples
            tgt_ops = target.Examples
            ws_id = _example_ws_id(target)
            type_guid = _translation_type_guid(target)

            target_entry = target.LexEntry.Create("TEST_1046_tgt_entry")
            ex_owner = tgt_ops.Create(target_entry.SensesOS[0], "TEST_1046_owner")
            tgt_ops.ApplySyncableProperties(
                ex_owner, {"TranslationsOC": [_row(G_OWNER, "owned", type_guid, ws_id)]}
            )
            assert G_OWNER in _translation_guids(ex_owner)

            source_entry = source.LexEntry.Create("TEST_1046_src_entry")
            src_ex = src_ops.Create(source_entry.SensesOS[0], "TEST_1046_src_ex")
            src_ops.ApplySyncableProperties(
                src_ex,
                {
                    "TranslationsOC": [
                        _row(G_OWNER, "clash attempt", type_guid, ws_id),
                        _row(G_OTHER, "fresh", type_guid, ws_id),
                    ]
                },
            )

            guids_before = {str(e.Guid) for e in target.LexiconAllEntries()}
            engine = SyncEngine(source, target)
            importer = HierarchicalImporter(source, target, sync_engine=engine)
            result = importer.import_with_dependencies(
                "LexEntry",
                [str(source_entry.Guid)],
                config=DependencyConfig(resolve_references=False),
                validate_references=False,
            )

            assert result.num_errors == 0, [e.error_message for e in result.errors]
            assert len(result.translation_guid_replacements) == 1
            assert G_OWNER.lower() in result.translation_guid_replacements
            assigned = result.translation_guid_replacements[G_OWNER.lower()]
            assert len(engine.translation_guid_replacements) == 1
            assert engine.translation_guid_replacements[G_OWNER.lower()] == assigned

            new_entries = [
                e for e in target.LexiconAllEntries() if str(e.Guid) not in guids_before
            ]
            assert len(new_entries) == 1
            imported_ex = new_entries[0].SensesOS[0].ExamplesOS[0]
            post_guids = _translation_guids(imported_ex)
            assert G_OWNER not in post_guids
            assert G_OTHER in post_guids
            assert assigned in post_guids
            assert target.Object(assigned).Owner.Hvo == imported_ex.Hvo
            assert target.Object(G_OWNER).Owner.Hvo == ex_owner.Hvo
        finally:
            if source_entry is not None:
                source.LexEntry.Delete(source_entry)
            try:
                source.CloseProject()
            except Exception:
                pass

    if target_entry is not None:
        target.LexEntry.Delete(target_entry)


@pytest.mark.live_phase("LexExampleSentenceOperations", "modify")
def test_merge_update_skips_stale_remap_after_direct_apply(target_sandbox):
    project = target_sandbox
    entry = None
    try:
        ops = project.Examples
        ws_id = _example_ws_id(project)
        type_guid = _translation_type_guid(project)

        entry = project.LexEntry.Create("TEST_1047_entry")
        ex_a = ops.Create(entry.SensesOS[0], "TEST_1047_a")
        ex_b = ops.Create(entry.SensesOS[0], "TEST_1047_b")

        ops.ApplySyncableProperties(
            ex_a, {"TranslationsOC": [_row(G_OWNER, "owned on a", type_guid, ws_id)]}
        )
        ops.ApplySyncableProperties(
            ex_b,
            {
                "TranslationsOC": [
                    _row(G_OWNER, "clash on b", type_guid, ws_id),
                    _row(G_CLASH, "fresh on b", type_guid, ws_id),
                ]
            },
        )
        stale_on_ops = dict(ops.GetLastTranslationGuidReplacements())
        assert len(stale_on_ops) == 1
        assert G_OWNER.lower() in stale_on_ops
        stale_assigned = stale_on_ops[G_OWNER.lower()]

        merger = MergeOperations(project)
        pre_last = dict(merger.GetLastUpdateTranslationGuidReplacements())
        assert pre_last == {}

        changed = merger.update_object(ex_b, ex_b, ops, ops)
        post_last = dict(merger.GetLastUpdateTranslationGuidReplacements())
        post_ops = dict(ops.GetLastTranslationGuidReplacements())

        assert not changed
        assert post_last == {}
        assert post_ops == {}
        assert stale_assigned  # captured for evidence tables; value is run-specific
    finally:
        if entry is not None:
            project.LexEntry.Delete(entry)