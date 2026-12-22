#
#   test_issue1305_function_reference_allomorph_stemname_offline.py
#
#   Offline ratchet for #1305: FUNCTION_REFERENCE documents
#   AllomorphOperations GetStemName / SetStemName (#580 contract).
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_FUNCTION_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "## Phase 11: Allomorphs, Media, Persons & Agents"
_SECTION_END = "### MediaOperations"

_REQUIRED = (
    "Stem names (issue #580)",
    "IMoStemAllomorph",
    "IMoStemName",
    "project.POS.GetStemNameText",
    "GetStemName",
    "SetStemName",
    "FP_ParameterError",
)


def _allomorph_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    block = text[start:end]
    allo_start = block.index("### AllomorphOperations")
    return block[allo_start:]


def test_function_reference_allomorph_stem_name_580_contract():
    text = _FUNCTION_REFERENCE.read_text(encoding="utf-8")
    section = _allomorph_section(text)
    missing = [frag for frag in _REQUIRED if frag not in section]
    assert not missing, (
        "FUNCTION_REFERENCE AllomorphOperations section missing "
        f"#1305 fragments: {missing}"
    )