#
#   test_issue955_956_957_apply_syncable.py
#
#   Class: TestReferenceProps / TestSingleTsString / TestReadTsStringByWs /
#          TestLexEntryLexemeForm / TestExampleReference
#          Offline regression tests for three ApplySyncableProperties bugs:
#
#   - #955: a *RA reference given as a GUID string (an allomorph's
#     MorphTypeRA, a sense's StatusRA, a pronunciation's LocationRA) was
#     silently skipped by the base ApplySyncableProperties.
#   - #956: LexEntry's LexemeForm key was never written (ILexEntry has no
#     LexemeForm attribute; the text lives on LexemeFormOA.Form).
#   - #957 / #970: single-string (ITsString) fields such as a sense's Source
#     (and pronunciation CVPattern/Tone, notebook record Title) were read
#     without their writing system and written to the target's default
#     analysis writing system.
#
#   Hand-written fakes, not Mock (Mock answers hasattr for every name).
#   Real TsStringUtils strings are used where an ITsString is needed; they
#   need pythonnet but no project. No requires_live_project marker.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import contextlib
import logging
from types import SimpleNamespace

import pytest

import flexicon.code.BaseOperations as base_mod
from flexicon.code.BaseOperations import (
    BaseOperations,
    _apply_props_loop,
    _apply_reference_props,
    _apply_single_ts_string,
    _reference_props,
)

STEM_GUID = "d7f713e8-e8cf-11d3-9764-00c04f186933"
SUFFIX_GUID = "d7f713dd-e8cf-11d3-9764-00c04f186933"
STATUS_GUID = "11111111-2222-3333-4444-555555555555"


# ============================================================================
# Fakes
# ============================================================================


class _TsString:
    def __init__(self, text, ws):
        self.Text = text
        self.ws = ws


class _TsUtils:
    def __init__(self):
        self.calls = []

    def MakeString(self, text, ws):
        self.calls.append((text, ws))
        return _TsString(text, ws)


class _MultiString:
    def __init__(self):
        self.store = {}

    def get_String(self, handle):
        return self.store.get(handle, _TsString("", handle))

    def set_String(self, handle, tss):
        self.store[handle] = tss


def _obj(guid, class_name, owner=None, **attrs):
    return SimpleNamespace(Guid=guid, ClassName=class_name, Owner=owner, **attrs)


def _resolver(*objects):
    table = {str(o.Guid).lower(): o for o in objects}

    def resolve(guid):
        if guid.lower() not in table:
            raise KeyError(guid)
        return table[guid.lower()]

    return resolve


# ============================================================================
# #955: *RA GUID strings
# ============================================================================


