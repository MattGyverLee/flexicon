"""
Offline regression tests for issues #933, #934 and #927.

#933  DependencyResolver's ownership / reference maps named properties
      that do not exist or are not what they say: a sense's MSA was typed
      as a part of speech, PhonEnvironmentsRC (no such property) sat in
      the ownership map where the RC suffix was never read,
      VariantEntryTypesRS likewise, and VariantFormEntryBackRefs (a
      back-reference to ILexEntryRef objects) was followed as if the entry
      referenced other entries. Derived members were read off base-
      interface objects without a cast.
#934  HierarchicalImporter caught every Exception, so programming errors
      became SyncErrors; a dry run counted would-be creations as skipped.
#927  Cycle edges, import_related's config, ASCII log text.

Stand-in objects only; no FLEx project is opened.

Platform: Python.NET, FieldWorks 9+ (offline)
Copyright (c) 2026 the flexicon contributors.
"""

import logging
import unittest
from unittest.mock import Mock, patch

from flexicon.code.exceptions import FP_ParameterError, FP_ReadOnlyError
from flexicon.sync import HierarchicalImporter
from flexicon.sync.dependency_graph import CircularDependencyError, DependencyGraph, DependencyType
from flexicon.sync.dependency_resolver import (
    IMPORT_DATA_ERRORS,
    DependencyConfig,
    DependencyResolver,
    _check_property_paths,
    is_import_data_error,
)
from flexicon.sync.tests.test_hierarchical_importer import _obj, _project
from flexicon.sync.tests.test_hierarchical_importer_owners import FakeLcm


class BaseView:
    """
    An LCM object seen through a base interface (IMoForm, IMoMorphSynAnalysis,
    ICmObject): only Guid / ClassName, no derived members until cast.
    """

    def __init__(self, real):
        self.real = real
        self.Guid = real.Guid
        self.ClassName = real.ClassName


def _fake_cast(obj):
    return obj.real if isinstance(obj, BaseView) else obj


def _resolver(target_guids=()):
    """Resolver whose target has exactly ``target_guids``; source lookups find nothing."""
    tgt = Mock()

    def target_object(guid):
        if guid in target_guids:
            return object()
        raise FP_ParameterError("not found")

    tgt.Object = Mock(side_effect=target_object)
    src = Mock()
    src.Object = Mock(side_effect=FP_ParameterError("not found"))
    return DependencyResolver(src, tgt)


def _resolve(obj, object_type, **config):
    config = DependencyConfig(**config)
    with patch("flexicon.sync.dependency_resolver.cast_to_concrete", side_effect=_fake_cast):
        return _resolver().resolve_dependencies(obj, object_type, config)


def _sense_with_msa(msa):
    return FakeLcm("s1", "LexSense", SensesOS=[], ExamplesOS=[], SemanticDomainsRC=[], MorphoSyntaxAnalysisRA=msa)


# ---------------------------------------------------------------------------
# #933: reference map
# ---------------------------------------------------------------------------


