#
#   test_issue968_wrapper_setattr_offline.py
#
#   Offline regression tests for issue #968: assigning an LCM property on
#   an LCMObjectWrapper must write through to the LCM object, not create a
#   shadowing Python attribute on the wrapper.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

"""
Issue #968 -- LCMObjectWrapper assignment must not shadow LCM properties.

Plain stand-in classes are used instead of MagicMock: a MagicMock reports
every attribute as present, which would hide the known/unknown distinction.
"""

import pytest

import flexicon.code.Shared.wrapper_base as wrapper_base
from flexicon.code.Shared.wrapper_base import LCMObjectWrapper
from flexicon.code.Grammar.adhoc_prohibition import AdhocProhibition


class _FakeBase:
    """Stands in for a base interface (e.g. IMoAdhocProhib)."""

    ClassName = "MoMorphAdhocProhib"

    def __init__(self):
        self.Hvo = 4242
        self.Disabled = False
        self._readonly = "fixed"

    @property
    def Guid(self):
        return self._readonly


class _FakeConcrete:
    """Stands in for the concrete interface cast of the same object."""

    def __init__(self, base):
        object.__setattr__(self, "_base", base)
        self.Adjacency = 0

    # Delegate base members, as a pythonnet interface cast would: the cast
    # and the base reference are views of one underlying object.
    def __getattr__(self, name):
        return getattr(object.__getattribute__(self, "_base"), name)

    def __setattr__(self, name, value):
        if name in self.__dict__ or not hasattr(self._base, name):
            object.__setattr__(self, name, value)
        else:
            setattr(self._base, name, value)


@pytest.fixture
def wrapped(monkeypatch):
    base = _FakeBase()
    conc = _FakeConcrete(base)
    monkeypatch.setattr(wrapper_base, "concrete", lambda obj: conc)
    return LCMObjectWrapper(base), base, conc


class TestIssue968WrapperSetattr:
    def test_concrete_property_assignment_writes_through(self, wrapped):
        w, base, conc = wrapped
        w.Adjacency = 2
        assert conc.Adjacency == 2
        assert "Adjacency" not in w.__dict__
        # A fresh wrapper on the same object sees the write.
        assert LCMObjectWrapper(base).Adjacency == 2

    def test_base_property_assignment_writes_through(self, wrapped):
        w, base, conc = wrapped
        w.Disabled = True
        assert base.Disabled is True
        assert "Disabled" not in w.__dict__

    def test_readonly_lcm_property_raises_and_does_not_shadow(self, wrapped):
        w, base, conc = wrapped
        with pytest.raises(AttributeError):
            w.Guid = "other"
        assert "Guid" not in w.__dict__
        assert w.Guid == "fixed"

    def test_unknown_public_name_raises_with_clear_message(self, wrapped):
        w, base, conc = wrapped
        with pytest.raises(AttributeError, match="lcm_object"):
            w.Adjecency = 2  # typo
        assert "Adjecency" not in w.__dict__
        assert not hasattr(conc, "Adjecency")
        assert not hasattr(base, "Adjecency")

    def test_private_names_still_set_on_wrapper(self, wrapped):
        w, base, conc = wrapped
        w._cache = {"x": 1}
        assert w.__dict__["_cache"] == {"x": 1}
        assert not hasattr(base, "_cache")

    def test_wrapper_property_without_setter_raises(self, wrapped):
        w, base, conc = wrapped
        with pytest.raises(AttributeError):
            w.lcm_object = object()
        assert w.lcm_object is base

    def test_subclass_property_without_setter_raises(self, monkeypatch):
        base = _FakeBase()
        conc = _FakeConcrete(base)
        monkeypatch.setattr(wrapper_base, "concrete", lambda obj: conc)
        w = AdhocProhibition(base)
        with pytest.raises(AttributeError):
            w.adjacency = 2
        assert conc.Adjacency == 0
        # The LCM name on the subclass wrapper writes through.
        w.Adjacency = 1
        assert conc.Adjacency == 1