class TestReferenceProps:
    def test_reference_props_picks_ra_guid_strings_the_item_has(self):
        item = SimpleNamespace(StatusRA=None, MorphTypeRA=None, Gloss=None)
        props = {
            "StatusRA": STATUS_GUID,
            "MorphTypeRA": "",          # empty: nothing to resolve
            "LocationRA": STATUS_GUID,  # item has no such attribute
            "Gloss": {"en": "x"},
            "SenseTypeRA": None,
        }
        assert _reference_props(item, props) == {"StatusRA": STATUS_GUID}

    def test_guid_string_is_resolved_and_assigned(self):
        status = _obj(STATUS_GUID, "CmPossibility")
        item = SimpleNamespace(Guid="s1", ClassName="LexSense", Owner=None, StatusRA=None)
        changed = _apply_reference_props(item, {"StatusRA": STATUS_GUID}, _resolver(status))
        assert changed is True
        assert item.StatusRA is status

    def test_missing_guid_is_skipped_with_warning(self, caplog):
        item = SimpleNamespace(Guid="s1", ClassName="LexSense", Owner=None, StatusRA=None)
        with caplog.at_level(logging.WARNING):
            changed = _apply_reference_props(item, {"StatusRA": STATUS_GUID}, _resolver())
        assert changed is False
        assert item.StatusRA is None
        assert "no object with GUID" in caplog.text

    def test_already_right_is_not_reassigned(self):
        status = _obj(STATUS_GUID, "CmPossibility")
        item = SimpleNamespace(Guid="s1", ClassName="LexSense", Owner=None, StatusRA=status)

        def resolve(guid):
            raise AssertionError("should not look up an unchanged reference")

        assert _apply_reference_props(item, {"StatusRA": STATUS_GUID.upper()}, resolve) is False

    def test_fill_gaps_keeps_existing_reference(self):
        old = _obj("aaaaaaaa-0000-0000-0000-000000000000", "CmPossibility")
        new = _obj(STATUS_GUID, "CmPossibility")
        item = SimpleNamespace(Guid="s1", ClassName="LexSense", Owner=None, StatusRA=old)
        _apply_reference_props(item, {"StatusRA": STATUS_GUID}, _resolver(new), fill_gaps=True)
        assert item.StatusRA is old

    def test_fill_gaps_fills_empty_reference(self):
        new = _obj(STATUS_GUID, "CmPossibility")
        item = SimpleNamespace(Guid="s1", ClassName="LexSense", Owner=None, StatusRA=None)
        _apply_reference_props(item, {"StatusRA": STATUS_GUID}, _resolver(new), fill_gaps=True)
        assert item.StatusRA is new

    def test_unassignable_object_is_skipped_with_warning(self, caplog):
        class _Item:
            Guid = "s1"
            ClassName = "LexSense"
            Owner = None

            @property
            def StatusRA(self):
                return None

            @StatusRA.setter
            def StatusRA(self, value):
                raise TypeError("cannot be converted to SIL.LCModel.ICmPossibility")

        wrong = _obj(STATUS_GUID, "LexEntry")
        with caplog.at_level(logging.WARNING):
            changed = _apply_reference_props(_Item(), {"StatusRA": STATUS_GUID}, _resolver(wrong))
        assert changed is False
        assert "cannot be assigned" in caplog.text

    def test_msa_of_another_entry_is_refused(self, caplog):
        entry_a = _obj("e-a", "LexEntry")
        entry_b = _obj("e-b", "LexEntry")
        msa_b = _obj(STATUS_GUID, "MoStemMsa", owner=entry_b)
        sense = SimpleNamespace(
            Guid="s1", ClassName="LexSense", Owner=entry_a, MorphoSyntaxAnalysisRA=None
        )
        with caplog.at_level(logging.WARNING):
            _apply_reference_props(
                sense, {"MorphoSyntaxAnalysisRA": STATUS_GUID}, _resolver(msa_b)
            )
        assert sense.MorphoSyntaxAnalysisRA is None
        assert "another entry" in caplog.text

    def test_msa_of_own_entry_is_assigned(self):
        entry_a = _obj("e-a", "LexEntry")
        msa_a = _obj(STATUS_GUID, "MoStemMsa", owner=entry_a)
        sense = SimpleNamespace(
            Guid="s1", ClassName="LexSense", Owner=entry_a, MorphoSyntaxAnalysisRA=None
        )
        _apply_reference_props(sense, {"MorphoSyntaxAnalysisRA": STATUS_GUID}, _resolver(msa_a))
        assert sense.MorphoSyntaxAnalysisRA is msa_a

    def test_msa_on_item_outside_any_entry_is_assigned(self):
        """A WfiMorphBundle's MsaRA may point at any entry's MSA."""
        msa = _obj(STATUS_GUID, "MoStemMsa", owner=_obj("e-b", "LexEntry"))
        bundle = SimpleNamespace(
            Guid="b1", ClassName="WfiMorphBundle",
            Owner=_obj("an", "WfiAnalysis"), MsaRA=None,
        )
        _apply_reference_props(bundle, {"MsaRA": STATUS_GUID}, _resolver(msa))
        assert bundle.MsaRA is msa

    def test_stem_affix_morph_type_mismatch_is_refused(self, monkeypatch, caplog):
        import flexicon.code.Shared.morph_type_utils as mtu

        monkeypatch.setattr(mtu, "is_stem_morph_type", lambda mt: mt.Guid == STEM_GUID)
        suffix = _obj(SUFFIX_GUID, "MoMorphType")
        stem_allo = SimpleNamespace(
            Guid="a1", ClassName="MoStemAllomorph", Owner=None, MorphTypeRA=None
        )
        with caplog.at_level(logging.WARNING):
            _apply_reference_props(stem_allo, {"MorphTypeRA": SUFFIX_GUID}, _resolver(suffix))
        assert stem_allo.MorphTypeRA is None
        assert "stem and affix" in caplog.text

    def test_affix_to_affix_morph_type_is_assigned(self, monkeypatch):
        import flexicon.code.Shared.morph_type_utils as mtu

        monkeypatch.setattr(mtu, "is_stem_morph_type", lambda mt: mt.Guid == STEM_GUID)
        suffix = _obj(SUFFIX_GUID, "MoMorphType")
        affix_allo = SimpleNamespace(
            Guid="a1", ClassName="MoAffixAllomorph", Owner=None, MorphTypeRA=None
        )
        _apply_reference_props(affix_allo, {"MorphTypeRA": SUFFIX_GUID}, _resolver(suffix))
        assert affix_allo.MorphTypeRA is suffix


