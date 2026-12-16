"""
Offline regression tests: HierarchicalImporter creates owned objects
through their owner (issues #926 and #932).

Before the fix, _import_objects never passed parent_obj to
create_object, looked up Operations by LCM class name (project.LexSense
does not exist; the accessor is project.Senses), and create_object
guessed the Create() call shape. These tests run the REAL
DependencyResolver, the real _import_objects and the real create_object
against stand-in LCM objects and signature-checked Operations fakes
(ops_fakes.spec_ops). No FLEx project is opened.

Platform: Python.NET, FieldWorks 9+ (offline)
Copyright (c) 2026 the flexicon contributors.
"""

import unittest
from unittest.mock import Mock, patch

from flexicon.code.Grammar.POSOperations import POSOperations
from flexicon.code.Lexicon.AllomorphOperations import AllomorphOperations
from flexicon.code.Lexicon.ExampleOperations import ExampleOperations
from flexicon.code.Lexicon.LexEntryOperations import LexEntryOperations
from flexicon.code.Lexicon.LexSenseOperations import LexSenseOperations
from flexicon.code.Lexicon.EtymologyOperations import EtymologyOperations
from flexicon.code.Lexicon.PronunciationOperations import PronunciationOperations
from flexicon.code.exceptions import FP_ParameterError
from flexicon.sync import HierarchicalImporter
from flexicon.sync.dependency_graph import DependencyGraph, DependencyType
from flexicon.sync.tests.ops_fakes import spec_ops


class FakeLcm:
    """
    Stand-in LCM object. Only the attributes passed in exist, so
    DependencyResolver's hasattr() checks behave as on a real object.
    """

    def __init__(self, guid, class_name, **attrs):
        self.Guid = guid
        self.ClassName = class_name
        self.Owner = None
        for name, value in attrs.items():
            setattr(self, name, value)
            children = value if isinstance(value, list) else [value]
            if name.endswith(("OA", "OS", "OC")):
                for child in children:
                    if isinstance(child, FakeLcm):
                        child.Owner = self

    def __repr__(self):
        return f"FakeLcm({self.ClassName} {self.Guid})"


MORPH_TYPE_STEM = FakeLcm("mt-stem", "MoMorphType")


def _source_entry():
    """entry -> lexeme form, alternate form, pronunciation, sense -> (subsense, example)."""
    example = FakeLcm("ex1", "LexExampleSentence")
    subsense = FakeLcm("sub1", "LexSense", SensesOS=[], ExamplesOS=[], SemanticDomainsRC=[])
    sense = FakeLcm("s1", "LexSense", SensesOS=[subsense], ExamplesOS=[example], SemanticDomainsRC=[])
    lexeme_form = FakeLcm("lf1", "MoStemAllomorph", MorphTypeRA=MORPH_TYPE_STEM)
    alt_form = FakeLcm("af1", "MoStemAllomorph", MorphTypeRA=MORPH_TYPE_STEM)
    pron = FakeLcm("pr1", "LexPronunciation")
    entry = FakeLcm(
        "e1",
        "LexEntry",
        LexemeFormOA=lexeme_form,
        AlternateFormsOS=[alt_form],
        PronunciationsOS=[pron],
        SensesOS=[sense],
        EtymologyOS=[],
    )
    return entry


def _walk(obj):
    yield obj
    for name in ("LexemeFormOA", "AlternateFormsOS", "PronunciationsOS", "SensesOS", "ExamplesOS"):
        value = getattr(obj, name, None)
        for child in value if isinstance(value, list) else ([value] if value is not None else []):
            yield from _walk(child)


