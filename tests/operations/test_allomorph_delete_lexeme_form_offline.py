#
#   test_allomorph_delete_lexeme_form_offline.py
#
#   Offline (mocked) coverage for AllomorphOperations.Delete on a lexeme form
#   that has alternates. The fake entry mimics the LCM rule that removing an
#   object from an owning sequence deletes it, and that assigning a deleted
#   object to LexemeFormOA raises. Live proof:
#   test_allomorph_delete_lexeme_form_live.py.
#
#   Platform: Python.NET, FieldWorks 9+
#   Copyright 2026
#

import contextlib
from types import SimpleNamespace

import pytest

from flexicon.code.Lexicon.AllomorphOperations import AllomorphOperations


class _Deleted(Exception):
    pass


def _form(name, hvo):
    return SimpleNamespace(ClassName="MoStemAllomorph", Hvo=hvo, name=name,
                           deleted=False)


class _OwningSeq:
    def __init__(self, items):
        self.items = list(items)

    @property
    def Count(self):
        return len(self.items)

    def __getitem__(self, i):
        return self.items[i]

    def __iter__(self):
        return iter(list(self.items))

    def RemoveAt(self, i):
        self.items.pop(i).deleted = True     # LCM deletes an unowned object


class _Entry:
    def __init__(self, lexeme, alternates):
        self._lexeme = lexeme
        self.AlternateFormsOS = _OwningSeq(alternates)

    @property
    def LexemeFormOA(self):
        return self._lexeme

    @LexemeFormOA.setter
    def LexemeFormOA(self, value):
        if value is not None and value.deleted:
            raise _Deleted("Using deleted object")
        if self._lexeme is not None:
            self._lexeme.deleted = True
        if value is not None and value in self.AlternateFormsOS.items:
            self.AlternateFormsOS.items.remove(value)     # LCM moves it
        self._lexeme = value


@pytest.fixture
def ops_and_entry(monkeypatch):
    lexeme, alt1, alt2 = _form("walk", 1), _form("walked", 2), _form("walking", 3)
    entry = _Entry(lexeme, [alt1, alt2])
    ops = AllomorphOperations(SimpleNamespace(writeEnabled=True))
    monkeypatch.setattr(ops, "_Resolve", lambda o, cls, allow_none=False: o)
    monkeypatch.setattr(ops, "_TransactionCM", lambda label: contextlib.nullcontext())
    monkeypatch.setattr(ops, "_GetTypedOwner", lambda a: entry)
    return ops, entry, lexeme, alt1, alt2


def test_delete_lexeme_form_promotes_first_alternate(ops_and_entry):
    ops, entry, lexeme, alt1, alt2 = ops_and_entry
    ops.Delete(lexeme)
    assert entry.LexemeFormOA is alt1 and not alt1.deleted
    assert entry.AlternateFormsOS.items == [alt2]
    assert lexeme.deleted


def test_delete_lexeme_form_without_alternates_clears_it(ops_and_entry):
    ops, entry, lexeme, alt1, alt2 = ops_and_entry
    entry.AlternateFormsOS.items.clear()
    ops.Delete(lexeme)
    assert entry.LexemeFormOA is None and lexeme.deleted
