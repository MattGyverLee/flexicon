#
#   test_complex_form_sense_component_offline.py
#
#   A complex form's component may be a sense as well as an entry
#   (ComponentLexemesRS holds both; GetComplexFormComponents returns both,
#   issue #270). Typed object resolution must accept a LexSense where these
#   methods take a component. Uses fake interfaces that respect the class
#   hierarchy, so a LexSense really is not a LexEntry here.
#
#   Copyright 2026
#

import contextlib
from unittest.mock import MagicMock

import pytest

from flexicon.code.exceptions import FP_ParameterError
from flexicon.code.Shared import object_resolution
from tests.operations.test_object_resolution import ENTRY, INTERFACES, POS, SENSE


@pytest.fixture
def lex_ops(monkeypatch):
    from flexicon.code.Lexicon.LexEntryOperations import LexEntryOperations

    monkeypatch.setattr(object_resolution, "INTERFACES", INTERFACES)
    project = MagicMock()
    project.writeEnabled = True
    ops = LexEntryOperations(project)
    monkeypatch.setattr(ops, "_TransactionCM",
                        lambda _label: contextlib.nullcontext())
    return ops


def test_remove_complex_form_component_accepts_a_sense(lex_ops):
    complex_entry = MagicMock(ClassName="LexEntry", Hvo=201, IsValidObject=True)
    complex_entry.EntryRefsOS = []
    lex_ops.RemoveComplexFormComponent(complex_entry, SENSE)


def test_remove_complex_form_component_accepts_an_entry(lex_ops):
    complex_entry = MagicMock(ClassName="LexEntry", Hvo=202, IsValidObject=True)
    complex_entry.EntryRefsOS = []
    lex_ops.RemoveComplexFormComponent(complex_entry, ENTRY)


def test_remove_complex_form_component_rejects_another_class(lex_ops):
    complex_entry = MagicMock(ClassName="LexEntry", Hvo=203, IsValidObject=True)
    complex_entry.EntryRefsOS = []
    with pytest.raises(FP_ParameterError, match="LexSense"):
        lex_ops.RemoveComplexFormComponent(complex_entry, POS)
