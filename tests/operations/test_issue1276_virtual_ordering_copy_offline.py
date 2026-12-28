#
#   test_issue1276_virtual_ordering_copy_offline.py
#
#   Offline coverage for issue #1276 (umbrella): the VirtualOrdering copy
#   surface completion -- GetAll(source/field filters), self-describing
#   sync bag, Apply field-mismatch refusal + skipped-GUID return, and the
#   one-call CreateOrUpdate reproduce primitive.
#
#   Loaded via the stub-loader pattern (cf. test_issue448) so the logic
#   actually runs without clr/FieldWorks instead of skipping; the live
#   counterpart is test_issue1276_virtual_ordering_copy_live.py.
#
#   Platform: Python 3.8+
#   Copyright 2026
#

import importlib.util
import sys
import types
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock

import pytest

_STUB_PREFIXES = ("flexicon", "SIL", "System")

_VO_GUID = "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"
_SOURCE_GUID = "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb"
_MEMBER_A = "cccccccc-cccc-cccc-cccc-cccccccccccc"
_MEMBER_B = "dddddddd-dddd-dddd-dddd-dddddddddddd"
_MISSING = "00000000-0000-0000-0000-000000000099"


@pytest.fixture(autouse=True)
def _restore_stubbed_sys_modules():
    """Undo the loader's sys.modules stubs after every test (cf. #448/#476)."""
    saved = {
        n: m
        for n, m in sys.modules.items()
        if any(n == p or n.startswith(p + ".") for p in _STUB_PREFIXES)
    }
    try:
        yield
    finally:
        for name in [
            n
            for n in sys.modules
            if any(n == p or n.startswith(p + ".") for p in _STUB_PREFIXES)
        ]:
            if name not in saved:
                del sys.modules[name]
        for name, module in saved.items():
            if sys.modules.get(name) is not module:
                sys.modules[name] = module


class _ItemsRS:
    """Minimal reference-sequence stand-in: ordered, Clear/Add/iterate."""

    def __init__(self, members=()):
        self._items = list(members)

    def __iter__(self):
        return iter(list(self._items))

    def Clear(self):
        self._items = []

    def Add(self, item):
        self._items.append(item)


def _guid_ns(value):
    return SimpleNamespace(__str__=lambda _self=None, v=value: v)


def _member(guid, hvo):
    # Guid as a plain string: _guid_str() str()s it either way.
    return SimpleNamespace(Guid=guid, Hvo=hvo)


def _make_vo(field="Subentries", members=(), hvo=10, source_hvo=42):
    return SimpleNamespace(
        Guid=_VO_GUID,
        Hvo=hvo,
        SourceRA=SimpleNamespace(Guid=_SOURCE_GUID, Hvo=source_hvo),
        Field=field,
        ItemsRS=_ItemsRS(members),
    )


def _load_ops():
    """Load VirtualOrderingOperations without flexicon package init or CLR."""
    exceptions = types.ModuleType("flexicon.code.exceptions")
    exceptions.FP_NullParameterError = type("FP_NullParameterError", (Exception,), {})
    exceptions.FP_ParameterError = type("FP_ParameterError", (Exception,), {})
    exceptions.FP_ReadOnlyError = type("FP_ReadOnlyError", (Exception,), {})

    base_ops = types.ModuleType("flexicon.code.BaseOperations")

    class _BaseOperations:
        def __init__(self, project):
            self.project = project

        def _EnsureWriteEnabled(self):
            if not getattr(self.project, "writeEnabled", False):
                raise exceptions.FP_ReadOnlyError()

        def _ValidateParam(self, value, name):
            if value is None:
                raise exceptions.FP_NullParameterError(name)

        def _Resolve(self, obj, expected, allow_none=False):
            return obj

        def _TransactionCM(self, _label):
            cm = MagicMock()
            cm.__enter__ = Mock(return_value=None)
            cm.__exit__ = Mock(return_value=False)
            return cm

        def _CreateWithGuid(self, factory, guid, _class_name):
            return SimpleNamespace(
                Guid=str(guid) if guid is not None else _VO_GUID,
                Hvo=99,
                SourceRA=None,
                Field=None,
                ItemsRS=_ItemsRS(),
            )

    base_ops.BaseOperations = _BaseOperations
    base_ops.OperationsMethod = lambda fn: fn
    # Identity: wrapper behaviour is covered by BaseOperations' own tests;
    # here GetAll's generator is materialized by the assertions.
    base_ops.wrap_enumerable = lambda fn: fn

    sil_lcm = types.ModuleType("SIL.LCModel")
    sil_lcm.IVirtualOrderingFactory = type("IVirtualOrderingFactory", (), {})
    sil_lcm.IVirtualOrderingRepository = type("IVirtualOrderingRepository", (), {})

    for name, module in {
        "flexicon": types.ModuleType("flexicon"),
        "flexicon.code": types.ModuleType("flexicon.code"),
        "flexicon.code.Shared": types.ModuleType("flexicon.code.Shared"),
        "flexicon.code.BaseOperations": base_ops,
        "flexicon.code.exceptions": exceptions,
        "SIL": types.ModuleType("SIL"),
        "SIL.LCModel": sil_lcm,
        "System": types.ModuleType("System"),
    }.items():
        sys.modules[name] = module

    path = (
        Path(__file__).resolve().parents[2]
        / "flexicon"
        / "code"
        / "Shared"
        / "VirtualOrderingOperations.py"
    )
    mod_name = "flexicon.code.Shared.VirtualOrderingOperations"
    spec = importlib.util.spec_from_file_location(mod_name, path)
    mod = importlib.util.module_from_spec(spec)
    mod.__package__ = "flexicon.code.Shared"
    sys.modules[mod_name] = mod
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod, exceptions


