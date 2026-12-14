"""
Unit tests for MergeOperations module - Phase 2

Tests safe execution of Create/Update/Delete operations.

Author: FlexTools Development Team
Date: 2025-11-26
"""

import unittest
from types import SimpleNamespace
from unittest.mock import Mock, MagicMock, patch, call
from flexicon.code.exceptions import FP_ParameterError
from flexicon.code.Grammar.EnvironmentOperations import EnvironmentOperations
from flexicon.code.Grammar.GramCatOperations import GramCatOperations
from flexicon.code.Grammar.POSOperations import POSOperations
from flexicon.code.Lexicon.AllomorphOperations import AllomorphOperations
from flexicon.code.Lexicon.EtymologyOperations import EtymologyOperations
from flexicon.code.Lexicon.ExampleOperations import ExampleOperations
from flexicon.code.Lexicon.LexEntryOperations import LexEntryOperations
from flexicon.code.Lexicon.LexSenseOperations import LexSenseOperations
from flexicon.code.Lexicon.PronunciationOperations import PronunciationOperations
from flexicon.code.Lexicon.SemanticDomainOperations import SemanticDomainOperations
from flexicon.code.Lexicon.VariantOperations import VariantOperations
from flexicon.sync.merge_ops import CREATE_STRATEGIES, MergeOperations, SyncChange, SyncError
from flexicon.sync.tests.ops_fakes import real_create_signature, spec_ops


class TestSyncChange(unittest.TestCase):
    """Test SyncChange data class."""

    def test_sync_change_create(self):
        """Test creating a SyncChange for create operation."""
        change = SyncChange(
            operation="create", object_type="Allomorph", object_guid="test-guid-123", details={"form": "test"}
        )

        self.assertEqual(change.operation, "create")
        self.assertEqual(change.object_type, "Allomorph")
        self.assertEqual(change.object_guid, "test-guid-123")
        self.assertEqual(change.details, {"form": "test"})

    def test_sync_change_minimal(self):
        """Test creating a SyncChange with minimal info."""
        change = SyncChange(operation="update", object_type="LexEntry", object_guid="guid-456")

        self.assertEqual(change.operation, "update")
        self.assertEqual(change.details, {})


class TestSyncError(unittest.TestCase):
    """Test SyncError data class."""

    def test_sync_error_create(self):
        """Test creating a SyncError."""
        error = SyncError(operation="create", object_guid="error-guid", error_message="Failed to create object")

        self.assertEqual(error.operation, "create")
        self.assertEqual(error.object_guid, "error-guid")
        self.assertEqual(error.error_message, "Failed to create object")

    def test_sync_error_minimal(self):
        """Test creating a SyncError without guid."""
        error = SyncError(operation="delete", object_guid=None, error_message="Object not found")

        self.assertEqual(error.operation, "delete")
        self.assertIsNone(error.object_guid)
        self.assertEqual(error.error_message, "Object not found")


class TestMergeOperationsInit(unittest.TestCase):
    """Test MergeOperations initialization."""

    def test_init_with_write_enabled(self):
        """Test initialization with writeEnabled=True."""
        project = Mock()
        project.writeEnabled = True

        merger = MergeOperations(project)

        self.assertEqual(merger.target_project, project)

    def test_init_readonly_raises_error(self):
        """Test initialization with writeEnabled=False raises error."""
        project = Mock()
        project.writeEnabled = False

        with self.assertRaises(RuntimeError) as ctx:
            MergeOperations(project)

        self.assertIn("not opened with writeEnabled=True", str(ctx.exception))

    def test_init_no_write_enabled_attribute(self):
        """Test initialization with project lacking writeEnabled attribute."""
        project = Mock(spec=[])  # No writeEnabled attribute

        # Should succeed - assumes write enabled
        merger = MergeOperations(project)
        self.assertEqual(merger.target_project, project)