class _Project:
    def __init__(self, objects=(), wss=(("en", 7),)):
        self.writeEnabled = True
        self.objects = {str(o.Guid).lower(): o for o in objects}
        self._wss = [SimpleNamespace(Id=i, Handle=h) for i, h in wss]
        self.WritingSystems = SimpleNamespace(GetAll=lambda: list(self._wss))

    def Object(self, guid):
        if str(guid).lower() not in self.objects:
            raise KeyError(guid)
        return self.objects[str(guid).lower()]

    def GetDefaultAnalysisWSHandle(self):
        return 7


def _ops(cls, project, monkeypatch):
    ops = cls.__new__(cls)
    ops.project = project
    monkeypatch.setattr(ops, "_TransactionCM", lambda label: contextlib.nullcontext(), raising=False)
    return ops


class TestBaseApplyResolvesReferences:
    def test_apply_assigns_ra_guid_and_keeps_it_out_of_the_loop(self, monkeypatch):
        """The base method resolves *RA GUIDs (#955) instead of letting the
        loop skip them; non-reference keys still reach the loop."""
        monkeypatch.setattr(base_mod, "concrete", lambda o: o)
        loc = _obj(STATUS_GUID, "CmLocation")
        item = SimpleNamespace(
            Guid="p1", ClassName="LexPronunciation", Owner=None,
            LocationRA=None, Form=_MultiString(),
        )
        seen = {}
        real_loop = base_mod._apply_props_loop

        def spy(item_, props_, *a, **k):
            seen.update(props_)
            return real_loop(item_, props_, *a, **k)

        monkeypatch.setattr(base_mod, "_apply_props_loop", spy)
        ops = _ops(BaseOperations, _Project([loc]), monkeypatch)
        ops.ApplySyncableProperties(item, {"LocationRA": STATUS_GUID, "Form": {"en": "ba"}})

        assert item.LocationRA is loc
        assert "LocationRA" not in seen and "Form" in seen
        assert item.Form.get_String(7).Text == "ba"


# ============================================================================
# #957: single-string (ITsString) fields
# ============================================================================


class _SenseLike:
    """Source is an ITsString property: no set_String, None when unset."""

    def __init__(self, source=None):
        self.Source = source
        self.Hvo = 1


