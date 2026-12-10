#
#   test_issue935_create_adhoc_prohibition.py
#
#   Offline coverage for MorphRuleOperations.CreateAdhocProhibition
#   (issue #935). Mocks the three factories, AdhocCoProhibitionsOC and the
#   member properties; no FieldWorks project is opened. The per-kind member
#   fields mirror what live reflection reported (IMoAdhocProhibGr: Name,
#   Description; IMoMorphAdhocProhib: FirstMorphemeRA / RestOfMorphsRS;
#   IMoAlloAdhocProhib: FirstAllomorphRA / RestOfAllosRS).
#
#   Copyright 2026
#

import contextlib
from unittest.mock import Mock

import pytest

from flexicon.code.FLExProject import (
    FP_NullParameterError,
    FP_ParameterError,
    FP_ReadOnlyError,
)
from flexicon.code.Grammar.MorphRuleOperations import MorphRuleOperations


class _Text:
    def __init__(self):
        self.writes = []

    def set_String(self, ws, text):
        self.writes.append((ws, text))


class _Seq:
    def __init__(self):
        self.items = []

    def Add(self, item):
        self.items.append(item)


class _Prohib:
    def __init__(self, class_name):
        self.ClassName = class_name
        self.Adjacency = 0
        self.Disabled = False
        self.Name = _Text()
        self.Description = _Text()
        self.FirstMorphemeRA = None
        self.RestOfMorphsRS = _Seq()
        self.FirstAllomorphRA = None
        self.RestOfAllosRS = _Seq()


class _OC:
    def __init__(self):
        self.added = []

    def Add(self, item):
        self.added.append(item)


def _ops(write_enabled=True):
    project = Mock()
    project.writeEnabled = write_enabled
    project.project.DefaultAnalWs = 999
    oc = _OC()
    project.lp.MorphologicalDataOA.AdhocCoProhibitionsOC = oc
    created = {}

    def get_service(factory_type):
        # Each factory interface is a distinct object; key on identity.
        factory = Mock()

        def create():
            obj = _Prohib(created["class_name"])
            created["obj"] = obj
            created["factory_type"] = factory_type
            return obj

        factory.Create = create
        return factory

    project.project.ServiceLocator.GetService = get_service
    ops = MorphRuleOperations(project)
    ops._TransactionCM = lambda label: contextlib.nullcontext()
    resolved = []

    def fake_resolve(obj, expected, allow_none=False):
        resolved.append((obj, expected))
        return obj

    ops._Resolve = fake_resolve
    return ops, project, oc, created, resolved


KINDS = [
    ("Grammatical", "MoAdhocProhibGr"),
    ("Morpheme", "MoMorphAdhocProhib"),
    ("Allomorph", "MoAlloAdhocProhib"),
    ("MoAdhocProhibGr", "MoAdhocProhibGr"),
    ("momorphadhocprohib", "MoMorphAdhocProhib"),
    ("MoAlloAdhocProhib", "MoAlloAdhocProhib"),
]


class TestKindSelection:
    @pytest.mark.parametrize("kind,class_name", KINDS)
    def test_creates_matching_class_and_adds_to_owning_collection(self, kind, class_name):
        ops, project, oc, created, _ = _ops()
        created["class_name"] = class_name
        result = ops.CreateAdhocProhibition(kind)
        assert result is created["obj"]
        assert result.ClassName == class_name
        assert oc.added == [result]

    def test_factory_interface_matches_kind(self):
        wanted = {
            "Grammatical": "IMoAdhocProhibGrFactory",
            "Morpheme": "IMoMorphAdhocProhibFactory",
            "Allomorph": "IMoAlloAdhocProhibFactory",
        }
        for kind, factory_name in wanted.items():
            ops, _, _, created, _ = _ops()
            created["class_name"] = "x"
            ops.CreateAdhocProhibition(kind)
            ft = created["factory_type"]
            assert getattr(ft, "__name__", None) == factory_name or factory_name in repr(ft)

    def test_unknown_kind_raises_before_writing(self):
        ops, _, oc, _, _ = _ops()
        with pytest.raises(FP_ParameterError):
            ops.CreateAdhocProhibition("MoAdhocProhibMorph")  # the wrong, pre-#923 name
        assert oc.added == []