def _ws_ops(handles_by_id, **getters):
    """A Mock ops whose project lists the given writing systems.

    getters maps a getter name to {handle: text}; the getter answers per
    writing-system handle, as the real Operations getters do (#939).
    """
    ops = Mock()
    ops.project.WritingSystems.GetAll.return_value = [
        SimpleNamespace(Id=ws_id, Handle=h) for ws_id, h in handles_by_id.items()
    ]
    for name, by_handle in getters.items():
        getattr(ops, name).side_effect = lambda obj, ws=None, _m=by_handle: _m.get(ws, "")
    return ops


class TestMergeOperationsCopyProperties(unittest.TestCase):
    """Test property copying between objects (Get*/Set* fallback).

    Before #939 these asserted the default-WS-only calls GetForm(obj) and
    SetForm(obj, text); each alternative now goes to its own writing system.
    """

    def test_copy_form_property(self):
        """Form is copied into the target writing system with the same Id."""
        source_obj = Mock()
        target_obj = Mock()
        source_ops = _ws_ops({"seh": 3}, GetForm={3: "nyumba"})
        target_ops = _ws_ops({"seh": 11})

        merger = MergeOperations(Mock(writeEnabled=True))
        result = merger.copy_properties(source_obj, target_obj, source_ops, target_ops)

        self.assertTrue(result)
        source_ops.GetForm.assert_any_call(source_obj, 3)
        target_ops.SetForm.assert_called_once_with(target_obj, "nyumba", 11)

    def test_copy_name_property(self):
        """Name is copied into the target writing system with the same Id."""
        source_obj = Mock()
        target_obj = Mock()
        source_ops = _ws_ops({"en": 2}, GetName={2: "Test Name"}, GetForm={})
        target_ops = _ws_ops({"en": 7})

        merger = MergeOperations(Mock(writeEnabled=True))
        result = merger.copy_properties(source_obj, target_obj, source_ops, target_ops)

        self.assertTrue(result)
        target_ops.SetName.assert_called_once_with(target_obj, "Test Name", 7)
        target_ops.SetForm.assert_not_called()

    def test_copy_no_common_properties(self):
        """Nothing to copy: no setter is called and no change is reported."""
        source_obj = Mock()
        target_obj = Mock()
        source_ops = Mock(spec=[])
        target_ops = Mock(spec=[])

        merger = MergeOperations(Mock(writeEnabled=True))
        result = merger.copy_properties(source_obj, target_obj, source_ops, target_ops)

        self.assertFalse(result)


class TestMergeOperationsCreate(unittest.TestCase):
    """Test object creation (Create() call shapes fixed in #926/#932)."""

    def test_create_simple_object(self):
        """An unowned type (LexEntry) is created without a parent."""
        target_ops = spec_ops(LexEntryOperations)
        source_ops = spec_ops(LexEntryOperations)
        source_obj = Mock()
        source_ops.GetLexemeForm.return_value = "test-form"
        source_ops.GetMorphType.return_value = None

        merger = MergeOperations(Mock(writeEnabled=True))

        with patch.object(merger, "copy_properties", return_value=True) as mock_copy:
            result = merger.create_object(target_ops, source_obj, source_ops)

        target_ops.Create.assert_called_once()
        mock_copy.assert_called_once_with(source_obj, result, source_ops, target_ops, ws_map=None)

    def test_create_with_parent(self):
        """An allomorph is created under the given target entry."""
        target_ops = spec_ops(AllomorphOperations)
        source_ops = spec_ops(AllomorphOperations)
        parent_obj = Mock()
        source_ops.GetForm.return_value = "test-form"
        source_ops.GetMorphType.return_value = None

        merger = MergeOperations(Mock(writeEnabled=True))

        with patch.object(merger, "copy_properties", return_value=True):
            merger.create_object(target_ops, Mock(), source_ops, parent_obj=parent_obj)

        bound = target_ops.bound_calls[0].arguments
        self.assertIs(bound["entry_or_hvo"], parent_obj)
        self.assertEqual(bound["form"], "test-form")
        self.assertIsNone(bound["morphType"])

    def test_create_fails_raises_error(self):
        """A failing Create() propagates with its own type, not wrapped in RuntimeError (#954)."""
        target_ops = spec_ops(LexEntryOperations)
        target_ops.Create.side_effect = ValueError("Creation failed")
        source_ops = spec_ops(LexEntryOperations)
        source_ops.GetMorphType.return_value = None

        merger = MergeOperations(Mock(writeEnabled=True))

        with self.assertRaises(ValueError) as ctx:
            merger.create_object(target_ops, Mock(), source_ops)

        self.assertEqual(str(ctx.exception), "Creation failed")

    def test_create_programming_error_keeps_its_type(self):
        """#954: a TypeError in the create path must not reach callers as RuntimeError."""
        target_ops = spec_ops(LexEntryOperations)
        target_ops.Create.side_effect = TypeError("bug")
        source_ops = spec_ops(LexEntryOperations)
        source_ops.GetMorphType.return_value = None

        with self.assertRaises(TypeError):
            MergeOperations(Mock(writeEnabled=True)).create_object(target_ops, Mock(), source_ops)