class TestSingleTsString:
    def test_unset_field_written_in_its_own_writing_system(self):
        item = _SenseLike()
        ts = _TsUtils()
        _apply_props_loop(
            item, {"Source": {"pt": "fonte"}}, {"en": 7, "pt": 9},
            _default_ws_getter=lambda: 7, _ts_string_utils=ts,
        )
        assert item.Source.Text == "fonte"
        assert item.Source.ws == 9  # not the default analysis WS (7)

    def test_ws_map_is_honoured(self):
        item = _SenseLike()
        _apply_props_loop(
            item, {"Source": {"pt": "fonte"}}, {"en": 7, "es": 11},
            ws_map={"pt": "es"}, _ts_string_utils=_TsUtils(),
        )
        assert item.Source.ws == 11

    def test_missing_ws_is_dropped_with_warning(self, caplog):
        item = _SenseLike()
        with caplog.at_level(logging.WARNING):
            _apply_props_loop(
                item, {"Source": {"pt": "fonte"}}, {"en": 7},
                _ts_string_utils=_TsUtils(),
            )
        assert item.Source is None
        assert "dropping Source" in caplog.text

    def test_fill_gaps_keeps_nonempty_target(self):
        item = _SenseLike(_TsString("old", 7))
        _apply_props_loop(
            item, {"Source": {"en": "new"}}, {"en": 7},
            fill_gaps=True, _ts_string_utils=_TsUtils(),
        )
        assert item.Source.Text == "old"

    def test_fill_gaps_fills_empty_target(self):
        item = _SenseLike(_TsString("", 7))
        _apply_props_loop(
            item, {"Source": {"en": "new"}}, {"en": 7},
            fill_gaps=True, _ts_string_utils=_TsUtils(),
        )
        assert item.Source.Text == "new"

    def test_overwrites_existing_text(self):
        item = _SenseLike(_TsString("old", 7))
        _apply_props_loop(
            item, {"Source": {"en": "new"}}, {"en": 7}, _ts_string_utils=_TsUtils()
        )
        assert item.Source.Text == "new"

    def test_empty_dict_writes_nothing(self):
        item = _SenseLike(_TsString("old", 7))
        _apply_props_loop(item, {"Source": {}}, {"en": 7}, _ts_string_utils=_TsUtils())
        assert item.Source.Text == "old"

    def test_first_resolvable_alternative_wins(self):
        item = _SenseLike()
        _apply_single_ts_string(
            item, "Source", {"xx": "lost", "en": "kept", "pt": "ignored"},
            {"en": 7, "pt": 9}, None, False, {}, _TsUtils(),
        )
        assert (item.Source.Text, item.Source.ws) == ("kept", 7)

    def test_multistring_dict_still_uses_set_string(self):
        item = SimpleNamespace(Gloss=_MultiString())
        _apply_props_loop(
            item, {"Gloss": {"en": "go"}}, {"en": 7}, _ts_string_utils=_TsUtils()
        )
        assert item.Gloss.get_String(7).Text == "go"

    def test_legacy_plain_str_still_goes_to_default_analysis_ws(self):
        """Old payloads (plain str) keep working, in the default analysis WS."""

        class _Item:
            Hvo = 1

            def __init__(self):
                self._source = None

            @property
            def Source(self):
                return self._source

            @Source.setter
            def Source(self, value):
                if isinstance(value, str):
                    raise TypeError("cannot convert to ITsString")
                self._source = value

        item = _Item()
        _apply_props_loop(
            item, {"Source": "legacy"}, {"en": 7, "pt": 9},
            _default_ws_getter=lambda: 7, _ts_string_utils=_TsUtils(),
        )
        assert (item.Source.Text, item.Source.ws) == ("legacy", 7)


class TestReadTsStringByWs:
    """Uses real TsStringUtils strings (pythonnet, no project)."""

    def _ops(self, wss=(("en", 7), ("pt", 9)), factory=None):
        ops = BaseOperations.__new__(BaseOperations)
        project = _Project(wss=wss)
        project.project = SimpleNamespace(WritingSystemFactory=factory)
        project.GetDefaultAnalysisWS = lambda: ("en", "English")
        ops.project = project
        return ops

    def test_reads_text_with_its_writing_system(self):
        from SIL.LCModel.Core.Text import TsStringUtils

        ops = self._ops()
        assert ops._ReadTsStringByWs(TsStringUtils.MakeString("fonte", 9)) == {"pt": "fonte"}

    def test_unset_and_null_marker_read_as_empty(self):
        from SIL.LCModel.Core.Text import TsStringUtils

        ops = self._ops()
        assert ops._ReadTsStringByWs(None) == {}
        assert ops._ReadTsStringByWs(TsStringUtils.MakeString("***", 9)) == {}

    def test_inactive_ws_resolved_through_factory(self):
        from SIL.LCModel.Core.Text import TsStringUtils

        factory = SimpleNamespace(GetStrFromWs=lambda h: "fr" if h == 13 else None)
        ops = self._ops(factory=factory)
        assert ops._ReadTsStringByWs(TsStringUtils.MakeString("x", 13)) == {"fr": "x"}

    def test_unknown_ws_falls_back_to_default_analysis_not_dropped(self, caplog):
        from SIL.LCModel.Core.Text import TsStringUtils

        ops = self._ops(factory=None)  # GetStrFromWs unavailable
        with caplog.at_level(logging.WARNING):
            assert ops._ReadTsStringByWs(TsStringUtils.MakeString("x", 13)) == {"en": "x"}
        assert "could not find the writing system" in caplog.text


