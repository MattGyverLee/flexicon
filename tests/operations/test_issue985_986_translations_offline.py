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

    @property
    def BestAnalysisAlternative(self):
        for tss in self.values():
            if getattr(tss, "Text", ""):
                return tss
        ws = next(iter(self.keys()), EN)
        return self.get(ws) or _tss("", ws)

    def get_String(self, ws):
        return self.get(ws) or _tss("", ws)

    def set_String(self, ws, tss):
        self.writes.append(ws)
        if tss is None:
            self.pop(ws, None)
        else:
            self[ws] = tss


TYPE_GUID = "11111111-1111-1111-1111-111111111111"


def _literal_type():
    return NS(
        Guid=TYPE_GUID,
        Name=_Multi({EN: _tss("Literal translation", EN)}),
        Abbreviation=_Multi({EN: _tss("lit", EN)}),
    )


def _subtype():
    return NS(
        Guid="22222222-2222-2222-2222-222222222222",
        Name=_Multi({EN: _tss("Subtype label", EN)}),
        Abbreviation=_Multi(),
        SubPossibilitiesOS=[],
    )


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


_MISSING = object()


def _trans(guid, text=None, type_obj=_MISSING, ws=EN):
    if type_obj is _MISSING:
        type_obj = _literal_type()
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


def _ops(types=None, used=()):
    if types is None:
        types = (_literal_type(),)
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
        lp=NS(
            TranslationTagsOA=NS(PossibilitiesOS=list(types)),
            CurrentAnalysisWritingSystems=[NS(Handle=EN)],
            CurrentVernacularWritingSystems=[],
        ),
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


def _row(guid=None, text="text", type_guid=TYPE_GUID, ws="en", **extra):
    row = {"Translation": {ws: text}, "TypeRA": type_guid}
    if guid is not None:
        row["Guid"] = guid
    row.update(extra)
    return row


def _apply(ops, example, *rows, **kwargs):
    ops.ApplySyncableProperties(example, {"TranslationsOC": list(rows)}, **kwargs)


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
        assert _rows(target) == [(G1, "one", TYPE_GUID), (G2, "two", TYPE_GUID)]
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
        assert _rows(target) == [(G1, "one", TYPE_GUID)]

    def test_existing_translation_is_updated_and_others_removed(self):
        kept = _trans(G1, "old")
        kept.Translation[FR] = _tss("vieux", FR)
        target = _example(kept, _trans(G2, "local"))

        _apply(_ops(), target, _row(G1.upper(), "new"), _row(G3, "added"))

        assert target.TranslationsOC[0] is kept
        assert _rows(target) == [(G1, "new", TYPE_GUID), (G3, "added", TYPE_GUID)]
        assert FR not in kept.Translation, "an alternative absent from the source is cleared"

    def test_payload_without_guid_still_works(self):
        ops = _ops()
        target = _example(_trans(G1, "old"))
        _apply(ops, target, _row(text="new"))
        assert ops.factory.calls == [()], "no GUID argument without a source GUID"
        assert [r[1] for r in _rows(target)] == ["new"]

    def test_guid_in_use_elsewhere_regenerates_for_create_rows(self):
        ops = _ops(used=[G3])
        target = _example(_trans(G1, "old"))
        _apply(ops, target, _row(G1, "new"), _row(G2), _row(G3, "clash"))
        rows = _rows(target)
        guids = {r[0] for r in rows}
        assert rows[0] == (G1, "new", TYPE_GUID)
        assert (G2, "text", TYPE_GUID) in rows
        assert G3 not in guids, "clashing create row must not reuse the taken GUID"
        assert len(guids) == 3
        assert len(ops.factory.calls) == 2
        assert len(ops.factory.calls[0]) == 1
        assert str(ops.factory.calls[0][0]).lower() == G2
        assert ops.factory.calls[1] == ()

    @pytest.mark.parametrize(
        "guids,expected_count",
        [
            ([""], 1),
            (["not-a-guid"], 1),
            ([G2, G2.upper()], 2),
        ],
    )
    def test_bad_or_duplicate_guid_regenerates_on_create(self, guids, expected_count):
        ops = _ops()
        target = _example(_trans(G1, "old"))
        _apply(ops, target, *[_row(g) for g in guids])
        assert len(target.TranslationsOC) == expected_count
        assert all(r[1] == "text" for r in _rows(target))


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

    def test_type_missing_from_target_keeps_text_untyped(self):
        ops = _ops()
        target = _example(_trans(G1, "old"))
        before = _rows(target)
        _apply(ops, target, _row(G2), _row(G3, type_guid=UNKNOWN_TYPE))
        assert _rows(target) == [(G2, "text", TYPE_GUID), (G3, "text", None)]
        assert len(ops.factory.calls) == 2

    def test_type_missing_strict_raises_and_changes_nothing(self):
        ops = _ops()
        target = _example(_trans(G1, "old"))
        before = _rows(target)
        with _param_error() as excinfo:
            _apply(
                ops,
                target,
                _row(G2),
                _row(G3, type_guid=UNKNOWN_TYPE),
                strict_translation_types=True,
            )
        assert UNKNOWN_TYPE in str(excinfo.value)
        assert _rows(target) == before
        assert ops.factory.calls == []

    def test_type_resolved_by_name_when_guid_absent_in_target(self):
        target = _example()
        _apply(
            _ops(),
            target,
            _row(
                G1,
                type_guid=UNKNOWN_TYPE,
                TypeName="Literal translation",
            ),
        )
        assert _rows(target) == [(G1, "text", TYPE_GUID)]

    def test_type_resolved_by_abbreviation_when_guid_absent(self):
        target = _example()
        _apply(
            _ops(),
            target,
            _row(G1, type_guid=UNKNOWN_TYPE, TypeAbbrev="lit"),
        )
        assert _rows(target) == [(G1, "text", TYPE_GUID)]

    def test_untyped_into_project_without_types_raises(self):
        target = _example(_trans(G1, "old"))
        before = _rows(target)
        with _param_error():
            _apply(_ops(types=()), target, _row(G2, type_guid=None))
        assert _rows(target) == before

    def test_nested_type_is_found(self):
        sub = _subtype()
        parent = NS(
            Guid=UNKNOWN_TYPE,
            Name=_Multi(),
            Abbreviation=_Multi(),
            SubPossibilitiesOS=[sub],
        )
        target = _example()
        _apply(_ops(types=[parent]), target, _row(G1, type_guid=sub.Guid))
        assert _rows(target) == [(G1, "text", sub.Guid)]
