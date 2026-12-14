#
#   test_issue949_diff_field_ws_live.py
#
#   Live verification for issue #949: DiffEngine fallback comparison and
#   FieldMatchStrategy must read multistring fields per writing system, not
#   each project's default analysis/vernacular writing system.
#
#   Projects: sena3_sandbox and target_sandbox ONLY (tempdir copies) -- never
#   the in-place Sena 3 or Target.
#
#   Invocation:
#     $env:FLEXLIBS_REQUIRE_LIVE = "1"
#     python -m pytest tests/operations/test_issue949_diff_field_ws_live.py \
#         -m requires_live_project -q -s
#
#   Platform: Python.NET, FieldWorks 9+
#   Copyright 2026
#

import uuid

import pytest

from flexicon.sync.diff import DiffEngine
from flexicon.sync.match_strategies import FieldMatchStrategy

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_949_"


def _ws_handles(project):
    return {ws.Id: ws.Handle for ws in project.WritingSystems.GetAll()}


def _gloss_by_ws(project, sense):
    handles = _ws_handles(project)
    return {ws_id: project.Senses.GetGloss(sense, h) for ws_id, h in handles.items()}


class _GlossOnlyOps:
    """Ops shim without CompareTo() to exercise DiffEngine's multistring fallback."""

    def __init__(self, project, inner):
        self.project = project
        self._inner = inner

    def GetGloss(self, obj, wsHandle=None):
        if wsHandle is None:
            return self._inner.GetGloss(obj)
        return self._inner.GetGloss(obj, wsHandle)


@pytest.fixture
def mirrored_gloss_pair(sena3_sandbox, target_sandbox):
    """Sense on Sena 3 mirrored on Target with identical gloss per shared WS."""
    src_ws = {ws.Id for ws in sena3_sandbox.WritingSystems.GetAll()}
    tgt_ws = {ws.Id for ws in target_sandbox.WritingSystems.GetAll()}
    shared = src_ws & tgt_ws
    if not shared:
        pytest.fail("sena3_sandbox and target_sandbox share no writing systems")
    pick_ws = "en" if "en" in shared else sorted(shared)[0]
    label = uuid.uuid4().hex[:8]
    gloss_text = f"{TEST_PREFIX}gloss_{label}"

    src_handles = _ws_handles(sena3_sandbox)
    src_entry = sena3_sandbox.LexEntry.Create(lexeme_form=f"{TEST_PREFIX}src_{label}")
    src_sense = src_entry.SensesOS[0]
    sena3_sandbox.Senses.SetGloss(src_sense, gloss_text, src_handles[pick_ws])

    tgt_entry = target_sandbox.LexEntry.Create(lexeme_form=f"{TEST_PREFIX}tgt_{label}")
    tgt_sense = tgt_entry.SensesOS[0]
    tgt_handles = _ws_handles(target_sandbox)
    target_sandbox.Senses.SetGloss(tgt_sense, gloss_text, tgt_handles[pick_ws])

    assert (
        sena3_sandbox.WritingSystems.GetDefaultAnalysis().Id
        != target_sandbox.WritingSystems.GetDefaultAnalysis().Id
    )

    return sena3_sandbox, target_sandbox, src_sense, tgt_sense, pick_ws


class TestIssue949DiffFieldWsLive:
    @pytest.mark.live_phase("DiffEngine", "read")
    def test_diff_fallback_unchanged_when_per_ws_glosses_match(self, mirrored_gloss_pair):
        source, target, src_sense, tgt_sense, _ws_id = mirrored_gloss_pair
        engine = DiffEngine()
        source_ops = _GlossOnlyOps(source, source.Senses)
        target_ops = _GlossOnlyOps(target, target.Senses)

        is_modified, details = engine._compare_objects(
            src_sense,
            tgt_sense,
            source_ops,
            target_ops,
            source,
            target,
        )
        assert not is_modified, details

    @pytest.mark.live_phase("FieldMatchStrategy", "read")
    def test_field_match_finds_target_by_shared_writing_system(self, mirrored_gloss_pair):
        source, target, src_sense, tgt_sense, ws_id = mirrored_gloss_pair
        strategy = FieldMatchStrategy(key_fields=["gloss"], writing_system=ws_id)

        decoy_entry = target.LexEntry.Create(lexeme_form=f"{TEST_PREFIX}decoy")
        decoy = decoy_entry.SensesOS[0]
        handles = _ws_handles(target)
        target.Senses.SetGloss(decoy, f"{TEST_PREFIX}other", handles[ws_id])

        match = strategy.match(src_sense, [decoy, tgt_sense], source, target)

        assert match is not None
        assert str(match.Guid) == str(tgt_sense.Guid)