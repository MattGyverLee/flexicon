"""Offline tests: import paths attach per-create translation Guid remaps (#1078)."""

import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from flexicon.sync.selective_import import SelectiveImport


REMAP = {
    "aaaaaaaa-1111-1111-1111-111111111111": "bbbbbbbb-2222-2222-2222-222222222222",
}


class TestSelectiveImportCreateSyncChangeDetails1078(unittest.TestCase):
    def test_import_new_objects_create_details_include_replacements(self):
        source, target = Mock(writeEnabled=True), Mock(writeEnabled=True)
        importer = SelectiveImport(source, target)
        importer.merger.create_object = Mock(return_value=Mock())
        importer.merger.details_for_last_translation_guid_replacements = Mock(
            return_value={"translation_guid_replacements": REMAP}
        )
        importer.merger.GetTranslationGuidReplacements = Mock(return_value=REMAP)
        importer.validator.validate_before_create = Mock()
        importer._get_operations = Mock(return_value=Mock())
        importer._exists_in_target = Mock(return_value=False)
        source.Allomorph = [SimpleNamespace(Guid="00000000-0000-0000-0000-000000000001")]

        result = importer.import_new_objects(
            "Allomorph",
            validate_references=False,
        )

        create = [c for c in result.changes if c.operation == "create"][0]
        self.assertEqual(create.details["translation_guid_replacements"], REMAP)

    def test_import_by_filter_create_details_include_replacements(self):
        source, target = Mock(writeEnabled=True), Mock(writeEnabled=True)
        importer = SelectiveImport(source, target)
        obj = SimpleNamespace(Guid="00000000-0000-0000-0000-000000000001")
        importer.merger.create_object = Mock(return_value=Mock())
        importer.merger.details_for_last_translation_guid_replacements = Mock(
            return_value={"translation_guid_replacements": REMAP}
        )
        importer.merger.GetTranslationGuidReplacements = Mock(return_value=REMAP)
        importer._get_operations = Mock(return_value=Mock(GetAll=Mock(return_value=[obj])))
        importer._exists_in_target = Mock(return_value=False)

        result = importer.import_by_filter("Allomorph", lambda o: True, validate_references=False)

        create = [c for c in result.changes if c.operation == "create"][0]
        self.assertEqual(create.details["translation_guid_replacements"], REMAP)


if __name__ == "__main__":
    unittest.main()