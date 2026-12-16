"""
Offline regression tests for HierarchicalImporter issues #972 and #973.

- #972: siblings (an entry's senses, a sense's examples and subsenses) were
  created in GUID order: DependencyGraph.get_import_order broke ties by
  sorting GUIDs. Each Create appends to its owner, so the target sequence
  came out in GUID order, not source order.
- #973: every object the importer created got a new GUID, so a later
  import run did not find it under its source GUID and created it again.
  Entries, senses, examples, parts of speech and semantic domains are now
  created with their source GUID (BaseOperations._CreateOwnedWithGuid).

These run the REAL DependencyResolver, validator, importer and
create_object against stand-in LCM objects and signature-checked
Operations fakes (ops_fakes.spec_ops). No FLEx project is opened, so they
cannot prove LCM keeps the GUID: that needs the live check.

Platform: Python.NET, FieldWorks 9+ (offline)
Copyright (c) 2026 the flexicon contributors.
"""

import contextlib
import unittest
from unittest.mock import Mock

from flexicon.code.BaseOperations import BaseOperations
from flexicon.sync.dependency_graph import DependencyGraph, DependencyType
from flexicon.sync.dependency_resolver import DependencyConfig
from flexicon.sync.tests.test_hierarchical_importer_owners import MORPH_TYPE_STEM, FakeLcm
from flexicon.sync.tests.test_importer_962_953_954 import (
    _Base,
    _domain,
    _msa,
    _pos,
    _sense,
)

# Source order is c, b, a; GUID order is a, b, c -- the reverse.
SENSE_GUIDS = ["s-c", "s-b", "s-a"]


def _entry(guid, *senses, alt_forms=(), prons=(), etymologies=()):
    lexeme_form = FakeLcm(f"lf-{guid}", "MoStemAllomorph", MorphTypeRA=MORPH_TYPE_STEM)
    return FakeLcm(
        guid,
        "LexEntry",
        LexemeFormOA=lexeme_form,
        AlternateFormsOS=list(alt_forms),
        PronunciationsOS=list(prons),
        SensesOS=list(senses),
        EtymologyOS=list(etymologies),
    )


def _example(guid):
    return FakeLcm(guid, "LexExampleSentence")


class _Importer(_Base):
    """_Base plus a target that remembers what was created under a kept GUID."""

    def _importer(self, roots, target_objects=None):
        imp = super()._importer(roots, target_objects)
        # The target's Object() lookup: objects created with a guid= become
        # findable under it, as they would be in a real project.
        self.target_objects = {"mt-stem": MORPH_TYPE_STEM}
        self.target_objects.update(target_objects or {})
        imp.target_project.Object.side_effect = self._lookup
        for accessor in (
            "LexEntry",
            "Senses",
            "Examples",
            "Allomorphs",
            "Pronunciations",
            "Etymology",
            "POS",
            "SemanticDomains",
        ):
            self._keep_guid(getattr(self.targets, accessor))
        return imp

    def _lookup(self, guid):
        from flexicon.code.exceptions import FP_ParameterError

        if guid not in self.target_objects:
            raise FP_ParameterError(f"Invalid parameter, hvoOrGuid {guid}")
        return self.target_objects[guid]

    def _keep_guid(self, ops):
        make = ops.Create.side_effect

        def create(*args, **kwargs):
            new = make(*args, **kwargs)
            if kwargs.get("guid") is not None:
                new.Guid = kwargs["guid"]
                self.target_objects[new.Guid] = new
            return new

        ops.Create.side_effect = create

    def _texts(self, accessor, param):
        """The source GUIDs named in each Create call's text, in call order."""
        ops = getattr(self.targets, accessor)
        return [str(b.arguments[param]).split(":", 1)[1] for b in ops.bound_calls]


