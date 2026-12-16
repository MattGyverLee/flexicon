"""
Offline regression tests for HierarchicalImporter issue #978.

With ``DependencyConfig(skip_existing=False)``, a re-import of an entry
already in the target must not create duplicate alternate forms,
pronunciations, or etymologies. That requires the importer to pass each
source GUID into Operations ``Create`` so the LCM object is findable on
the next run (#973 pattern extended to allomorphs / pronunciations /
etymologies).

Platform: Python.NET, FieldWorks 9+ (offline)
Copyright (c) 2026 the flexicon contributors.
"""

import unittest

from flexicon.sync.dependency_resolver import DependencyConfig
from flexicon.sync.tests.test_importer_972_973 import TestSourceGuidsKept973

_CONFIG_SKIP_EXISTING_FALSE = DependencyConfig(skip_existing=False)


class TestGuidLessChildren978(TestSourceGuidsKept973):
    def test_skip_existing_false_second_run_creates_no_guided_children(self):
        """Before #978: af1/pr1/et1 were created with new GUIDs, so run 2
        created them again under the entry already in the target."""
        imp = self._first_import()
        # Lexeme form is merged onto the entry, not created via Create(guid=), but
        # must still be findable by GUID on a re-run (as in a real project).
        target_entry = imp.target_project.Object("e1")
        self.target_objects["lf-e1"] = target_entry.LexemeFormOA
        before_allo = len(self.targets.created_of("Allomorphs"))
        before_pron = len(self.targets.created_of("Pronunciations"))
        before_etym = len(self.targets.created_of("Etymology"))

        result = imp.import_with_dependencies("LexEntry", ["e1"], config=_CONFIG_SKIP_EXISTING_FALSE)

        self.assertEqual(result.num_errors, 0, [e.error_message for e in result.errors])
        self.assertEqual(len(self.targets.created_of("Allomorphs")), before_allo)
        self.assertEqual(len(self.targets.created_of("Pronunciations")), before_pron)
        self.assertEqual(len(self.targets.created_of("Etymology")), before_etym)


if __name__ == "__main__":
    unittest.main()