class TargetOps:
    """Signature-checked target ops that create FakeLcm objects and record (parent, new)."""

    def __init__(self):
        self.created = []  # (accessor, parent, new_obj)
        self.LexEntry = self._ops(LexEntryOperations, "LexEntry", owned=False)
        self.Senses = self._ops(LexSenseOperations, "Senses")
        self.Examples = self._ops(ExampleOperations, "Examples")
        self.Allomorphs = self._ops(AllomorphOperations, "Allomorphs")
        self.Pronunciations = self._ops(PronunciationOperations, "Pronunciations")
        self.Etymology = self._ops(EtymologyOperations, "Etymology")
        self.POS = self._ops(POSOperations, "POS", owned=False)

    def _ops(self, cls, accessor, owned=True):
        ops = spec_ops(cls)
        real = ops.Create.side_effect

        def create(*args, **kwargs):
            real(*args, **kwargs)  # binds against the real signature
            n = sum(1 for c in self.created if c[0] == accessor)
            new = FakeLcm(f"t-{accessor}-{n}", accessor)
            if accessor == "LexEntry":
                # LexEntry.Create builds the lexeme form itself
                new.LexemeFormOA = FakeLcm(f"t-lf-{n}", "MoStemAllomorph")
            parent = args[0] if owned else kwargs.get("parent")
            self.created.append((accessor, parent, new))
            return new

        ops.Create.side_effect = create
        return ops


def _source_ops_project(objects):
    src = Mock()
    src.writeEnabled = True
    src.Object = Mock(side_effect=lambda g: objects.get(g))
    for accessor, cls in (
        ("LexEntry", LexEntryOperations),
        ("Senses", LexSenseOperations),
        ("Examples", ExampleOperations),
        ("Allomorphs", AllomorphOperations),
        ("Pronunciations", PronunciationOperations),
        ("Etymology", EtymologyOperations),
        ("POS", POSOperations),
    ):
        ops = spec_ops(cls)
        for getter in (
            "GetLexemeForm",
            "GetGloss",
            "GetExample",
            "GetForm",
            "GetName",
            "GetAbbreviation",
            "GetSource",
        ):
            if hasattr(ops, getter):
                getattr(ops, getter).side_effect = lambda o, g=getter: f"{g}:{o.Guid}"
        if hasattr(ops, "GetMorphType"):
            ops.GetMorphType.return_value = None
        setattr(src, accessor, ops)
    return src


def _target_project(target_ops, objects=None):
    objects = dict(objects or {})
    tgt = Mock()
    tgt.writeEnabled = True
    tgt.Object = Mock(side_effect=lambda g: objects.get(g))
    for accessor in ("LexEntry", "Senses", "Examples", "Allomorphs", "Pronunciations", "Etymology", "POS"):
        setattr(tgt, accessor, getattr(target_ops, accessor))
    return tgt


class TestOwnedObjectsCreatedThroughOwner(unittest.TestCase):
    def setUp(self):
        self.entry = _source_entry()
        src_objects = {o.Guid: o for o in _walk(self.entry)}
        self.target_ops = TargetOps()
        # Morph types share fixed GUIDs across projects: present in target.
        self.importer = HierarchicalImporter(
            _source_ops_project(src_objects),
            _target_project(self.target_ops, {"mt-stem": MORPH_TYPE_STEM}),
        )
        self.importer.merger.copy_properties = Mock(return_value=True)

    def _run(self):
        return self.importer.import_with_dependencies("LexEntry", ["e1"], validate_references=False)

    def _created(self, accessor):
        return [(p, n) for a, p, n in self.target_ops.created if a == accessor]

    def test_no_errors_and_every_object_accounted_for(self):
        result = self._run()
        self.assertEqual(result.num_errors, 0, [e.error_message for e in result.errors])
        # entry, lexeme form, alt form, pronunciation, sense, subsense, example
        self.assertEqual(result.num_created, 7)

    def test_senses_created_under_new_entry(self):
        self._run()
        (_, new_entry), = self._created("LexEntry")
        senses = self._created("Senses")
        self.assertEqual(len(senses), 2)
        top, sub = senses
        self.assertIs(top[0], new_entry)
        # The subsense is created under the new TARGET sense, not the source one
        self.assertIs(sub[0], top[1])

    def test_example_created_under_new_sense(self):
        self._run()
        top_sense = self._created("Senses")[0][1]
        (parent, _), = self._created("Examples")
        self.assertIs(parent, top_sense)

    def test_pronunciation_and_alternate_form_under_new_entry(self):
        self._run()
        (_, new_entry), = self._created("LexEntry")
        (pron_parent, _), = self._created("Pronunciations")
        self.assertIs(pron_parent, new_entry)
        allomorphs = self._created("Allomorphs")
        # Only the alternate form: the lexeme form maps onto the one
        # LexEntry.Create already made, instead of a duplicate allomorph.
        self.assertEqual(len(allomorphs), 1)
        self.assertIs(allomorphs[0][0], new_entry)

    def test_lexeme_form_properties_copied_onto_existing_lexeme_form(self):
        self._run()
        (_, new_entry), = self._created("LexEntry")
        targets = [c.args[1] for c in self.importer.merger.copy_properties.call_args_list]
        self.assertIn(new_entry.LexemeFormOA, targets)

    def test_entry_created_without_blank_sense(self):
        self._run()
        bound = self.target_ops.LexEntry.bound_calls[0].arguments
        self.assertIs(bound["create_blank_sense"], False)

    def test_blank_sense_kept_when_senses_not_imported(self):
        """include_owned=False: no senses follow, so LexEntry.Create keeps its default."""
        from flexicon.sync.dependency_resolver import DependencyConfig

        self.importer.import_with_dependencies(
            "LexEntry", ["e1"], config=DependencyConfig(include_owned=False), validate_references=False
        )
        bound = self.target_ops.LexEntry.bound_calls[0].arguments
        self.assertNotIn("create_blank_sense", bound)

    def test_failed_owner_blocks_children_instead_of_orphaning_them(self):
        # A data error from the LCM side (#934: only data errors are recorded).
        self.target_ops.Senses.Create.side_effect = FP_ParameterError("sense boom")
        result = self._run()
        self.assertEqual(self._created("Examples"), [])
        failed = {e.object_guid for e in result.errors}
        self.assertEqual(failed, {"s1", "sub1", "ex1"})
        owner_errors = [e.error_message for e in result.errors if e.object_guid in ("sub1", "ex1")]
        self.assertTrue(all("not creating it without its owner" in m for m in owner_errors))


