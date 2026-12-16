"""
Offline regression tests for HierarchicalImporter issues #962, #953, #954.

- #962: with the default validate_references=True the importer refused
  nearly every real entry. The validator checked the sense's MSA (never in
  the target: MSAs are owned by the entry) and treated references the same
  run imports as missing.
- #953: the importer imported a sense's part of speech and semantic
  domains but never linked the new sense to them; a sub-category was
  imported without its owning part of speech.
- #954: MergeOperations re-raised every exception as RuntimeError, so a
  programming error inside create_object reached callers disguised.

These run the REAL DependencyResolver, validator, importer and
create_object against stand-in LCM objects and signature-checked
Operations fakes (ops_fakes.spec_ops). No FLEx project is opened.

Platform: Python.NET, FieldWorks 9+ (offline)
Copyright (c) 2026 the flexicon contributors.
"""

import unittest
from unittest.mock import Mock, create_autospec

from flexicon.code.Lexicon.MSAOperations import MSAOperations
from flexicon.code.Lexicon.SemanticDomainOperations import SemanticDomainOperations
from flexicon.code.exceptions import FP_ParameterError
from flexicon.sync import HierarchicalImporter
from flexicon.sync.dependency_graph import DependencyType
from flexicon.sync.dependency_resolver import DependencyConfig, DependencyResolver
from flexicon.sync.tests.ops_fakes import spec_ops
from flexicon.sync.tests.test_hierarchical_importer_owners import (
    MORPH_TYPE_STEM,
    FakeLcm,
    TargetOps,
    _source_ops_project,
)
from flexicon.sync.validation import LinguisticValidator, ValidationError, ValidationSeverity

POS_LIST = FakeLcm("pos-list", "CmPossibilityList")
DOMAIN_LIST = FakeLcm("sd-list", "CmPossibilityList")


def _pos(guid, owner=POS_LIST):
    pos = FakeLcm(guid, "PartOfSpeech")
    pos.Owner = owner
    return pos


def _domain(guid, owner=DOMAIN_LIST):
    domain = FakeLcm(guid, "CmSemanticDomain")
    domain.Owner = owner
    return domain


def _msa(guid, class_name="MoStemMsa", **pos_props):
    return FakeLcm(guid, class_name, **pos_props)


def _sense(guid, msa=None, domains=()):
    return FakeLcm(
        guid, "LexSense", SensesOS=[], ExamplesOS=[], SemanticDomainsRC=list(domains), MorphoSyntaxAnalysisRA=msa
    )


def _entry(*senses):
    lexeme_form = FakeLcm("lf1", "MoStemAllomorph", MorphTypeRA=MORPH_TYPE_STEM)
    return FakeLcm(
        "e1", "LexEntry", LexemeFormOA=lexeme_form, AlternateFormsOS=[], PronunciationsOS=[], SensesOS=list(senses),
        EtymologyOS=[],
    )


def _all(*roots):
    """Every source object reachable from roots, by GUID (owners included)."""
    found = {}

    def visit(obj):
        if obj is None or not hasattr(obj, "Guid") or obj.Guid in found:
            return
        found[obj.Guid] = obj
        for name, value in vars(obj).items():
            if name == "Guid":
                continue
            for item in value if isinstance(value, list) else [value]:
                if isinstance(item, FakeLcm):
                    visit(item)

    for root in roots:
        visit(root)
    return found


class _Targets(TargetOps):
    """TargetOps plus SemanticDomains, and an MSA accessor that makes MSAs."""

    def __init__(self):
        super().__init__()
        self.SemanticDomains = self._ops(SemanticDomainOperations, "SemanticDomains", owned=False)
        # Autospec: every Create* call is bound against the real signature.
        self.MSA = create_autospec(MSAOperations, instance=True)
        self.msas = []
        for method in ("CreateStem", "CreateInflAff", "CreateUnclassifiedAffix", "CreateDerivAff"):
            getattr(self.MSA, method).side_effect = self._make_msa(method)

    def _make_msa(self, method):
        def make(sense, *args, **kwargs):
            msa = FakeLcm(f"t-msa-{len(self.msas)}", method)
            sense.MorphoSyntaxAnalysisRA = msa
            self.msas.append(msa)
            return msa

        return make

    def created_of(self, accessor):
        return [new for a, _, new in self.created if a == accessor]


