#
#   test_issue1007_compareto_differences_contract.py
#
#   CompareTo differences stay {prop: (v1, v2)}; guid-only metadata is
#   on CompareToDifferences.guid_only_keys (#1007).
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

from flexicon.code.Shared.compare_to import CompareToDifferences


class TestCompareToDifferencesContract:
    def test_items_unpack_as_value_pairs(self):
        diff = CompareToDifferences(Example=({"en": "a"}, {"en": "b"}))
        for name, (left, right) in diff.items():
            assert name == "Example"
            assert left == {"en": "a"}
            assert right == {"en": "b"}

    def test_plain_dict_behavior_when_no_guid_only_keys(self):
        diff = CompareToDifferences()
        assert diff.guid_only_keys == ()
        assert diff == {}

    def test_no_magic_keys_in_mapping(self):
        diff = CompareToDifferences(TranslationsOC=([], []))
        diff.guid_only_keys = ("TranslationsOC",)
        assert "__guid_only_keys__" not in diff
        assert set(diff.keys()) == {"TranslationsOC"}


class TestDiffEngineSkipsGuidOnlyDetailLines:
    def test_guid_only_property_omitted_from_details(self):
        from flexicon.sync.diff import DiffEngine

        class _Ops:
            def CompareTo(self, item1, item2, ops1=None, ops2=None):
                diff = CompareToDifferences(
                    Example=({"en": "a"}, {"en": "b"}),
                    TranslationsOC=([{"Guid": "g1"}], [{"Guid": "g2"}]),
                )
                diff.guid_only_keys = ("TranslationsOC",)
                return True, diff

        engine = DiffEngine()
        modified, details = engine._compare_objects(
            object(),
            object(),
            _Ops(),
            _Ops(),
            object(),
            object(),
        )
        assert modified is True
        assert "Example" in details
        assert "TranslationsOC" not in details