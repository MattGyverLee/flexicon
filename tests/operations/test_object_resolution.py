#
#   test_object_resolution.py
#
#   Offline behaviour of typed object resolution (decision record
#   docs/decisions/02-typed-object-resolution.md).
#
#   Everything goes through the module's interface: resolve(), unwrap(),
#   concrete(), typed_owner(), typed_elements(), with fake LCM objects, a
#   fake repo and a fake interface lookup. No FieldWorks needed.
#
#   Platform: Python 3.8+
#   Copyright 2026
#

import uuid

import pytest

from flexicon.code.exceptions import FP_ParameterError
from flexicon.code.PythonicWrapper import PythonicWrapper
from flexicon.code.Shared.object_resolution import (
    concrete,
    is_a,
    resolve,
    typed_elements,
    typed_owner,
    unwrap,
)
from flexicon.code.Shared.wrapper_base import LCMObjectWrapper


# ---- fakes --------------------------------------------------------------


class FakeInterface:
    """A fake concrete interface: calling it 'casts' (records the view)."""

    def __init__(self, obj):
        if not is_a(obj.ClassName, self.__class__.__name__[1:], INTERFACES):
            raise TypeError(f"object does not implement {type(self).__name__}")
        self.obj = obj

    def __getattr__(self, name):
        return getattr(self.obj, name)


class ICmObject(FakeInterface):
    pass


class ICmPossibility(ICmObject):
    pass


class IPartOfSpeech(ICmPossibility):
    pass


class ILexEntry(ICmObject):
    pass


class ILexSense(ICmObject):
    pass


class IFsFeatDefn(ICmObject):
    pass


class IFsClosedFeature(IFsFeatDefn):
    pass


class IFsComplexFeature(IFsFeatDefn):
    pass


_FAKE_INTERFACES = {cls.__name__[1:]: cls for cls in (
    ICmObject, ICmPossibility, IPartOfSpeech, ILexEntry, ILexSense,
    IFsFeatDefn, IFsClosedFeature, IFsComplexFeature)}


def INTERFACES(class_name):
    """The fake ClassName -> interface lookup."""
    return _FAKE_INTERFACES.get(class_name)


class FakeObj:
    def __init__(self, class_name, hvo, valid=True, owner=None):
        self.ClassName = class_name
        self.Hvo = hvo
        self.Guid = uuid.uuid5(uuid.NAMESPACE_OID, str(hvo))
        self.IsValidObject = valid
        self.Owner = owner


class FakeRepo:
    """``GetObject(hvo_or_guid)`` over a few objects; KeyError otherwise."""

    def __init__(self, *objects):
        self._by_key = {}
        for obj in objects:
            self._by_key[obj.Hvo] = obj
            self._by_key[str(obj.Guid).lower()] = obj

    def GetObject(self, key):
        if isinstance(key, int):
            return self._by_key[key]
        return self._by_key[str(key).lower()]


ENTRY = FakeObj("LexEntry", 101)
SENSE = FakeObj("LexSense", 102, owner=ENTRY)
POS = FakeObj("PartOfSpeech", 103)
CLOSED = FakeObj("FsClosedFeature", 104)
COMPLEX = FakeObj("FsComplexFeature", 105)
DELETED = FakeObj("LexEntry", 106, valid=False)
REPO = FakeRepo(ENTRY, SENSE, POS, CLOSED, COMPLEX, DELETED)


def _resolve(x, expected, allow_none=False):
    return resolve(x, expected, REPO, allow_none, interfaces=INTERFACES)


class _LcmWrapper(LCMObjectWrapper):
    pass


# ---- resolve: accepted inputs -------------------------------------------


@pytest.mark.parametrize("given", [
    pytest.param(ENTRY, id="object"),
    pytest.param(101, id="hvo"),
    pytest.param(str(ENTRY.Guid), id="guid-str"),
    pytest.param(str(ENTRY.Guid).upper(), id="guid-str-upper"),
    pytest.param("{" + str(ENTRY.Guid) + "}", id="guid-str-braces"),
    pytest.param(_LcmWrapper(ENTRY), id="lcm-wrapper"),
    pytest.param(PythonicWrapper(ENTRY), id="pythonic-wrapper"),
])
def test_resolve_accepts_every_input_shape(given):
    result = _resolve(given, "LexEntry")
    assert isinstance(result, ILexEntry)
    assert result.obj is ENTRY


def test_resolve_accepts_a_clr_guid():
    System = pytest.importorskip("System")
    result = _resolve(System.Guid(str(ENTRY.Guid)), "LexEntry")
    assert result.obj is ENTRY


def test_resolve_casts_to_the_concrete_interface_not_the_expected_one():
    result = _resolve(POS, "CmPossibility")
    assert type(result) is IPartOfSpeech


# ---- resolve: "is a" ----------------------------------------------------