class BaseInterfaceView:
    """What FLExProject.Object() really returns: a bare ICmObject view (no SensesOS)."""

    def __init__(self, real):
        self.real = real
        self.Guid = real.Guid
        self.ClassName = real.ClassName
        self.Owner = real.Owner


class TestObjectLookupIsCast(unittest.TestCase):
    """
    Found by the live run: Object() returns ICmObject, on which the
    resolver's hasattr(obj, "SensesOS") is False, so only the entry was
    imported and no error was reported. Lookups are cast to the concrete
    interface.
    """

    def test_root_from_object_lookup_still_imports_owned_tree(self):
        entry = _source_entry()
        views = {o.Guid: BaseInterfaceView(o) for o in _walk(entry)}
        target_ops = TargetOps()
        imp = HierarchicalImporter(
            _source_ops_project(views), _target_project(target_ops, {"mt-stem": MORPH_TYPE_STEM})
        )
        imp.merger.copy_properties = Mock(return_value=True)

        def fake_cast(obj):
            return obj.real if isinstance(obj, BaseInterfaceView) else obj

        with patch("flexicon.sync.hierarchical_importer.cast_to_concrete", side_effect=fake_cast):
            result = imp.import_with_dependencies("LexEntry", ["e1"], validate_references=False)

        self.assertEqual(result.num_errors, 0, [e.error_message for e in result.errors])
        self.assertEqual(result.num_created, 7)
        self.assertEqual(len([c for c in target_ops.created if c[0] == "Senses"]), 2)

    def test_uncast_root_would_lose_the_tree(self):
        """Control: without the cast, the base view has no owned members."""
        view = BaseInterfaceView(_source_entry())
        self.assertFalse(hasattr(view, "SensesOS"))


