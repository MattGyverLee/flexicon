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


def compareto_has_substantive_differences(differences) -> bool:
    """True when CompareTo reports a property outside ``guid_only_keys`` (#1082)."""
    if not differences:
        return False
    guid_only = getattr(differences, "guid_only_keys", ())
    return any(prop not in guid_only for prop in differences)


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