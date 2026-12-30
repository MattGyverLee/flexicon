#
#   test_issue1652_semanticdomain_setquestions_clear_live.py
#
#   Live gate for issue #1652: SetQuestions shortens list via cleared slots.
#
#   Copyright 2026
#

import pytest

from flexicon import cast_to_concrete

TEST_PREFIX = "TEST_1652_"


@pytest.mark.requires_live_project
class TestIssue1652SemanticDomainSetQuestionsClearLive:
    def test_shorten_questions_read_back(self, target_sandbox):
        project = target_sandbox
        sd = project.SemanticDomains
        en = project.WritingSystems.Get("en")
        if en is None:
            pytest.skip("Target project has no 'en' writing system")

        number = f"900.{TEST_PREFIX}1"
        domain = sd.Create(f"{TEST_PREFIX}Domain", number, wsHandle=en.Handle)

        try:
            sd.SetQuestions(domain, "First line\nSecond line", wsHandle=en.Handle)
            sd.SetQuestions(domain, "Only one line", wsHandle=en.Handle)

            reread = cast_to_concrete(
                project.project.ServiceLocator.GetObject(domain.Hvo)
            )
            got = sd.GetQuestions(reread, wsHandle=en.Handle)
            assert got == "Only one line"
        finally:
            sd.Delete(domain)