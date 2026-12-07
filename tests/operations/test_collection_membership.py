#
#   test_collection_membership.py
#
#   Offline behaviour tests for Members, membership by HVO on owning and
#   reference collections (decision record
#   docs/decisions/01-collection-membership.md, issue #894).
#
#   The fake collection implements only the liblcm surface Members uses, and
#   models the pythonnet hazard that motivated it: two proxies of the same
#   LCM object are different Python objects, so Remove / Contains / `in`
#   with the "wrong" proxy silently miss. Every test below passes a second
#   proxy, a wrapper, or a bare HVO, never the collection's own member.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

from flexicon.code.exceptions import FP_ParameterError
from flexicon.code.BaseOperations import BaseOperations
from flexicon.code.PythonicWrapper import PythonicWrapper
from flexicon.code.Shared.collection_membership import Members
from flexicon.code.Shared.wrapper_base import LCMObjectWrapper


class FakeObject:
    """A pythonnet proxy: identity is per proxy, the HVO is the object."""

    def __init__(self, hvo):
        self.Hvo = hvo

    def proxy(self):
        """Another proxy for the same LCM object."""
        return FakeObject(self.Hvo)

    def __repr__(self):
        return f"FakeObject({self.Hvo})"


class FakeCollection:
    """liblcm collection surface: ToHvoArray, Count, iteration, Add, Remove,
    and for sequences an indexer, Insert and MoveTo. Remove and Contains
    match by proxy identity, as they do for a mismatched pythonnet proxy."""

    ORDERED = ("OS", "RS")

    def __init__(self, kind, hvos=()):
        self.kind = kind
        self.items = [FakeObject(h) for h in hvos]

    # -- read surface --
    def ToHvoArray(self):
        return tuple(o.Hvo for o in self.items)

    @property
    def Count(self):
        return len(self.items)

    def __iter__(self):
        return iter(list(self.items))

    def __getitem__(self, index):
        if self.kind not in self.ORDERED:
            raise TypeError("unordered LCM collections have no indexer")
        return self.items[index]

    # -- write surface --
    def Add(self, obj):
        self.items.append(obj)

    def Remove(self, obj):
        for i, item in enumerate(self.items):
            if item is obj:
                del self.items[i]
                return True
        return False

    def Insert(self, index, obj):
        if self.kind not in self.ORDERED:
            raise TypeError("unordered LCM collections have no Insert")
        self.items.insert(index, obj)

    def MoveTo(self, start, end, dest, dest_index):
        # liblcm: dest_index is in pre-removal coordinates.
        assert dest is self and start == end
        item = self.items[start]
        self.items.insert(dest_index, item)
        del self.items[start if dest_index > start else start + 1]

    def hvos(self):
        return list(self.ToHvoArray())


class FakeOwner:
    def __init__(self, **collections):
        for name, coll in collections.items():
            setattr(self, name, coll)


def _wrapper(obj):
    wrapper = LCMObjectWrapper.__new__(LCMObjectWrapper)
    wrapper._obj = obj
    return wrapper


# ---------------------------------------------------------------- OS --------


