#
#   test_issue1257_datanotebook_icmmedia_ratchet.py
#
#   Pins issue #1257: DataNotebook media docs must describe ICmMedia on
#   MediaFilesOS (#828), not ICmFile-only typing.
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_FUNCTION_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"
_DATANOTEBOOK_OPS = (
    _REPO_ROOT / "flexicon" / "code" / "Notebook" / "DataNotebookOperations.py"
)

_BANNED_FUNCTION_REFERENCE = (
    "GetMediaFiles(record_or_hvo)\n**Replaces:** `IRnGenericRec.MediaFilesOS` list conversion "
    "(returns `ICmFile` objects)"
)

_BANNED_OPS_FRAGMENTS = (
    "List of ICmFile objects",
    "Files are ICmFile references",
    "media file object (ICmFile) to attach",
    "media file object (ICmFile) to remove",
)

_REQUIRED_FUNCTION_REFERENCE = (
    "DataNotebook.GetMediaFiles",
    "**Returns:** list of **`ICmMedia`**",
)

_REQUIRED_OPS_FRAGMENTS = (
    "List of ICmMedia objects",
    "ICmMedia on MediaFilesOS",
)


def _datanotebook_media_section(fn_ref: str) -> str:
    start = fn_ref.find("### DataNotebookOperations")
    assert start != -1, "DataNotebookOperations section missing"
    end = fn_ref.find("### ", start + 5)
    if end == -1:
        return fn_ref[start:]
    return fn_ref[start:end]


def _get_media_docstring_source(text: str) -> str:
    marker = "def GetMediaFiles(self, record_or_hvo):"
    idx = text.find(marker)
    assert idx != -1, "GetMediaFiles not found"
    start = text.find('"""', idx)
    assert start != -1
    end = text.find('"""', start + 3)
    assert end != -1
    return text[start : end + 3]


def test_function_reference_datanotebook_media_icmmedia():
    text = _FUNCTION_REFERENCE.read_text(encoding="utf-8")

    assert _BANNED_FUNCTION_REFERENCE not in text, (
        "FUNCTION_REFERENCE still has pre-#1257 ICmFile-only GetMediaFiles row"
    )

    for frag in _REQUIRED_FUNCTION_REFERENCE:
        assert frag in text, f"FUNCTION_REFERENCE DataNotebook media missing: {frag!r}"


def test_datanotebook_operations_media_docstrings_icmmedia():
    text = _DATANOTEBOOK_OPS.read_text(encoding="utf-8")
    media_doc = _get_media_docstring_source(text)

    for frag in _BANNED_OPS_FRAGMENTS:
        assert frag not in text, (
            f"DataNotebookOperations still contains stale ICmFile-only phrase: {frag!r}"
        )

    for frag in _REQUIRED_OPS_FRAGMENTS:
        assert frag in media_doc, (
            f"GetMediaFiles docstring missing required #1257 fragment: {frag!r}"
        )