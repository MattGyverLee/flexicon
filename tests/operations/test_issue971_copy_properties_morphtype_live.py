#
#   test_issue971_copy_properties_morphtype_live.py
#
#   Live #971: MergeOperations.copy_properties applies MorphTypeRA via
#   ApplySyncableProperties on target_sandbox (single project).
#
#   Copyright 2026
#

import pytest

from flexicon.code.lcm_casting import cast_to_concrete
from flexicon.sync.merge_ops import MergeOperations

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_971_"


def _morph_type(project, tag_name):
    from SIL.LCModel import MoMorphTypeTags

    return cast_to_concrete(project.Object(getattr(MoMorphTypeTags, tag_name)))


def _affix(project, label, tag_name):
    entry = project.LexEntry.Create(lexeme_form=f"{TEST_PREFIX}{label}")
    allo = project.Allomorphs.Create(
        entry, f"{TEST_PREFIX}{label}", _morph_type(project, tag_name)
    )
    return entry, cast_to_concrete(allo)


@pytest.mark.live_phase("MergeOperations", "modify")
def test_copy_properties_sets_morph_type_ra_via_apply_syncable(target_sandbox):
    project = target_sandbox
    suffix_guid = str(_morph_type(project, "kguidMorphSuffix").Guid)

    src_entry, src = _affix(project, "src", "kguidMorphSuffix")
    tgt_entry, tgt = _affix(project, "tgt", "kguidMorphPrefix")
    try:
        project.Allomorphs.SetIsAbstract(src, True)
        pre = (str(tgt.MorphTypeRA.Guid), tgt.IsAbstract)
        assert pre[0] != suffix_guid and pre[1] is False

        changed = MergeOperations(project).copy_properties(
            src, tgt, project.Allomorphs, project.Allomorphs
        )
        tgt = cast_to_concrete(project.Object(str(tgt.Guid)))
        post = (str(tgt.MorphTypeRA.Guid), tgt.IsAbstract)
        print(f"\n#971 copy_properties MorphTypeRA pre={pre} post={post}")
        assert changed is True
        assert post == (suffix_guid, True)
    finally:
        project.LexEntry.Delete(src_entry)
        project.LexEntry.Delete(tgt_entry)