class TestOwningSequence:
    def test_index_of_finds_a_member_through_another_proxy(self):
        coll = FakeCollection("OS", [10, 20, 30])
        assert Members(coll, kind="OS").index_of(FakeObject(20)) == 1

    def test_index_of_accepts_an_hvo(self):
        coll = FakeCollection("OS", [10, 20, 30])
        assert Members(coll, kind="OS").index_of(30) == 2

    def test_index_of_unwraps_flexicon_wrappers(self):
        coll = FakeCollection("OS", [10, 20, 30])
        members = Members(coll, kind="OS")
        assert members.index_of(_wrapper(FakeObject(10))) == 0
        assert members.index_of(PythonicWrapper(FakeObject(20))) == 1

    def test_index_of_an_absent_object_is_minus_one(self):
        coll = FakeCollection("OS", [10, 20])
        assert Members(coll, kind="OS").index_of(FakeObject(99)) == -1

    def test_contains_is_true_only_for_members(self):
        members = Members(FakeCollection("OS", [10, 20]), kind="OS")
        assert members.contains(FakeObject(10)) is True
        assert members.contains(99) is False

    def test_get_returns_the_collections_own_proxy(self):
        coll = FakeCollection("OS", [10, 20])
        assert Members(coll, kind="OS").get(FakeObject(20)) is coll.items[1]

    def test_get_of_an_absent_object_is_none(self):
        coll = FakeCollection("OS", [10, 20])
        assert Members(coll, kind="OS").get(99) is None

    def test_require_returns_the_collections_own_proxy(self):
        coll = FakeCollection("OS", [10, 20])
        assert Members(coll, kind="OS").require(10) is coll.items[0]

    def test_require_of_an_absent_object_raises(self):
        coll = FakeCollection("OS", [10, 20])
        members = Members(coll, kind="OS", name="SensesOS")
        with pytest.raises(FP_ParameterError, match="not a member of SensesOS"):
            members.require(FakeObject(99))

    def test_remove_through_another_proxy_removes_the_member(self):
        coll = FakeCollection("OS", [10, 20, 30])
        Members(coll, kind="OS").remove(FakeObject(20))
        assert coll.hvos() == [10, 30]

    def test_remove_of_an_absent_object_raises_and_changes_nothing(self):
        coll = FakeCollection("OS", [10, 20])
        with pytest.raises(FP_ParameterError):
            Members(coll, kind="OS").remove(99)
        assert coll.hvos() == [10, 20]

    def test_add_appends(self):
        coll = FakeCollection("OS", [10])
        Members(coll, kind="OS").add(FakeObject(20))
        assert coll.hvos() == [10, 20]

    def test_insert_after_places_the_new_object_after_the_anchor(self):
        coll = FakeCollection("OS", [10, 20, 30])
        Members(coll, kind="OS").insert_after(FakeObject(10), FakeObject(99))
        assert coll.hvos() == [10, 99, 20, 30]

    def test_insert_after_an_absent_anchor_appends(self):
        coll = FakeCollection("OS", [10, 20])
        Members(coll, kind="OS").insert_after(FakeObject(55), FakeObject(99))
        assert coll.hvos() == [10, 20, 99]

    def test_move_to_moves_a_member_forward(self):
        coll = FakeCollection("OS", [10, 20, 30, 40])
        Members(coll, kind="OS").move_to(FakeObject(10), 2)
        assert coll.hvos() == [20, 30, 10, 40]

    def test_move_to_moves_a_member_backward(self):
        coll = FakeCollection("OS", [10, 20, 30, 40])
        Members(coll, kind="OS").move_to(40, 1)
        assert coll.hvos() == [10, 40, 20, 30]

    def test_move_to_the_current_index_changes_nothing(self):
        coll = FakeCollection("OS", [10, 20, 30])
        Members(coll, kind="OS").move_to(20, 1)
        assert coll.hvos() == [10, 20, 30]

    def test_move_to_an_absent_object_raises(self):
        coll = FakeCollection("OS", [10, 20])
        with pytest.raises(FP_ParameterError):
            Members(coll, kind="OS").move_to(99, 0)

    def test_move_to_an_out_of_range_index_raises(self):
        coll = FakeCollection("OS", [10, 20])
        with pytest.raises(IndexError):
            Members(coll, kind="OS").move_to(10, 2)
        assert coll.hvos() == [10, 20]


# ---------------------------------------------------------------- OC --------


class TestOwningCollection:
    def test_get_returns_the_collections_own_proxy_without_an_indexer(self):
        coll = FakeCollection("OC", [10, 20, 30])
        assert Members(coll, kind="OC").get(FakeObject(30)) is coll.items[2]

    def test_remove_through_another_proxy_removes_the_member(self):
        coll = FakeCollection("OC", [10, 20])
        Members(coll, kind="OC").remove(FakeObject(10))
        assert coll.hvos() == [20]

    def test_remove_of_an_absent_object_raises(self):
        coll = FakeCollection("OC", [10])
        with pytest.raises(FP_ParameterError, match="not a member of ChartsOC"):
            Members(coll, kind="OC", name="ChartsOC").remove(FakeObject(99))
        assert coll.hvos() == [10]

    def test_insert_after_is_refused_on_an_unordered_collection(self):
        coll = FakeCollection("OC", [10])
        with pytest.raises(FP_ParameterError):
            Members(coll, kind="OC").insert_after(10, FakeObject(99))


