#
#   test_hierarchical_importer_live.py
#
#   Live verification for issue #892: HierarchicalImporter must construct
#   and resolve source objects through project.Object(guid) against real
#   LCM projects.
#
#   Both projects are tempdir sandboxes (Sena 3 as source, Target as
#   destination); no real project is touched.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

from flexicon.sync import HierarchicalImporter
from flexicon.sync.dependency_resolver import DependencyConfig

pytestmark = pytest.mark.requires_live_project


class TestHierarchicalImporterLive:
    @pytest.mark.live_phase("HierarchicalImporter", "read")
    def test_construct_and_dry_run_resolves_real_entry(self, sena3_sandbox, target_sandbox):
        """
        Construction works on real projects and a dry run resolves a real
        source entry through project.Object(guid) and the real resolver.

        The non-dry-run create path is deliberately NOT asserted here: it
        currently fails inside MergeOperations.create_object (an
        IMoMorphType is passed where LexEntry.Create wants a string) --
        tracked in #932.
        """
        importer = HierarchicalImporter(sena3_sandbox, target_sandbox)

        entry = next(iter(sena3_sandbox.LexEntry.GetAll()))
        guid = str(entry.Guid)
        assert not importer._exists_in_target(guid)

        config = DependencyConfig(include_owned=False, resolve_references=False)
        result = importer.import_with_dependencies(
            "LexEntry", [guid], config=config, validate_references=False, dry_run=True
        )

        assert result.num_errors == 0, [e.error_message for e in result.errors]
        assert result.num_would_create == 1  # dry run: counted, nothing written (#934)
        assert result.num_skipped == 0
        assert not importer._exists_in_target(guid)

    @pytest.mark.live_phase("HierarchicalImporter", "read")
    def test_missing_guid_reports_error(self, sena3_sandbox, target_sandbox):
        importer = HierarchicalImporter(sena3_sandbox, target_sandbox)
        result = importer.import_with_dependencies(
            "LexEntry", ["00000000-0000-0000-0000-000000000001"], validate_references=False
        )
        assert result.num_errors == 1
        assert result.errors[0].operation == "resolve"