class TestGuards:
    def test_read_only_raises(self):
        ops, _, oc, _, _ = _ops(write_enabled=False)
        with pytest.raises(FP_ReadOnlyError):
            ops.CreateAdhocProhibition("Morpheme")
        assert oc.added == []

    def test_none_kind_raises(self):
        ops, _, _, _, _ = _ops()
        with pytest.raises(FP_NullParameterError):
            ops.CreateAdhocProhibition(None)

    def test_no_morph_data_raises(self):
        ops, project, _, _, _ = _ops()
        project.lp.MorphologicalDataOA = None
        with pytest.raises(FP_ParameterError):
            ops.CreateAdhocProhibition("Morpheme")

    def test_non_int_adjacency_raises(self):
        ops, _, oc, _, _ = _ops()
        with pytest.raises(FP_ParameterError):
            ops.CreateAdhocProhibition("Morpheme", adjacency="left")
        assert oc.added == []

    def test_gr_rejects_items(self):
        ops, _, oc, _, _ = _ops()
        with pytest.raises(FP_ParameterError):
            ops.CreateAdhocProhibition("Grammatical", items=[object()])
        assert oc.added == []

    @pytest.mark.parametrize("kind", ["Morpheme", "Allomorph"])
    def test_name_description_rejected_for_kinds_without_them(self, kind):
        ops, _, oc, _, _ = _ops()
        with pytest.raises(FP_ParameterError):
            ops.CreateAdhocProhibition(kind, name="x")
        with pytest.raises(FP_ParameterError):
            ops.CreateAdhocProhibition(kind, description="x")
        assert oc.added == []

    def test_bad_item_aborts_before_create(self):
        ops, _, oc, created, _ = _ops()

        def bad_resolve(obj, expected, allow_none=False):
            raise FP_ParameterError("wrong class")

        ops._Resolve = bad_resolve
        with pytest.raises(FP_ParameterError):
            ops.CreateAdhocProhibition("Morpheme", items=[object()])
        assert oc.added == []
        assert "obj" not in created


class TestPerKindMembers:
    def test_morpheme_items_split_first_and_rest_and_resolve_as_msa(self):
        ops, _, _, created, resolved = _ops()
        created["class_name"] = "MoMorphAdhocProhib"
        a, b, c = object(), object(), object()
        p = ops.CreateAdhocProhibition("Morpheme", items=[a, b, c], adjacency=3, disabled=True)
        assert p.FirstMorphemeRA is a
        assert p.RestOfMorphsRS.items == [b, c]
        assert p.Adjacency == 3
        assert p.Disabled is True
        assert {e for _, e in resolved} == {"MoMorphSynAnalysis"}
        # Allomorph fields untouched.
        assert p.FirstAllomorphRA is None

    def test_allomorph_items_split_first_and_rest_and_resolve_as_moform(self):
        ops, _, _, created, resolved = _ops()
        created["class_name"] = "MoAlloAdhocProhib"
        a, b = object(), object()
        p = ops.CreateAdhocProhibition("Allomorph", items=[a, b])
        assert p.FirstAllomorphRA is a
        assert p.RestOfAllosRS.items == [b]
        assert {e for _, e in resolved} == {"MoForm"}
        assert p.FirstMorphemeRA is None

    def test_single_item_leaves_rest_empty(self):
        ops, _, _, created, _ = _ops()
        created["class_name"] = "MoMorphAdhocProhib"
        a = object()
        p = ops.CreateAdhocProhibition("Morpheme", items=[a])
        assert p.FirstMorphemeRA is a
        assert p.RestOfMorphsRS.items == []

    def test_defaults_leave_adjacency_and_disabled_alone(self):
        ops, _, _, created, _ = _ops()
        created["class_name"] = "MoAlloAdhocProhib"
        p = ops.CreateAdhocProhibition("Allomorph")
        assert p.Adjacency == 0
        assert p.Disabled is False

    def test_grammatical_name_and_description_use_default_analysis_ws(self, monkeypatch):
        ops, project, _, created, _ = _ops()
        created["class_name"] = "MoAdhocProhibGr"

        class _Ts:
            @staticmethod
            def MakeString(text, ws):
                return (text, ws)

        monkeypatch.setattr(
            "flexicon.code.Grammar.MorphRuleOperations.TsStringUtils", _Ts
        )
        p = ops.CreateAdhocProhibition("Grammatical", name="N", description="D", adjacency=1)
        assert p.Name.writes == [(999, ("N", 999))]
        assert p.Description.writes == [(999, ("D", 999))]
        assert p.Adjacency == 1


class TestEmptyItemsWarning:
    @pytest.mark.parametrize("kind,class_name", [
        ("Morpheme", "MoMorphAdhocProhib"),
        ("Allomorph", "MoAlloAdhocProhib"),
    ])
    @pytest.mark.parametrize("items", [None, []])
    def test_empty_items_warns_but_creates(self, caplog, kind, class_name, items):
        ops, _, oc, created, _ = _ops()
        created["class_name"] = class_name
        with caplog.at_level("WARNING"):
            p = ops.CreateAdhocProhibition(kind, items=items)
        assert oc.added == [p]
        assert any("no items" in r.getMessage() for r in caplog.records)

    def test_grammatical_does_not_warn(self, caplog):
        ops, _, _, created, _ = _ops()
        created["class_name"] = "MoAdhocProhibGr"
        with caplog.at_level("WARNING"):
            ops.CreateAdhocProhibition("Grammatical")
        assert not [r for r in caplog.records if "no items" in r.getMessage()]

    def test_nonempty_items_do_not_warn(self, caplog):
        ops, _, _, created, _ = _ops()
        created["class_name"] = "MoMorphAdhocProhib"
        with caplog.at_level("WARNING"):
            ops.CreateAdhocProhibition("Morpheme", items=[object()])
        assert not [r for r in caplog.records if "no items" in r.getMessage()]