# ---------------------------------------------------------------- RS --------


class TestReferenceSequence:
    def test_add_appends_a_duplicate(self):
        coll = FakeCollection("RS", [10, 20])
        Members(coll, kind="RS").add(FakeObject(10))
        assert coll.hvos() == [10, 20, 10]

    def test_remove_through_another_proxy_removes_one_occurrence(self):
        coll = FakeCollection("RS", [10, 20, 10])
        Members(coll, kind="RS").remove(FakeObject(10))
        assert coll.hvos() == [20, 10]

    def test_remove_of_an_absent_object_is_a_no_op(self):
        coll = FakeCollection("RS", [10, 20])
        Members(coll, kind="RS").remove(99)
        assert coll.hvos() == [10, 20]

    def test_insert_after_places_the_reference_after_the_anchor(self):
        coll = FakeCollection("RS", [10, 20])
        Members(coll, kind="RS").insert_after(10, FakeObject(99))
        assert coll.hvos() == [10, 99, 20]


# ---------------------------------------------------------------- RC --------


class TestReferenceCollection:
    def test_add_of_a_present_member_through_another_proxy_is_a_no_op(self):
        coll = FakeCollection("RC", [10, 20])
        Members(coll, kind="RC").add(FakeObject(20))
        assert coll.hvos() == [10, 20]

    def test_add_of_a_new_member_adds_it(self):
        coll = FakeCollection("RC", [10])
        Members(coll, kind="RC").add(_wrapper(FakeObject(20)))
        assert coll.hvos() == [10, 20]

    def test_remove_through_another_proxy_removes_the_member(self):
        coll = FakeCollection("RC", [10, 20])
        Members(coll, kind="RC").remove(PythonicWrapper(FakeObject(20)))
        assert coll.hvos() == [10]

    def test_remove_of_an_absent_object_is_a_no_op(self):
        coll = FakeCollection("RC", [10])
        Members(coll, kind="RC").remove(FakeObject(99))
        assert coll.hvos() == [10]

    def test_contains_through_another_proxy(self):
        members = Members(FakeCollection("RC", [10, 20]), kind="RC")
        assert members.contains(FakeObject(20)) is True
        assert members.contains(FakeObject(30)) is False


# ------------------------------------------------------ arguments -----------


class TestArguments:
    def test_an_unknown_kind_is_refused(self):
        with pytest.raises(FP_ParameterError):
            Members(FakeCollection("OS"), kind="RA")

    def test_add_refuses_a_bare_hvo(self):
        coll = FakeCollection("RC", [10])
        with pytest.raises(FP_ParameterError):
            Members(coll, kind="RC").add(20)
        assert coll.hvos() == [10]

    @pytest.mark.parametrize("bad", [None, "SensesOS", 1.5, True])
    def test_lookup_refuses_values_that_are_not_objects_or_hvos(self, bad):
        with pytest.raises(FP_ParameterError):
            Members(FakeCollection("OS", [1]), kind="OS").contains(bad)


# ------------------------------------------------ BaseOperations ------------


class TestBaseOperationsAccessor:
    def _ops(self):
        return BaseOperations(project=None)

    def test_the_property_suffix_sets_the_kind(self):
        owner = FakeOwner(SensesOS=FakeCollection("OS", [10]),
                          SemanticDomainsRC=FakeCollection("RC", [10]))
        ops = self._ops()
        with pytest.raises(FP_ParameterError, match="SensesOS"):
            ops._Members(owner, "SensesOS").remove(99)
        ops._Members(owner, "SemanticDomainsRC").remove(99)  # RC: no-op
        assert owner.SemanticDomainsRC.hvos() == [10]

    def test_it_reads_the_collection_through_a_wrapper_owner(self):
        owner = FakeOwner(ExamplesOS=FakeCollection("OS", [10, 20]))
        members = self._ops()._Members(_wrapper(owner), "ExamplesOS")
        assert members.index_of(20) == 1

    def test_a_property_without_a_collection_suffix_is_refused(self):
        owner = FakeOwner(MorphoSyntaxAnalysisRA=FakeObject(5))
        with pytest.raises(FP_ParameterError):
            self._ops()._Members(owner, "MorphoSyntaxAnalysisRA")
