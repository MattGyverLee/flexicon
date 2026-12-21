#
#   test_issue1259_datanotebook_media_828_live.py
#
#   Live verification for issue #1259: DataNotebook media linking uses ICmMedia on
#   MediaFilesOS when attaching a catalog ICmFile (issue #828).
#
#   Copyright 2026
#

import pytest

from flexicon import cast_to_concrete

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1259_"


def _notebook_media(project, record_hvo):
    return list(cast_to_concrete(project.Object(record_hvo)).MediaFilesOS)


class TestIssue1259DataNotebookMedia828Live:
    def test_add_catalog_icmfile_stores_icmmedia(self, target_sandbox):
        project = target_sandbox
        op = project.DataNotebook
        title = f"{TEST_PREFIX}wrap"
        record = op.Create(title)
        record_hvo = record.Hvo
        try:
            catalog_file = project.Media.Create("dummy_1259.wav")
            op.AddMediaFile(record, catalog_file)
            items = _notebook_media(project, record_hvo)
            assert len(items) == 1
            media = items[0]
            assert media.ClassName == "CmMedia"
            assert media.MediaFileRA is not None
            assert media.MediaFileRA.Hvo == catalog_file.Hvo
            print(
                f"[EVIDENCE-1259] notebook media_hvo={media.Hvo} "
                f"MediaFileRA.Hvo={media.MediaFileRA.Hvo}"
            )
        finally:
            found = op.Find(title)
            if found is not None:
                op.Delete(found)

    def test_remove_by_catalog_icmfile_hvo(self, target_sandbox):
        project = target_sandbox
        op = project.DataNotebook
        title = f"{TEST_PREFIX}rm"
        record = op.Create(title)
        try:
            catalog_file = project.Media.Create("dummy_1259b.wav")
            op.AddMediaFile(record, catalog_file)
            bare_file = project.Object(catalog_file.Hvo)
            op.RemoveMediaFile(record, bare_file)
            assert len(op.GetMediaFiles(record)) == 0
        finally:
            found = op.Find(title)
            if found is not None:
                op.Delete(found)