class TestSiblingOrder972(_Importer):
    def test_import_order_keeps_insertion_order_among_ready_siblings(self):
        graph = DependencyGraph()
        graph.add_object("e1", "LexEntry")
        for guid in SENSE_GUIDS:
            graph.add_object(guid, "LexSense")
            graph.add_dependency(guid, "e1", DependencyType.OWNERSHIP)

        order = [g for g, _ in graph.get_import_order()]

        self.assertEqual(order, ["e1"] + SENSE_GUIDS)  # before #972: e1, s-a, s-b, s-c

    def test_senses_created_in_source_order(self):
        entry = _entry("e1", *[_sense(g) for g in SENSE_GUIDS])
        imp = self._importer([entry])

        result = imp.import_with_dependencies("LexEntry", ["e1"])

        self.assertEqual(result.num_errors, 0, [e.error_message for e in result.errors])
        self.assertEqual(self._texts("Senses", "gloss"), SENSE_GUIDS)

    def test_first_sense_waiting_on_an_imported_pos_still_comes_first(self):
        """The first sense depends on a POS that must be imported; the later
        senses depend on nothing new. They must not overtake it."""
        pos = _pos("pos-z")  # sorts after every sense GUID
        senses = [_sense("s-c", _msa("msa1", PartOfSpeechRA=pos))] + [_sense(g) for g in SENSE_GUIDS[1:]]
        imp = self._importer([_entry("e1", *senses)])

        result = imp.import_with_dependencies("LexEntry", ["e1"])

        self.assertEqual(result.num_errors, 0, [e.error_message for e in result.errors])
        self.assertEqual(self._texts("Senses", "gloss"), SENSE_GUIDS)

    def test_examples_and_subsenses_created_in_source_order(self):
        sense = _sense("s1")
        sense.ExamplesOS = [_example("x-c"), _example("x-b"), _example("x-a")]
        sense.SensesOS = [_sense("sub-c"), _sense("sub-b"), _sense("sub-a")]
        for child in sense.ExamplesOS + sense.SensesOS:
            child.Owner = sense
        imp = self._importer([_entry("e1", sense)])

        result = imp.import_with_dependencies("LexEntry", ["e1"])

        self.assertEqual(result.num_errors, 0, [e.error_message for e in result.errors])
        self.assertEqual(self._texts("Examples", "example_text"), ["x-c", "x-b", "x-a"])
        self.assertEqual(self._texts("Senses", "gloss"), ["s1", "sub-c", "sub-b", "sub-a"])

    def test_two_root_entries_each_keep_their_sense_order(self):
        e2 = _entry("e2", _sense("t-c"), _sense("t-b"), _sense("t-a"))
        e1 = _entry("e1", *[_sense(g) for g in SENSE_GUIDS])
        imp = self._importer([e2, e1])

        result = imp.import_with_dependencies("LexEntry", ["e2", "e1"])

        self.assertEqual(result.num_errors, 0, [e.error_message for e in result.errors])
        glosses = self._texts("Senses", "gloss")
        self.assertEqual([g for g in glosses if g.startswith("t-")], ["t-c", "t-b", "t-a"])
        self.assertEqual([g for g in glosses if g.startswith("s-")], SENSE_GUIDS)

    def test_cycle_break_path_keeps_insertion_order(self):
        graph = DependencyGraph()
        for guid in ["e1"] + SENSE_GUIDS + ["x"]:
            graph.add_object(guid, "LexSense")
        for guid in SENSE_GUIDS:
            graph.add_dependency(guid, "e1", DependencyType.OWNERSHIP)
        graph.add_dependency("e1", "x", DependencyType.CROSS_REFERENCE)
        graph.add_dependency("x", "e1", DependencyType.REFERENCE)
        imp = self._importer([])

        order = [g for g, _ in imp._break_cycles_and_sort(graph)]

        self.assertEqual([g for g in order if g in SENSE_GUIDS], SENSE_GUIDS)


