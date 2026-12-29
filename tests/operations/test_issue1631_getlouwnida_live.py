#
#   test_issue1631_getlouwnida_live.py
#
#   Live verification for issue #1631: GetLouwNidaCodes reads back from LCM.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_"
TEST_LOUW = f"{TEST_PREFIX}LN31"


@pytest.mark.live_phase("SemanticDomainOperations", "modify")
def test_get_louwnida_codes_readback(target_sandbox):
    project = target_sandbox
    assert project.writeEnabled is True

    parent = project.SemanticDomains.Find("0") or project.SemanticDomains.Find("1")
    if parent is None:
        domains = list(project.SemanticDomains.GetAll(recursive=False))
        parent = domains[0] if domains else None
    if parent is None:
        pytest.skip("no semantic domain available in Target sandbox to attach under")

    number = f"9.99.{TEST_PREFIX}1631"
    created = None
    try:
        created = project.SemanticDomains.Create(
            name=f"{TEST_PREFIX}LouwNida getter",
            number=number,
            parent=parent,
        )
        created.LouwNidaCodes = TEST_LOUW

        assert project.SemanticDomains.GetLouwNidaCodes(created) == TEST_LOUW

        reread = project.project.Services.GetObject(created.Hvo)
        assert (reread.LouwNidaCodes or "") == TEST_LOUW
        assert project.SemanticDomains.GetLouwNidaCodes(reread.Hvo) == TEST_LOUW
    finally:
        if created is not None:
            try:
                project.SemanticDomains.Delete(created)
            except Exception:
                pass