def _morph_type(name):
    """Stand-in IMoMorphType; GetMorphTypeName is stubbed to return name."""
    mt = Mock(name=f"mt_{name}")
    mt.test_name = name
    return mt


class TestCreateStrategies(unittest.TestCase):
    """
    Each supported Operations class gets the right Create() arguments
    (#926/#932). The fakes bind calls against the real Create signature, so
    a wrong argument shape raises TypeError.
    """

    def setUp(self):
        self.merger = MergeOperations(Mock(writeEnabled=True))
        self.copy = patch.object(self.merger, "copy_properties", return_value=True)
        self.copy.start()
        self.addCleanup(self.copy.stop)
        self.parent = Mock(name="target_owner")

    def _create(self, ops_cls, configure, parent=None):
        target_ops, source_ops = spec_ops(ops_cls), spec_ops(ops_cls)
        configure(source_ops)
        self.merger.create_object(target_ops, Mock(), source_ops, parent_obj=parent)
        self.assertEqual(len(target_ops.bound_calls), 1)
        return target_ops.bound_calls[0].arguments

    def test_lexentry_passes_morph_type_name(self):
        mt = _morph_type("suffix")

        def configure(ops):
            ops.GetLexemeForm.return_value = "ing"
            ops.GetMorphType.return_value = mt
            ops.GetMorphTypeName.side_effect = lambda m: m.test_name

        args = self._create(LexEntryOperations, configure)
        self.assertEqual(args["lexeme_form"], "ing")
        # A name, not the source project's IMoMorphType object
        self.assertEqual(args["morph_type_name"], "suffix")
        # Blank-sense policy is the caller's (HierarchicalImporter passes
        # False when the senses follow); the strategy leaves the default.
        self.assertNotIn("create_blank_sense", args)

    def test_sense_created_under_owner_with_gloss(self):
        args = self._create(
            LexSenseOperations, lambda ops: setattr(ops.GetGloss, "return_value", "to run"), self.parent
        )
        self.assertIs(args["entry_or_hvo"], self.parent)
        self.assertEqual(args["gloss"], "to run")

    def test_example_created_under_sense_with_text(self):
        args = self._create(
            ExampleOperations, lambda ops: setattr(ops.GetExample, "return_value", "He runs."), self.parent
        )
        self.assertIs(args["sense_or_hvo"], self.parent)
        self.assertEqual(args["example_text"], "He runs.")

    def test_allomorph_morph_type_by_name_via_lexentry_namer(self):
        mt = _morph_type("prefix")

        def configure(ops):
            ops.GetForm.return_value = "pre"
            ops.GetMorphType.return_value = mt
            ops.project = Mock()
            ops.project.LexEntry.GetMorphTypeName.side_effect = lambda m: m.test_name

        args = self._create(AllomorphOperations, configure, self.parent)
        self.assertIs(args["entry_or_hvo"], self.parent)
        self.assertEqual(args["form"], "pre")
        self.assertEqual(args["morphType"], "prefix")

    def test_pronunciation_created_under_entry(self):
        args = self._create(
            PronunciationOperations, lambda ops: setattr(ops.GetForm, "return_value", "ran"), self.parent
        )
        self.assertIs(args["entry_or_hvo"], self.parent)
        self.assertEqual(args["form"], "ran")

    def test_etymology_form_goes_to_form_not_source(self):
        """The old probing sent etymologies down the allomorph path (#932)."""

        def configure(ops):
            ops.GetSource.return_value = ""
            ops.GetForm.return_value = "telephonus"
            ops.GetGloss.return_value = "far voice"

        args = self._create(EtymologyOperations, configure, self.parent)
        self.assertIs(args["entry_or_hvo"], self.parent)
        self.assertIsNone(args.get("source"))
        # Form and gloss are not passed to Create(), which would put them in
        # the default writing system; copy_properties writes each
        # alternative to its own writing system afterwards (#939).
        self.assertIsNone(args.get("form"))
        self.assertIsNone(args.get("gloss"))

    def test_pos_passes_name_and_abbreviation(self):
        def configure(ops):
            ops.GetName.return_value = "Noun"
            ops.GetAbbreviation.return_value = "n"

        args = self._create(POSOperations, configure)
        self.assertEqual((args["name"], args["abbreviation"]), ("Noun", "n"))
        self.assertIsNone(args.get("parent"))

    def test_pos_subcategory_gets_parent(self):
        def configure(ops):
            ops.GetName.return_value = "Proper"
            ops.GetAbbreviation.return_value = "pn"

        args = self._create(POSOperations, configure, self.parent)
        self.assertIs(args["parent"], self.parent)

    def test_semantic_domain_passes_name_and_number(self):
        def configure(ops):
            ops.GetName.return_value = "Sky"
            ops.GetNumber.return_value = "1.1"

        args = self._create(SemanticDomainOperations, configure)
        self.assertEqual((args["name"], args["number"]), ("Sky", "1.1"))

    def test_empty_required_value_refused_before_create(self):
        """Every Create() rejects ''; say which field was empty instead."""
        target_ops, source_ops = spec_ops(LexSenseOperations), spec_ops(LexSenseOperations)
        source_ops.GetGloss.return_value = ""
        with self.assertRaises(FP_ParameterError) as ctx:
            self.merger.create_object(target_ops, Mock(), source_ops, parent_obj=self.parent)
        self.assertIn("no gloss in the default writing system", str(ctx.exception))
        target_ops.Create.assert_not_called()

    def test_empty_optional_etymology_fields_become_none(self):
        def configure(ops):
            ops.GetSource.return_value = ""
            ops.GetForm.return_value = ""
            ops.GetGloss.return_value = ""

        args = self._create(EtymologyOperations, configure, self.parent)
        self.assertEqual([args.get(k) for k in ("source", "form", "gloss")], [None, None, None])

    def test_subclass_overriding_create_gets_its_own_strategy(self):
        """GramCatOperations(POSOperations) overrides Create(name, parent): no POS recipe."""
        args = self._create(GramCatOperations, lambda ops: setattr(ops.GetName, "return_value", "Noun"))
        self.assertEqual(args["name"], "Noun")
        self.assertNotIn("abbreviation", args)

    def test_environment_passes_name(self):
        args = self._create(EnvironmentOperations, lambda ops: setattr(ops.GetName, "return_value", "V_V"))
        self.assertEqual(args["name"], "V_V")

    def test_owned_type_without_parent_refused(self):
        target_ops, source_ops = spec_ops(LexSenseOperations), spec_ops(LexSenseOperations)
        with self.assertRaises(FP_ParameterError):
            self.merger.create_object(target_ops, Mock(), source_ops)
        target_ops.Create.assert_not_called()

    def test_unsupported_type_refused_not_called_bare(self):
        """No more fall-through to a no-argument Create()."""
        target_ops = spec_ops(VariantOperations)
        with self.assertRaises(FP_ParameterError):
            self.merger.create_object(target_ops, Mock(), spec_ops(VariantOperations), parent_obj=self.parent)
        target_ops.Create.assert_not_called()

    def test_create_kwargs_override_strategy(self):
        def configure(ops):
            ops.GetLexemeForm.return_value = "run"
            ops.GetMorphType.return_value = None

        target_ops, source_ops = spec_ops(LexEntryOperations), spec_ops(LexEntryOperations)
        configure(source_ops)
        self.merger.create_object(target_ops, Mock(), source_ops, create_blank_sense=True)
        self.assertIs(target_ops.bound_calls[0].arguments["create_blank_sense"], True)


