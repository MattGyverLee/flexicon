"""
Offline tests for HierarchicalImporter (issue #892).

The class could never be constructed (it passed two arguments to
MergeOperations, which takes one), so none of its methods had ever run.
These tests use stand-in projects only; no FLEx project is opened.
"""

import unittest
from unittest.mock import Mock

from flexicon.sync import HierarchicalImporter
from flexicon.sync.dependency_graph import DependencyGraph, DependencyType, CircularDependencyError
from flexicon.sync.merge_ops import MergeOperations
from flexicon.sync.validation import ValidationError, ValidationIssue, ValidationResult, ValidationSeverity
from flexicon.code.Lexicon.LexEntryOperations import LexEntryOperations
from flexicon.code.Lexicon.SemanticDomainOperations import SemanticDomainOperations
from flexicon.sync.tests.ops_fakes import spec_ops
from flexicon.code.exceptions import FP_ParameterError


def _project(objects=None):
    """
    Stand-in project: writeEnabled, Object(guid) lookup over a dict.

    The LexEntry / SemanticDomains accessors are autospec'd from the real
    Operations classes: create_object refuses Operations classes it has no
    Create() strategy for (#926/#932), and a bare Mock is one of those.
    """
    objects = objects or {}
    p = Mock()
    p.writeEnabled = True
    p.Object = Mock(side_effect=lambda g: objects.get(g))
    p.LexEntry = spec_ops(LexEntryOperations)
    p.SemanticDomains = spec_ops(SemanticDomainOperations)
    return p


def _obj(guid):
    o = Mock()
    o.Guid = guid
    return o


class TestConstruction(unittest.TestCase):
    def test_construct_succeeds(self):
        """Reproduction from #892: construction must not raise TypeError."""
        imp = HierarchicalImporter(_project(), _project())
        self.assertIsInstance(imp.merger, MergeOperations)
        self.assertIsNotNone(imp.resolver)
        self.assertIsNotNone(imp.validator)

    def test_merger_bound_to_target(self):
        target = _project()
        imp = HierarchicalImporter(_project(), target)
        self.assertIs(imp.merger.target_project, target)

    def test_readonly_target_raises(self):
        target = _project()
        target.writeEnabled = False
        with self.assertRaises(RuntimeError):
            HierarchicalImporter(_project(), target)


