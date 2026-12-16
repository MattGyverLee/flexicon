#
#   test_issue989_duplicate_untyped_translation_offline.py
#
#   ExampleOperations.Duplicate(deep=True) must copy translations with no
#   TypeRA (#989). Fake LCM objects.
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

    def CopyAlternatives(self, other):
        self.update(other)


class _Owning(list):
    def Add(self, obj):
        if obj not in self:
            self.append(obj)

    def insert_after(self, _src, obj):
        self.append(obj)


_hvo = iter(range(3000, 100000))


def _ops():
    from flexicon.code.Lexicon.ExampleOperations import ExampleOperations

    parent = NS(Hvo=next(_hvo), ExamplesOS=_Owning())
    created = []

    class _ExFactory:
        def Create(self):
            ex = NS(
                Hvo=next(_hvo),
                Example=_Multi(),
                TranslationsOC=_Owning(),
            )
            created.append(ex)
            return ex

    ex_factory = _ExFactory()

    class _TransFactory:
        def Create(self, owner, type_obj, *guid):
            trans = NS(
                Hvo=next(_hvo),
                TypeRA=type_obj,
                Translation=_Multi(),
            )
            owner.TranslationsOC.Add(trans)
            return trans

    trans_factory = _TransFactory()

    def _service(typ):
        name = getattr(typ, "__name__", "")
        if "Example" in name:
            return ex_factory
        if "Translation" in name:
            return trans_factory
        return None

    project = NS(
        writeEnabled=True,
        lp=NS(TranslationTagsOA=NS(PossibilitiesOS=[TYPE])),
        project=NS(ServiceLocator=NS(GetService=_service)),
    )
    ops = ExampleOperations(project)
    ops._TransactionCM = lambda label: contextlib.nullcontext()
    ops._Resolve = lambda hvo, _cn: hvo
    ops._GetTypedOwner = lambda ex: parent
    ops._Members = lambda owner, name: NS(insert_after=owner.ExamplesOS.insert_after)
    ops._created = created
    return ops, parent


def _example():
    untyped = NS(
        Hvo=next(_hvo),
        TypeRA=None,
        Translation=_Multi({EN: _tss("gloss", EN)}),
    )
    return NS(
        Hvo=next(_hvo),
        ClassName="LexExampleSentence",
        Example=_Multi({EN: _tss("vern", EN)}),
        TranslationsOC=_Owning([untyped]),
    )


class TestDuplicateUntypedTranslation:
    def test_deep_duplicate_copies_untyped_translation(self):
        ops, parent = _ops()
        source = _example()
        dup = ops.Duplicate(source, deep=True, insert_after=True)
        assert dup is ops._created[0]
        assert len(dup.TranslationsOC) == 1
        assert dup.TranslationsOC[0].TypeRA is None
        assert dup.TranslationsOC[0].Translation.get_String(EN).Text == "gloss"