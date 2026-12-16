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