class TestCreateStrategyContract(unittest.TestCase):
    """Every strategy's argument shape binds to the real Create signature."""

    @staticmethod
    def _operations_classes():
        """Every Operations class in flexicon.code that defines its own Create()."""
        import importlib
        import inspect
        import pkgutil

        import flexicon.code as code_pkg

        found = {}
        for info in pkgutil.walk_packages(code_pkg.__path__, "flexicon.code."):
            module = importlib.import_module(info.name)
            for name, obj in vars(module).items():
                if inspect.isclass(obj) and obj.__module__ == module.__name__ and "Create" in obj.__dict__:
                    found[name] = obj
        return found

    def test_every_strategy_binds_real_signature(self):
        classes = self._operations_classes()
        self.assertLessEqual(set(CREATE_STRATEGIES), set(classes))
        for name, strategy in CREATE_STRATEGIES.items():
            with self.subTest(ops=name):
                # Getter names must exist on the class (autospec enforces it)
                source_ops = spec_ops(classes[name])
                if hasattr(source_ops, "GetMorphType"):
                    source_ops.GetMorphType.return_value = None
                args, kwargs = strategy.build(source_ops, Mock(), Mock())
                real_create_signature(classes[name]).bind(None, *args, **kwargs)


class TestMergeOperationsUpdate(unittest.TestCase):
    """Test object updates."""

    def test_update_all_fields(self):
        """Test updating object with all fields."""
        target_project = Mock(writeEnabled=True)
        target_obj = Mock()
        source_obj = Mock()
        source_ops = Mock()
        target_ops = Mock()

        merger = MergeOperations(target_project)

        with patch.object(merger, "copy_properties", return_value=True) as mock_copy:
            result = merger.update_object(target_obj, source_obj, source_ops, target_ops)

        self.assertTrue(result)
        mock_copy.assert_called_once_with(source_obj, target_obj, source_ops, target_ops, ws_map=None)

    def test_update_specific_fields(self):
        """Test updating only specific fields."""
        target_project = Mock(writeEnabled=True)
        target_obj = Mock()
        source_obj = Mock()
        source_ops = _ws_ops({"seh": 3, "en": 2}, GetForm={3: "updated-form"}, GetName={2: "updated-name"})
        target_ops = _ws_ops({"seh": 11, "en": 7})

        merger = MergeOperations(target_project)
        result = merger.update_object(target_obj, source_obj, source_ops, target_ops, fields=["form", "name"])

        self.assertTrue(result)
        # Each field goes to its own writing system (#939), and only those
        # two fields are touched.
        target_ops.SetForm.assert_called_once_with(target_obj, "updated-form", 11)
        target_ops.SetName.assert_called_once_with(target_obj, "updated-name", 7)
        target_ops.SetGloss.assert_not_called()

    def test_update_fails_returns_false(self):
        """Test update that fails."""
        target_project = Mock(writeEnabled=True)
        target_obj = Mock()
        source_obj = Mock()
        source_ops = Mock()
        target_ops = Mock()

        merger = MergeOperations(target_project)

        with patch.object(merger, "copy_properties", return_value=False):
            result = merger.update_object(target_obj, source_obj, source_ops, target_ops)

        self.assertFalse(result)