def _target_project(targets, objects=None):
    """Object() raises FP_ParameterError for an unknown GUID, as FLExProject does."""
    objects = dict(objects or {})

    def lookup(guid):
        if guid not in objects:
            raise FP_ParameterError(f"Invalid parameter, hvoOrGuid {guid}")
        return objects[guid]

    tgt = Mock()
    tgt.writeEnabled = True
    tgt.Object = Mock(side_effect=lookup)
    for accessor in (
        "LexEntry",
        "Senses",
        "Examples",
        "Allomorphs",
        "Pronunciations",
        "Etymology",
        "POS",
        "SemanticDomains",
        "MSA",
    ):
        setattr(tgt, accessor, getattr(targets, accessor))
    return tgt


def _source_project(objects):
    src = _source_ops_project(objects)
    ops = spec_ops(SemanticDomainOperations)
    ops.GetName.side_effect = lambda o: f"GetName:{o.Guid}"
    ops.GetNumber.side_effect = lambda o: f"num:{o.Guid}"
    src.SemanticDomains = ops
    return src


class _Base(unittest.TestCase):
    def _importer(self, roots, target_objects=None):
        self.targets = _Targets()
        target = {"mt-stem": MORPH_TYPE_STEM}
        target.update(target_objects or {})
        imp = HierarchicalImporter(_source_project(_all(*roots)), _target_project(self.targets, target))
        imp.merger.copy_properties = Mock(return_value=True)
        return imp

    def _sense_targets(self):
        return self.targets.created_of("Senses")

    def _target_sense(self, source_guid):
        """The target sense created from source_guid (the fake gloss text names it)."""
        for bound, new in zip(self.targets.Senses.bound_calls, self._sense_targets()):
            if str(bound.arguments["gloss"]).endswith(f":{source_guid}"):
                return new
        raise AssertionError(f"no target sense for {source_guid}")


class TestDefaultValidationAcceptsRealEntries(_Base):
    """#962: the default validate_references=True."""

    def test_entry_with_new_pos_and_domain_imports_with_default_validation(self):
        """Before #962: CRITICAL 'Referenced POS/MSA does not exist' for the MSA -> ValidationError."""
        pos, domain = _pos("pos-new"), _domain("sd-new")
        entry = _entry(_sense("s1", _msa("msa1", PartOfSpeechRA=pos), [domain]))
        imp = self._importer([entry])

        result = imp.import_with_dependencies("LexEntry", ["e1"])  # validate_references defaults to True

        self.assertEqual(result.num_errors, 0, [e.error_message for e in result.errors])
        created = {c.object_guid for c in result.changes}
        self.assertTrue({"e1", "s1", "pos-new", "sd-new"} <= created, created)
        self.assertNotIn("msa1", created)

    def test_missing_pos_not_imported_still_blocks(self):
        """resolve_references=False: the POS is neither in the target nor imported -> CRITICAL."""
        entry = _entry(_sense("s1", _msa("msa1", PartOfSpeechRA=_pos("pos-new"))))
        imp = self._importer([entry])

        with self.assertRaises(ValidationError) as ctx:
            imp.import_with_dependencies("LexEntry", ["e1"], config=DependencyConfig(resolve_references=False))

        issues = [i for i in ctx.exception.result.issues if i.severity == ValidationSeverity.CRITICAL]
        self.assertEqual([i.details.get("pos_guid") for i in issues], ["pos-new"])
        self.assertEqual(self.targets.created, [])

    def test_morph_type_missing_from_target_is_not_satisfied_by_the_graph(self):
        """A MoMorphType node has no import path, so it does not count as imported."""
        entry = _entry(_sense("s1"))
        imp = self._importer([entry])
        imp.target_project.Object.side_effect = lambda g: (_ for _ in ()).throw(FP_ParameterError(g))

        with self.assertRaises(ValidationError) as ctx:
            imp.import_with_dependencies("LexEntry", ["e1"])

        messages = [i.message for i in ctx.exception.result.issues if i.severity == ValidationSeverity.CRITICAL]
        self.assertTrue(any("Morph type" in m for m in messages), messages)


