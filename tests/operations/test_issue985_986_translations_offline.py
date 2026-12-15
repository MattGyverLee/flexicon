#
#   test_issue985_986_translations_offline.py
#
#   Example translations through Get/ApplySyncableProperties: the source GUID
#   is kept (#985) and no translation text is lost silently (#986). Fake LCM
#   objects; the live run is test_issue985_986_translations_live.py.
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

G1 = "aaaaaaaa-0000-0000-0000-000000000001"
G2 = "aaaaaaaa-0000-0000-0000-000000000002"
G3 = "aaaaaaaa-0000-0000-0000-000000000003"
TYPE = NS(Guid="11111111-1111-1111-1111-111111111111")
SUBTYPE = NS(Guid="22222222-2222-2222-2222-222222222222")
UNKNOWN_TYPE = "99999999-9999-9999-9999-999999999999"
EN, FR = 7, 8


@pytest.fixture(autouse=True)
def _needs_lcm():
    if "SIL.LCModel" not in sys.modules:
        pytest.skip("Requires SIL.LCModel (FieldWorks installed)")


def _tss(text, ws=EN):
    from SIL.LCModel.Core.Text import TsStringUtils

    return TsStringUtils.MakeString(text, ws)


class _Multi(dict):
    def __init__(self, *args):
        super().__init__(*args)
        self.writes = []

    def get_String(self, ws):
        return self.get(ws) or _tss("", ws)

    def set_String(self, ws, tss):
        self.writes.append(ws)
        if tss is None:
            self.pop(ws, None)
        else:
            self[ws] = tss


class _Owning(list):
    Clear = list.clear

    def Add(self, obj):
        if obj not in self:
            self.append(obj)

    def Remove(self, obj):
        self.remove(obj)

    def ToHvoArray(self):
        return [t.Hvo for t in self]


_hvo = iter(range(1000, 100000))


def _trans(guid, text=None, type_obj=TYPE, ws=EN):
    return NS(Hvo=next(_hvo), Guid=guid, TypeRA=type_obj,
              Translation=_Multi({ws: _tss(text, ws)} if text else {}))


class _Factory:
    """Create(owner, type[, guid]). Like LCM it refuses a null type but does
    NOT refuse a GUID that is already in use."""

    def __init__(self):
        self.calls = []

    def Create(self, owner, type_obj, *guid):
        assert type_obj is not None
        self.calls.append(guid)
        key = str(guid[0]).lower() if guid else "new-%d" % len(self.calls)
        new = _trans(key, type_obj=type_obj)
        owner.TranslationsOC.Add(new)
        return new


def _ops(types=(TYPE,), used=()):
    from flexicon.code.FLExProject import FP_ParameterError
    from flexicon.code.Lexicon.ExampleOperations import ExampleOperations

    factory = _Factory()

    def _object(guid):
        if str(guid).lower() not in used:
            raise FP_ParameterError("no such object")
        return NS(Guid=guid)

    project = NS(
        writeEnabled=True,
        Object=_object,
        WritingSystems=NS(GetAll=lambda: [NS(Id="en", Handle=EN), NS(Id="fr", Handle=FR)]),
        lp=NS(TranslationTagsOA=NS(PossibilitiesOS=list(types))),
        project=NS(ServiceLocator=NS(GetService=lambda _t: factory), DefaultAnalWs=EN),
        GetDefaultAnalysisWSHandle=lambda: EN,
    )
    ops = ExampleOperations(project)
    ops._TransactionCM = lambda label: contextlib.nullcontext()
    ops.factory = factory
    return ops


def _example(*translations):
    return NS(Hvo=next(_hvo), ClassName="LexExampleSentence",
              TranslationsOC=_Owning(translations))


def _rows(example):
    return [
        (t.Guid, t.Translation.get_String(EN).Text, t.TypeRA and t.TypeRA.Guid)
        for t in example.TranslationsOC
    ]


def _row(guid=None, text="text", type_guid=TYPE.Guid, ws="en"):
    row = {"Translation": {ws: text}, "TypeRA": type_guid}
    if guid is not None:
        row["Guid"] = guid
    return row


def _apply(ops, example, *rows):
    ops.ApplySyncableProperties(example, {"TranslationsOC": list(rows)})


def _param_error():
    from flexicon.code.FLExProject import FP_ParameterError

    return pytest.raises(FP_ParameterError)


