#
#   test_issue1277_reversal_create_subentry_live.py
#
#   Live verification for issue #1277 CreateSubentry.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1277_"


def _find_free_analysis_ws_handles(project, count=1):
    rev = project.ReversalIndexes
    taken = {str(i.WritingSystem) for i in rev.GetAll()}
    handles = []
    for ws in project.WritingSystems.GetAnalysis():
        tag = project.WritingSystems.GetLanguageTag(ws)
        if tag not in taken:
            handles.append(int(ws.Handle))
            if len(handles) >= count:
                break
    return handles


def _scratch_index(project):
    free = _find_free_analysis_ws_handles(project, count=1)
    if not free:
        pytest.skip(
            "No analysis WS free of a reversal index in the Target sandbox."
        )
    ws_handle = free[0]
    return project.ReversalIndexes.Create(f"{TEST_PREFIX}idx", ws_handle), ws_handle


@pytest.mark.live_phase("ReversalIndexEntryOperations", "add")
def test_create_subentry_parented_under_subentries_os(target_sandbox):
    """Subentry lands in parent.SubentriesOS and not index.EntriesOC."""
    project = target_sandbox
    index, ws_handle = _scratch_index(project)
    entries = project.ReversalEntries
    parent = entries.Create(index, f"{TEST_PREFIX}parent", wsHandle=ws_handle)
    sub = entries.CreateSubentry(parent, f"{TEST_PREFIX}child", wsHandle=ws_handle)
    try:
        subs = list(parent.SubentriesOS)
        assert any(e.Hvo == sub.Hvo for e in subs)
        top_hvos = {e.Hvo for e in index.EntriesOC}
        assert sub.Hvo not in top_hvos
        assert parent.Hvo in top_hvos
        assert entries.GetForm(sub) == f"{TEST_PREFIX}child"
    finally:
        entries.Delete(sub)
        entries.Delete(parent)
        project.ReversalIndexes.Delete(index)