# -*- coding: utf-8 -*-
#
#   flexicon.code.Shared.compare_to
#
#   Helpers for CompareTo() difference payloads.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#


def multistring_equal_under_ws_map(val1, val2, ws_map):
    """True when two multistring dicts match after mapping source ws Ids (#1076)."""
    if not ws_map:
        return False
    if not isinstance(val1, dict) or not isinstance(val2, dict):
        return False
    return {ws_map.get(k, k): v for k, v in val1.items()} == val2


def translations_oc_equal_under_ws_map(rows1, rows2, ws_map):
    """True when translation rows match modulo per-row ``Translation`` ws keys."""
    if rows1 == rows2:
        return True
    if not isinstance(rows1, list) or not isinstance(rows2, list):
        return False
    if len(rows1) != len(rows2):
        return False
    for left, right in zip(rows1, rows2):
        if not isinstance(left, dict) or not isinstance(right, dict):
            return False
        if {k: v for k, v in left.items() if k != "Translation"} != {
            k: v for k, v in right.items() if k != "Translation"
        }:
            return False
        if not multistring_equal_under_ws_map(
            left.get("Translation") or {},
            right.get("Translation") or {},
            ws_map,
        ):
            return False
    return True


def compareto_difference_suppressed_by_ws_map(prop, val1, val2, ws_map):
    """Whether a CompareTo property pair is equal under ``ws_map``."""
    if not ws_map:
        return False
    if prop == "TranslationsOC":
        return translations_oc_equal_under_ws_map(val1, val2, ws_map)
    if isinstance(val1, dict) and isinstance(val2, dict):
        return multistring_equal_under_ws_map(val1, val2, ws_map)
    return False


def apply_ws_map_to_compareto_differences(differences, ws_map):
    """Drop CompareTo entries that only differ by unmapped writing-system Ids."""
    if not ws_map or not differences:
        return
    guid_only = getattr(differences, "guid_only_keys", ())
    drop = [
        prop
        for prop, (val1, val2) in differences.items()
        if prop not in guid_only
        and compareto_difference_suppressed_by_ws_map(prop, val1, val2, ws_map)
    ]
    for prop in drop:
        del differences[prop]

def compareto_has_substantive_differences(differences) -> bool:
    """True when CompareTo reports a property outside ``guid_only_keys`` (#1082)."""
    if not differences:
        return False
    guid_only = getattr(differences, "guid_only_keys", ())
    return any(prop not in guid_only for prop in differences)


# Keys merge apply skips via ``merge_ops.NOT_COPIED`` (#941). Mirrored here
# to keep diff/merge CompareTo gates free of a circular import.
MERGE_NOT_COPIED = frozenset({"HomographNumber"})


def compareto_has_merge_actionable_differences(differences, target_ops) -> bool:
    """True when a merge or diff should treat CompareTo drift as MODIFIED (#1096).

    Extends #1082: ignore ``guid_only_keys`` and ``MERGE_NOT_COPIED`` keys that
    ``copy_properties`` will not apply, except on ``VariantOperations`` where
    owning-entry ``HomographNumber`` must remain actionable (#1037, #1086).
    """
    if not differences:
        return False
    guid_only = getattr(differences, "guid_only_keys", ())
    ignored = set(guid_only)
    if getattr(target_ops, "__class__", type(target_ops)).__name__ != "VariantOperations":
        ignored |= MERGE_NOT_COPIED
    return any(prop not in ignored for prop in differences)


def translation_rows_equal_modulo_guid(rows1, rows2):
    """True when two ``TranslationsOC`` payloads match except per-row ``Guid``."""
    if rows1 == rows2:
        return True
    if not isinstance(rows1, list) or not isinstance(rows2, list):
        return False
    if len(rows1) != len(rows2):
        return False
    for left, right in zip(rows1, rows2):
        if not isinstance(left, dict) or not isinstance(right, dict):
            return False
        if {k: v for k, v in left.items() if k != "Guid"} != {
            k: v for k, v in right.items() if k != "Guid"
        }:
            return False
    return True


class CompareToDifferences(dict):
    """
    Property-level differences from ``CompareTo()``: ``{name: (v1, v2)}``.

    Every key maps to a two-tuple so callers can safely use
    ``for name, (a, b) in differences.items()``.

    ``guid_only_keys`` names properties whose values differ only by nested
    GUIDs (cosmetic drift). Those properties remain in the dict for
    inspection; sync callers may ignore them when reporting or merging.
    """

    guid_only_keys = ()

    def __repr__(self):
        base = super().__repr__()
        if self.guid_only_keys:
            return f"{base[:-1]}, guid_only_keys={self.guid_only_keys!r}}}"
        return base