class TestSenseMsaIsNotAPartOfSpeech(unittest.TestCase):
    def test_pos_reached_through_stem_msa(self):
        noun = FakeLcm("pos-n", "PartOfSpeech")
        msa = FakeLcm("msa1", "MoStemMsa", PartOfSpeechRA=noun)
        graph = _resolve(_sense_with_msa(msa), "LexSense")

        self.assertNotIn("msa1", graph, "the MSA itself must not enter the graph as a POS")
        self.assertIn("pos-n", graph)
        self.assertEqual(graph.nodes["pos-n"].object_type, "PartOfSpeech")
        self.assertIs(graph.nodes["pos-n"].obj, noun)
        self.assertEqual(graph.nodes["s1"].dependency_types["pos-n"], DependencyType.REFERENCE)

    def test_derivational_msa_gives_from_and_to_pos(self):
        verb, noun = FakeLcm("pos-v", "PartOfSpeech"), FakeLcm("pos-n", "PartOfSpeech")
        msa = FakeLcm("msa1", "MoDerivAffMsa", FromPartOfSpeechRA=verb, ToPartOfSpeechRA=noun)
        graph = _resolve(_sense_with_msa(msa), "LexSense")
        self.assertEqual({g for g in graph.nodes if g.startswith("pos-")}, {"pos-v", "pos-n"})
        self.assertNotIn("msa1", graph)

    def test_msa_behind_base_interface_is_cast_before_reading_pos(self):
        """MorphoSyntaxAnalysisRA is typed IMoMorphSynAnalysis: PartOfSpeechRA needs the cast."""
        noun = FakeLcm("pos-n", "PartOfSpeech")
        msa = BaseView(FakeLcm("msa1", "MoStemMsa", PartOfSpeechRA=noun))
        self.assertFalse(hasattr(msa, "PartOfSpeechRA"))
        graph = _resolve(_sense_with_msa(msa), "LexSense")
        self.assertIn("pos-n", graph)

    def test_null_msa_and_null_pos_are_skipped(self):
        graph = _resolve(_sense_with_msa(None), "LexSense")
        self.assertEqual(set(graph.nodes), {"s1"})
        msa = FakeLcm("msa1", "MoStemMsa", PartOfSpeechRA=None)
        graph = _resolve(_sense_with_msa(msa), "LexSense")
        self.assertEqual(set(graph.nodes), {"s1"})


class TestAllomorphReferences(unittest.TestCase):
    def _entry(self, form):
        return FakeLcm("e1", "LexEntry", LexemeFormOA=None, AlternateFormsOS=[form], PronunciationsOS=[], SensesOS=[], EtymologyOS=[])

    def test_morph_type_read_after_cast(self):
        """AlternateFormsOS items are typed IMoForm; the resolver casts before reading."""
        mt = FakeLcm("mt", "MoMorphType")
        form = BaseView(FakeLcm("af1", "MoStemAllomorph", MorphTypeRA=mt, PhoneEnvRC=[FakeLcm("env1", "PhEnvironment")]))
        graph = _resolve(self._entry(form), "LexEntry")
        self.assertEqual(graph.nodes["af1"].dependency_types["mt"], DependencyType.REFERENCE)
        # Environments are deliberately not followed (no faithful import path).
        self.assertNotIn("env1", graph)

    def test_graph_stores_the_cast_object(self):
        form = BaseView(FakeLcm("af1", "MoStemAllomorph", MorphTypeRA=None, PhoneEnvRC=[]))
        graph = _resolve(self._entry(form), "LexEntry")
        self.assertIsInstance(graph.nodes["af1"].obj, FakeLcm)

    def test_null_morph_type_is_skipped(self):
        form = FakeLcm("af1", "MoAffixProcess", MorphTypeRA=None)
        graph = _resolve(self._entry(form), "LexEntry")
        self.assertEqual(set(graph.nodes), {"e1", "af1"})


class TestEntryBackReferencesNotFollowed(unittest.TestCase):
    def test_variant_back_refs_and_entry_refs_not_in_graph(self):
        """VariantFormEntryBackRefs yields ILexEntryRef objects pointing AT the entry."""
        back_ref = FakeLcm("ref1", "LexEntryRef")
        entry_ref = FakeLcm("ref2", "LexEntryRef")
        entry = FakeLcm(
            "e1",
            "LexEntry",
            LexemeFormOA=None,
            AlternateFormsOS=[],
            PronunciationsOS=[],
            SensesOS=[],
            EtymologyOS=[],
            EntryRefsOS=[entry_ref],
            VariantFormEntryBackRefs=[back_ref],
            VariantEntryTypesRS=[FakeLcm("vt", "LexEntryType")],
        )
        graph = _resolve(entry, "LexEntry")
        self.assertEqual(set(graph.nodes), {"e1"})


