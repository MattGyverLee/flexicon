"""
Unit tests for MergeOperations.copy_properties via ApplySyncableProperties
(issues #941 and #952).

#941: copy_properties copied only the six keys in its own setter table
(Form, Name, Gloss, Definition, Comment, CitationForm, plus MorphTypeRA).
Every other field from GetSyncableProperties -- a sense's DiscourseNote, a
bool such as IsAbstract, references such as SenseTypeRA -- was silently not
synced. It now hands the source properties to the target ops'
ApplySyncableProperties, with an optional writing-system map.

#952 / #955: an allomorph's MorphTypeRA arrives as the morph type's GUID
string. ApplySyncableProperties resolves it to the TARGET project's object
with that GUID (#971: merge_ops no longer resolves references itself).

Hand-written fakes, not ``Mock``: ``Mock`` answers ``hasattr`` for every
name and accepts any call signature, which is what hid both bugs.

Platform: offline (no FieldWorks / LCM required).
Copyright: Flexicon contributors.
"""

import contextlib
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from flexicon.code.BaseOperations import _apply_reference_props, _reference_props
from flexicon.code.exceptions import FP_ParameterError
from flexicon.code.lcm_casting import cast_to_concrete
from flexicon.sync import merge_ops
from flexicon.sync.engine import SyncEngine
from flexicon.sync.merge_ops import MergeOperations
from flexicon.sync.selective_import import SelectiveImport

STEM_GUID = "d7f713e8-e8cf-11d3-9764-00c04f186933"
SUFFIX_GUID = "d7f713dd-e8cf-11d3-9764-00c04f186933"
SENSE_TYPE_GUID = "11111111-2222-3333-4444-555555555555"


def _ref(guid, class_name="MoMorphType", owner=None):
    return SimpleNamespace(Guid=guid, ClassName=class_name, Owner=owner)


class _Project:
    """Target project: writing systems plus Object(guid) lookup."""

    def __init__(self, objects=()):
        self.writeEnabled = True
        self.objects = {str(o.Guid): o for o in objects}
        self.lookups = []
        wss = [SimpleNamespace(Id="en", Handle=7)]
        self.WritingSystems = SimpleNamespace(GetAll=lambda: list(wss))

    def Object(self, guid):
        self.lookups.append(guid)
        if guid not in self.objects:
            raise FP_ParameterError(f"no object {guid}")
        return self.objects[guid]


class _SourceOps:
    def __init__(self, props):
        self.props = props

    def GetSyncableProperties(self, item):
        return dict(self.props)


class _TargetOps:
    """Target ops recording ApplySyncableProperties calls.

    GetSyncableProperties reads the target object's attributes back, the
    way the real classes do (references as GUID strings). Apply mirrors
    BaseOperations.ApplySyncableProperties for plain fields and *RA GUID
    resolution (#955).
    """

    def __init__(self, project, keys, apply_error=None):
        self.project = project
        self.keys = keys
        self.apply_error = apply_error
        self.apply_calls = []
        self.transactions = []
        self.deleted = []

    @contextlib.contextmanager
    def _TransactionCM(self, label):
        self.transactions.append(label)
        yield

    def GetSyncableProperties(self, item):
        props = {}
        for key in self.keys:
            value = getattr(item, key, None)
            props[key] = str(value.Guid) if key.endswith("RA") and value is not None else value
        return props

    def ApplySyncableProperties(self, item, props, ws_map=None, fill_gaps=False):
        self.apply_calls.append({"props": dict(props), "ws_map": ws_map, "fill_gaps": fill_gaps, "in_tx": bool(self.transactions)})
        if self.apply_error:
            raise self.apply_error
        refs = _reference_props(item, props)
        loop_props = {k: v for k, v in props.items() if k not in refs} if refs else props
        for key, value in loop_props.items():
            setattr(item, key, value)
        if refs:
            _apply_reference_props(
                item,
                refs,
                lambda guid: cast_to_concrete(self.project.Object(guid)),
                fill_gaps=fill_gaps,
            )

    def SetMorphType(self, item, morph_type):
        raise AssertionError("SetMorphType must not be called with a GUID string (#952)")

    def Delete(self, obj):
        self.deleted.append(obj)