def _make_ops(mod, vos=()):
    project = MagicMock()
    project.writeEnabled = True
    repo = MagicMock()
    repo.AllInstances.return_value = list(vos)
    project.GetService.return_value = repo
    return mod.VirtualOrderingOperations(project), project


class TestGetAllFilters:
    def test_unfiltered_returns_everything(self):
        mod, _ = _load_ops()
        vos = [_make_vo(hvo=1), _make_vo(field="VisibleComplexFormBackRefs", hvo=2)]
        ops, _ = _make_ops(mod, vos)
        assert list(ops.GetAll()) == vos

    def test_filter_by_field(self):
        mod, _ = _load_ops()
        sub = _make_vo(hvo=1)
        back = _make_vo(field="VisibleComplexFormBackRefs", hvo=2)
        ops, _ = _make_ops(mod, [sub, back])
        assert list(ops.GetAll(field="Subentries")) == [sub]

    def test_filter_by_source_and_field(self):
        mod, _ = _load_ops()
        mine = _make_vo(hvo=1, source_hvo=42)
        other = _make_vo(hvo=2, source_hvo=43)
        ops, _ = _make_ops(mod, [mine, other])
        source = SimpleNamespace(Guid=_SOURCE_GUID, Hvo=42)
        assert list(ops.GetAll(source=source, field="Subentries")) == [mine]
        assert list(ops.GetAll(source=source, field="Nope")) == []

    def test_blank_field_rejected_eagerly(self):
        mod, exc = _load_ops()
        ops, _ = _make_ops(mod, [])
        # No iteration: validation must not hide inside the generator.
        with pytest.raises(exc.FP_ParameterError):
            ops.GetAll(field="  ")


class TestSyncBag:
    def test_bag_is_self_describing(self):
        mod, _ = _load_ops()
        vo = _make_vo(members=[_member(_MEMBER_A, 1), _member(_MEMBER_B, 2)])
        ops, _ = _make_ops(mod, [vo])
        assert ops.GetSyncableProperties(vo) == {
            "Guid": _VO_GUID,
            "SourceGuid": _SOURCE_GUID,
            "Field": "Subentries",
            "MemberGuids": [_MEMBER_A, _MEMBER_B],
        }

    def test_descriptor_skips_guidless_member_with_warning(self, caplog):
        mod, _ = _load_ops()
        vo = _make_vo(
            members=[_member(_MEMBER_A, 1), SimpleNamespace(Guid=None, Hvo=2)]
        )
        ops, _ = _make_ops(mod, [vo])
        with caplog.at_level("WARNING"):
            desc = ops.GetDescriptor(vo)
        assert desc["member_guids"] == [_MEMBER_A]
        assert "without a Guid" in caplog.text