# ---------------------------------------------------------------------------
# #933: maps are well-formed
# ---------------------------------------------------------------------------


class TestMapsAreReadable(unittest.TestCase):
    def test_every_ownership_entry_has_an_owning_suffix(self):
        r = _resolver()
        for entries in r.ownership_map.values():
            for prop, _ in entries:
                self.assertTrue(prop.endswith(("OA", "OS", "OC")), prop)

    def test_every_reference_path_ends_in_a_reference_suffix(self):
        r = _resolver()
        for entries in r.reference_map.values():
            for path, _ in entries:
                self.assertTrue(path.split(".")[-1].endswith(("RA", "RS", "RC")), path)

    def test_unreadable_entries_are_refused(self):
        with self.assertRaises(ValueError):
            _check_property_paths({"MoForm": [("PhonEnvironmentsRC", "PhEnvironment")]}, ("OA", "OS", "OC"), "ownership_map")
        with self.assertRaises(ValueError):
            _check_property_paths({"LexEntry": [("VariantFormEntryBackRefs", "LexEntry")]}, ("RA", "RS", "RC"), "reference_map")
        with self.assertRaises(ValueError):
            _check_property_paths({"LexSense": [("A.B.CRA", "X")]}, ("RA",), "reference_map")

    def test_every_referenced_type_has_an_import_accessor_or_is_shared(self):
        """Referenced types either import through an accessor or are shared across projects (morph types)."""
        from flexicon.sync.hierarchical_importer import LCM_TYPE_TO_ACCESSOR

        r = _resolver()
        for mapping in (r.ownership_map, r.reference_map):
            for entries in mapping.values():
                for _, graph_type in entries:
                    self.assertTrue(graph_type in LCM_TYPE_TO_ACCESSOR or graph_type == "MoMorphType", graph_type)


# ---------------------------------------------------------------------------
# #934: exception policy
# ---------------------------------------------------------------------------


