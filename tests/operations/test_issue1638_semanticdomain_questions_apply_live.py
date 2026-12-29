#
#   test_issue1638_semanticdomain_questions_apply_live.py
#
#   Live gate for issue #1638: Questions sync props round-trip via
#   ApplySyncableProperties.
#
#   Copyright 2026
#

import pytest

from flexicon import cast_to_concrete

TEST_PREFIX = "TEST_1638_"


@pytest.mark.requires_live_project
class TestIssue1638SemanticDomainQuestionsApplyLive:
    def test_questions_sync_props_round_trip(self, target_sandbox):
        project = target_sandbox
        sd = project.SemanticDomains
        en = project.WritingSystems.Get("en")
        if en is None:
            pytest.skip("Target project has no 'en' writing system")

        number = f"900.{TEST_PREFIX}1"
        domain = sd.Create(f"{TEST_PREFIX}Domain", number, wsHandle=en.Handle)

        try:
            props = sd.GetSyncableProperties(domain)
            q_key = "Questions"
            assert q_key in props

            props[q_key] = {en.Id: "Line one\nLine two"}
            while domain.QuestionsOS.Count > 0:
                domain.QuestionsOS.RemoveAt(0)
            assert sd.GetQuestions(domain) == ""

            sd.ApplySyncableProperties(domain, props)

            reread = cast_to_concrete(
                project.project.ServiceLocator.GetObject(domain.Hvo)
            )
            got = sd.GetQuestions(reread)
            assert got == "Line one\nLine two"
        finally:
            sd.Delete(domain)