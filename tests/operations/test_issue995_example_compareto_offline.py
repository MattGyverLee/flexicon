#
#   test_issue995_example_compareto_offline.py
#
#   ExampleOperations.CompareTo flags translation rows that differ only by
#   GUID (#995). Uses fake items via GetSyncableProperties monkeypatch.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

G1 = "aaaaaaaa-0000-0000-0000-000000000001"
G2 = "bbbbbbbb-0000-0000-0000-000000000002"
TYPE = "11111111-1111-1111-1111-111111111111"


def _row(guid, text="same", type_guid=TYPE):
    return {
        "Guid": guid,
        "Translation": {"en": text},
        "TypeRA": type_guid,
    }


def _ops(monkeypatch, props_a, props_b):
    from flexicon.code.Lexicon.ExampleOperations import ExampleOperations

    item_a, item_b = object(), object()
    props_by_item = {id(item_a): props_a, id(item_b): props_b}
    ops = ExampleOperations(object())

    def _fake_get(self, item):
        return props_by_item[id(item)]

    monkeypatch.setattr(ExampleOperations, "GetSyncableProperties", _fake_get)
    return ops, item_a, item_b


class TestExampleCompareToGuidOnlyTranslations:
    def test_translation_guid_only_difference_is_flagged(self, monkeypatch):
        rows_a = [_row(G1)]
        rows_b = [_row(G2)]
        base = {"Example": {"en": "ex"}, "Reference": {}}
        ops, item_a, item_b = _ops(
            monkeypatch,
            {**base, "TranslationsOC": rows_a},
            {**base, "TranslationsOC": rows_b},
        )

        is_diff, differences = ops.CompareTo(item_a, item_b)

        assert is_diff is True
        assert "TranslationsOC" in differences
        assert differences.guid_only_keys == ("TranslationsOC",)
        unpacked = list(differences.items())
        assert all(len(pair) == 2 for _, pair in unpacked)

    def test_translation_text_difference_is_not_guid_only(self, monkeypatch):
        rows_a = [_row(G1, text="one")]
        rows_b = [_row(G1, text="two")]
        base = {"Example": {"en": "ex"}, "Reference": {}}
        ops, item_a, item_b = _ops(
            monkeypatch,
            {**base, "TranslationsOC": rows_a},
            {**base, "TranslationsOC": rows_b},
        )

        is_diff, differences = ops.CompareTo(item_a, item_b)

        assert is_diff is True
        assert "TranslationsOC" in differences
        assert differences.guid_only_keys == ()

    def test_identical_examples_report_no_difference(self, monkeypatch):
        rows = [_row(G1)]
        props = {"Example": {"en": "ex"}, "Reference": {}, "TranslationsOC": rows}
        ops, item_a, item_b = _ops(monkeypatch, props, dict(props))

        is_diff, differences = ops.CompareTo(item_a, item_b)

        assert is_diff is False
        assert differences == {}

    def test_example_text_change_excludes_guid_only_flag(self, monkeypatch):
        rows_a = [_row(G1)]
        rows_b = [_row(G2)]
        ops, item_a, item_b = _ops(
            monkeypatch,
            {"Example": {"en": "a"}, "Reference": {}, "TranslationsOC": rows_a},
            {"Example": {"en": "b"}, "Reference": {}, "TranslationsOC": rows_b},
        )

        is_diff, differences = ops.CompareTo(item_a, item_b)

        assert is_diff is True
        assert "Example" in differences
        assert differences.guid_only_keys == ("TranslationsOC",)