#
#   test_hierarchical_importer_978_live.py
#
#   Live write-path verification for issue #978: allomorphs, pronunciations
#   and etymologies keep their source GUID on import so a re-run with
#   skip_existing=False does not duplicate them.
#
#   Source: sena3_sandbox (read only). Target: target_sandbox.
#
#   Run with:
#     $env:FLEXLIBS_REQUIRE_LIVE = "1"
#     python -m pytest tests/test_hierarchical_importer_978_live.py -m requires_live_project -q -s
#
#   Platform: Python.NET, FieldWorks 9+
#   Copyright 2026
#

import logging

import pytest

from tests.test_hierarchical_importer_972_973_live import NOT_KEPT, _alts, _guids, _in_target, _no_guid_loss

pytestmark = pytest.mark.requires_live_project


def _counts(entry):
    return (
        entry.AlternateFormsOS.Count,
        entry.PronunciationsOS.Count,
        entry.EtymologyOS.Count,
    )


def _has_target_text(project, multistring, target_ws_ids):
    return bool(set(_alts(project, multistring)) & target_ws_ids)


def _entry_for_978(project, entry, target_ws_ids):
    """Entry Target can import fully: single-level sense tree plus owned children
    whose forms are not dropped by #939."""
    if not project.LexEntry.GetLexemeForm(entry):
        return False
    for sense in entry.SensesOS:
        if sense.SensesOS.Count or sense.ExamplesOS.Count:
            return False
        if not set(_alts(project, sense.Gloss)) & target_ws_ids:
            return False
    for allo in entry.AlternateFormsOS:
        if not _has_target_text(project, allo.Form, target_ws_ids):
            return False
    for pron in entry.PronunciationsOS:
        if not _has_target_text(project, pron.Form, target_ws_ids):
            return False
    for etym in entry.EtymologyOS:
        if etym.Form is not None and not _has_target_text(project, etym.Form, target_ws_ids):
            return False
    return entry.AlternateFormsOS.Count >= 1


class TestImporterGuidLessChildren978:
    @pytest.mark.live_phase("HierarchicalImporter", "add")
    def test_skip_existing_false_rerun_does_not_duplicate_children(self, sena3_sandbox, target_sandbox, caplog):
        from flexicon.sync import HierarchicalImporter
        from flexicon.sync.dependency_resolver import DependencyConfig

        caplog.set_level(logging.WARNING)
        vern = sena3_sandbox.WritingSystems.GetDefaultVernacular()
        vern_tag = sena3_sandbox.WritingSystems.GetLanguageTag(vern)
        target_sandbox.WritingSystems.Ensure(vern_tag, f"TEST_978_{vern_tag}")
        target_ws_ids = {ws.Id for ws in target_sandbox.WritingSystems.GetAll()}
        source = None
        best_score = 0
        for entry in sena3_sandbox.LexiconAllEntries():
            if _in_target(target_sandbox, str(entry.Guid)) is not None:
                continue
            if not _entry_for_978(sena3_sandbox, entry, target_ws_ids):
                continue
            alts, prons, etyms = _counts(entry)
            score = alts + prons + etyms
            if score > best_score:
                best_score, source = score, entry
        if source is None:
            pytest.fail(
                "Sena 3 sandbox has no importable entry with alternate forms whose "
                "text is in a writing system Target has"
            )

        source_guid = str(source.Guid)
        source_alts = _guids(source.AlternateFormsOS)
        source_prons = _guids(source.PronunciationsOS)
        source_etyms = _guids(source.EtymologyOS)
        print(
            f"[INFO] pre-state: entry {source_guid} alts={source_alts} prons={source_prons} etyms={source_etyms}"
        )

        importer = HierarchicalImporter(sena3_sandbox, target_sandbox)
        first = importer.import_with_dependencies("LexEntry", [source_guid])
        assert first.num_errors == 0, [e.error_message for e in first.errors]

        target_entry = _in_target(target_sandbox, source_guid)
        assert target_entry is not None
        assert _guids(target_entry.AlternateFormsOS) == source_alts
        if source_prons:
            assert _guids(target_entry.PronunciationsOS) == source_prons
        if source_etyms:
            assert _guids(target_entry.EtymologyOS) == source_etyms
        _no_guid_loss(caplog)

        cfg = DependencyConfig(skip_existing=False)
        rerun = HierarchicalImporter(sena3_sandbox, target_sandbox).import_with_dependencies(
            "LexEntry", [source_guid], config=cfg
        )
        target_entry = _in_target(target_sandbox, source_guid)
        print(
            f"[INFO] re-run skip_existing=False: created {rerun.num_created}; "
            f"alts={_guids(target_entry.AlternateFormsOS)} prons={_guids(target_entry.PronunciationsOS)} "
            f"etyms={_guids(target_entry.EtymologyOS)}"
        )
        assert rerun.num_errors == 0, [e.error_message for e in rerun.errors]
        # #978: owned children must not duplicate (entry-level re-import may
        # still create other graph members, e.g. an MSA the first run skipped).
        assert len(_guids(target_entry.AlternateFormsOS)) == len(source_alts)
        assert len(_guids(target_entry.PronunciationsOS)) == len(source_prons)
        assert len(_guids(target_entry.EtymologyOS)) == len(source_etyms)
        assert _guids(target_entry.AlternateFormsOS) == source_alts
        if source_prons:
            assert _guids(target_entry.PronunciationsOS) == source_prons
        if source_etyms:
            assert _guids(target_entry.EtymologyOS) == source_etyms
        _no_guid_loss(caplog)


class TestCreateGuid978:
    @pytest.mark.live_phase("Create guid=", "add")
    def test_allomorph_pronunciation_etymology_create_keeps_guid(self, target_sandbox, caplog):
        from System import Guid

        caplog.set_level(logging.WARNING)
        p = target_sandbox

        def fresh():
            return str(Guid.NewGuid())

        def check(obj, guid, owner_hvo, seq):
            back = p.Object(guid)
            assert str(back.Guid) == guid and back.Hvo == obj.Hvo
            assert back.Owner.Hvo == owner_hvo
            assert sum(1 for o in seq if o.Hvo == obj.Hvo) == 1

        g = {k: fresh() for k in ("e", "allo", "pron", "etym")}
        entry = p.LexEntry.Create("TEST_978_guid", create_blank_sense=False, guid=g["e"])
        allo = p.Allomorphs.Create(entry, "TEST_978_alt", guid=g["allo"])
        check(allo, g["allo"], entry.Hvo, entry.AlternateFormsOS)
        pron = p.Pronunciations.Create(entry, "tɛst", guid=g["pron"])
        check(pron, g["pron"], entry.Hvo, entry.PronunciationsOS)
        etym = p.Etymology.Create(entry, source="Greek", form="test", guid=g["etym"])
        check(etym, g["etym"], entry.Hvo, entry.EtymologyOS)
        print(f"[INFO] post-state: kept GUIDs {g}")
        _no_guid_loss(caplog)