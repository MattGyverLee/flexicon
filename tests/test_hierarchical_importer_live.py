#
#   test_hierarchical_importer_live.py
#
#   Live write-path verification for issues #926 / #932:
#   HierarchicalImporter must create owned objects (senses, subsenses,
#   examples, allomorphs, pronunciations) under their newly created
#   target owner, with create_object calling each Create() correctly.
#
#   Source: sena3_sandbox (populated, read only here).
#   Target: target_sandbox (a tempdir copy -- nothing can leak).
#
#   #939: an object none of whose text is in a writing system Target has
#   is skipped unless an imported child with such text relies on it; then
#   it is created with FLEx's *** placeholder in its default slot. Sena 3
#   vernacular text is 'seh', which Target lacks, so the expected tree is
#   computed from which text Target can hold.
#
#   Run with:
#     $env:FLEXLIBS_REQUIRE_LIVE = "1"
#     python -m pytest tests/test_hierarchical_importer_live.py -m requires_live_project -q
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project


def _alts(project, multistring):
    """{ws_id: text} for every non-empty alternative of an LCM multistring."""
    wsf = project.project.WritingSystemFactory
    out = {}
    for handle in multistring.AvailableWritingSystemIds:
        text = multistring.get_String(handle).Text
        if text:
            out[wsf.GetStrFromWs(handle)] = text
    return out


def _count(seq):
    return seq.Count if hasattr(seq, "Count") else len(list(seq))


def _copyable(project, entry):
    """
    True if every owned object has the value its Create() requires.

    Create() rejects an empty gloss / example text / form, and Sena 3 has
    degenerate objects (e.g. an example with no text in any writing
    system), which the importer correctly refuses per object. This test is
    about ownership, so it picks an entry whose whole tree is copyable.
    """
    if not project.LexEntry.GetLexemeForm(entry):
        return False
    senses = list(entry.SensesOS)
    for sense in senses:
        senses.extend(sense.SensesOS)
    for sense in senses:
        if not project.Senses.GetGloss(sense):
            return False
        if any(not project.Examples.GetExample(x) for x in sense.ExamplesOS):
            return False
    if any(not project.Allomorphs.GetForm(f) for f in entry.AlternateFormsOS):
        return False
    return all(project.Pronunciations.GetForm(p) for p in entry.PronunciationsOS)


def _pick_source_entry(project):
    """A Sena 3 entry with an example sentence whose whole owned tree is copyable."""
    for entry in project.LexiconAllEntries():
        if any(s.ExamplesOS.Count > 0 for s in entry.SensesOS) and _copyable(project, entry):
            return entry
    pytest.fail("Sena 3 has no copyable entry with an example sentence; pick another source")


def _fits(project, multistring, target_ws_ids):
    """True if some non-empty alternative is in a writing system the target has."""
    return any(ws_id in target_ws_ids for ws_id in _alts(project, multistring))


def _expected_tree(project, entry, target_ws_ids):
    """Owned-tree counts the import should produce under the #939 ruling."""

    def kept(sense):
        return (
            _fits(project, sense.Gloss, target_ws_ids)
            or any(_fits(project, x.Example, target_ws_ids) for x in sense.ExamplesOS)
            or any(kept(sub) for sub in sense.SensesOS)
        )

    senses = [s for s in entry.SensesOS if kept(s)]
    return {
        "senses": len(senses),
        "subsenses": sum(1 for s in senses for sub in s.SensesOS if kept(sub)),
        "examples": sum(1 for s in senses for x in s.ExamplesOS if _fits(project, x.Example, target_ws_ids)),
        "alternate_forms": sum(1 for f in entry.AlternateFormsOS if _fits(project, f.Form, target_ws_ids)),
        "pronunciations": sum(1 for p in entry.PronunciationsOS if _fits(project, p.Form, target_ws_ids)),
    }


def _owned_tree_counts(entry):
    senses = list(entry.SensesOS)
    return {
        "senses": len(senses),
        "subsenses": sum(s.SensesOS.Count for s in senses),
        "examples": sum(s.ExamplesOS.Count for s in senses),
        "alternate_forms": entry.AlternateFormsOS.Count,
        "pronunciations": entry.PronunciationsOS.Count,
    }


