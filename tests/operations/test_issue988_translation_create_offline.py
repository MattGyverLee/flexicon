#
#   test_issue988_translation_create_offline.py
#
#   SetTranslation and _CreateTranslationOnExample use
#   ICmTranslationFactory.Create(owner, type) -- the no-arg Create() overload
#   does not exist (#988). Fake LCM objects only.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import contextlib
import sys
from types import SimpleNamespace as NS

import pytest

TYPE = NS(Guid="11111111-1111-1111-1111-111111111111")
EN = 7


@pytest.fixture(autouse=True)
def _needs_lcm():
    if "SIL.LCModel" not in sys.modules:
        pytest.skip("Requires SIL.LCModel (FieldWorks installed)")


def _tss(text, ws=EN):
    from SIL.LCModel.Core.Text import TsStringUtils

    return TsStringUtils.MakeString(text, ws)


class _Multi(dict):
    def get_String(self, ws):
        return self.get(ws) or _tss("", ws)

    def set_String(self, ws, tss):
        if tss is None:
            self.pop(ws, None)
        else:
            self[ws] = tss


class _Owning(list):
    def Add(self, obj):
        if obj not in self:
            self.append(obj)


_hvo = iter(range(2000, 100000))


class _Factory:
    """Raises if Create() is invoked without owner and type (#988)."""

    def __init__(self):
        self.calls = []

    def Create(self, owner, type_obj, *guid):
        self.calls.append((owner, type_obj, guid))
        assert type_obj is not None
        trans = NS(
            Hvo=next(_hvo),
            Guid=f"new-{len(self.calls)}",
            TypeRA=type_obj,
            Translation=_Multi(),
        )
        owner.TranslationsOC.Add(trans)
        return trans


def _ops(types=(TYPE,)):
    from flexicon.code.Lexicon.ExampleOperations import ExampleOperations

    factory = _Factory()
    project = NS(
        writeEnabled=True,
        WritingSystems=NS(GetAll=lambda: [NS(Id="en", Handle=EN)]),
        lp=NS(TranslationTagsOA=NS(PossibilitiesOS=list(types))),
        project=NS(ServiceLocator=NS(GetService=lambda _t: factory), DefaultAnalWs=EN),
        GetDefaultAnalysisWSHandle=lambda: EN,
    )
    ops = ExampleOperations(project)
    ops._TransactionCM = lambda label: contextlib.nullcontext()
    ops._EnsureWriteEnabled = lambda: None
    ops._Resolve = lambda hvo, _cn: hvo
    ops._ValidateParam = lambda *a, **k: None
    ops._factory = factory
    return ops


def _example():
    return NS(Hvo=next(_hvo), ClassName="LexExampleSentence", TranslationsOC=_Owning())


class TestSetTranslationFactoryContract:
    """#988"""

    def test_set_translation_uses_create_owner_type(self):
        ops = _ops()
        example = _example()
        ops.SetTranslation(example, "hello")
        assert len(ops._factory.calls) == 1
        owner, type_obj, guid = ops._factory.calls[0]
        assert owner is example
        assert type_obj is TYPE
        assert guid == ()
        assert example.TranslationsOC[0].TypeRA is None
        assert example.TranslationsOC[0].Translation.get_String(EN).Text == "hello"

    def test_add_translation_is_the_same_path(self):
        ops = _ops()
        example = _example()
        ops.AddTranslation(example, "hola")
        assert len(ops._factory.calls) == 1
        assert ops._factory.calls[0][0] is example

    def test_reuses_existing_translation_row_for_writing_system(self):
        ops = _ops()
        existing = NS(
            Hvo=next(_hvo),
            Translation=_Multi({EN: _tss("old", EN)}),
        )
        example = NS(
            Hvo=next(_hvo),
            ClassName="LexExampleSentence",
            TranslationsOC=_Owning([existing]),
        )
        ops.SetTranslation(example, "new")
        assert ops._factory.calls == []
        assert existing.Translation.get_String(EN).Text == "new"