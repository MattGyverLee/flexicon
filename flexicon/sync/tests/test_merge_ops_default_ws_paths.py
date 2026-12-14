"""
Unit tests for the MergeOperations paths that copied only the default
writing system (issues #939 and #928).

Before the fix, three paths called the source getter and the target setter
with no writing system, so the source's default-WS text was written into the
target's default WS -- a different language when the projects' defaults
differ (Sena 3's default analysis WS is ``pt``; Target's is ``en``):

- the Get*/Set* pattern-matching fallback in ``copy_properties``
- ``_update_field`` (``update_object(..., fields=[...])``)
- ``create_object`` (text passed to ``Create()`` without a writing system;
  the lexeme form of a LexEntry was never corrected afterwards)

Hand-written fakes, not ``Mock``: ``Mock`` answers ``hasattr`` for every
name and accepts any call signature, which is what hid the original bug.
Source and target handles deliberately differ: handles are per-project.

Platform: offline (no FieldWorks / LCM required).
Copyright: Flexicon contributors.
"""

import logging
import unittest
from types import SimpleNamespace

from flexicon.code.exceptions import FP_ParameterError, FP_RuntimeError
from flexicon.sync.merge_ops import PLACEHOLDER, MergeOperations

# Source project: default analysis "pt", default vernacular "seh".
SRC = {"pt": 1, "en": 2, "seh": 3, "seh-fonipa": 4}
SRC_DEFAULT_ANAL = SRC["pt"]
SRC_DEFAULT_VERN = SRC["seh"]

# Target project: default analysis "en", default vernacular "seh".
TGT = {"en": 7, "pt": 9, "seh": 11, "seh-fonipa": 13}
TGT_DEFAULT_ANAL = TGT["en"]
TGT_DEFAULT_VERN = TGT["seh"]


def _project(ws_ids_to_handles):
    wss = [SimpleNamespace(Id=ws_id, Handle=h) for ws_id, h in ws_ids_to_handles.items()]
    return SimpleNamespace(writeEnabled=True, WritingSystems=SimpleNamespace(GetAll=lambda: list(wss)))


class _Obj:
    """An LCM object stand-in: {field: {handle: text}}."""

    _next_hvo = 1000

    def __init__(self, **fields):
        _Obj._next_hvo += 1
        self.Hvo = _Obj._next_hvo
        self.Guid = f"00000000-0000-0000-0000-{self.Hvo:012d}"
        self.fields = {name: dict(values) for name, values in fields.items()}

    def get(self, field, handle):
        return self.fields.get(field, {}).get(handle, "")

    def set(self, field, handle, text):
        self.fields.setdefault(field, {})[handle] = text


class _GlossOps:
    """Shaped like LexSenseOperations: no GetSyncableProperties, so
    copy_properties takes the Get*/Set* fallback."""

    def __init__(self, project, default):
        self.project = project
        self.default = default
        self.set_calls = []

    def GetGloss(self, sense, wsHandle=None):
        return sense.get("Gloss", wsHandle or self.default)

    def SetGloss(self, sense, text, wsHandle=None):
        handle = wsHandle or self.default
        self.set_calls.append((text, handle))
        sense.set("Gloss", handle, text)


class _NoWsNameOps:
    """Shaped like ConstChartOperations: GetName/SetName take no WS."""

    def __init__(self, project, default):
        self.project = project
        self.default = default

    def GetName(self, obj):
        return obj.get("Name", self.default)

    def SetName(self, obj, name):
        obj.set("Name", self.default, name)


# The create fakes carry the real Operations class names: create_object
# picks its Create() recipe from CREATE_STRATEGIES by class name (#950).


class LexEntryOperations:
    """Shaped like LexEntryOperations: Create(lexeme_form, morph_type_name,
    wsHandle) and per-WS Get/SetLexemeForm."""

    def __init__(self, project, default):
        self.project = project
        self.default = default
        self.create_calls = []

    def GetLexemeForm(self, entry, wsHandle=None):
        return entry.get("LexemeForm", wsHandle or self.default)

    def SetLexemeForm(self, entry, text, wsHandle=None):
        entry.set("LexemeForm", wsHandle or self.default, text)

    def GetMorphType(self, entry):
        return None

    def Create(self, lexeme_form, morph_type_name=None, wsHandle=None, create_blank_sense=True):
        self.create_calls.append((lexeme_form, wsHandle))
        entry = _Obj()
        entry.set("LexemeForm", wsHandle or self.default, lexeme_form)
        return entry


