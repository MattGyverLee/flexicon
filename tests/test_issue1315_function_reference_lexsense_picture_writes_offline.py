#
#   test_issue1315_function_reference_lexsense_picture_writes_offline.py
#
#   Offline ratchet for #1315: FUNCTION_REFERENCE documents
#   LexSenseOperations picture write/move/caption APIs.
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_FUNCTION_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "## Phase 7: Lexical Sense Operations"
_SECTION_END = "## Phase 8: Pronunciations, Variants & Allomorphs"

_REQUIRED_LEXSENSE = (
    "PicturesOS",
    "#688",
    "#690",
    "AddPicture",
    "RemovePicture",
    "MovePicture",
    "GetCaption",
    "SetCaption",
    "RenamePicture",
    "CopyToProject",
    "internal_subdir=\"Pictures\"",
    "ICmPictureFactory",
    "PictureFileRA",
)

_REQUIRED_PHASE6 = (
    "LexSenseOperations",
    "separate `PictureOperations` class",
    "GetPictures` through `RenamePicture",
)


def _lexsense_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    block = text[start:end]
    sense_start = block.index("### LexSenseOperations")
    return block[sense_start:]


def test_function_reference_lexsense_picture_writes_1315_contract():
    text = _FUNCTION_REFERENCE.read_text(encoding="utf-8")
    section = _lexsense_section(text)
    missing = [frag for frag in _REQUIRED_LEXSENSE if frag not in section]
    assert not missing, (
        "FUNCTION_REFERENCE LexSenseOperations section missing "
        f"#1315 fragments: {missing}"
    )
    phase6_start = text.index("### Picture operations (on `LexSenseOperations`)")
    phase6_end = text.index("## Phase 7: Lexical Sense Operations", phase6_start)
    phase6 = text[phase6_start:phase6_end]
    missing_phase6 = [frag for frag in _REQUIRED_PHASE6 if frag not in phase6]
    assert not missing_phase6, (
        "FUNCTION_REFERENCE Phase 6 picture pointer missing "
        f"#1315 fragments: {missing_phase6}"
    )