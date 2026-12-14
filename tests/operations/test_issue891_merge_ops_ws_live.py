#
#   test_issue891_merge_ops_ws_live.py
#
#   Class: TestMergeOpsWritingSystemsLive
#          Live verification for issue #891: MergeOperations.copy_properties
#          must write each writing-system alternative of a multistring to its
#          own writing system in the target, never to the target's default.
#
#   Projects: sena3_sandbox and target_sandbox ONLY (fresh tempdir copies of
#   the .fwbackup fixtures) -- never the in-place Sena 3 or Target. Nothing
#   written here can reach a real project, and nothing is shared with other
#   sessions writing to those projects.
#
#   Live inventory (read-only check, 2026-12-10):
#     Sena 3: en, pt, seh, seh-fonipa-x-etic; default analysis WS 'pt'.
#     Target: en, etu;                         default analysis WS 'en'.
#   The only writing system the two share is 'en'. Two resolvable
#   alternatives are therefore proved within Sena 3 (test 1), and the
#   cross-project handle mapping plus the missing-WS drop are proved
#   Sena 3 -> Target (test 2). No writing system is activated or created:
#   WritingSystems.Ensure() can touch the machine-wide WS store, which is
#   outside the sandboxes.
#
#   Invocation (never bare `pytest` -- see tests/LIVE_TESTING.md):
#     $env:FLEXLIBS_REQUIRE_LIVE = "1"
#     python -m pytest tests/operations/test_issue891_merge_ops_ws_live.py \
#         -m requires_live_project -q -s
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import logging

import pytest

from flexicon.sync.merge_ops import MergeOperations

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_891_"


def _ws_handles(project):
    """{ws_id: handle} for the project's active writing systems."""
    return {ws.Id: ws.Handle for ws in project.WritingSystems.GetAll()}


def _gloss_by_ws(project, sense):
    """Read every active-WS alternative of sense.Gloss back from the LCM."""
    return {ws_id: project.Senses.GetGloss(sense, h) for ws_id, h in _ws_handles(project).items()}


def _source_sense(project):
    """First sense in the project, as the sync source."""
    for entry in project.LexiconAllEntries():
        for sense in entry.SensesOS:
            return sense
    pytest.fail("Source project has no senses")


def _new_target_sense(project, label):
    """Create a TEST_ entry with one blank sense; return (entry, sense)."""
    entry = project.LexEntry.Create(lexeme_form=f"{TEST_PREFIX}{label}")
    for sense in entry.SensesOS:
        return entry, sense
    pytest.fail("LexEntry.Create(create_blank_sense=True) made no sense")


class TestMergeOpsWritingSystemsLive:
    @pytest.mark.live_phase("MergeOperations", "modify")
    def test_two_alternatives_land_in_their_own_writing_systems(self, sena3_sandbox):
        """Within Sena 3 (default analysis 'pt'): en and pt alternatives are
        each written to their own WS; pt is not overwritten by en."""
        project = sena3_sandbox
        handles = _ws_handles(project)
        src = _source_sense(project)
        project.Senses.SetGloss(src, f"{TEST_PREFIX}house", handles["en"])
        project.Senses.SetGloss(src, f"{TEST_PREFIX}casa", handles["pt"])

        entry, tgt = _new_target_sense(project, "two_alts")
        try:
            pre = _gloss_by_ws(project, tgt)
            print(f"\n[INFO] test1 source Gloss: {project.Senses.GetSyncableProperties(src)['Gloss']}")
            print(f"[INFO] test1 target pre-state: {pre}")

            changed = MergeOperations(project).update_object(tgt, src, project.Senses, project.Senses)

            post = _gloss_by_ws(project, tgt)
            print(f"[INFO] test1 target post-state: {post}")
            assert changed is True
            assert post["en"] == f"{TEST_PREFIX}house"
            assert post["pt"] == f"{TEST_PREFIX}casa"
        finally:
            project.LexEntry.Delete(entry)

    @pytest.mark.live_phase("MergeOperations", "modify")
    def test_cross_project_maps_handles_and_drops_missing_ws(self, sena3_sandbox, target_sandbox, caplog):
        """Sena 3 -> Target: 'en' lands in Target's own 'en' handle; 'pt'
        and 'seh' (absent in Target) are dropped with a WARNING and never
        written into Target's default analysis WS ('en')."""
        src_project, tgt_project = sena3_sandbox, target_sandbox
        src_handles = _ws_handles(src_project)
        assert "pt" not in _ws_handles(tgt_project) and "seh" not in _ws_handles(tgt_project)

        src = _source_sense(src_project)
        src_project.Senses.SetGloss(src, f"{TEST_PREFIX}house", src_handles["en"])
        src_project.Senses.SetGloss(src, f"{TEST_PREFIX}casa", src_handles["pt"])
        src_project.Senses.SetGloss(src, f"{TEST_PREFIX}nyumba", src_handles["seh"])
        src_texts = {f"{TEST_PREFIX}house", f"{TEST_PREFIX}casa", f"{TEST_PREFIX}nyumba"}

        entry, tgt = _new_target_sense(tgt_project, "cross_project")
        try:
            pre = _gloss_by_ws(tgt_project, tgt)
            print(f"\n[INFO] test2 source Gloss: {src_project.Senses.GetSyncableProperties(src)['Gloss']}")
            print(f"[INFO] test2 source handles: {src_handles}; target handles: {_ws_handles(tgt_project)}")
            print(f"[INFO] test2 target pre-state: {pre}")
            assert not (set(pre.values()) & src_texts)

            with caplog.at_level(logging.WARNING, logger="flexicon.sync.merge_ops"):
                changed = MergeOperations(tgt_project).update_object(
                    tgt, src, src_project.Senses, tgt_project.Senses
                )

            post = _gloss_by_ws(tgt_project, tgt)
            print(f"[INFO] test2 target post-state: {post}")
            dropped = [r.getMessage() for r in caplog.records if "dropping Gloss alt" in r.getMessage()]
            print(f"[INFO] test2 drop warnings: {dropped}")

            assert changed is True
            # Default analysis WS keeps the en text -- not casa/nyumba.
            assert post["en"] == f"{TEST_PREFIX}house"
            # No other alternative received any source text.
            assert all(v not in src_texts for ws_id, v in post.items() if ws_id != "en")
            assert any("'pt'" in m for m in dropped), dropped
            assert any("'seh'" in m for m in dropped), dropped
        finally:
            tgt_project.LexEntry.Delete(entry)