class VariantOperations(_TargetOps):
    """Fake Variant ops: merge_ops keys off this class name (#1086 / #1037)."""


def _sense(**kw):
    base = dict(Hvo=1, Guid="sense-guid", ClassName="LexSense", Owner=None, DiscourseNote={}, IsAbstract=False, SenseTypeRA=None)
    base.update(kw)
    return SimpleNamespace(**base)


class TestCopyPropertiesUsesApply(unittest.TestCase):
    """#941: every syncable field reaches ApplySyncableProperties."""

    KEYS = ("Gloss", "DiscourseNote", "IsAbstract", "HomographNumber")

    def _run(self, source_props, target, ws_map=None):
        project = _Project()
        ops = _TargetOps(project, self.KEYS)
        changed = MergeOperations(project).copy_properties(
            object(), target, _SourceOps(source_props), ops, ws_map=ws_map
        )
        return changed, ops

    def test_fields_outside_old_setter_table_are_applied(self):
        target = SimpleNamespace(Gloss={"en": "house"}, DiscourseNote={}, IsAbstract=False, HomographNumber=0)

        changed, ops = self._run(
            {"Gloss": {"en": "house"}, "DiscourseNote": {"en": "topic marker"}, "IsAbstract": True}, target
        )

        self.assertTrue(changed)
        self.assertEqual(len(ops.apply_calls), 1)
        # Unchanged Gloss is not passed; the two fields the old table
        # dropped are.
        self.assertEqual(ops.apply_calls[0]["props"], {"DiscourseNote": {"en": "topic marker"}, "IsAbstract": True})
        self.assertEqual(target.DiscourseNote, {"en": "topic marker"})
        self.assertIs(target.IsAbstract, True)

    def test_apply_is_overwrite_mode_with_ws_map_in_one_transaction(self):
        target = SimpleNamespace(Gloss={}, DiscourseNote={}, IsAbstract=False, HomographNumber=0)

        ops = self._run({"DiscourseNote": {"en-GB": "x"}}, target, ws_map={"en-GB": "en"})[1]

        call = ops.apply_calls[0]
        self.assertIs(call["fill_gaps"], False)
        self.assertEqual(call["ws_map"], {"en-GB": "en"})
        self.assertTrue(call["in_tx"])
        self.assertEqual(ops.transactions, ["Copy syncable properties"])

    def test_homograph_number_is_never_copied_for_lexentry_style_ops(self):
        target = SimpleNamespace(Gloss={}, DiscourseNote={}, IsAbstract=False, HomographNumber=0)

        changed, ops = self._run({"HomographNumber": 2}, target)

        self.assertFalse(changed)
        self.assertEqual(ops.apply_calls, [])
        self.assertEqual(target.HomographNumber, 0)

    def test_variant_homograph_number_reaches_apply_syncable(self):
        target = SimpleNamespace(Gloss={}, DiscourseNote={}, IsAbstract=False, HomographNumber=0)
        project = _Project()
        ops = VariantOperations(project, self.KEYS)
        changed = MergeOperations(project).copy_properties(
            object(), target, _SourceOps({"HomographNumber": 2}), ops
        )

        self.assertTrue(changed)
        self.assertEqual(len(ops.apply_calls), 1)
        self.assertEqual(ops.apply_calls[0]["props"]["HomographNumber"], 2)
        self.assertEqual(target.HomographNumber, 2)

    def test_none_source_value_is_not_applied(self):
        target = SimpleNamespace(Gloss={}, DiscourseNote={"en": "keep"}, IsAbstract=False, HomographNumber=0)

        changed, ops = self._run({"DiscourseNote": None}, target)

        self.assertFalse(changed)
        self.assertEqual(ops.apply_calls, [])

    def test_empty_string_source_value_does_not_clear_target(self):
        target = SimpleNamespace(Gloss="keep", DiscourseNote={}, IsAbstract=False, HomographNumber=0)

        changed, ops = self._run({"Gloss": ""}, target)

        self.assertFalse(changed)
        self.assertEqual(ops.apply_calls, [])

    def test_feature_struct_pair_is_never_split(self):
        # Same content, different struct GUIDs (the normal cross-project
        # case). Sending MsEnvFeaturesGuid alone would make the override
        # attach an EMPTY structure.
        project = _Project()
        ops = _TargetOps(project, ("MsEnvFeatures", "MsEnvFeaturesGuid"))
        spec = {"feat-guid": "value-guid"}
        target = SimpleNamespace(MsEnvFeatures=spec, MsEnvFeaturesGuid="target-struct")

        MergeOperations(project).copy_properties(
            object(), target, _SourceOps({"MsEnvFeatures": spec, "MsEnvFeaturesGuid": "source-struct"}), ops
        )

        self.assertEqual(ops.apply_calls[0]["props"], {"MsEnvFeatures": spec, "MsEnvFeaturesGuid": "source-struct"})

    def test_apply_that_changes_nothing_reports_no_change(self):
        project = _Project()
        ops = _TargetOps(project, self.KEYS)
        ops.ApplySyncableProperties = lambda item, props, ws_map=None, fill_gaps=False: None
        target = SimpleNamespace(Gloss={}, DiscourseNote={}, IsAbstract=False, HomographNumber=0)

        changed = MergeOperations(project).copy_properties(object(), target, _SourceOps({"IsAbstract": True}), ops)

        self.assertFalse(changed)

    def test_apply_error_propagates_and_is_not_retried(self):
        project = _Project()
        ops = _TargetOps(project, self.KEYS, apply_error=FP_ParameterError("unresolvable feature"))
        target = SimpleNamespace(Gloss={}, DiscourseNote={}, IsAbstract=False, HomographNumber=0)

        with self.assertRaises(FP_ParameterError):
            MergeOperations(project).copy_properties(object(), target, _SourceOps({"IsAbstract": True}), ops)
        self.assertEqual(len(ops.apply_calls), 1)

    def test_objects_are_cast_before_reading_and_applying(self):
        # SyncEngine passes project.Object(guid), which can be typed as a
        # base interface that hides the fields.
        project = _Project()
        ops = _TargetOps(project, self.KEYS)
        raw = object()
        concrete = SimpleNamespace(Gloss={}, DiscourseNote={}, IsAbstract=False, HomographNumber=0)

        with patch.object(merge_ops, "cast_to_concrete", side_effect=lambda o: concrete if o is raw else o):
            MergeOperations(project).copy_properties(object(), raw, _SourceOps({"IsAbstract": True}), ops)

        self.assertIs(concrete.IsAbstract, True)


