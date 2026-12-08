#
#   test_issue618_resolver_type_check.py
#
#   Issue #618: Operations resolvers used to return any non-int argument
#   unchanged, so a wrong-type caller (a str, a list, a float) got a raw
#   AttributeError deep inside the method instead of an FP_ParameterError.
#   The shared root was BaseOperations._GetObject; per-class resolvers had
#   the same shape (issue #600 / WordformOperations.__ResolveWordform is
#   the model).
#
#   The private resolvers are gone (every one is now _Resolve, covered by
#   test_object_resolution.py); this checks the public methods that used to
#   resolve inline. The live counterpart is
#   test_issue618_resolver_type_check_live.py.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import importlib
from types import SimpleNamespace

import pytest

from flexicon.code.exceptions import FP_ParameterError
from flexicon.code.BaseOperations import BaseOperations
from flexicon.code.Shared.arg_checks import is_non_lcm_value, require_lcm_object
from flexicon.code.Shared.wrapper_base import LCMObjectWrapper

WRONG_TYPE_ARGS = [
    pytest.param("not-an-object", id="str"),
    pytest.param(["a", "list"], id="list"),
    pytest.param(1.5, id="float"),
    pytest.param({"k": "v"}, id="dict"),
    pytest.param(b"bytes", id="bytes"),
    pytest.param(None, id="None"),
]


# Public methods that resolve their object-or-HVO argument inline (no
# separate private resolver). (module, class, method, call) where call
# builds the argument list around the wrong-type value ``bad``.
_STUB = SimpleNamespace(Hvo=1, MediaFilesOS=[], FeaturesOC=[])
PUBLIC_INLINE = [
    ("Grammar.InflectionFeatureOperations", "InflectionFeatureOperations", "GetFeatures", lambda b: (b,)),
    ("Grammar.InflectionFeatureOperations", "InflectionFeatureOperations", "GetFeatureConstraints", lambda b: (b,)),
    ("Lexicon.ExampleOperations", "ExampleOperations", "RemoveMediaFile", lambda b: (_STUB, b)),
    ("Lexicon.PronunciationOperations", "PronunciationOperations", "RemoveMediaFile", lambda b: (_STUB, b)),
    ("TextsWords.SegmentOperations", "SegmentOperations", "GetGloss", lambda b: (b,)),
    ("Shared.MediaOperations", "MediaOperations", "Delete", lambda b: (b,)),
    ("Shared.MediaOperations", "MediaOperations", "Duplicate", lambda b: (b,)),
    ("Shared.MediaOperations", "MediaOperations", "GetInternalPath", lambda b: (b,)),
    ("Shared.MediaOperations", "MediaOperations", "GetExternalPath", lambda b: (b,)),
    ("Shared.MediaOperations", "MediaOperations", "SetInternalPath", lambda b: (b, "x")),
    ("Shared.MediaOperations", "MediaOperations", "RenameMediaFile", lambda b: (b, "x.wav")),
    ("Shared.MediaOperations", "MediaOperations", "GetLabel", lambda b: (b,)),
    ("Shared.MediaOperations", "MediaOperations", "SetLabel", lambda b: (b, "x")),
    ("Shared.MediaOperations", "MediaOperations", "GetMediaType", lambda b: (b,)),
    ("Shared.MediaOperations", "MediaOperations", "GetOwners", lambda b: (b,)),
    ("Shared.MediaOperations", "MediaOperations", "GetGuid", lambda b: (b,)),
]


@pytest.mark.parametrize("module_name,class_name,method,call", PUBLIC_INLINE)
@pytest.mark.parametrize("bad", WRONG_TYPE_ARGS[:4])
def test_public_inline_resolver_wrong_type_raises_parameter_error(
    module_name, class_name, method, call, bad
):
    """Public methods with an inline int-or-object resolve also reject wrong types."""
    ops = _make_ops(module_name, class_name)
    with pytest.raises(FP_ParameterError):
        getattr(ops, method)(*call(bad))


class _Project:
    """Minimal project stand-in: Object(hvo) returns a marker stub."""

    writeEnabled = True

    def __init__(self):
        self.object_calls = []

    def Object(self, hvo):
        self.object_calls.append(hvo)
        return SimpleNamespace(Hvo=hvo)


def _make_ops(module_name, class_name):
    mod = importlib.import_module("flexicon.code." + module_name)
    cls = getattr(mod, class_name)
    ops = object.__new__(cls)
    ops.project = _Project()
    return ops


class TestResolveSharedResolver:
    """BaseOperations._Resolve(x, "CmObject"): the shared root of #618.

    It replaced ``_GetObject`` (decision record
    docs/decisions/02-typed-object-resolution.md).
    """

    def _ops(self):
        ops = object.__new__(BaseOperations)
        ops.project = _Project()
        return ops

    @pytest.mark.parametrize("bad", WRONG_TYPE_ARGS)
    def test_wrong_type_raises_parameter_error_naming_expected(self, bad):
        ops = self._ops()
        with pytest.raises(FP_ParameterError, match="Expected a CmObject"):
            ops._Resolve(bad, "CmObject")

    def test_error_names_the_offending_value(self):
        with pytest.raises(FP_ParameterError, match="oops"):
            self._ops()._Resolve("oops", "CmObject")

    def test_int_hvo_still_resolves_through_project(self):
        ops = self._ops()
        calls = ops.project.object_calls

        def _object(hvo):
            calls.append(hvo)
            return SimpleNamespace(Hvo=hvo, ClassName="LexSense")

        ops.project.Object = _object
        obj = ops._Resolve(1234, "CmObject")
        assert calls == [1234]
        assert obj.Hvo == 1234

    def test_lcm_object_still_returned_unchanged(self):
        ops = self._ops()
        stub = SimpleNamespace(Hvo=7, ClassName="LexSense")
        assert ops._Resolve(stub, "CmObject") is stub
        assert ops.project.object_calls == []

    def test_wrapper_is_unwrapped_to_the_raw_object(self):
        ops = self._ops()
        stub = SimpleNamespace(Hvo=7, ClassName="LexSense")
        assert ops._Resolve(LCMObjectWrapper(stub), "CmObject") is stub


class TestArgChecksHelper:
    def test_require_returns_object_identity(self):
        stub = SimpleNamespace(Hvo=1)
        assert require_lcm_object(stub, "X") is stub

    @pytest.mark.parametrize("bad", ["s", [1], 1.5, {}, (), b"b", None, {1}])
    def test_require_rejects_builtins_and_none(self, bad):
        with pytest.raises(FP_ParameterError, match="Expected IFoo object"):
            require_lcm_object(bad, "IFoo")
        assert is_non_lcm_value(bad)

    def test_is_non_lcm_value_false_for_objects(self):
        assert not is_non_lcm_value(SimpleNamespace())