class TestValidatorImportSet(unittest.TestCase):
    """#962 at the validator level."""

    def _validator(self, objects=None):
        objects = dict(objects or {})

        def lookup(guid):
            if guid not in objects:
                raise FP_ParameterError(guid)
            return objects[guid]

        return LinguisticValidator(Mock(Object=Mock(side_effect=lookup)))

    def test_unknown_guid_is_critical_not_a_warning(self):
        """Object() raises FP_ParameterError for an unknown GUID. Before #962 that
        escaped to the catch-all: one WARNING and the remaining checks skipped."""
        sense = _sense("s1", _msa("msa1", PartOfSpeechRA=_pos("pos1")), [_domain("sd1")])
        sense.Owner = FakeLcm("e1", "LexEntry")

        result = self._validator().validate_before_create(sense, Mock(), "LexSense")

        categories = sorted(i.category for i in result.issues if i.severity == ValidationSeverity.CRITICAL)
        self.assertEqual(categories, ["missing_parent", "missing_reference", "missing_reference"])
        self.assertFalse(any(i.category == "validation_error" for i in result.issues))

    def test_pos_behind_msa_is_checked_not_the_msa(self):
        pos = _pos("pos1")
        sense = _sense("s1", _msa("msa1", PartOfSpeechRA=pos))

        result = self._validator({"pos1": pos}).validate_before_create(sense, Mock(), "LexSense")

        self.assertFalse(result.has_critical, [str(i) for i in result.issues])

    def test_derivational_msa_checks_from_and_to(self):
        sense = _sense("s1", _msa("msa1", "MoDerivAffMsa", FromPartOfSpeechRA=_pos("v"), ToPartOfSpeechRA=_pos("n")))

        result = self._validator({"v": object()}).validate_before_create(sense, Mock(), "LexSense")

        missing = [(i.details["msa_property"], i.details["pos_guid"]) for i in result.issues if i.severity == ValidationSeverity.CRITICAL]
        self.assertEqual(missing, [("ToPartOfSpeechRA", "n")])

    def test_imported_references_owner_and_owned_objects_are_satisfied(self):
        example, sub = FakeLcm("x1", "LexExampleSentence"), _sense("sub1")
        sense = _sense("s1", _msa("msa1", PartOfSpeechRA=_pos("pos1")), [_domain("sd1")])
        sense.ExamplesOS, sense.SensesOS = [example], [sub]
        sense.Owner = FakeLcm("e1", "LexEntry")

        result = self._validator().validate_before_create(
            sense, Mock(), "LexSense", importing_guids={"pos1", "sd1", "e1", "x1", "sub1"}
        )

        self.assertFalse(result.has_critical, [str(i) for i in result.issues])
        self.assertFalse(any(i.category == "owned_objects" for i in result.issues))

    def test_owned_objects_left_behind_are_still_reported(self):
        sense = _sense("s1")
        sense.ExamplesOS = [FakeLcm("x1", "LexExampleSentence"), FakeLcm("x2", "LexExampleSentence")]

        result = self._validator().validate_before_create(sense, Mock(), "LexSense", importing_guids={"x1"})

        (issue,) = [i for i in result.issues if i.category == "owned_objects"]
        self.assertEqual(issue.details, {"num_examples": 1})

    def test_one_object_mode_unchanged_without_import_set(self):
        """SelectiveImport passes no import set: owner and references must be in the target."""
        sense = _sense("s1", domains=[_domain("sd1")])
        sense.Owner = FakeLcm("e1", "LexEntry")

        result = self._validator().validate_before_create(sense, Mock(), "LexSense")

        self.assertEqual(result.num_critical, 2)

    def test_programming_error_propagates(self):
        validator = LinguisticValidator(Mock(Object=Mock(side_effect=TypeError("bug"))))
        with self.assertRaises(TypeError):
            validator.validate_before_create(_sense("s1", domains=[_domain("sd1")]), Mock(), "LexSense")

    def test_data_error_becomes_a_warning(self):
        validator = LinguisticValidator(Mock(Object=Mock(side_effect=ValueError("unreadable"))))
        result = validator.validate_before_create(_sense("s1", domains=[_domain("sd1")]), Mock(), "LexSense")
        self.assertEqual([i.category for i in result.issues], ["validation_error"])

    def test_report_is_ascii(self):
        validator = self._validator()
        result = validator.validate_before_create(_sense("s1", domains=[_domain("sd1")]), Mock(), "LexSense")
        self.assertTrue(result.detailed_report().isascii(), result.detailed_report())