class TestReferenceResolution(unittest.TestCase):
    """#952: a GUID-string reference is resolved in the target project."""

    def _copy(self, source_props, target, objects=(), keys=("MorphTypeRA",)):
        project = _Project(objects)
        ops = _TargetOps(project, keys)
        changed = MergeOperations(project).copy_properties(object(), target, _SourceOps(source_props), ops)
        return changed, project, ops

    def test_morph_type_guid_is_resolved_to_target_object(self):
        stem, suffix = _ref(STEM_GUID), _ref(SUFFIX_GUID)
        allomorph = SimpleNamespace(Guid="allo", ClassName="MoAffixAllomorph", MorphTypeRA=stem)

        changed, project, ops = self._copy({"MorphTypeRA": SUFFIX_GUID}, allomorph, objects=(stem, suffix))

        self.assertTrue(changed)
        self.assertIs(allomorph.MorphTypeRA, suffix)  # the object, not the string
        self.assertEqual(project.lookups, [SUFFIX_GUID])
        self.assertTrue(ops.transactions)

    def test_unchanged_morph_type_is_not_looked_up_or_rewritten(self):
        stem = _ref(STEM_GUID)
        allomorph = SimpleNamespace(Guid="allo", ClassName="MoStemAllomorph", MorphTypeRA=stem)

        changed, project, ops = self._copy({"MorphTypeRA": STEM_GUID.upper()}, allomorph, objects=(stem,))

        self.assertFalse(changed)
        self.assertEqual(project.lookups, [])

    def test_guid_missing_from_target_is_skipped_with_warning(self):
        stem = _ref(STEM_GUID)
        allomorph = SimpleNamespace(Guid="allo", ClassName="MoStemAllomorph", MorphTypeRA=stem)

        with self.assertLogs("flexicon.code.BaseOperations", level="WARNING") as logs:
            changed, _, _ = self._copy({"MorphTypeRA": SUFFIX_GUID}, allomorph, objects=(stem,))

        self.assertFalse(changed)
        self.assertIs(allomorph.MorphTypeRA, stem)
        self.assertTrue(any("MorphTypeRA" in line and SUFFIX_GUID in line for line in logs.output), logs.output)

    def test_object_of_wrong_type_is_skipped_with_warning(self):
        class _Strict:
            # Not an allomorph class, so only the assignment can refuse it.
            Guid, ClassName = "obj", "TestObject"

            def __init__(self):
                self._mt = None

            @property
            def MorphTypeRA(self):
                return self._mt

            @MorphTypeRA.setter
            def MorphTypeRA(self, value):
                if value.ClassName != "MoMorphType":
                    raise TypeError("value cannot be converted to SIL.LCModel.IMoMorphType")
                self._mt = value

        wrong = _ref(SUFFIX_GUID, class_name="CmPossibility")
        allomorph = _Strict()

        with self.assertLogs("flexicon.code.BaseOperations", level="WARNING"):
            changed, _, _ = self._copy({"MorphTypeRA": SUFFIX_GUID}, allomorph, objects=(wrong,))

        self.assertFalse(changed)
        self.assertIsNone(allomorph.MorphTypeRA)

    def test_reference_set_by_class_override_is_left_alone(self):
        # LexSenseOperations resolves SenseTypeRA itself; the follow-up
        # step must see it is already right and not look it up again.
        sense_type = _ref(SENSE_TYPE_GUID, class_name="CmPossibility")
        sense = _sense()
        project = _Project((sense_type,))
        ops = _TargetOps(project, ("SenseTypeRA",))

        def apply(item, props, ws_map=None, fill_gaps=False):
            item.SenseTypeRA = sense_type

        ops.ApplySyncableProperties = apply

        changed = MergeOperations(project).copy_properties(
            object(), sense, _SourceOps({"SenseTypeRA": SENSE_TYPE_GUID}), ops
        )

        self.assertTrue(changed)
        self.assertEqual(project.lookups, [])

    def test_morph_type_that_changes_stem_affix_class_is_skipped(self):
        stem, suffix = _ref(STEM_GUID), _ref(SUFFIX_GUID)
        allomorph = SimpleNamespace(Guid="allo", ClassName="MoStemAllomorph", MorphTypeRA=stem)
        fake_utils = SimpleNamespace(is_stem_morph_type=lambda mt: mt.Guid == STEM_GUID)

        with patch.dict(sys.modules, {"flexicon.code.Shared.morph_type_utils": fake_utils}), \
                self.assertLogs("flexicon.code.BaseOperations", level="WARNING") as logs:
            changed, _, _ = self._copy({"MorphTypeRA": SUFFIX_GUID}, allomorph, objects=(stem, suffix))

        self.assertFalse(changed)
        self.assertIs(allomorph.MorphTypeRA, stem)
        self.assertTrue(any("MoStemAllomorph" in line for line in logs.output), logs.output)

    def test_msa_of_another_entry_is_not_assigned(self):
        entry = SimpleNamespace(Guid="entry-1", ClassName="LexEntry", Owner=None)
        other_entry = SimpleNamespace(Guid="entry-2", ClassName="LexEntry", Owner=None)
        msa = _ref("msa-guid", class_name="MoStemMsa", owner=other_entry)
        sense = SimpleNamespace(Guid="s", ClassName="LexSense", Owner=entry, MorphoSyntaxAnalysisRA=None)

        with self.assertLogs("flexicon.code.BaseOperations", level="WARNING"):
            changed, _, _ = self._copy(
                {"MorphoSyntaxAnalysisRA": "msa-guid"}, sense, objects=(msa,), keys=("MorphoSyntaxAnalysisRA",)
            )

        self.assertFalse(changed)
        self.assertIsNone(sense.MorphoSyntaxAnalysisRA)

    def test_msa_of_own_entry_is_assigned(self):
        entry = SimpleNamespace(Guid="entry-1", ClassName="LexEntry", Owner=None)
        msa = _ref("msa-guid", class_name="MoStemMsa", owner=entry)
        subsense_owner = SimpleNamespace(Guid="s0", ClassName="LexSense", Owner=entry)
        sense = SimpleNamespace(Guid="s", ClassName="LexSense", Owner=subsense_owner, MorphoSyntaxAnalysisRA=None)

        changed, _, _ = self._copy(
            {"MorphoSyntaxAnalysisRA": "msa-guid"}, sense, objects=(msa,), keys=("MorphoSyntaxAnalysisRA",)
        )

        self.assertTrue(changed)
        self.assertIs(sense.MorphoSyntaxAnalysisRA, msa)