class TestSourceGuidsKept973(_Importer):
    def _first_import(self):
        pos, domain = _pos("pos-new"), _domain("sd-new")
        sense = _sense("s1", _msa("msa1", PartOfSpeechRA=pos), [domain])
        sense.ExamplesOS = [_example("x1")]
        sense.ExamplesOS[0].Owner = sense
        alt = FakeLcm("af1", "MoStemAllomorph", MorphTypeRA=MORPH_TYPE_STEM)
        entry = _entry(
            "e1",
            sense,
            alt_forms=[alt],
            prons=[FakeLcm("pr1", "LexPronunciation")],
            etymologies=[FakeLcm("et1", "LexEtymology")],
        )
        imp = self._importer([entry])
        result = imp.import_with_dependencies("LexEntry", ["e1"])
        self.assertEqual(result.num_errors, 0, [e.error_message for e in result.errors])
        return imp

    def _guid_passed(self, accessor):
        return [b.arguments.get("guid") for b in getattr(self.targets, accessor).bound_calls]

    def test_source_guid_reaches_create_for_types_that_can_keep_it(self):
        self._first_import()

        self.assertEqual(self._guid_passed("LexEntry"), ["e1"])
        self.assertEqual(self._guid_passed("Senses"), ["s1"])
        self.assertEqual(self._guid_passed("Examples"), ["x1"])
        self.assertEqual(self._guid_passed("POS"), ["pos-new"])
        self.assertEqual(self._guid_passed("SemanticDomains"), ["sd-new"])
        self.assertEqual(self._guid_passed("Allomorphs"), ["af1"])
        self.assertEqual(self._guid_passed("Pronunciations"), ["pr1"])
        self.assertEqual(self._guid_passed("Etymology"), ["et1"])

    def test_second_run_on_the_same_importer_creates_nothing(self):
        """Also guards the resolver's existence cache: a stale 'not in
        target' from run 1 would re-resolve and re-create the entry's tree."""
        imp = self._first_import()
        before = len(self.targets.created)

        result = imp.import_with_dependencies("LexEntry", ["e1"])

        self.assertEqual(result.num_errors, 0, [e.error_message for e in result.errors])
        self.assertEqual(self.targets.created[before:], [])
        self.assertEqual(result.num_created, 0)

    def test_second_run_with_a_new_importer_creates_nothing(self):
        imp = self._first_import()
        before = len(self.targets.created)
        imp2 = type(imp)(imp.source_project, imp.target_project)
        imp2.merger.copy_properties = Mock(return_value=True)

        result = imp2.import_with_dependencies("LexEntry", ["e1"])

        self.assertEqual(result.num_errors, 0, [e.error_message for e in result.errors])
        self.assertEqual(self.targets.created[before:], [])

    def test_shared_pos_imported_in_separate_runs_is_created_once(self):
        pos = _pos("pos-shared")
        e1 = _entry("e1", _sense("s1", _msa("msa1", PartOfSpeechRA=pos)))
        e2 = _entry("e2", _sense("s2", _msa("msa2", PartOfSpeechRA=pos)))
        imp = self._importer([e1, e2])

        r1 = imp.import_with_dependencies("LexEntry", ["e1"])
        r2 = imp.import_with_dependencies("LexEntry", ["e2"])

        self.assertEqual(r1.num_errors + r2.num_errors, 0)
        self.assertEqual(len(self.targets.created_of("POS")), 1)
        # e2's sense is linked to the POS run 1 created.
        stem_calls = self.targets.MSA.CreateStem.call_args_list
        self.assertEqual(len(stem_calls), 2)
        self.assertIs(stem_calls[0].args[1], stem_calls[1].args[1])

    def test_guid_not_kept_is_logged(self):
        imp = self._importer([_entry("e1", _sense("s1"))])
        make = self.targets.Senses.Create.side_effect

        def ignore_guid(*args, **kwargs):
            new = make(*args, **{k: v for k, v in kwargs.items() if k != "guid"})
            new.Guid = "t-new"
            return new

        self.targets.Senses.Create.side_effect = ignore_guid

        with self.assertLogs("flexicon.sync.hierarchical_importer", "WARNING") as logs:
            imp.import_with_dependencies("LexEntry", ["e1"])

        self.assertTrue(any("s1 was created under a new GUID" in m for m in logs.output), logs.output)

    def test_dry_run_passes_no_guid_and_creates_nothing(self):
        imp = self._importer([_entry("e1", _sense("s1"))])

        result = imp.import_with_dependencies("LexEntry", ["e1"], dry_run=True)

        self.assertEqual(self.targets.created, [])
        self.assertGreater(result.num_would_create, 0)

    def test_gramcat_create_is_not_given_a_guid(self):
        """GramCatOperations overrides POS Create without guid: not offered one."""
        from flexicon.code.Grammar.GramCatOperations import GramCatOperations
        from flexicon.code.Grammar.POSOperations import POSOperations
        from flexicon.sync import HierarchicalImporter
        from flexicon.sync.tests.ops_fakes import spec_ops

        self.assertTrue(HierarchicalImporter._create_takes_guid(spec_ops(POSOperations)))
        self.assertFalse(HierarchicalImporter._create_takes_guid(spec_ops(GramCatOperations)))