class AllomorphOperations:
    """Shaped like AllomorphOperations: Create(entry, form, morphType, wsHandle)."""

    def __init__(self, project, default):
        self.project = project
        self.default = default
        self.create_calls = []

    def GetForm(self, allo, wsHandle=None):
        return allo.get("Form", wsHandle or self.default)

    def SetForm(self, allo, form, wsHandle=None):
        allo.set("Form", wsHandle or self.default, form)

    def GetMorphType(self, allo):
        return None

    def Create(self, entry, form, morphType=None, wsHandle=None):
        self.create_calls.append((entry, form, wsHandle))
        allo = _Obj()
        allo.set("Form", wsHandle or self.default, form)
        return allo


class EnvironmentOperations:
    """Shaped like EnvironmentOperations: Create(name) takes no writing
    system; Get/SetName do. SetName refuses empty text, as the real one does."""

    def __init__(self, project, default):
        self.project = project
        self.default = default
        self.create_calls = []
        self.deleted = []

    def GetName(self, obj, wsHandle=None):
        return obj.get("Name", wsHandle or self.default)

    def SetName(self, obj, name, wsHandle=None):
        if not name:
            raise FP_ParameterError("Name cannot be empty")
        obj.set("Name", wsHandle or self.default, name)

    def Create(self, name, description=None):
        self.create_calls.append(name)
        obj = _Obj()
        obj.set("Name", self.default, name)
        return obj

    def Delete(self, obj):
        self.deleted.append(obj)


class _RefusesPlaceholderOps(EnvironmentOperations):
    """A SetName that also refuses the *** placeholder."""

    def SetName(self, obj, name, wsHandle=None):
        if name == PLACEHOLDER:
            raise FP_ParameterError("no placeholder here")
        super().SetName(obj, name, wsHandle)


def _non_empty(obj, field):
    return {h: t for h, t in obj.fields.get(field, {}).items() if t}


class _Base(unittest.TestCase):
    def setUp(self):
        self.src_project = _project(SRC)
        self.tgt_project = _project(TGT)
        self.merger = MergeOperations(self.tgt_project)


class TestFallbackCopyAllWritingSystems(_Base):
    """copy_properties Get*/Set* fallback (no GetSyncableProperties)."""

    def test_each_alternative_lands_in_its_own_writing_system(self):
        src = _Obj(Gloss={SRC["pt"]: "casa", SRC["en"]: "house"})
        tgt = _Obj()
        tgt_ops = _GlossOps(self.tgt_project, TGT_DEFAULT_ANAL)

        changed = self.merger.copy_properties(src, tgt, _GlossOps(self.src_project, SRC_DEFAULT_ANAL), tgt_ops)

        self.assertTrue(changed)
        self.assertEqual(_non_empty(tgt, "Gloss"), {TGT["en"]: "house", TGT["pt"]: "casa"})
        self.assertNotIn(("casa", TGT_DEFAULT_ANAL), tgt_ops.set_calls)

    def test_source_default_text_not_written_into_target_default(self):
        # Source has Portuguese only. Target's English gloss must not
        # receive it -- the live Sena 3 -> Target case from #939.
        src = _Obj(Gloss={SRC["pt"]: "casa"})
        tgt = _Obj(Gloss={TGT["en"]: "house"})

        self.merger.copy_properties(
            src, tgt, _GlossOps(self.src_project, SRC_DEFAULT_ANAL), _GlossOps(self.tgt_project, TGT_DEFAULT_ANAL)
        )

        self.assertEqual(_non_empty(tgt, "Gloss"), {TGT["en"]: "house", TGT["pt"]: "casa"})

    def test_writing_system_missing_from_target_is_skipped_with_warning(self):
        tgt_project = _project({"en": 7})
        merger = MergeOperations(tgt_project)
        src = _Obj(Gloss={SRC["pt"]: "casa", SRC["en"]: "house"})
        tgt = _Obj()

        with self.assertLogs("flexicon", level="WARNING") as logs:
            merger.copy_properties(
                src, tgt, _GlossOps(self.src_project, SRC_DEFAULT_ANAL), _GlossOps(tgt_project, 7)
            )

        self.assertEqual(_non_empty(tgt, "Gloss"), {7: "house"})
        self.assertTrue(any("'pt'" in line for line in logs.output), logs.output)

    def test_getter_without_ws_parameter_is_not_copied(self):
        src = _Obj(Name={SRC_DEFAULT_ANAL: "Gráfico"})
        tgt = _Obj()

        with self.assertLogs("flexicon", level="WARNING"):
            changed = self.merger.copy_properties(
                src, tgt, _NoWsNameOps(self.src_project, SRC_DEFAULT_ANAL), _NoWsNameOps(self.tgt_project, TGT_DEFAULT_ANAL)
            )

        self.assertFalse(changed)
        self.assertEqual(_non_empty(tgt, "Name"), {})

    def test_ambiguous_target_writing_system_raises(self):
        tgt_project = _project({"en-US": 1, "en_us": 2})
        merger = MergeOperations(tgt_project)
        src_project = _project({"EN-us": 5})
        src = _Obj(Gloss={5: "x"})

        with self.assertRaises(FP_ParameterError):
            merger.copy_properties(src, _Obj(), _GlossOps(src_project, 5), _GlossOps(tgt_project, 1))