class TestProgrammingErrorsPropagate(unittest.TestCase):
    def _importer(self, side_effect):
        imp = HierarchicalImporter(_project({"g1": _obj("g1")}), _project())

        def resolve(obj, object_type, config):
            g = DependencyGraph()
            g.add_object("g1", object_type, _obj("g1"))
            return g

        imp.resolver.resolve_dependencies = resolve
        imp.merger.create_object = Mock(side_effect=side_effect)
        return imp

    def _run(self, imp):
        return imp.import_with_dependencies("LexEntry", ["g1"], validate_references=False)

    def test_type_error_from_create_propagates(self):
        with self.assertRaises(TypeError):
            self._run(self._importer(TypeError("bug")))

    def test_attribute_error_from_create_propagates(self):
        with self.assertRaises(AttributeError):
            self._run(self._importer(AttributeError("bug")))

    def test_type_error_wrapped_by_create_object_propagates(self):
        """create_object re-raises everything as RuntimeError(...) from the original."""
        try:
            raise RuntimeError("Object creation failed: bug") from TypeError("bug")
        except RuntimeError as wrapped:
            err = wrapped
        with self.assertRaises(RuntimeError):
            self._run(self._importer(err))

    def test_data_error_wrapped_by_create_object_is_recorded(self):
        try:
            raise RuntimeError("Object creation failed: bad value") from ValueError("bad value")
        except RuntimeError as wrapped:
            err = wrapped
        result = self._run(self._importer(err))
        self.assertEqual(result.num_errors, 1)
        self.assertEqual(result.errors[0].object_guid, "g1")

    def test_bare_runtime_error_from_merge_ops_is_recorded(self):
        """merge_ops raises a bare RuntimeError for data conditions (stuck writing-system text)."""
        try:
            raise RuntimeError("Object creation failed: stuck") from RuntimeError("stuck")
        except RuntimeError as wrapped:
            err = wrapped
        result = self._run(self._importer(err))
        self.assertEqual(result.num_errors, 1)

    def test_runtime_error_subclass_propagates(self):
        with self.assertRaises(NotImplementedError):
            self._run(self._importer(NotImplementedError("bug")))

    def test_read_only_propagates(self):
        with self.assertRaises(FP_ReadOnlyError):
            self._run(self._importer(FP_ReadOnlyError()))

    def test_resolver_type_error_propagates(self):
        imp = HierarchicalImporter(_project({"g1": _obj("g1")}), _project())
        imp.resolver.resolve_dependencies = Mock(side_effect=TypeError("bug"))
        with self.assertRaises(TypeError):
            self._run(imp)

    def test_resolver_data_error_is_recorded(self):
        imp = HierarchicalImporter(_project({"g1": _obj("g1")}), _project())
        imp.resolver.resolve_dependencies = Mock(side_effect=FP_ParameterError("unreadable"))
        result = self._run(imp)
        self.assertEqual(result.num_errors, 1)
        self.assertEqual(result.errors[0].operation, "import")

    def test_unsupported_type_is_still_a_per_object_error(self):
        """_get_operations raises FP_ParameterError now that AttributeError propagates."""
        imp = HierarchicalImporter(_project(), _project())
        graph = DependencyGraph()
        graph.add_object("x", "NoSuchType", _obj("x"))
        from flexicon.sync.engine import SyncResult

        imp.target_project = Mock(spec=["Object", "writeEnabled"])
        imp.target_project.Object = Mock(side_effect=FP_ParameterError("no"))
        result = SyncResult("NoSuchType")
        imp._import_objects(graph, graph.get_import_order(), result, None, dry_run=False)
        self.assertEqual(result.num_errors, 1)

    def test_dotnet_exception_is_a_data_error(self):
        dotnet = [t for t in IMPORT_DATA_ERRORS if t.__module__ == "System"]
        if not dotnet:
            self.skipTest("pythonnet System.Exception not available")
        import System

        self.assertTrue(is_import_data_error(System.ArgumentException("bad")))


class TestTargetLookupDoesNotHideBugs(unittest.TestCase):
    """A swallowed bug in an existence check reads as "not in target": a duplicate."""

    def test_resolver_exists_in_target(self):
        r = _resolver(target_guids={"there"})
        self.assertTrue(r._exists_in_target("there"))
        self.assertFalse(r._exists_in_target("missing"))
        r.target_project.Object = Mock(side_effect=TypeError("bug"))
        r.clear_cache()
        with self.assertRaises(TypeError):
            r._exists_in_target("x")

    def test_importer_lookup_in_target(self):
        tgt = _project()
        tgt.Object = Mock(side_effect=TypeError("bug"))
        imp = HierarchicalImporter(_project(), tgt)
        with self.assertRaises(TypeError):
            imp._lookup_in_target("x")


# ---------------------------------------------------------------------------
# #934: dry run
# ---------------------------------------------------------------------------


class TestDryRunCounts(unittest.TestCase):
    def test_unsupported_type_is_an_error_in_a_dry_run_too(self):
        imp = HierarchicalImporter(_project(), _project())
        imp.target_project = Mock(spec=["Object", "writeEnabled"])
        imp.target_project.Object = Mock(side_effect=FP_ParameterError("no"))
        graph = DependencyGraph()
        graph.add_object("x", "NoSuchType", _obj("x"))
        from flexicon.sync.engine import SyncResult

        result = SyncResult("NoSuchType")
        imp._import_objects(graph, graph.get_import_order(), result, None, dry_run=True)
        self.assertEqual((result.num_would_create, result.num_errors), (0, 1))

    def test_would_create_not_in_total(self):
        from flexicon.sync.engine import SyncResult

        result = SyncResult("LexEntry")
        result.would_create()
        self.assertEqual(result.total, 0)
        self.assertNotIn("Would create", SyncResult("LexEntry").summary())


