#
#   test_issue1629_semanticdomain_louwnida_sync_live.py
#
#   Live verification for issue #1629: LouwNidaCodes in GetSyncableProperties
#   and Duplicate read back from the LCM after write.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_"
TEST_LOUW = f"{TEST_PREFIX}LN29"


@pytest.mark.live_phase("SemanticDomainOperations", "modify")
def test_louwnida_codes_sync_and_duplicate_readback(target_sandbox):
    project = target_sandbox
    assert project.writeEnabled is True

    parent = project.SemanticDomains.Find("0") or project.SemanticDomains.Find("1")
    if parent is None:
        domains = list(project.SemanticDomains.GetAll(recursive=False))
        parent = domains[0] if domains else None
    if parent is None:
        pytest.skip("no semantic domain available in Target sandbox to attach under")

    number = f"9.99.{TEST_PREFIX}1629"
    created = None
    duplicate = None
    try:
        created = project.SemanticDomains.Create(
            name=f"{TEST_PREFIX}LouwNida slice",
            number=number,
            parent=parent,
        )
        created.LouwNidaCodes = TEST_LOUW

        props = project.SemanticDomains.GetSyncableProperties(created)
        assert props.get("LouwNidaCodes") == TEST_LOUW

        reread = project.project.Services.GetObject(created.Hvo)
        assert (reread.LouwNidaCodes or "") == TEST_LOUW

        duplicate = project.SemanticDomains.Duplicate(created, insert_after=False)
        dup_props = project.SemanticDomains.GetSyncableProperties(duplicate)
        assert dup_props.get("LouwNidaCodes") == TEST_LOUW

        dup_reread = project.project.Services.GetObject(duplicate.Hvo)
        assert (dup_reread.LouwNidaCodes or "") == TEST_LOUW
    finally:
        if duplicate is not None:
            try:
                project.SemanticDomains.Delete(duplicate)
            except Exception:
                pass
        if created is not None:
            try:
                project.SemanticDomains.Delete(created)
            except Exception:
                pass