# create_object picks its Create() recipe by the ops class name.
class AllomorphOperations(_TargetOps):
    def __init__(self, project, apply_error=None):
        super().__init__(project, ("Form", "MorphTypeRA"), apply_error)
        self.create_kwargs = None

    def GetForm(self, obj, wsHandle=None):
        return obj.Form.get(wsHandle, "")

    def SetForm(self, obj, text, wsHandle=None):
        obj.Form[wsHandle] = text

    def GetMorphType(self, obj):
        return None

    def Create(self, entry_or_hvo, form, morphType=None, wsHandle=None):
        self.create_kwargs = {"morphType": morphType, "wsHandle": wsHandle}
        return SimpleNamespace(Guid="new-allo", ClassName="MoAffixAllomorph", Form={wsHandle: form}, MorphTypeRA=None)


class _SourceAllomorphOps(AllomorphOperations):
    def __init__(self, project, props):
        super().__init__(project)
        self.props = props

    def GetSyncableProperties(self, item):
        return dict(self.props)


class TestCreateObject(unittest.TestCase):
    def setUp(self):
        self.source_project = SimpleNamespace(
            WritingSystems=SimpleNamespace(GetAll=lambda: [SimpleNamespace(Id="seh-GB", Handle=3)])
        )
        self.suffix = _ref(SUFFIX_GUID)
        self.project = _Project((self.suffix,))
        self.project.WritingSystems = SimpleNamespace(GetAll=lambda: [SimpleNamespace(Id="seh", Handle=11)])
        self.source_obj = SimpleNamespace(Form={3: "-ka"})

    def test_created_allomorph_gets_source_morph_type_and_mapped_text(self):
        source_ops = _SourceAllomorphOps(self.source_project, {"Form": {"seh-GB": "-ka"}, "MorphTypeRA": SUFFIX_GUID})
        target_ops = AllomorphOperations(self.project)

        created = MergeOperations(self.project).create_object(
            target_ops, self.source_obj, source_ops, parent_obj=object(), ws_map={"seh-GB": "seh"}
        )

        self.assertIs(created.MorphTypeRA, self.suffix)
        # ws_map steered Create() to the mapped writing system and was not
        # forwarded to Create() itself.
        self.assertEqual(target_ops.create_kwargs, {"morphType": None, "wsHandle": 11})
        self.assertEqual(target_ops.apply_calls[0]["ws_map"], {"seh-GB": "seh"})

    def test_failed_copy_deletes_the_new_object(self):
        source_ops = _SourceAllomorphOps(self.source_project, {"Form": {"seh-GB": "-ka"}, "IsAbstract": True})
        target_ops = AllomorphOperations(self.project, apply_error=FP_ParameterError("bad feature GUID"))

        with self.assertRaises(FP_ParameterError) as ctx:
            MergeOperations(self.project).create_object(
                target_ops, self.source_obj, source_ops, parent_obj=object(), ws_map={"seh-GB": "seh"}
            )

        self.assertEqual(str(ctx.exception), "bad feature GUID")
        self.assertEqual([o.Guid for o in target_ops.deleted], ["new-allo"])