class TestImportWithDependencies(unittest.TestCase):
    def _importer(self, source_objs=None, target_objs=None):
        src = _project(source_objs)
        tgt = _project(target_objs)
        return HierarchicalImporter(src, tgt), src, tgt

    def _stub_graph(self, imp, guids):
        def resolve(obj, object_type, config):
            g = DependencyGraph()
            for guid in guids:
                g.add_object(guid, object_type, _obj(guid))
            return g

        imp.resolver.resolve_dependencies = resolve

    def test_missing_source_object_recorded_as_error(self):
        imp, _, _ = self._importer()
        result = imp.import_with_dependencies("LexEntry", ["g1"], validate_references=False)
        self.assertEqual(result.num_errors, 1)
        self.assertEqual(result.errors[0].object_guid, "g1")

    def test_source_lookup_uses_project_object(self):
        """Object lookup goes through project.Object, not the ops class."""
        imp, src, _ = self._importer()
        imp.import_with_dependencies("LexEntry", ["g1"], validate_references=False)
        src.Object.assert_called_with("g1")

    def test_dry_run_counts_without_creating(self):
        imp, _, _ = self._importer(source_objs={"g1": _obj("g1")})
        self._stub_graph(imp, ["g1"])
        imp.merger.create_object = Mock()
        msgs = []
        result = imp.import_with_dependencies(
            "LexEntry", ["g1"], validate_references=False, dry_run=True, progress_callback=msgs.append
        )
        imp.merger.create_object.assert_not_called()
        # #934: counted as "would create", not as skipped.
        self.assertEqual(result.num_would_create, 1)
        self.assertEqual(result.num_skipped, 0)
        self.assertEqual(result.num_created, 0)
        self.assertEqual(result.num_errors, 0)
        self.assertIn("Would create (dry run): 1", result.summary())
        self.assertTrue(any("Dry run complete" in m for m in msgs))

    def test_real_import_creates_object(self):
        imp, _, _ = self._importer(source_objs={"g1": _obj("g1")})
        self._stub_graph(imp, ["g1"])
        imp.merger.create_object = Mock(return_value=_obj("new"))
        result = imp.import_with_dependencies("LexEntry", ["g1"], validate_references=False)
        imp.merger.create_object.assert_called_once()
        self.assertEqual(result.num_created, 1)
        self.assertEqual(result.changes[0].object_guid, "g1")

    def test_existing_in_target_is_skipped(self):
        imp, _, _ = self._importer(source_objs={"g1": _obj("g1")}, target_objs={"g1": _obj("g1")})
        self._stub_graph(imp, ["g1"])
        imp.merger.create_object = Mock()
        result = imp.import_with_dependencies("LexEntry", ["g1"], validate_references=False)
        imp.merger.create_object.assert_not_called()
        self.assertEqual(result.num_created, 0)

    def test_create_failure_recorded_not_raised(self):
        """A data error from create_object is recorded per object (#934)."""
        imp, _, _ = self._importer(source_objs={"g1": _obj("g1")})
        self._stub_graph(imp, ["g1"])
        imp.merger.create_object = Mock(side_effect=FP_ParameterError("boom"))
        result = imp.import_with_dependencies("LexEntry", ["g1"], validate_references=False)
        self.assertEqual(result.num_errors, 1)
        self.assertIn("boom", result.errors[0].error_message)

    def test_cycle_raises_when_not_allowed(self):
        imp, _, _ = self._importer(source_objs={"a": _obj("a")})

        def resolve(obj, object_type, config):
            g = DependencyGraph()
            g.add_object("a", "LexEntry", _obj("a"))
            g.add_object("b", "LexEntry", _obj("b"))
            g.add_dependency("a", "b", DependencyType.REFERENCE)
            g.add_dependency("b", "a", DependencyType.REFERENCE)
            return g

        imp.resolver.resolve_dependencies = resolve
        with self.assertRaises(CircularDependencyError):
            imp.import_with_dependencies("LexEntry", ["a"], validate_references=False)

    def test_cycle_broken_when_allowed(self):
        imp, _, _ = self._importer()
        g = DependencyGraph()
        g.add_object("a", "LexEntry", _obj("a"))
        g.add_object("b", "LexEntry", _obj("b"))
        g.add_dependency("a", "b", DependencyType.CROSS_REFERENCE)
        g.add_dependency("b", "a", DependencyType.REFERENCE)
        order = imp._break_cycles_and_sort(g)
        self.assertEqual({guid for guid, _ in order}, {"a", "b"})


class TestImportRelated(unittest.TestCase):
    def test_missing_object_recorded_as_error(self):
        imp = HierarchicalImporter(_project(), _project())
        result = imp.import_related("CmSemanticDomain", "g1")
        self.assertEqual(result.num_errors, 1)

    def test_dry_run_with_referring_objects(self):
        main, referrer = _obj("sd"), _obj("e1")
        src = _project({"sd": main})
        src.LexEntry = Mock()
        src.LexEntry.GetAll = Mock(return_value=[referrer])
        imp = HierarchicalImporter(src, _project())

        def resolve(obj, object_type, config):
            g = DependencyGraph()
            g.add_object(str(obj.Guid), object_type, obj)
            return g

        imp.resolver.resolve_dependencies = resolve
        imp.resolver.get_referenced_objects = Mock(return_value=[(main, "CmSemanticDomain")])
        # Bare Mock objects are not valid input for the validator (since #962
        # a TypeError there propagates instead of becoming a WARNING); this
        # test is about the dry-run count.
        result = imp.import_related(
            "CmSemanticDomain", "sd", include_referring_objects=["LexEntry"], dry_run=True, validate_references=False
        )
        self.assertEqual(result.num_errors, 0)
        self.assertEqual(result.num_would_create, 2)
        self.assertEqual(result.num_skipped, 0)


