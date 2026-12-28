#
#   test_issue1561_wfi_remove_human_eval_pyi_ratchet.py
#
#   Source ratchet for WfiAnalysisOperations.RemoveAllHumanEvaluations return
#   type (#1561).
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PYI = REPO / "flexicon" / "code" / "TextsWords" / "WfiAnalysisOperations.pyi"
PY = REPO / "flexicon" / "code" / "TextsWords" / "WfiAnalysisOperations.py"


def test_remove_all_human_evaluations_pyi_returns_int():
    pyi = PYI.read_text(encoding="utf-8")
    assert (
        "def RemoveAllHumanEvaluations(self, analysis_or_hvo: Any) -> int: ..."
        in pyi
    ), "RemoveAllHumanEvaluations stub must annotate int return (#1561)"
    tail = pyi.split("RemoveAllHumanEvaluations", 1)[1].split("...", 1)[0]
    assert "-> None" not in tail, "RemoveAllHumanEvaluations must not be annotated -> None"


def test_remove_all_human_evaluations_runtime_documents_int_return():
    py = PY.read_text(encoding="utf-8")
    assert "return before - _human_evaluation_count()" in py
    assert "int: The number of human evaluations actually removed" in py