class TestOwnerResolution(unittest.TestCase):
    def test_owner_already_in_target_by_guid_is_used(self):
        """A sense imported as a root finds its owning entry in the target via Owner."""
        entry = FakeLcm("e1", "LexEntry", SensesOS=[])
        sense = FakeLcm("s1", "LexSense", SensesOS=[], ExamplesOS=[], SemanticDomainsRC=[])
        sense.Owner = entry
        target_entry = FakeLcm("e1", "LexEntry")
        target_ops = TargetOps()
        imp = HierarchicalImporter(
            _source_ops_project({"s1": sense, "e1": entry}),
            _target_project(target_ops, {"e1": target_entry}),
        )
        imp.merger.copy_properties = Mock(return_value=True)
        result = imp.import_with_dependencies("LexSense", ["s1"], validate_references=False)
        self.assertEqual(result.num_errors, 0, [e.error_message for e in result.errors])
        (_, parent, _), = target_ops.created
        self.assertIs(parent, target_entry)

    def test_owned_object_with_unresolvable_owner_is_an_error(self):
        entry = FakeLcm("e1", "LexEntry", SensesOS=[])
        sense = FakeLcm("s1", "LexSense", SensesOS=[], ExamplesOS=[], SemanticDomainsRC=[])
        sense.Owner = entry
        target_ops = TargetOps()
        imp = HierarchicalImporter(_source_ops_project({"s1": sense}), _target_project(target_ops))
        result = imp.import_with_dependencies("LexSense", ["s1"], validate_references=False)
        self.assertEqual(target_ops.created, [])
        self.assertEqual(result.num_errors, 1)
        self.assertIn("e1", result.errors[0].error_message)

    def test_top_level_pos_gets_no_parent(self):
        """A POS owned by the possibility list is created top-level, not under the list."""
        pos_list = FakeLcm("list", "CmPossibilityList")
        pos = FakeLcm("p1", "PartOfSpeech")
        pos.Owner = pos_list
        target_ops = TargetOps()
        imp = HierarchicalImporter(
            _source_ops_project({"p1": pos}), _target_project(target_ops, {"list": pos_list})
        )
        imp.merger.copy_properties = Mock(return_value=True)
        result = imp.import_with_dependencies("PartOfSpeech", ["p1"], validate_references=False)
        self.assertEqual(result.num_errors, 0, [e.error_message for e in result.errors])
        self.assertIsNone(target_ops.POS.bound_calls[0].arguments.get("parent"))

    def test_sub_pos_created_under_target_parent(self):
        parent_pos = FakeLcm("p0", "PartOfSpeech")
        pos = FakeLcm("p1", "PartOfSpeech")
        pos.Owner = parent_pos
        target_parent = FakeLcm("p0", "PartOfSpeech")
        target_ops = TargetOps()
        imp = HierarchicalImporter(
            _source_ops_project({"p1": pos}), _target_project(target_ops, {"p0": target_parent})
        )
        imp.merger.copy_properties = Mock(return_value=True)
        imp.import_with_dependencies("PartOfSpeech", ["p1"], validate_references=False)
        self.assertIs(target_ops.POS.bound_calls[0].arguments["parent"], target_parent)

    def test_unsupported_graph_type_is_a_per_object_error(self):
        """MoMorphType has no creation path: refused for that object, not called bare."""
        imp = HierarchicalImporter(_source_ops_project({}), _target_project(TargetOps()))
        graph = DependencyGraph()
        graph.add_object("mt", "MoMorphType", FakeLcm("mt", "MoMorphType"))
        from flexicon.sync.engine import SyncResult

        result = SyncResult("MoMorphType")
        imp._import_objects(graph, graph.get_import_order(), result, None, dry_run=False)
        self.assertEqual(result.num_errors, 1)


class TestTypeToAccessor(unittest.TestCase):
    def test_graph_type_names_map_to_flexproject_accessors(self):
        target_ops = TargetOps()
        imp = HierarchicalImporter(_source_ops_project({}), _target_project(target_ops))
        tgt = imp.target_project
        self.assertIs(imp._get_operations(tgt, "LexSense"), target_ops.Senses)
        self.assertIs(imp._get_operations(tgt, "LexExampleSentence"), target_ops.Examples)
        self.assertIs(imp._get_operations(tgt, "MoForm"), target_ops.Allomorphs)
        self.assertIs(imp._get_operations(tgt, "LexPronunciation"), target_ops.Pronunciations)
        self.assertIs(imp._get_operations(tgt, "PartOfSpeech"), target_ops.POS)
        # Accessor names still work directly
        self.assertIs(imp._get_operations(tgt, "Senses"), target_ops.Senses)

    def test_ownership_edges_in_graph_are_authoritative(self):
        """OWNERSHIP edge wins over the object's Owner attribute."""
        graph = DependencyGraph()
        owner = FakeLcm("e1", "LexEntry")
        other = FakeLcm("e2", "LexEntry")
        sense = FakeLcm("s1", "LexSense")
        sense.Owner = other
        graph.add_object("e1", "LexEntry", owner)
        graph.add_object("s1", "LexSense", sense)
        graph.add_dependency("s1", "e1", DependencyType.OWNERSHIP)
        from flexicon.sync.merge_ops import CREATE_STRATEGIES

        found = HierarchicalImporter._source_owner(
            graph, graph.nodes["s1"], CREATE_STRATEGIES["LexSenseOperations"]
        )
        self.assertIs(found, owner)