class TestUpdateObjectCasts(unittest.TestCase):
    def test_objects_are_cast_before_compare(self):
        # SyncEngine passes raw project.Object(guid) objects; CompareTo must
        # see the concrete ones or every field reads as missing.
        raw_src, raw_tgt = object(), object()
        src, tgt = SimpleNamespace(name="src"), SimpleNamespace(name="tgt", Guid="tgt-guid")
        seen = []
        ops = SimpleNamespace(CompareTo=lambda a, b, ops1=None, ops2=None: (seen.append((a, b)), (False, {}))[1])
        mapping = {id(raw_src): src, id(raw_tgt): tgt}

        with patch.object(merge_ops, "cast_to_concrete", side_effect=lambda o: mapping.get(id(o), o)):
            MergeOperations(_Project()).update_object(raw_tgt, raw_src, ops, ops)

        self.assertEqual(seen, [(src, tgt)])


class TestWsMapPlumbing(unittest.TestCase):
    """#941: SyncEngine and SelectiveImport pass ws_map on every call."""

    WS_MAP = {"seh-GB": "seh"}

    def test_sync_engine_passes_ws_map_to_create_and_update(self):
        source, target = Mock(writeEnabled=True), Mock(writeEnabled=True)
        engine = SyncEngine(source, target)
        diff = SimpleNamespace(
            num_new=1, num_modified=1, num_deleted=0,
            new_changes=[SimpleNamespace(source_guid="a")],
            modified_changes=[SimpleNamespace(source_guid="b", target_guid="b", details={})],
        )
        merger = Mock()
        merger.create_object.return_value = Mock()
        merger.update_object.return_value = True
        resolver = Mock()
        resolver.resolve.side_effect = lambda s, t, sp, tp: s

        with patch.object(engine, "compare", return_value=diff), \
                patch.object(engine, "_get_operations", return_value=Mock()), \
                patch.object(engine, "_resolve_resolver", return_value=resolver), \
                patch("flexicon.sync.merge_ops.MergeOperations", return_value=merger):
            result = engine.sync("Allomorph", ws_map=self.WS_MAP)

        self.assertEqual(result.errors, [])
        self.assertEqual(merger.create_object.call_args.kwargs["ws_map"], self.WS_MAP)
        self.assertEqual(merger.update_object.call_args.kwargs["ws_map"], self.WS_MAP)

    def test_sync_update_details_use_merger_last_update_replacements(self):
        source, target = Mock(writeEnabled=True), Mock(writeEnabled=True)
        engine = SyncEngine(source, target)
        diff = SimpleNamespace(
            num_new=0,
            num_modified=1,
            num_deleted=0,
            new_changes=[],
            modified_changes=[
                SimpleNamespace(source_guid="b", target_guid="b", details={})
            ],
        )
        merger = Mock()
        merger.update_object.return_value = True
        merger.GetLastUpdateTranslationGuidReplacements.return_value = {
            "aaaaaaaa-1111-1111-1111-111111111111": "bbbbbbbb-2222-2222-2222-222222222222",
        }
        resolver = Mock()
        resolver.resolve.side_effect = lambda s, t, sp, tp: s

        with patch.object(engine, "compare", return_value=diff), \
                patch.object(engine, "_get_operations", return_value=Mock()), \
                patch.object(engine, "_resolve_resolver", return_value=resolver), \
                patch("flexicon.sync.merge_ops.MergeOperations", return_value=merger):
            result = engine.sync("LexExampleSentence", conflict_resolver="source_wins")

        update_changes = [c for c in result.changes if c.operation == "update"]
        self.assertEqual(len(update_changes), 1)
        self.assertEqual(
            update_changes[0].details["translation_guid_replacements"],
            merger.GetLastUpdateTranslationGuidReplacements.return_value,
        )
        merger.GetLastUpdateTranslationGuidReplacements.assert_called()

    def test_selective_import_passes_ws_map_to_create(self):
        importer = SelectiveImport(Mock(writeEnabled=True), Mock(writeEnabled=True))
        importer.merger = Mock()
        importer.merger.create_object.return_value = Mock()
        source_ops = Mock()
        source_ops.GetAll.return_value = [SimpleNamespace(Guid="x")]

        with patch.object(importer, "_get_operations", return_value=source_ops), \
                patch.object(importer, "_exists_in_target", return_value=False):
            importer.import_by_filter("Allomorph", lambda o: True, validate_references=False, ws_map=self.WS_MAP)

        self.assertEqual(importer.merger.create_object.call_args.kwargs["ws_map"], self.WS_MAP)


if __name__ == "__main__":
    unittest.main()
