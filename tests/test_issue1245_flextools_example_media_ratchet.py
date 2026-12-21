#
#   test_issue1245_flextools_example_media_ratchet.py
#
#   Pins issue #1245: FLEXTOOLSMCP_WRITE_CONTRACT must not teach the pre-#831
#   ExampleOperations.AddMediaFile -> Media.CopyToProject nesting path.
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_CONTRACT = _REPO_ROOT / "docs" / "FLEXTOOLSMCP_WRITE_CONTRACT.md"

_REQUIRED_FRAGMENTS = (
    ("two wrapper pairs heading", "two real, decorated"),
    ("#831 withdrawal note", "issue **#831** withdrew"),
    ("raises before nested call", "before any nested wrapper call"),
)


def test_flextools_mcp_contract_no_example_add_media_nesting_pair():
    text = _CONTRACT.read_text(encoding="utf-8")
    if "Lexicon/ExampleOperations.py:" in text and "AddMediaFile" in text:
        assert False, (
            "docs/FLEXTOOLSMCP_WRITE_CONTRACT.md still lists an active "
            "ExampleOperations.AddMediaFile wrapper-calls-wrapper path "
            "(withdrawn in #831)"
        )

    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in text]
    assert not missing, (
        "docs/FLEXTOOLSMCP_WRITE_CONTRACT.md is missing required #1245 "
        f"fragments: {missing}"
    )