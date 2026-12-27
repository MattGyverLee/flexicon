#
#   test_issue1279_text_tags_live.py
#
#   Live verification for issue #1279 TextOperations text-markup tags.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1279_"


def _first_markup_tag_possibility(project):
    lp = project.project.LangProject
    tag_list = lp.TextMarkupTagsOA
    assert tag_list is not None, "project has no TextMarkupTagsOA list"
    possibilities = list(tag_list.PossibilitiesOS)
    assert possibilities, "text markup tag list has no possibilities"
    return possibilities[0]


class TestIssue1279TextTagsLive:
    """AddTag / GetTags round-trip on IStText.TagsOC."""

    @pytest.mark.live_phase("TextOperations", "modify")
    def test_add_tag_round_trip_via_get_tags_and_descriptor(self, target_sandbox):
        poss = _first_markup_tag_possibility(target_sandbox)
        note = f"{TEST_PREFIX}tagged"
        text = target_sandbox.Texts.Create(f"{TEST_PREFIX}text")
        para = target_sandbox.Paragraphs.Create(text, note)
        segments = list(target_sandbox.Segments.GetAll(para))
        assert segments, "expected at least one segment"
        segment = segments[0]
        beg_idx = 0
        end_idx = 0

        before = len(target_sandbox.Texts.GetTags(text))
        created = target_sandbox.Texts.AddTag(
            text, poss, segment, beg_idx, segment, end_idx
        )
        after_tags = target_sandbox.Texts.GetTags(text)
        assert len(after_tags) == before + 1
        assert created in after_tags

        descriptor = target_sandbox.Texts.GetTagDescriptor(created)
        assert descriptor["begin_analysis_index"] == beg_idx
        assert descriptor["end_analysis_index"] == end_idx
        assert descriptor.get("tag_guid") == str(poss.Guid)

        reread = target_sandbox.Texts.GetTagDescriptors(text)
        assert any(d["guid"] == descriptor["guid"] for d in reread)