class TestUpdateFieldAllWritingSystems(_Base):
    """update_object(..., fields=[...]) -> _update_field."""

    def test_update_gloss_field_copies_every_alternative(self):
        src = _Obj(Gloss={SRC["pt"]: "casa", SRC["en"]: "house"})
        tgt = _Obj(Gloss={TGT["en"]: "old"})

        changed = self.merger.update_object(
            tgt,
            src,
            _GlossOps(self.src_project, SRC_DEFAULT_ANAL),
            _GlossOps(self.tgt_project, TGT_DEFAULT_ANAL),
            fields=["gloss"],
        )

        self.assertTrue(changed)
        self.assertEqual(_non_empty(tgt, "Gloss"), {TGT["en"]: "house", TGT["pt"]: "casa"})

    def test_portuguese_gloss_never_reaches_english_slot(self):
        src = _Obj(Gloss={SRC["pt"]: "casa"})
        tgt = _Obj(Gloss={TGT["en"]: "house"})
        tgt_ops = _GlossOps(self.tgt_project, TGT_DEFAULT_ANAL)

        self.merger.update_object(tgt, src, _GlossOps(self.src_project, SRC_DEFAULT_ANAL), tgt_ops, fields=["gloss"])

        self.assertEqual(tgt.get("Gloss", TGT["en"]), "house")
        self.assertEqual(tgt.get("Gloss", TGT["pt"]), "casa")
        self.assertEqual(tgt_ops.set_calls, [("casa", TGT["pt"])])

    def test_identical_values_report_no_change(self):
        src = _Obj(Gloss={SRC["pt"]: "casa", SRC["en"]: "house"})
        tgt = _Obj(Gloss={TGT["en"]: "house", TGT["pt"]: "casa"})
        tgt_ops = _GlossOps(self.tgt_project, TGT_DEFAULT_ANAL)

        changed = self.merger.update_object(
            tgt, src, _GlossOps(self.src_project, SRC_DEFAULT_ANAL), tgt_ops, fields=["gloss"]
        )

        self.assertFalse(changed)
        self.assertEqual(tgt_ops.set_calls, [])