class TestTranslationGuid:
    """#985"""

    def test_round_trip_keeps_guids_and_is_idempotent(self):
        ops = _ops()
        source = _example(_trans(G1, "one"), _trans(G2, "two"))
        target = _example()
        props = ops.GetSyncableProperties(source)

        ops.ApplySyncableProperties(target, props)
        assert _rows(target) == [(G1, "one", TYPE.Guid), (G2, "two", TYPE.Guid)]
        assert ops.GetSyncableProperties(target) == props

        before = list(target.TranslationsOC)
        ops.ApplySyncableProperties(target, props)
        assert len(ops.factory.calls) == 2, "re-apply must not create anything"
        assert all(a is b for a, b in zip(before, target.TranslationsOC))
        assert [t.Translation.writes for t in before] == [[EN], [EN]], (
            "unchanged text must not be rewritten"
        )

    def test_round_trip_with_a_minimal_stand_in_project(self):
        """GramTrans checks #985 with fakes like these: no project.Object and
        a target with only TranslationsOC. Keep that shape working."""
        ops = _ops()
        del ops.project.Object
        target = NS(TranslationsOC=_Owning())
        ops.ApplySyncableProperties(
            target, ops.GetSyncableProperties(_example(_trans(G1, "one")))
        )
        assert _rows(target) == [(G1, "one", TYPE.Guid)]

    def test_existing_translation_is_updated_and_others_removed(self):
        kept = _trans(G1, "old")
        kept.Translation[FR] = _tss("vieux", FR)
        target = _example(kept, _trans(G2, "local"))

        _apply(_ops(), target, _row(G1.upper(), "new"), _row(G3, "added"))

        assert target.TranslationsOC[0] is kept
        assert _rows(target) == [(G1, "new", TYPE.Guid), (G3, "added", TYPE.Guid)]
        assert FR not in kept.Translation, "an alternative absent from the source is cleared"

    def test_payload_without_guid_still_works(self):
        ops = _ops()
        target = _example(_trans(G1, "old"))
        _apply(ops, target, _row(text="new"))
        assert ops.factory.calls == [()], "no GUID argument without a source GUID"
        assert [r[1] for r in _rows(target)] == ["new"]

    def test_guid_in_use_elsewhere_raises_and_changes_nothing(self):
        ops = _ops(used=[G3])
        target = _example(_trans(G1, "old"))
        before = _rows(target)
        with _param_error() as excinfo:
            _apply(ops, target, _row(G1, "new"), _row(G2), _row(G3))
        assert G3 in str(excinfo.value)
        assert _rows(target) == before
        assert ops.factory.calls == []

    @pytest.mark.parametrize("guids", [[""], ["not-a-guid"], [G2, G2.upper()]])
    def test_bad_guid_raises_and_changes_nothing(self, guids):
        target = _example(_trans(G1, "old"))
        before = _rows(target)
        with _param_error():
            _apply(_ops(), target, *[_row(g) for g in guids])
        assert _rows(target) == before


class TestTranslationWithoutUsableType:
    """#986"""

    def test_untyped_translation_round_trips(self):
        ops = _ops()
        target = _example()
        ops.ApplySyncableProperties(
            target, ops.GetSyncableProperties(_example(_trans(G1, "text", type_obj=None)))
        )
        assert _rows(target) == [(G1, "text", None)]

    def test_untyped_source_clears_type_of_existing_translation(self):
        target = _example(_trans(G1, "text"))
        _apply(_ops(types=()), target, _row(G1, type_guid=None))
        assert _rows(target) == [(G1, "text", None)]

    def test_type_missing_from_target_raises_and_changes_nothing(self):
        ops = _ops()
        target = _example(_trans(G1, "old"))
        before = _rows(target)
        with _param_error() as excinfo:
            _apply(ops, target, _row(G2), _row(G3, type_guid=UNKNOWN_TYPE))
        assert UNKNOWN_TYPE in str(excinfo.value)
        assert _rows(target) == before
        assert ops.factory.calls == []

    def test_untyped_into_project_without_types_raises(self):
        target = _example(_trans(G1, "old"))
        before = _rows(target)
        with _param_error():
            _apply(_ops(types=()), target, _row(G2, type_guid=None))
        assert _rows(target) == before

    def test_nested_type_is_found(self):
        parent = NS(Guid=UNKNOWN_TYPE, SubPossibilitiesOS=[SUBTYPE])
        target = _example()
        _apply(_ops(types=[parent]), target, _row(G1, type_guid=SUBTYPE.Guid))
        assert _rows(target) == [(G1, "text", SUBTYPE.Guid)]