class _Ops(BaseOperations):
    def __init__(self):  # no project needed for the helper
        self.transactions = []

    def _TransactionCM(self, label):
        self.transactions.append(label)
        return contextlib.nullcontext()


class TestCreateOwnedWithGuid(unittest.TestCase):
    """BaseOperations._CreateOwnedWithGuid: the Create(Guid, owner) overload."""

    def setUp(self):
        self.ops = _Ops()
        self.owner, self.attach = object(), Mock()
        self.guid = object()  # a System.Guid stand-in: not parsed

    def test_guid_uses_the_two_argument_overload_and_does_not_attach_again(self):
        factory = Mock()

        obj = self.ops._CreateOwnedWithGuid(factory, self.guid, self.owner, self.attach, "ILexSense")

        factory.Create.assert_called_once_with(self.guid, self.owner)
        self.assertIs(obj, factory.Create.return_value)
        self.attach.assert_not_called()
        self.assertEqual(self.ops.transactions, ["Create ILexSense"])

    def test_unbindable_overload_falls_back_to_create_guid_and_attaches(self):
        """Live: pythonnet finds no Create(Guid, owner) on PartOfSpeechFactory."""
        made = object()

        def create(*args):
            if len(args) == 2:
                raise TypeError("No method matches given arguments")
            return made

        factory = Mock()
        factory.Create.side_effect = create

        obj = self.ops._CreateOwnedWithGuid(factory, self.guid, self.owner, self.attach, "IPartOfSpeech")

        self.assertIs(obj, made)
        self.assertEqual(factory.Create.call_args_list[-1].args, (self.guid,))
        self.attach.assert_called_once_with(made)

    def test_no_guid_creates_and_attaches(self):
        factory = Mock()

        obj = self.ops._CreateOwnedWithGuid(factory, None, self.owner, self.attach)

        factory.Create.assert_called_once_with()
        self.attach.assert_called_once_with(obj)

    def test_refused_guid_falls_back_to_a_new_one_with_a_warning(self):
        fresh = object()
        factory = Mock()
        factory.Create.side_effect = lambda *a: (_ for _ in ()).throw(RuntimeError("in use")) if a else fresh

        with self.assertLogs("flexicon", "WARNING") as logs:
            obj = self.ops._CreateOwnedWithGuid(factory, self.guid, self.owner, self.attach, "ILexSense")

        self.assertIs(obj, fresh)
        self.attach.assert_called_once_with(fresh)
        self.assertTrue(any("NOT preserved" in m for m in logs.output), logs.output)


if __name__ == "__main__":
    unittest.main()
