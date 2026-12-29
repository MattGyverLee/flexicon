#
#   test_issue1634_semanticdomain_scalar_setters_offline.py
#
#   Offline ratchet for issue #1634: SetOcmCodes / SetLouwNidaCodes.
#
#   Copyright 2026
#

from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
PY = REPO / "flexicon" / "code" / "Lexicon" / "SemanticDomainOperations.py"
PYI = REPO / "flexicon" / "code" / "Lexicon" / "SemanticDomainOperations.pyi"


@pytest.fixture(autouse=True)
def _require_source():
    if not PY.is_file():
        pytest.skip(f"Missing {PY}")


def test_scalar_setters_present_and_assign_lcm_fields():
    text = PY.read_text(encoding="utf-8")
    for name, field in (
        ("SetOcmCodes", "OcmCodes"),
        ("SetLouwNidaCodes", "LouwNidaCodes"),
    ):
        assert f"def {name}(self, domain_or_hvo, codes):" in text
        start = text.index(f"def {name}(")
        end = text.index("\n    @OperationsMethod\n    def ", start + 1)
        block = text[start:end]
        assert "_EnsureWriteEnabled()" in block
        assert f"domain.{field} = codes or \"\"" in block
        assert "_TransactionCM" in block


def test_pyi_declares_scalar_setters():
    pyi = PYI.read_text(encoding="utf-8")
    assert "def SetOcmCodes(self, domain_or_hvo: Any, codes: str) -> None: ..." in pyi
    assert (
        "def SetLouwNidaCodes(self, domain_or_hvo: Any, codes: str) -> None: ..."
        in pyi
    )