if __name__ == "__main__":
    unittest.main()


class TestNoTextInAnyTargetWritingSystem(unittest.TestCase):
    """
    The user's ruling for #939, as HierarchicalImporter applies it: an
    object none of whose text fits the target's writing systems is skipped
    unless something being imported relies on it -- an owned child that will
    get real text, or a reference from another imported object. Then it is
    created (create_object puts the *** placeholder in its default slot).

    ``has_placeable_text`` is stubbed per source GUID; create_object is
    wrapped so a not-needed, text-less object returns None as the real one
    does.
    """

    def setUp(self):
        self.entry = _source_entry()
        src_objects = {o.Guid: o for o in _walk(self.entry)}
        self.target_ops = TargetOps()
        self.importer = HierarchicalImporter(
            _source_ops_project(src_objects),
            _target_project(self.target_ops, {"mt-stem": MORPH_TYPE_STEM}),
        )
        merger = self.importer.merger
        merger.copy_properties = Mock(return_value=True)
        self.placeable = set()  # source GUIDs with text the target can hold
        merger.has_placeable_text = Mock(side_effect=lambda t, obj, s: obj.Guid in self.placeable)
        real_create = merger.create_object
        self.needed = {}

        def create(target_ops, source_obj, source_ops, parent_obj=None, needed_by_others=False, **kw):
            self.needed[source_obj.Guid] = needed_by_others
            if source_obj.Guid not in self.placeable and not needed_by_others:
                return None
            return real_create(target_ops, source_obj, source_ops, parent_obj, needed_by_others, **kw)

        merger.create_object = Mock(side_effect=create)

    def _run(self):
        return self.importer.import_with_dependencies("LexEntry", ["e1"], validate_references=False)

    def test_owner_without_text_is_needed_by_a_child_with_text(self):
        # Entry text unplaceable (seh), sense gloss placeable (en).
        self.placeable = {"s1"}
        result = self._run()

        self.assertTrue(self.needed["e1"])
        self.assertEqual(result.num_errors, 0, [e.error_message for e in result.errors])
        (_, new_entry), = [(p, n) for a, p, n in self.target_ops.created if a == "LexEntry"]
        (sense_parent, _), = [(p, n) for a, p, n in self.target_ops.created if a == "Senses"]
        self.assertIs(sense_parent, new_entry)

    def test_needed_through_a_grandchild(self):
        # Only the example has placeable text: sense and entry both needed.
        self.placeable = {"ex1"}
        self._run()
        self.assertTrue(self.needed["e1"])
        self.assertTrue(self.needed["s1"])
        self.assertFalse(self.needed["sub1"])

    def test_nothing_placeable_skips_the_whole_tree_without_errors(self):
        self.placeable = set()
        result = self._run()

        self.assertFalse(self.needed["e1"])
        self.assertEqual(self.target_ops.created, [])
        self.assertEqual(result.num_errors, 0, [e.error_message for e in result.errors])
        self.assertEqual(result.num_created, 0)
        self.assertGreater(result.num_skipped, 0)

    def test_referenced_object_is_needed(self):
        graph = DependencyGraph()
        graph.add_object("pos1", "POS", obj=FakeLcm("pos1", "PartOfSpeech"))
        graph.add_object("s9", "Senses", obj=FakeLcm("s9", "LexSense"))
        graph.add_dependency("s9", "pos1", DependencyType.REFERENCE)

        self.assertTrue(self.importer._needed_by_others(graph, "pos1", {}))
        self.assertFalse(self.importer._needed_by_others(graph, "s9", {}))