class TestSensesLinkedToReferences(_Base):
    """#953: the new sense points at the imported (or existing) POS and domains."""

    def test_new_sense_gets_msa_with_imported_pos_and_domains(self):
        pos, new_domain, shared_domain = _pos("pos-new"), _domain("sd-new"), _domain("sd-shared")
        entry = _entry(_sense("s1", _msa("msa1", PartOfSpeechRA=pos), [new_domain, shared_domain]))
        target_shared = FakeLcm("sd-shared", "CmSemanticDomain")  # same GUID in both projects
        imp = self._importer([entry], {"sd-shared": target_shared})

        result = imp.import_with_dependencies("LexEntry", ["e1"])

        self.assertEqual(result.num_errors, 0, [e.error_message for e in result.errors])
        (target_sense,) = self._sense_targets()
        (target_pos,) = self.targets.created_of("POS")
        (target_domain,) = self.targets.created_of("SemanticDomains")
        self.targets.MSA.CreateStem.assert_called_once_with(target_sense, target_pos)
        self.assertEqual(
            self.targets.Senses.AddSemanticDomain.call_args_list,
            [unittest.mock.call(target_sense, target_domain), unittest.mock.call(target_sense, target_shared)],
        )
        # The MSA is not a change of its own (the #963 live test pins this).
        self.assertEqual({c.object_type for c in result.changes} & {"MoStemMsa"}, set())

    def test_existing_pos_in_target_is_linked(self):
        pos = _pos("pos-shared")
        target_pos = FakeLcm("pos-shared", "PartOfSpeech")
        imp = self._importer([_entry(_sense("s1", _msa("msa1", PartOfSpeechRA=pos)))], {"pos-shared": target_pos})

        imp.import_with_dependencies("LexEntry", ["e1"])

        (target_sense,) = self._sense_targets()
        self.targets.MSA.CreateStem.assert_called_once_with(target_sense, target_pos)
        self.assertEqual(self.targets.created_of("POS"), [])

    def test_senses_sharing_an_msa_share_the_new_one(self):
        msa = _msa("msa1", PartOfSpeechRA=_pos("pos-new"))
        imp = self._importer([_entry(_sense("s1", msa), _sense("s2", msa))])

        imp.import_with_dependencies("LexEntry", ["e1"])

        self.assertEqual(self.targets.MSA.CreateStem.call_count, 1)
        first = self.targets.MSA.CreateStem.call_args.args[0]
        (second,) = [t for t in self._sense_targets() if t is not first]
        self.targets.Senses.SetGrammaticalInfo.assert_called_once_with(second, first.MorphoSyntaxAnalysisRA)

    def test_affix_msa_classes_map_to_their_creators(self):
        v, n = _pos("v"), _pos("n")
        entry = _entry(
            _sense("s1", _msa("m1", "MoInflAffMsa", PartOfSpeechRA=v)),
            _sense("s2", _msa("m2", "MoUnclassifiedAffixMsa", PartOfSpeechRA=n)),
            _sense("s3", _msa("m3", "MoDerivAffMsa", FromPartOfSpeechRA=v, ToPartOfSpeechRA=n)),
        )
        tv, tn = FakeLcm("v", "PartOfSpeech"), FakeLcm("n", "PartOfSpeech")
        imp = self._importer([entry], {"v": tv, "n": tn})

        imp.import_with_dependencies("LexEntry", ["e1"])

        s1, s2, s3 = (self._target_sense(g) for g in ("s1", "s2", "s3"))
        self.targets.MSA.CreateInflAff.assert_called_once_with(s1, tv)
        self.targets.MSA.CreateUnclassifiedAffix.assert_called_once_with(s2, tn)
        self.targets.MSA.CreateDerivAff.assert_called_once_with(s3, tv, to_pos=tn)

    def test_msa_without_pos_is_recreated_without_pos(self):
        imp = self._importer([_entry(_sense("s1", _msa("msa1")))])

        imp.import_with_dependencies("LexEntry", ["e1"])

        (target_sense,) = self._sense_targets()
        self.targets.MSA.CreateStem.assert_called_once_with(target_sense, None)

    def test_pos_neither_in_target_nor_imported_is_left_unset(self):
        imp = self._importer([_entry(_sense("s1", _msa("msa1", PartOfSpeechRA=_pos("pos-new"))))])

        with self.assertLogs("flexicon.sync.hierarchical_importer", level="WARNING") as logs:
            result = imp.import_with_dependencies(
                "LexEntry", ["e1"], config=DependencyConfig(resolve_references=False), validate_references=False
            )

        self.assertEqual(result.num_errors, 0)
        self.targets.MSA.CreateStem.assert_not_called()
        self.assertTrue(any("pos-new" in m for m in logs.output), logs.output)

    def test_dry_run_links_nothing(self):
        imp = self._importer([_entry(_sense("s1", _msa("msa1", PartOfSpeechRA=_pos("pos-new")), [_domain("sd1")]))])

        imp.import_with_dependencies("LexEntry", ["e1"], dry_run=True)

        self.targets.MSA.CreateStem.assert_not_called()
        self.targets.Senses.AddSemanticDomain.assert_not_called()

    def test_link_data_error_is_recorded_and_sense_kept(self):
        imp = self._importer([_entry(_sense("s1", domains=[_domain("sd1")]))])
        self.targets.Senses.AddSemanticDomain.side_effect = FP_ParameterError("refused")

        result = imp.import_with_dependencies("LexEntry", ["e1"])

        self.assertEqual([(e.operation, e.object_guid) for e in result.errors], [("link", "s1")])
        self.assertIn("s1", {c.object_guid for c in result.changes})

    def test_link_programming_error_propagates(self):
        imp = self._importer([_entry(_sense("s1", domains=[_domain("sd1")]))])
        self.targets.Senses.AddSemanticDomain.side_effect = AttributeError("bug")

        with self.assertRaises(AttributeError):
            imp.import_with_dependencies("LexEntry", ["e1"])