class TestCreateObjectAllWritingSystems(_Base):
    """create_object: the create-time text field."""

    def test_lexentry_created_in_matching_ws_with_every_lexeme_form_alternative(self):
        # Target default vernacular deliberately differs from the source's.
        tgt_project = _project({"xyz": 20, "seh": 11, "seh-fonipa": 13, "en": 7})
        merger = MergeOperations(tgt_project)
        src = _Obj(LexemeForm={SRC["seh"]: "nyumba", SRC["seh-fonipa"]: "ɲumba"})
        tgt_ops = LexEntryOperations(tgt_project, 20)

        created = merger.create_object(tgt_ops, src, LexEntryOperations(self.src_project, SRC_DEFAULT_VERN))

        self.assertEqual(tgt_ops.create_calls, [("nyumba", 11)])
        self.assertEqual(_non_empty(created, "LexemeForm"), {11: "nyumba", 13: "ɲumba"})

    def test_allomorph_created_with_parent_and_target_handle(self):
        parent = _Obj()
        src = _Obj(Form={SRC["seh"]: "-a", SRC["seh-fonipa"]: "-ɑ"})
        tgt_ops = AllomorphOperations(self.tgt_project, TGT_DEFAULT_VERN)

        created = self.merger.create_object(
            tgt_ops, src, AllomorphOperations(self.src_project, SRC_DEFAULT_VERN), parent_obj=parent
        )

        self.assertEqual(tgt_ops.create_calls, [(parent, "-a", TGT["seh"])])
        self.assertEqual(_non_empty(created, "Form"), {TGT["seh"]: "-a", TGT["seh-fonipa"]: "-ɑ"})

    def test_seed_is_an_alternative_the_target_has(self):
        # Source default-WS text (pt) cannot be placed when the target lacks
        # pt; the English alternative is used to create instead.
        tgt_project = _project({"en": 7})
        merger = MergeOperations(tgt_project)
        src = _Obj(LexemeForm={SRC["pt"]: "casa", SRC["en"]: "house"})
        tgt_ops = LexEntryOperations(tgt_project, 7)

        with self.assertLogs("flexicon", level="WARNING"):
            created = merger.create_object(tgt_ops, src, LexEntryOperations(self.src_project, SRC["pt"]))

        self.assertEqual(tgt_ops.create_calls, [("house", 7)])
        self.assertEqual(_non_empty(created, "LexemeForm"), {7: "house"})

    def test_create_without_ws_parameter_puts_placeholder_in_default(self):
        # Create(name) would put the Portuguese name in the target's English
        # (default) slot; the source has no English, so the slot gets ***.
        src = _Obj(Name={SRC["pt"]: "substantivo"})
        tgt_ops = EnvironmentOperations(self.tgt_project, TGT_DEFAULT_ANAL)

        with self.assertLogs("flexicon", level="WARNING"):
            created = self.merger.create_object(tgt_ops, src, EnvironmentOperations(self.src_project, SRC_DEFAULT_ANAL))

        self.assertEqual(tgt_ops.create_calls, ["substantivo"])
        self.assertEqual(_non_empty(created, "Name"), {TGT["en"]: PLACEHOLDER, TGT["pt"]: "substantivo"})

    def test_create_without_ws_parameter_overwrites_default_with_its_own_alternative(self):
        src = _Obj(Name={SRC["pt"]: "substantivo", SRC["en"]: "noun"})
        tgt_ops = EnvironmentOperations(self.tgt_project, TGT_DEFAULT_ANAL)

        created = self.merger.create_object(tgt_ops, src, EnvironmentOperations(self.src_project, SRC_DEFAULT_ANAL))

        self.assertEqual(tgt_ops.deleted, [])
        self.assertEqual(_non_empty(created, "Name"), {TGT["en"]: "noun", TGT["pt"]: "substantivo"})

    def test_setter_refusing_placeholder_deletes_object_and_raises(self):
        src = _Obj(Name={SRC["pt"]: "substantivo"})
        tgt_ops = _RefusesPlaceholderOps(self.tgt_project, TGT_DEFAULT_ANAL)

        with self.assertLogs("flexicon", level="WARNING"), self.assertRaises(FP_RuntimeError) as ctx:
            self.merger.create_object(tgt_ops, src, _RefusesPlaceholderOps(self.src_project, SRC_DEFAULT_ANAL))

        self.assertEqual(len(tgt_ops.deleted), 1)
        self.assertIn("system(s) en,", str(ctx.exception))


class TestNoTextInAnyTargetWritingSystem(_Base):
    """The user's ruling (#939): no source text fits any target writing
    system. Skip the object unless something being imported relies on it;
    then create it with the *** placeholder. Never abort the whole sync."""

    def setUp(self):
        super().setUp()
        # The #950 live case: Target has en + etu; the source text is seh.
        self.tgt_project = _project({"en": 7, "etu": 21})
        self.merger = MergeOperations(self.tgt_project)
        self.src = _Obj(LexemeForm={SRC["seh"]: "nyumba"})

    def test_not_needed_is_skipped_with_warning_and_returns_none(self):
        tgt_ops = LexEntryOperations(self.tgt_project, 21)

        with self.assertLogs("flexicon", level="WARNING") as logs:
            created = self.merger.create_object(tgt_ops, self.src, LexEntryOperations(self.src_project, SRC_DEFAULT_VERN))

        self.assertIsNone(created)
        self.assertEqual(tgt_ops.create_calls, [])
        self.assertTrue(any("Not creating" in line and "seh" in line for line in logs.output), logs.output)

    def test_needed_is_created_with_placeholder_in_default_slot(self):
        tgt_ops = LexEntryOperations(self.tgt_project, 21)

        with self.assertLogs("flexicon", level="WARNING") as logs:
            created = self.merger.create_object(
                tgt_ops, self.src, LexEntryOperations(self.src_project, SRC_DEFAULT_VERN), needed_by_others=True
            )

        self.assertIsNotNone(created)
        # No wsHandle: the placeholder goes to the target's default slot.
        self.assertEqual(tgt_ops.create_calls, [(PLACEHOLDER, None)])
        self.assertEqual(_non_empty(created, "LexemeForm"), {21: PLACEHOLDER})
        self.assertNotIn("nyumba", _non_empty(created, "LexemeForm").values())
        self.assertTrue(any("placeholder" in line for line in logs.output), logs.output)

    def test_source_with_no_text_at_all_follows_the_same_rule(self):
        tgt_ops = LexEntryOperations(self.tgt_project, 21)
        empty = _Obj()
        src_ops = LexEntryOperations(self.src_project, SRC_DEFAULT_VERN)

        with self.assertLogs("flexicon", level="WARNING"):
            self.assertIsNone(self.merger.create_object(tgt_ops, empty, src_ops))
            self.assertIsNotNone(self.merger.create_object(tgt_ops, empty, src_ops, needed_by_others=True))

    def test_has_placeable_text(self):
        tgt_ops = LexEntryOperations(self.tgt_project, 21)
        src_ops = LexEntryOperations(self.src_project, SRC_DEFAULT_VERN)

        self.assertFalse(self.merger.has_placeable_text(tgt_ops, self.src, src_ops))
        self.assertTrue(self.merger.has_placeable_text(tgt_ops, _Obj(LexemeForm={SRC["en"]: "house"}), src_ops))