class TestMergeOperationsDelete(unittest.TestCase):
    """Test object deletion."""

    def test_delete_without_validation(self):
        """Test deleting object without safety validation."""
        target_project = Mock(writeEnabled=True)
        target_ops = Mock()
        target_obj = Mock()

        target_ops.Delete.return_value = True

        merger = MergeOperations(target_project)
        result = merger.delete_object(target_ops, target_obj, validate_safe=False)

        self.assertTrue(result)
        target_ops.Delete.assert_called_once_with(target_obj)

    def test_delete_with_validation_no_references(self):
        """Test deleting object with validation (no references)."""
        target_project = Mock(writeEnabled=True)
        target_ops = Mock()
        target_obj = Mock()

        # Object has no referring objects
        target_ops.GetReferringObjects = Mock(return_value=[])
        target_ops.Delete.return_value = True

        merger = MergeOperations(target_project)
        result = merger.delete_object(target_ops, target_obj, validate_safe=True)

        self.assertTrue(result)
        target_ops.Delete.assert_called_once_with(target_obj)

    def test_delete_with_validation_has_references(self):
        """Test deleting object with validation.

        Note: Phase 2 validation is stubbed (passes). Will be implemented in Phase 3.
        """
        target_project = Mock(writeEnabled=True)
        target_ops = Mock()
        target_obj = Mock()
        target_obj.Guid = Mock()
        target_obj.Guid.__str__ = Mock(return_value="delete-guid-123")

        # Object has referring objects
        target_ops.GetReferringObjects = Mock(return_value=[Mock(), Mock()])

        merger = MergeOperations(target_project)
        result = merger.delete_object(target_ops, target_obj, validate_safe=True)

        # Phase 2: Validation is stubbed, so delete proceeds
        # Phase 3 will add actual reference checking
        self.assertTrue(result)
        target_ops.Delete.assert_called_once()

    def test_delete_no_validation_method(self):
        """Test deleting when GetReferringObjects doesn't exist."""
        target_project = Mock(writeEnabled=True)
        target_ops = Mock(spec=["Delete"])  # No GetReferringObjects
        target_obj = Mock()

        target_ops.Delete.return_value = True

        merger = MergeOperations(target_project)
        result = merger.delete_object(target_ops, target_obj, validate_safe=True)

        # Should proceed with delete (can't validate, so trust user)
        self.assertTrue(result)
        target_ops.Delete.assert_called_once_with(target_obj)

    def test_delete_fails_raises_error(self):
        """A failing Delete() propagates with its own type (#954; it also lost its chain before)."""
        target_project = Mock(writeEnabled=True)
        target_ops = Mock()
        target_obj = Mock()

        target_ops.Delete.side_effect = KeyError("Delete failed")

        merger = MergeOperations(target_project)

        with self.assertRaises(KeyError) as ctx:
            merger.delete_object(target_ops, target_obj, validate_safe=False)

        self.assertIn("Delete failed", str(ctx.exception))


class TestMergeOperationsIntegration(unittest.TestCase):
    """Integration tests for MergeOperations workflows."""

    def test_full_create_update_workflow(self):
        """Test creating then updating an object."""
        target_project = Mock(writeEnabled=True)
        new_obj = Mock()
        target_ops = spec_ops(LexEntryOperations, created=new_obj)
        source_ops = spec_ops(LexEntryOperations)
        source_obj = Mock()

        # Create phase
        source_ops.GetLexemeForm.return_value = "initial-form"
        source_ops.GetMorphType.return_value = None

        merger = MergeOperations(target_project)

        with patch.object(merger, "copy_properties", return_value=True):
            created = merger.create_object(target_ops, source_obj, source_ops)

        self.assertEqual(created, new_obj)

        # Update phase
        source_obj_updated = Mock()
        source_ops.GetLexemeForm.return_value = "updated-form"

        with patch.object(merger, "copy_properties", return_value=True):
            updated = merger.update_object(new_obj, source_obj_updated, source_ops, target_ops)

        self.assertTrue(updated)


if __name__ == "__main__":
    unittest.main()