class TestSubCategoryOwnerChain(_Base):
    """#953: a referenced sub-POS / sub-domain brings its owner along."""

    def test_sub_pos_imported_under_its_imported_parent(self):
        """Before: 'Owner pos-parent of PartOfSpeech pos-child is not in the target'."""
        parent = _pos("pos-parent")
        child = _pos("pos-child", owner=parent)
        imp = self._importer([_entry(_sense("s1", _msa("msa1", PartOfSpeechRA=child)))])

        result = imp.import_with_dependencies("LexEntry", ["e1"])

        self.assertEqual(result.num_errors, 0, [e.error_message for e in result.errors])
        created = [(p, n) for a, p, n in self.targets.created if a == "POS"]
        self.assertEqual(len(created), 2)
        (_, target_parent), (child_parent, target_child) = created
        self.assertIs(child_parent, target_parent)
        (target_sense,) = self._sense_targets()
        self.targets.MSA.CreateStem.assert_called_once_with(target_sense, target_child)

    def test_owner_already_in_target_is_used(self):
        parent = _pos("pos-parent")
        child = _pos("pos-child", owner=parent)
        target_parent = FakeLcm("pos-parent", "PartOfSpeech")
        imp = self._importer([_entry(_sense("s1", _msa("msa1", PartOfSpeechRA=child)))], {"pos-parent": target_parent})

        result = imp.import_with_dependencies("LexEntry", ["e1"])

        self.assertEqual(result.num_errors, 0, [e.error_message for e in result.errors])
        ((owner, _),) = [(p, n) for a, p, n in self.targets.created if a == "POS"]
        self.assertIs(owner, target_parent)

    def test_resolver_adds_owner_chain_beyond_reference_depth(self):
        grand = _domain("sd-1")
        parent = _domain("sd-1.1", owner=grand)
        child = _domain("sd-1.1.1", owner=parent)
        sense = _sense("s1", domains=[child])
        target = Mock()
        target.Object = Mock(side_effect=FP_ParameterError("unknown"))
        resolver = DependencyResolver(Mock(), target)

        graph = resolver.resolve_dependencies(sense, "LexSense", DependencyConfig(max_reference_depth=1))

        for owned, owner in (("sd-1.1.1", "sd-1.1"), ("sd-1.1", "sd-1")):
            self.assertEqual(graph.nodes[owned].dependency_types[owner], DependencyType.OWNERSHIP)
            self.assertIsNotNone(graph.nodes[owner].obj)
        self.assertNotIn("sd-list", graph.nodes)
        order = [g for g, _ in graph.get_import_order()]
        self.assertLess(order.index("sd-1"), order.index("sd-1.1"))
        self.assertLess(order.index("sd-1.1"), order.index("sd-1.1.1"))


class TestMergeOpsErrorsKeepTheirType(_Base):
    """#954 through the importer and the real create_object."""

    def test_type_error_in_create_reaches_the_caller_as_type_error(self):
        """Before: create_object wrapped it in RuntimeError, and the importer had to unwrap."""
        imp = self._importer([_entry(_sense("s1"))])
        real = self.targets.Senses.Create.side_effect

        def broken(*args, **kwargs):
            real(*args, **kwargs)
            raise TypeError("bug in the create path")

        self.targets.Senses.Create.side_effect = broken

        with self.assertRaises(TypeError):
            imp.import_with_dependencies("LexEntry", ["e1"])

    def test_data_error_in_create_is_recorded(self):
        imp = self._importer([_entry(_sense("s1"))])
        self.targets.Senses.Create.side_effect = FP_ParameterError("refused")

        result = imp.import_with_dependencies("LexEntry", ["e1"])

        self.assertEqual([(e.operation, e.object_guid) for e in result.errors], [("create", "s1")])


if __name__ == "__main__":
    unittest.main()
