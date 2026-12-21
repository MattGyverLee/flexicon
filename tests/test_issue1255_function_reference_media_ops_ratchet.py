#
#   test_issue1255_function_reference_media_ops_ratchet.py
#
#   Pins LinkedFiles ICmFile typing for MediaOperations helpers in
#   docs/FUNCTION_REFERENCE.md (issue #1255).
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "### MediaOperations"
_SECTION_END = "### PersonOperations"

_REQUIRED_FRAGMENTS = (
    ("GetAll ICmFileRepository", "ICmFileRepository"),
    ("Create ICmFileFactory", "ICmFileFactory.Create()"),
    ("Create ICmFile path", "ICmFile.InternalPath"),
    ("GetInternalPath ICmFile", "`ICmFile.InternalPath`"),
    ("GetLabel Description", "ICmFile.Description.get_String()"),
    ("SetLabel Description", "ICmFile.Description.set_String()"),
)

_BANNED_IN_SECTION = (
    "ICmMediaFactory",
    "ICmMedia.Label",
    "ICmMedia.InternalPath",
    "ICmMediaRepository",
)


def _media_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    return text[start:end]


def test_function_reference_media_operations_icmfile_contract():
    text = _REFERENCE.read_text(encoding="utf-8")
    section = _media_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md MediaOperations section is missing "
        f"required ICmFile catalog fragments: {missing}"
    )
    for banned in _BANNED_IN_SECTION:
        assert banned not in section, (
            "docs/FUNCTION_REFERENCE.md MediaOperations section restored "
            f"pronunciation ICmMedia typing on project.Media.* rows: {banned!r}"
        )