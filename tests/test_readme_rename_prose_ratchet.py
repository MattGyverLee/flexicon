#
#   test_readme_rename_prose_ratchet.py
#
#   Class: TestReadmeRenameProse
#          Ratchet guard for issue #1243: the README rename note must not
#          claim flexicon was "previously named flexicon".
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

"""Ratchet: README.rst rename note stays accurate (issue #1243)."""

import pathlib

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
README = REPO_ROOT / "README.rst"

# Concatenated so this file's source never contains the forbidden substring.
_BAD = "previously named " + "flexicon"


class TestReadmeRenameProse:
    def test_readme_does_not_claim_prior_name_was_flexicon(self):
        text = README.read_text(encoding="utf-8")
        assert _BAD not in text, (
            f"README.rst still contains the erroneous phrase; "
            f"flexicon was previously flexlibs2 (#1243)."
        )

    def test_readme_names_flexlibs2_as_prior_publication(self):
        text = README.read_text(encoding="utf-8")
        assert "flexlibs2" in text
        assert "previously" in text.lower()