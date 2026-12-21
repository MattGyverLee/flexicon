#
#   test_issue1247_example_ops_docstrings_ratchet.py
#
#   Pins issue #1247: ExampleOperations module/class docstrings must not teach
#   removed media-collection workflows after #831 withdrawal.
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_MODULE = _REPO_ROOT / "flexicon" / "code" / "Lexicon" / "ExampleOperations.py"

_BANNED_FRAGMENTS = (
    "associated media files",
    "media can also be added separately",
)

_REQUIRED_FRAGMENTS = (
    ("#831 withdrawal in class doc", "#831"),
    ("audio ws route", "audio writing-system alternative"),
    ("SetExample wsHandle", "SetExample"),
)


def _class_docstring_source(text: str) -> str:
    marker = 'class ExampleOperations(BaseOperations):'
    idx = text.find(marker)
    assert idx != -1, "ExampleOperations class not found"
    # Class docstring only (first triple-quoted block after the class line).
    start = text.find('"""', idx)
    assert start != -1
    end = text.find('"""', start + 3)
    assert end != -1
    return text[start : end + 3]


def test_example_operations_docstrings_no_withdrawn_media_collection_api():
    text = _MODULE.read_text(encoding="utf-8")
    class_doc = _class_docstring_source(text)

    for frag in _BANNED_FRAGMENTS:
        assert frag not in class_doc, (
            f"ExampleOperations class docstring still contains stale media API "
            f"phrase: {frag!r} (#1247)"
        )

    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in class_doc]
    assert not missing, (
        "ExampleOperations class docstring is missing required #1247 "
        f"fragments: {missing}"
    )