class TestGetSyncableShapes:
    """The ITsString fields named in #957 / #970 are read with _ReadTsStringByWs."""

    @pytest.mark.parametrize(
        "relpath, method_marker, fields",
        [
            ("Lexicon/LexSenseOperations.py", "def GetSyncableProperties",
             ("Source", "ScientificName", "ImportResidue")),
            ("Lexicon/LexEntryOperations.py", "def GetSyncableProperties",
             ("ImportResidue",)),
            ("Lexicon/ExampleOperations.py", "def GetSyncableProperties",
             ("Reference",)),
            ("Lexicon/PronunciationOperations.py", "def GetSyncableProperties",
             ("CVPattern", "Tone")),
        ],
    )
    def test_fields_read_by_ws(self, relpath, method_marker, fields):
        import pathlib

        root = pathlib.Path(base_mod.__file__).parent
        text = (root / relpath).read_text(encoding="utf-8")
        start = text.index(method_marker)
        end = len(text)
        for marker in ("def ApplySyncableProperties", "def CompareTo"):
            try:
                end = min(end, text.index(marker, start + len(method_marker)))
            except ValueError:
                continue
        block = text[start:end]
        for field in fields:
            assert f'props["{field}"] = self._ReadTsStringByWs(item.{field})' in block

    def test_datanotebook_title_read_by_ws(self):
        import pathlib

        root = pathlib.Path(base_mod.__file__).parent
        text = (root / "Notebook/DataNotebookOperations.py").read_text(encoding="utf-8")
        start = text.index("def GetSyncableProperties")
        end = text.index("def CompareTo", start)
        block = text[start:end]
        assert 'props["Title"] = self._ReadTsStringByWs(record.Title)' in block


class Test970PronunciationAndNotebook:
    """#970: CVPattern, Tone and notebook Title round-trip per writing system."""

    def test_pronunciation_get_syncable_emits_ws_dicts(self, monkeypatch):
        from SIL.LCModel.Core.Text import TsStringUtils

        from flexicon.code.Lexicon.PronunciationOperations import PronunciationOperations

        ops = _ops(PronunciationOperations, _Project(wss=(("pt", 9), ("en", 7))), monkeypatch)
        form = _MultiString()
        for handle in (9, 7):
            form.set_String(handle, TsStringUtils.MakeString("", handle))
        item = SimpleNamespace(
            Form=form,
            CVPattern=TsStringUtils.MakeString("CVC", 9),
            Tone=TsStringUtils.MakeString("HL", 9),
        )
        props = ops.GetSyncableProperties(item)
        assert props["CVPattern"] == {"pt": "CVC"}
        assert props["Tone"] == {"pt": "HL"}

    def test_pronunciation_apply_keeps_writing_system(self, monkeypatch):
        from flexicon.code.Lexicon.PronunciationOperations import PronunciationOperations

        ops = _ops(
            PronunciationOperations, _Project(wss=(("en", 7), ("pt", 9))), monkeypatch,
        )
        item = SimpleNamespace(
            Guid="p1", ClassName="LexPronunciation", Owner=None,
            Form=_MultiString(), CVPattern=None, Tone=None,
        )
        ops.ApplySyncableProperties(item, {"CVPattern": {"pt": "CVC"}, "Tone": {"pt": "HL"}})
        from SIL.LCModel.Core.KernelInterfaces import ITsString

        assert ITsString(item.CVPattern).Text == "CVC"
        assert ITsString(item.CVPattern).get_Properties(0).GetIntPropValues(1, 0)[0] == 9
        assert ITsString(item.Tone).Text == "HL"
        assert ITsString(item.Tone).get_Properties(0).GetIntPropValues(1, 0)[0] == 9

    def test_notebook_title_get_syncable_emits_ws_dict(self, monkeypatch):
        from SIL.LCModel.Core.Text import TsStringUtils

        from flexicon.code.Notebook.DataNotebookOperations import DataNotebookOperations

        ops = _ops(DataNotebookOperations, _Project(wss=(("en", 7),)), monkeypatch)
        record = SimpleNamespace(
            Title=TsStringUtils.MakeString("TEST title", 7),
            TypeRA=None, StatusRA=None, ConfidenceRA=None,
        )
        monkeypatch.setattr(ops, "_ValidateParam", lambda *a: None)
        monkeypatch.setattr(ops, "_Resolve", lambda item, *a: record)
        monkeypatch.setattr(ops, "_ReadRecordContent", lambda r: "body")
        props = ops.GetSyncableProperties(record)
        assert props["Title"] == {"en": "TEST title"}


