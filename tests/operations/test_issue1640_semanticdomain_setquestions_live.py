#
#   test_issue1640_semanticdomain_setquestions_live.py
#
#   Live gate for issue #1640: SetQuestions round-trip via GetQuestions.
#
#   Copyright 2026
#

import pytest

from flexicon import cast_to_concrete

TEST_PREFIX = "TEST_1640_"


@pytest.mark.requires_live_project
class TestIssue1640SemanticDomainSetQuestionsLive:
    def test_setquestions_round_trip(self, target_sandbox):
        project = target_sandbox
        sd = project.SemanticDomains
        en = project.WritingSystems.Get("en")
        if en is None:
            pytest.skip("Target project has no 'en' writing system")

        number = f"900.{TEST_PREFIX}1"
        domain = sd.Create(f"{TEST_PREFIX}Domain", number, wsHandle=en.Handle)

        try:
            payload = "Line one\nLine two"
            sd.SetQuestions(domain, payload, wsHandle=en.Handle)

            reread = cast_to_concrete(
                project.project.ServiceLocator.GetObject(domain.Hvo)
            )
            got = sd.GetQuestions(reread, wsHandle=en.Handle)
            assert got == payload
        finally:
            sd.Delete(domain)