class _FlakyGlossOps(_GlossOps):
    """Source getter that fails for one writing system."""

    def __init__(self, project, default, bad_handle):
        super().__init__(project, default)
        self.bad_handle = bad_handle

    def GetGloss(self, sense, wsHandle=None):
        if wsHandle == self.bad_handle:
            raise RuntimeError("unreadable writing system")
        return super().GetGloss(sense, wsHandle)


class TestEdgeCases(_Base):
    def test_one_unreadable_source_writing_system_does_not_drop_the_others(self):
        src = _Obj(Gloss={SRC["pt"]: "casa", SRC["en"]: "house"})
        tgt = _Obj()

        with self.assertLogs("flexicon", level="WARNING"):
            self.merger.update_object(
                tgt,
                src,
                _FlakyGlossOps(self.src_project, SRC_DEFAULT_ANAL, bad_handle=SRC["seh"]),
                _GlossOps(self.tgt_project, TGT_DEFAULT_ANAL),
                fields=["gloss"],
            )

        self.assertEqual(_non_empty(tgt, "Gloss"), {TGT["en"]: "house", TGT["pt"]: "casa"})


class TestRealOperationsSignatures(unittest.TestCase):
    """The writing-system detection must work on the real Operations
    classes, not only on these fakes (OperationsMethod keeps signatures;
    wrap_enumerable would flatten them to *args/**kwargs)."""

    @staticmethod
    def _bound(ops_cls, name):
        return getattr(object.__new__(ops_cls), name)

    def test_create_ws_parameter_detected(self):
        from flexicon.code.Lexicon.AllomorphOperations import AllomorphOperations
        from flexicon.code.Lexicon.LexEntryOperations import LexEntryOperations
        from flexicon.code.Lexicon.LexSenseOperations import LexSenseOperations

        for cls in (LexEntryOperations, AllomorphOperations, LexSenseOperations):
            with self.subTest(cls=cls.__name__):
                self.assertEqual(MergeOperations._ws_parameter_name(self._bound(cls, "Create")), "wsHandle")

    def test_per_ws_getters_detected(self):
        from flexicon.code.Grammar.POSOperations import POSOperations
        from flexicon.code.Lexicon.LexEntryOperations import LexEntryOperations
        from flexicon.code.Lexicon.LexSenseOperations import LexSenseOperations

        for cls, name in ((LexEntryOperations, "GetLexemeForm"), (LexSenseOperations, "GetGloss"), (POSOperations, "GetName")):
            with self.subTest(method=f"{cls.__name__}.{name}"):
                self.assertEqual(MergeOperations._ws_parameter_name(self._bound(cls, name)), "wsHandle")

    def test_no_ws_accessors_and_creates_rejected(self):
        from flexicon.code.Discourse.ConstChartOperations import ConstChartOperations
        from flexicon.code.Grammar.POSOperations import POSOperations

        self.assertIsNone(MergeOperations._ws_parameter_name(self._bound(ConstChartOperations, "GetName")))
        self.assertIsNone(MergeOperations._ws_parameter_name(self._bound(POSOperations, "Create")))


if __name__ == "__main__":
    logging.basicConfig()
    unittest.main()