# ---------------------------------------------------------------------------
# #927
# ---------------------------------------------------------------------------


class TestCycleEdges(unittest.TestCase):
    def test_closed_and_open_cycles_give_the_same_edges(self):
        closed = HierarchicalImporter._cycle_edges(["a", "b", "c", "a"])
        opened = HierarchicalImporter._cycle_edges(["a", "b", "c"])
        self.assertEqual(closed, [("a", "b"), ("b", "c"), ("c", "a")])
        self.assertEqual(opened, closed)

    def test_closing_edge_of_an_open_cycle_is_considered(self):
        """Only the edge back to the start is a cross-reference: it must be the one broken."""
        imp = HierarchicalImporter(_project(), _project())
        g = DependencyGraph()
        for guid in "abc":
            g.add_object(guid, "LexEntry", _obj(guid))
        g.add_dependency("a", "b", DependencyType.OWNERSHIP)
        g.add_dependency("b", "c", DependencyType.OWNERSHIP)
        g.add_dependency("c", "a", DependencyType.CROSS_REFERENCE)
        real_detect = g.detect_cycles
        calls = []

        def open_cycles():
            calls.append(1)
            return [["a", "b", "c"]] if len(calls) == 1 else real_detect()

        g.detect_cycles = open_cycles
        imp._break_cycles_and_sort(g)
        self.assertNotIn("a", g.nodes["c"].dependencies)
        self.assertIn("b", g.nodes["a"].dependencies)

    def test_circular_dependency_message_is_ascii(self):
        str(CircularDependencyError(["a", "b", "a"])).encode("ascii")


class TestImportRelatedHonoursConfig(unittest.TestCase):
    def _importer(self):
        src = _project({"a": _obj("a")})
        imp = HierarchicalImporter(src, _project())

        def resolve(obj, object_type, config):
            g = DependencyGraph()
            g.add_object("a", "CmSemanticDomain", _obj("a"))
            g.add_object("b", "CmSemanticDomain", _obj("b"))
            g.add_dependency("a", "b", DependencyType.REFERENCE)
            g.add_dependency("b", "a", DependencyType.REFERENCE)
            return g

        imp.resolver.resolve_dependencies = resolve
        return imp

    def test_cycle_raises_by_default(self):
        with self.assertRaises(CircularDependencyError):
            self._importer().import_related("CmSemanticDomain", "a", validate_references=False, dry_run=True)

    def test_allow_cycles_is_honoured(self):
        result = self._importer().import_related(
            "CmSemanticDomain",
            "a",
            validate_references=False,
            dry_run=True,
            config=DependencyConfig(allow_cycles=True),
        )
        self.assertEqual(result.num_errors, 0)
        self.assertEqual(result.num_would_create, 2)

    def test_main_object_resolved_without_owned_objects(self):
        imp = HierarchicalImporter(_project({"a": _obj("a")}), _project())
        seen = []

        def resolve(obj, object_type, config):
            seen.append(config)
            g = DependencyGraph()
            g.add_object("a", object_type, obj)
            return g

        imp.resolver.resolve_dependencies = resolve
        imp.import_related("CmSemanticDomain", "a", validate_references=False, dry_run=True, config=DependencyConfig(max_reference_depth=5))
        self.assertFalse(seen[0].include_owned)
        self.assertEqual(seen[0].max_reference_depth, 5)

    def test_graph_summary_logged_without_progress_callback(self):
        imp = self._importer()
        with self.assertLogs("flexicon.sync.hierarchical_importer", level=logging.INFO) as logs:
            imp.import_related(
                "CmSemanticDomain", "a", validate_references=False, dry_run=True, config=DependencyConfig(allow_cycles=True)
            )
        self.assertTrue(any("Total Objects" in line or "DEPENDENCY" in line.upper() for line in logs.output), logs.output)


if __name__ == "__main__":
    unittest.main()