class TestApplySyncableProperties:
    def _ops_with_members(self, mod, vo):
        ops, _ = _make_ops(mod, [vo])
        by_guid = {_MEMBER_A: _member(_MEMBER_A, 1), _MEMBER_B: _member(_MEMBER_B, 2)}

        def _resolve(guid, _expected):
            if guid in by_guid:
                return by_guid[guid]
            raise ValueError("missing")

        ops._Resolve = _resolve
        return ops

    def test_field_mismatch_refused_before_mutation(self):
        mod, exc = _load_ops()
        vo = _make_vo(members=[_member(_MEMBER_A, 1)])
        ops = self._ops_with_members(mod, vo)
        with pytest.raises(exc.FP_ParameterError):
            ops.ApplySyncableProperties(
                vo,
                {"Field": "VisibleComplexFormBackRefs", "MemberGuids": [_MEMBER_B]},
            )
        assert [m.Guid for m in vo.ItemsRS] == [_MEMBER_A]

    def test_returns_skipped_guids(self, caplog):
        mod, _ = _load_ops()
        vo = _make_vo()
        ops = self._ops_with_members(mod, vo)
        with caplog.at_level("WARNING"):
            skipped = ops.ApplySyncableProperties(
                vo, {"Field": "Subentries", "MemberGuids": [_MEMBER_B, _MISSING]}
            )
        assert skipped == [_MISSING]
        assert [m.Guid for m in vo.ItemsRS] == [_MEMBER_B]

    def test_duplicate_guids_deduped_preserving_order(self, caplog):
        mod, _ = _load_ops()
        vo = _make_vo()
        ops = self._ops_with_members(mod, vo)
        with caplog.at_level("WARNING"):
            skipped = ops.ApplySyncableProperties(
                vo, {"MemberGuids": [_MEMBER_B, _MEMBER_A, _MEMBER_B]}
            )
        assert skipped == []
        assert [m.Guid for m in vo.ItemsRS] == [_MEMBER_B, _MEMBER_A]
        assert "duplicate MemberGuid" in caplog.text

    def test_unchanged_order_is_noop_returning_empty(self):
        mod, _ = _load_ops()
        vo = _make_vo(members=[_member(_MEMBER_A, 1)])
        ops = self._ops_with_members(mod, vo)
        assert ops.ApplySyncableProperties(vo, {"MemberGuids": [_MEMBER_A]}) == []


class TestCreateOrUpdate:
    def _ops(self, mod, vos):
        ops, project = _make_ops(mod, vos)
        by_guid = {_MEMBER_A: _member(_MEMBER_A, 1), _MEMBER_B: _member(_MEMBER_B, 2)}

        def _resolve(obj, _expected, allow_none=False):
            if isinstance(obj, str) and obj in by_guid:
                return by_guid[obj]
            return obj

        ops._Resolve = _resolve
        return ops, project

    def test_creates_then_applies_members(self):
        mod, _ = _load_ops()
        ops, _ = self._ops(mod, [])
        source = SimpleNamespace(Guid=_SOURCE_GUID, Hvo=42)
        vo = ops.CreateOrUpdate(source, "Subentries", [_MEMBER_B, _MEMBER_A])
        assert vo.Field == "Subentries"
        assert vo.SourceRA is source
        assert [m.Guid for m in vo.ItemsRS] == [_MEMBER_B, _MEMBER_A]

    def test_updates_existing_row_instead_of_raising(self):
        mod, _ = _load_ops()
        existing = _make_vo(members=[_member(_MEMBER_A, 1)])
        ops, _ = self._ops(mod, [existing])
        source = SimpleNamespace(Guid=_SOURCE_GUID, Hvo=42)
        vo = ops.CreateOrUpdate(source, "Subentries", [_MEMBER_B])
        assert vo is existing
        assert [m.Guid for m in vo.ItemsRS] == [_MEMBER_B]

    def test_guid_pin_ignored_with_warning_on_existing(self, caplog):
        mod, _ = _load_ops()
        existing = _make_vo()
        ops, _ = self._ops(mod, [existing])
        source = SimpleNamespace(Guid=_SOURCE_GUID, Hvo=42)
        with caplog.at_level("WARNING"):
            vo = ops.CreateOrUpdate(source, "Subentries", guid=_MISSING)
        assert vo is existing
        assert "already exists" in caplog.text

    def test_none_members_leaves_sequence_untouched(self):
        mod, _ = _load_ops()
        existing = _make_vo(members=[_member(_MEMBER_A, 1)])
        ops, _ = self._ops(mod, [existing])
        source = SimpleNamespace(Guid=_SOURCE_GUID, Hvo=42)
        ops.CreateOrUpdate(source, "Subentries")
        assert [m.Guid for m in existing.ItemsRS] == [_MEMBER_A]

    def test_rejects_bad_member_guids_type(self):
        mod, exc = _load_ops()
        ops, _ = self._ops(mod, [])
        source = SimpleNamespace(Guid=_SOURCE_GUID, Hvo=42)
        with pytest.raises(exc.FP_ParameterError):
            ops.CreateOrUpdate(source, "Subentries", member_guids=_MEMBER_A)