@pytest.mark.parametrize("obj, expected", [
    (POS, "CmPossibility"),
    (POS, "CmObject"),
    (CLOSED, "FsFeatDefn"),
    (SENSE, ("LexEntry", "LexSense")),
    (ENTRY, ("LexEntry", "LexSense")),
])
def test_resolve_matches_subclasses_and_tuples(obj, expected):
    assert _resolve(obj, expected).obj is obj


@pytest.mark.parametrize("obj, expected", [
    (SENSE, "LexEntry"),
    (COMPLEX, "FsClosedFeature"),
    (FakeObj("CmPossibility", 1), "PartOfSpeech"),
    (POS, ("LexEntry", "LexSense")),
])
def test_resolve_rejects_a_wrong_type(obj, expected):
    with pytest.raises(FP_ParameterError, match=obj.ClassName):
        _resolve(obj, expected)


def test_resolve_rejects_a_wrong_type_given_by_hvo():
    with pytest.raises(FP_ParameterError, match="FsComplexFeature"):
        _resolve(105, "FsClosedFeature")


def test_resolve_rejects_a_class_with_no_interface():
    with pytest.raises(FP_ParameterError):
        _resolve(FakeObj("NoSuchClass", 1), "LexEntry")


def test_every_lcm_class_is_a_cmobject():
    unknown = FakeObj("NoSuchClass", 1)
    assert _resolve(unknown, "CmObject") is unknown
    assert _resolve(SENSE, "CmObject").obj is SENSE


# ---- resolve: errors ----------------------------------------------------


@pytest.mark.parametrize("given", [
    pytest.param(999, id="unknown-hvo"),
    pytest.param(str(uuid.uuid4()), id="unknown-guid"),
    pytest.param("noun", id="str-not-a-guid"),
    pytest.param("", id="empty-str"),
    pytest.param(1.5, id="float"),
    pytest.param([ENTRY], id="list"),
    pytest.param({"hvo": 101}, id="dict"),
    pytest.param(True, id="bool"),
    pytest.param(object(), id="non-lcm-object"),
    pytest.param(DELETED, id="deleted-object"),
    pytest.param(106, id="deleted-by-hvo"),
])
def test_resolve_raises_parameter_error(given):
    with pytest.raises(FP_ParameterError):
        _resolve(given, "LexEntry")


def test_resolve_none_raises_by_default():
    with pytest.raises(FP_ParameterError, match="None"):
        _resolve(None, "LexEntry")


def test_resolve_none_returns_none_when_allowed():
    assert _resolve(None, "LexEntry", allow_none=True) is None


def test_resolve_allow_none_still_checks_a_real_value():
    with pytest.raises(FP_ParameterError):
        _resolve(SENSE, "LexEntry", allow_none=True)


def test_resolve_unknown_hvo_message_names_the_hvo():
    with pytest.raises(FP_ParameterError, match="999"):
        _resolve(999, "LexEntry")


def test_concrete_is_total_when_the_interface_lookup_raises():
    def broken(class_name):
        raise RuntimeError("CLR namespace unavailable")

    assert concrete(ENTRY, broken) is ENTRY


def test_resolve_lets_an_attribute_error_from_the_lookup_propagate():
    class BrokenRepo:
        def GetObject(self, key):
            raise AttributeError("genuine coding mistake")

    with pytest.raises(AttributeError, match="genuine coding mistake"):
        resolve(101, "LexEntry", BrokenRepo(), interfaces=INTERFACES)


# ---- unwrap -------------------------------------------------------------


@pytest.mark.parametrize("given, expected", [
    (_LcmWrapper(ENTRY), ENTRY),
    (PythonicWrapper(ENTRY), ENTRY),
    (ENTRY, ENTRY),
    (101, 101),
    ("x", "x"),
    (None, None),
])
def test_unwrap(given, expected):
    assert unwrap(given) is expected


# ---- concrete (cast_to_concrete's implementation) -----------------------


def test_concrete_casts_to_the_concrete_interface():
    assert type(concrete(POS, INTERFACES)) is IPartOfSpeech


@pytest.mark.parametrize("given", [
    pytest.param(FakeObj("NoSuchClass", 1), id="unknown-class"),
    pytest.param(object(), id="no-classname"),
    pytest.param(None, id="none"),
    pytest.param(42, id="int"),
])
def test_concrete_is_total_and_returns_unrecognised_objects_unchanged(given):
    assert concrete(given, INTERFACES) is given


def test_concrete_returns_the_object_when_the_cast_fails():
    liar = FakeObj("LexEntry", 1)
    liar.ClassName = "LexEntry"

    def refusing(class_name):
        def interface(obj):
            raise TypeError("does not implement")
        return interface

    assert concrete(liar, refusing) is liar


# ---- typed_owner / typed_elements ---------------------------------------


def test_typed_owner_and_elements_are_total():
    assert typed_owner(None) is None
    assert typed_owner(ENTRY) is None
    assert typed_owner(object()) is None
    assert typed_elements(None) == []
    assert typed_elements([1, "x"]) == [1, "x"]
