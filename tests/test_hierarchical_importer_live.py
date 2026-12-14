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
#   NOT YET EXECUTED. Written alongside the offline fix; run it with:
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
        expected = _owned_tree_counts(source_entry)
        entries_before = _count(target_sandbox.LexiconAllEntries())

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
        assert len(entries_after) == entries_before + 1
        source_lf = sena3_sandbox.LexEntry.GetLexemeForm(source_entry)
        matches = [e for e in entries_after if target_sandbox.LexEntry.GetLexemeForm(e) == source_lf]
        assert matches, f"no target entry with lexeme form {source_lf!r}"
        target_entry = matches[-1]
        print(
            f"[INFO] source entry {source_lf!r} {source_entry.Guid}; target entries "
            f"{entries_before} -> {len(entries_after)}; new target entry {target_entry.Guid}; "
            f"changes {[(c.object_type, c.object_guid) for c in result.changes]}"
        )

        actual = _owned_tree_counts(target_entry)
        print(f"[INFO] source tree {expected}; target tree {actual}")
        # No blank sense, no duplicated lexeme form as an alternate form.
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