class TestImportRelatedValidation(unittest.TestCase):
    def _importer(self):
        src = _project({"sd": _obj("sd")})
        imp = HierarchicalImporter(src, _project())

        def resolve(obj, object_type, config):
            g = DependencyGraph()
            g.add_object("sd", object_type, obj)
            return g

        imp.resolver.resolve_dependencies = resolve
        bad = ValidationResult()
        bad.add_issue(ValidationIssue(ValidationSeverity.CRITICAL, "x", "CmSemanticDomain", "sd", "bad"))
        imp.validator.validate_before_create = Mock(return_value=bad)
        imp.merger.create_object = Mock()
        return imp

    def test_critical_validation_raises(self):
        imp = self._importer()
        with self.assertRaises(ValidationError):
            imp.import_related("CmSemanticDomain", "sd")
        imp.merger.create_object.assert_not_called()

    def test_validation_can_be_disabled(self):
        imp = self._importer()
        imp.merger.create_object = Mock(return_value=_obj("new"))
        result = imp.import_related("CmSemanticDomain", "sd", validate_references=False)
        self.assertEqual(result.num_created, 1)


class TestHelpers(unittest.TestCase):
    def test_get_operations_missing_raises(self):
        """Unsupported type is a data error (FP_ParameterError), not AttributeError (#934)."""
        imp = HierarchicalImporter(_project(), _project())
        with self.assertRaises(FP_ParameterError):
            imp._get_operations(Mock(spec=[]), "Nope")

    def test_exists_in_target(self):
        imp = HierarchicalImporter(_project(), _project({"g": _obj("g")}))
        self.assertTrue(imp._exists_in_target("g"))
        self.assertFalse(imp._exists_in_target("x"))

    def test_merge_graphs_copies_nodes_and_edges(self):
        imp = HierarchicalImporter(_project(), _project())
        a, b = DependencyGraph(), DependencyGraph()
        b.add_object("x", "LexEntry", _obj("x"))
        b.add_object("y", "LexSense", _obj("y"))
        b.add_dependency("y", "x", DependencyType.OWNERSHIP)
        imp._merge_graphs(a, b)
        self.assertIn("x", a)
        self.assertIn("x", a.nodes["y"].dependencies)

    def test_find_referring_objects_swallows_errors(self):
        src = _project()
        src.LexEntry = Mock()
        src.LexEntry.GetAll = Mock(side_effect=FP_ParameterError("x"))
        imp = HierarchicalImporter(src, _project())
        self.assertEqual(imp._find_referring_objects("g", "LexEntry"), [])

    def test_find_referring_objects_propagates_programming_errors(self):
        src = _project()
        src.LexEntry = Mock()
        src.LexEntry.GetAll = Mock(side_effect=TypeError("bug"))
        imp = HierarchicalImporter(src, _project())
        with self.assertRaises(TypeError):
            imp._find_referring_objects("g", "LexEntry")


if __name__ == "__main__":
    unittest.main()


class TestLookupUnknownGuid(unittest.TestCase):
    """FLExProject.Object() raises FP_ParameterError for an unknown GUID (verified live)."""

    def test_unknown_source_guid_reported_as_resolve_error(self):
        from flexicon.code.exceptions import FP_ParameterError

        src = _project()
        src.Object = Mock(side_effect=FP_ParameterError("not found"))
        imp = HierarchicalImporter(src, _project())
        result = imp.import_with_dependencies("LexEntry", ["g1"], validate_references=False)
        self.assertEqual(result.errors[0].operation, "resolve")

    def test_unknown_target_guid_is_not_existing(self):
        from flexicon.code.exceptions import FP_ParameterError

        tgt = _project()
        tgt.Object = Mock(side_effect=FP_ParameterError("not found"))
        imp = HierarchicalImporter(_project(), tgt)
        self.assertFalse(imp._exists_in_target("g1"))
