#
#   test_issue998_feature_spec_guid_offline.py
#
#   Offline coverage for issue #998: C4 feature-spec row GUIDs on read/apply.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

from types import SimpleNamespace
from unittest.mock import MagicMock

from flexicon.code.BaseOperations import BaseOperations
from flexicon.code.Shared import feature_struc_utils


def test_parse_c4_closed_spec_legacy_string():
    val, spec = BaseOperations._ParseC4ClosedSpecValue("abc-val-guid")
    assert val == "abc-val-guid"
    assert spec is None


def test_parse_c4_closed_spec_envelope():
    val, spec = BaseOperations._ParseC4ClosedSpecValue({
        "ValueGuid": "v", "SpecGuid": "s",
    })
    assert val == "v"
    assert spec == "s"


def test_c4_nested_vs_closed_dict_discrimination():
    assert BaseOperations._C4SpecValueIsNestedStruct({"specs": {}}) is True
    assert BaseOperations._C4SpecValueIsNestedStruct({
        "ValueGuid": "v", "SpecGuid": "s",
    }) is False


def test_c4_to_spec_strips_closed_envelope():
    c4 = {
        "TypeGuid": None,
        "specs": {
            "feat": {"ValueGuid": "val-guid", "SpecGuid": "spec-guid"},
        },
    }
    assert feature_struc_utils.c4_to_feat_struc_spec(c4) == {"feat": "val-guid"}


class _NullContext:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def test_apply_c4_closed_spec_passes_spec_guid_to_create_with_guid():
    ops = BaseOperations.__new__(BaseOperations)
    ops.project = SimpleNamespace(project=SimpleNamespace())

    struct = SimpleNamespace(
        ClassName="FsFeatStruc",
        TypeRA=None,
        FeatureSpecsOC=MagicMock(),
    )
    struct.FeatureSpecsOC.__iter__ = lambda self: iter(())

    feat_obj = SimpleNamespace(Guid="11111111-1111-1111-1111-111111111111")
    val_obj = SimpleNamespace(Guid="22222222-2222-2222-2222-222222222222")
    ops._ResolveFsByGuid = lambda guid, kind=None: {
        str(feat_obj.Guid).lower(): feat_obj,
        str(val_obj.Guid).lower(): val_obj,
    }.get(str(guid).lower(), None)

    created_args = []
    ops._CreateWithGuid = lambda factory, guid=None, kind=None: (
        created_args.append((guid, kind))
        or SimpleNamespace(ClassName="FsClosedValue", Guid=guid or "minted")
    )
    ops._CastFsClosedValue = lambda obj: obj
    ops._TransactionCM = lambda label: _NullContext()

    spec_guid = "33333333-3333-3333-3333-333333333333"
    ops._ApplyFeatureStrucSpecMap(
        struct,
        {
            "TypeGuid": None,
            "specs": {
                str(feat_obj.Guid): {
                    "ValueGuid": str(val_obj.Guid),
                    "SpecGuid": spec_guid,
                },
            },
        },
        "raise",
        "TEST",
        MagicMock(),
    )

    assert created_args == [(spec_guid, "closed feature spec")]