# ============================================================================
# #956: LexEntry LexemeForm
# ============================================================================


class TestLexEntryLexemeForm:
    def _entry_ops(self, monkeypatch, project):
        from flexicon.code.Lexicon.LexEntryOperations import LexEntryOperations

        return _ops(LexEntryOperations, project, monkeypatch)

    def test_lexeme_form_written_to_lexeme_form_oa(self, monkeypatch):
        ops = self._entry_ops(monkeypatch, _Project(wss=(("en", 7), ("seh", 3))))
        form_obj = SimpleNamespace(Form=_MultiString())
        entry = SimpleNamespace(Guid="e1", LexemeFormOA=form_obj, CitationForm=_MultiString())
        ops.ApplySyncableProperties(
            entry, {"LexemeForm": {"xx": "kuda"}, "CitationForm": {"seh": "kudya"}},
            ws_map={"xx": "seh"},
        )
        assert form_obj.Form.get_String(3).Text == "kuda"
        assert entry.CitationForm.get_String(3).Text == "kudya"
        assert not hasattr(entry, "LexemeForm")

    def test_fill_gaps_keeps_existing_lexeme_form(self, monkeypatch):
        ops = self._entry_ops(monkeypatch, _Project(wss=(("seh", 3),)))
        form_obj = SimpleNamespace(Form=_MultiString())
        form_obj.Form.set_String(3, _TsString("old", 3))
        entry = SimpleNamespace(Guid="e1", LexemeFormOA=form_obj)
        ops.ApplySyncableProperties(entry, {"LexemeForm": {"seh": "new"}}, fill_gaps=True)
        assert form_obj.Form.get_String(3).Text == "old"

    def test_missing_lexeme_form_oa_warns(self, monkeypatch, caplog):
        ops = self._entry_ops(monkeypatch, _Project(wss=(("seh", 3),)))
        entry = SimpleNamespace(Guid="e1", LexemeFormOA=None)
        with caplog.at_level(logging.WARNING):
            ops.ApplySyncableProperties(entry, {"LexemeForm": {"seh": "kuda"}})
        assert entry.LexemeFormOA is None
        assert "no lexeme-form" in caplog.text

    def test_empty_lexeme_form_is_a_no_op(self, monkeypatch, caplog):
        ops = self._entry_ops(monkeypatch, _Project(wss=(("seh", 3),)))
        entry = SimpleNamespace(Guid="e1", LexemeFormOA=None)
        with caplog.at_level(logging.WARNING):
            ops.ApplySyncableProperties(entry, {"LexemeForm": {}})
        assert "no lexeme-form" not in caplog.text


# ============================================================================
# #957: Example Reference goes through the base path
# ============================================================================


class TestExampleReference:
    def test_reference_written_in_its_own_ws(self, monkeypatch):
        from flexicon.code.Lexicon.ExampleOperations import ExampleOperations

        ops = _ops(ExampleOperations, _Project(wss=(("en", 7), ("pt", 9))), monkeypatch)
        item = _SenseLike()
        item.Reference = None
        ops.ApplySyncableProperties(item, {"Reference": {"pt": "Gn 1:1"}})
        from SIL.LCModel.Core.KernelInterfaces import ITsString

        tss = ITsString(item.Reference)
        assert tss.Text == "Gn 1:1"
        assert tss.get_Properties(0).GetIntPropValues(1, 0)[0] == 9