class TestHierarchicalImporterOwnedObjects:
    @pytest.mark.live_phase("HierarchicalImporter", "add")
    def test_import_entry_creates_owned_tree_under_new_owners(self, sena3_sandbox, target_sandbox):
        from flexicon.sync import HierarchicalImporter
        from flexicon.sync.dependency_resolver import DependencyConfig

        source_entry = _pick_source_entry(sena3_sandbox)
        target_ws_ids = {ws.Id for ws in target_sandbox.WritingSystems.GetAll()}
        expected = _expected_tree(sena3_sandbox, source_entry, target_ws_ids)
        guids_before = {str(e.Guid) for e in target_sandbox.LexiconAllEntries()}

        importer = HierarchicalImporter(sena3_sandbox, target_sandbox)
        # References (POS, semantic domains) are out of scope here; the
        # owned tree is what #926/#932 fixed.
        config = DependencyConfig(resolve_references=False)
        result = importer.import_with_dependencies(
            "LexEntry", [str(source_entry.Guid)], config=config, validate_references=False
        )

        assert result.num_errors == 0, [e.error_message for e in result.errors]

        # Read back from the LCM -- re-query, do not trust the return values.
        entries_after = list(target_sandbox.LexiconAllEntries())
        new_entries = [e for e in entries_after if str(e.Guid) not in guids_before]
        assert len(new_entries) == 1, [str(e.Guid) for e in new_entries]
        target_entry = new_entries[0]

        src_lf = _alts(sena3_sandbox, source_entry.LexemeFormOA.Form)
        tgt_lf = _alts(target_sandbox, target_entry.LexemeFormOA.Form)
        default_vern = target_sandbox.WritingSystems.GetDefaultVernacular().Id
        print(
            f"[INFO] source entry {source_entry.Guid} lexeme form {src_lf}; target entries "
            f"{len(guids_before)} -> {len(entries_after)}; new target entry {target_entry.Guid} "
            f"lexeme form {tgt_lf}; changes {[(c.object_type, c.object_guid) for c in result.changes]}; "
            f"skipped {result.num_skipped}"
        )
        if any(ws_id in target_ws_ids for ws_id in src_lf):
            assert all(tgt_lf[w] == src_lf[w] for w in tgt_lf), (src_lf, tgt_lf)
        else:
            # #939: kept for its senses, with the placeholder -- not the
            # source's seh text under the target's default vernacular.
            assert tgt_lf.get(default_vern) == "***", tgt_lf
            assert not set(src_lf.values()) & set(tgt_lf.values()), (src_lf, tgt_lf)

        actual = _owned_tree_counts(target_entry)
        print(f"[INFO] source tree {_owned_tree_counts(source_entry)}; expected {expected}; target tree {actual}")
        # No blank sense, no duplicated lexeme form as an alternate form,
        # and nothing created whose text the target cannot hold (#939).
        assert actual == expected

        for sense in target_entry.SensesOS:
            print(
                f"[INFO] sense {sense.Guid} owner {sense.Owner.Guid}; examples "
                f"{[(str(x.Guid), str(x.Owner.Guid), _alts(target_sandbox, x.Example)) for x in sense.ExamplesOS]}"
            )
            assert sense.Owner.Hvo == target_entry.Hvo
            for sub in sense.SensesOS:
                assert sub.Owner.Hvo == sense.Hvo
            for example in sense.ExamplesOS:
                assert example.Owner.Hvo == sense.Hvo
                # #939: no example text outside the writing systems it came from.
                assert set(_alts(target_sandbox, example.Example)) <= target_ws_ids
        for form in target_entry.AlternateFormsOS:
            assert form.Owner.Hvo == target_entry.Hvo
        for pron in target_entry.PronunciationsOS:
            assert pron.Owner.Hvo == target_entry.Hvo

        # Field values came across, not just the shape. Compared writing
        # system by writing system: the two projects' default analysis
        # writing systems differ (Sena 3: pt, Target: en), so a default-WS
        # comparison would compare different languages.
        src_senses, tgt_senses = list(source_entry.SensesOS), list(target_entry.SensesOS)
        for s, t in zip(src_senses, tgt_senses):
            src = _alts(sena3_sandbox, s.Gloss)
            tgt = _alts(target_sandbox, t.Gloss)
            print(f"[INFO] gloss source {src}; target {tgt}")
            shared = set(src) & set(tgt)
            assert shared, "no gloss alternative in a writing system both projects have"
            for ws_id in tgt:
                assert tgt[ws_id] == src.get(ws_id), f"gloss alt {ws_id!r}: target {tgt[ws_id]!r}, source {src.get(ws_id)!r}"
