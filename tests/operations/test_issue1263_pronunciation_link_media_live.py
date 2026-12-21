#
#   test_issue1263_pronunciation_link_media_live.py
#
#   Live verification for issue #1263: LinkMediaFile attaches catalog ICmFile
#   without a second CopyToProject (issue #828).
#
#   Copyright 2026
#

import pytest

from flexicon import cast_to_concrete

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1263_"


def _media(project, pron_hvo):
    return list(cast_to_concrete(project.Object(pron_hvo)).MediaFilesOS)


class TestIssue1263PronunciationLinkMediaLive:
    def test_link_catalog_icmfile_twice_shares_file(self, target_sandbox):
        entry = target_sandbox.LexEntry.Create(f"{TEST_PREFIX}link")
        try:
            pron1 = target_sandbox.Pronunciations.Create(entry, f"{TEST_PREFIX}p1")
            pron2 = target_sandbox.Pronunciations.Create(entry, f"{TEST_PREFIX}p2")
            catalog_file = target_sandbox.Media.Create("dummy_1263.wav")
            catalog_hvo = catalog_file.Hvo
            m1 = target_sandbox.Pronunciations.LinkMediaFile(pron1, catalog_file)
            m2 = target_sandbox.Pronunciations.LinkMediaFile(pron2, catalog_file)
            assert m1.Hvo != m2.Hvo
            assert m1.MediaFileRA.Hvo == catalog_hvo == m2.MediaFileRA.Hvo
            assert len(_media(target_sandbox, pron1.Hvo)) == 1
            assert len(_media(target_sandbox, pron2.Hvo)) == 1
            # Idempotent re-link returns same ICmMedia
            again = target_sandbox.Pronunciations.LinkMediaFile(pron1, catalog_file)
            assert again.Hvo == m1.Hvo
            print(
                f"[EVIDENCE-1263] catalog_hvo={catalog_hvo} "
                f"m1={m1.Hvo} m2={m2.Hvo}"
            )
        finally:
            target_sandbox.LexEntry.Delete(entry)