#
#   test_ratchet_setter_sync_parity.py
#
#   Offline ratchet: every field GetSyncableProperties exports must
#   be writable. Two seams, one principle (a syncable field with no
#   write path is silently lost on sync/restore):
#
#   1. Setter parity: Set<Field> exists (inherited counts), or a
#      differently-named setter is recorded in _SETTER_ALIASES, or
#      the field is in _NO_SETTER with the reason no public setter
#      is the right shape (reference/collection handled by generic
#      Apply + Add/Remove, identity, derived, structural/design).
#   2. Apply parity: ApplySyncableProperties consumes the key --
#      the class override mentions it (or a class-level key table
#      does), or generic Apply dispatch can: *RA GUID string, *RC
#      GUID collection, or exact LCM attribute name (evidenced by
#      attribute access in the defining file). Keys generic Apply
#      silently drops (alias names, GUID lists under non-RC keys,
#      plain str for a multistring, ws-handle-keyed dicts) are
#      recorded in _APPLY_DROPS with the reason; fixing one means
#      removing its entry, and the stale check fails if an entry
#      no longer names a dropped row.
#
#   Why this fence exists: the sync-completeness fence
#   (test_ratchet_sync_completeness.py) only compared the Get and
#   Duplicate field lists. SemanticDomain exported Abbreviation /
#   Questions / OcmCodes / LouwNidaCodes with getters but no
#   setters, and generic Apply dropped Questions (alias for the
#   QuestionsOS owning sequence) -- five hourly slices
#   (#1634-#1642) probed exactly that unfenced seam. This fence
#   reuses that fence's extractor so both enumerate the same rows.
#
#   Rows are enumerated from source per (class, key); no census.
#   Classes that only inherit GetSyncableProperties are fenced at
#   the defining class.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import ast
import importlib.util
import pathlib
import re

import pytest

_HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location(
    "test_ratchet_sync_completeness", _HERE / "test_ratchet_sync_completeness.py"
)
_sync = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_sync)

# Differently-named public setter for a sync key. The named method
# must exist (inherited counts); stale entries fail.
_SETTER_ALIASES = {
    ("AnnotationDefOperations", "AllowsMultiple"): "SetMultiple",
    ("AnnotationDefOperations", "CopyCutPastable"): "SetCopyCutPasteAllowed",
    ("DataNotebookOperations", "Text"): "SetContent",
    ("DataNotebookOperations", "Type"): "SetRecordType",
    ("DiscourseOperations", "Name"): "SetChartName",
    ("EtymologyOperations", "language_rs"): "SetLanguages",
    ("FilterOperations", "criteria"): "SetCriteria",
    ("FilterOperations", "name"): "SetName",
    ("InflectionFeatureOperations", "Abbreviation"): "InflectionClassSetAbbreviation",
    ("InflectionFeatureOperations", "Description"): "InflectionClassSetDescription",
    ("InflectionFeatureOperations", "Name"): "InflectionClassSetName",
    ("LocationOperations", "Abbreviation"): "SetAlias",
    ("MediaOperations", "Description"): "SetLabel",
    ("MorphRuleOperations", "StratumGuid"): "SetStratum",
    ("NoteOperations", "AnnotationType"): "SetNoteType",
    ("NoteOperations", "Comment"): "SetContent",
    ("NoteOperations", "Source"): "SetAuthor",
    ("ParagraphOperations", "Contents"): "SetText",
    ("PersonOperations", "Abbreviation"): "SetAddress",
    ("PersonOperations", "Description"): "SetEducation",
    ("PhonemeOperations", "Name"): "SetRepresentation",
    ("PhonologicalRuleOperations", "StratumGuid"): "SetStratum",
    ("PossibilityListOperations", "Abbreviation"): "SetItemAbbreviation",
    ("PossibilityListOperations", "Description"): "SetItemDescription",
    ("PossibilityListOperations", "Name"): "SetItemName",
    ("PronunciationOperations", "LocationRA"): "SetLocation",
    ("TextOperations", "Name"): "SetTitle",
}

_REF = "atomic reference: generic Apply *RA dispatch writes it; public repointing is a design decision"
_COLL = "reference collection: generic Apply *RC dispatch writes it; Add/Remove helpers own membership"
_IDENTITY = "identity: minted at creation, never reassigned"
_STRUCT = "structural: set at creation / owned-object wiring, not a field setter"
_DESIGN = "design ruling needed before a setter is safe (see PR body residuals)"

_NO_SETTER = {
    ("AgentOperations", "Guid"): _IDENTITY,
    ("AllomorphOperations", "MorphTypeRA"): _REF,
    ("AllomorphOperations", "MsEnvFeatures"): "owned feature struct: SetRequiredFeatures writes it",
    ("AllomorphOperations", "MsEnvFeaturesGuid"): "owned feature struct identity companion key",
    ("AllomorphOperations", "PhoneEnvRC"): _COLL,
    ("AnnotationDefOperations", "InstanceOf"): _DESIGN + " (InstanceOfSignature class-id, no validation domain)",
    ("DataNotebookOperations", "Type"): "alias recorded above",  # replaced below
    ("DiscourseOperations", "BasedOnRA"): _REF,
    ("EnvironmentOperations", "LeftContextRA"): _REF,
    ("EnvironmentOperations", "RightContextRA"): _REF,
    ("ExampleOperations", "DoNotPublishInRC"): _COLL,
    ("ExampleOperations", "TranslationsOC"): "owning sequence: SetTranslation writes it",
    ("FilterOperations", "filter_type"): _DESIGN + " (type change invalidates criteria)",
    ("LexEntryOperations", "DoNotPublishInRC"): _COLL,
    ("LexEntryOperations", "DoNotShowMainEntryInRC"): _COLL,
    ("LexReferenceOperations", "owner_guid"): "verify-only identity key in Apply",
    ("LexReferenceOperations", "targets_rs"): "reference sequence: Add/RemoveTarget own membership",
    ("LexSenseOperations", "AnthroCodesRC"): _COLL,
    ("LexSenseOperations", "DoNotPublishInRC"): _COLL,
    ("LexSenseOperations", "DomainTypesRC"): _COLL,
    ("LexSenseOperations", "MorphoSyntaxAnalysisRA"): _REF,
    ("LexSenseOperations", "SemanticDomainsRC"): _COLL,
    ("LexSenseOperations", "SenseTypeRA"): _REF,
    ("LexSenseOperations", "StatusRA"): _REF,
    ("LexSenseOperations", "UsageTypesRC"): _COLL,
    ("MSAOperations", "FromMsFeatures"): "owned feature struct, Apply override rewires",
    ("MSAOperations", "FromMsFeaturesGuid"): "owned feature struct identity companion key",
    ("MSAOperations", "InflFeats"): "owned feature struct, Apply override rewires",
    ("MSAOperations", "InflFeatsGuid"): "owned feature struct identity companion key",
    ("MSAOperations", "MsFeatures"): "owned feature struct, Apply override rewires",
    ("MSAOperations", "MsFeaturesGuid"): "owned feature struct identity companion key",
    ("MSAOperations", "ToMsFeatures"): "owned feature struct, Apply override rewires",
    ("MSAOperations", "ToMsFeaturesGuid"): "owned feature struct identity companion key",
    ("NaturalClassOperations", "FeaturesGuid"): "owned feature struct identity companion key",
    ("NaturalClassOperations", "PhonemeGuids"): "reference collection: Add/RemovePhoneme own membership",
    ("NoteOperations", "BeginObject"): _STRUCT + " (annotation anchor)",
    ("OverlayOperations", "Guid"): _IDENTITY,
    ("OverlayOperations", "PossItemsRC"): _COLL,
    ("OverlayOperations", "PossListRA"): _REF,
    ("POSOperations", "DefaultFeaturesGuid"): "owned feature struct identity companion key",
    ("POSOperations", "InherFeatValGuid"): "owned feature struct identity companion key",
    ("PersonOperations", "PlaceOfBirthRA"): _REF,
    ("PersonOperations", "PlacesOfResidence"): "reference collection: AddResidence owns membership",
    ("PersonOperations", "Positions"): "reference collection: AddPosition owns membership",
    ("PhonFeatureOperations", "Values"): "owned values: CreateValue/DeleteValue own membership",
    ("PhonemeOperations", "Features"): "owned feature struct, Apply override rewires",
    ("PhonemeOperations", "FeaturesGuid"): "owned feature struct identity companion key",
    ("PossibilityItemOperations", "Guid"): _IDENTITY,
    ("SegmentOperations", "BeginOffset"): "derived from paragraph text/analyses; Split/Merge/Reparse maintain it",
    ("SegmentOperations", "EndOffset"): "derived from paragraph text/analyses; Split/Merge/Reparse maintain it",
    ("StStyleOperations", "BasedOnGuid"): "style link: Apply override rewires by GUID",
    ("StStyleOperations", "Context"): "style enum written via Apply/Create; no public setter surface yet",
    ("StStyleOperations", "Function"): "style enum written via Apply/Create; no public setter surface yet",
    ("StStyleOperations", "Guid"): _IDENTITY,
    ("StStyleOperations", "IsBuiltIn"): "catalog-owned flag, Apply restores it",
    ("StStyleOperations", "IsFootnoteStyle"): "style flag written via Apply/Create; no public setter surface yet",
    ("StStyleOperations", "IsModified"): "derived/dirty flag, Apply restores it",
    ("StStyleOperations", "IsPublishedTextStyle"): "style flag written via Apply/Create; no public setter surface yet",
    ("StStyleOperations", "Name"): "style identity name: rename is a design decision (references by name)",
    ("StStyleOperations", "NextGuid"): "style link: Apply override rewires by GUID",
    ("StStyleOperations", "ShortName"): "style field written via Apply/Create; no public setter surface yet",
    ("StStyleOperations", "Structure"): "style enum written via Apply/Create; no public setter surface yet",
    ("StStyleOperations", "Type"): "style enum fixed at creation",
    ("StStyleOperations", "UserLevel"): "style field written via Apply/Create; no public setter surface yet",
    ("TextOperations", "DateCreated"): "creation timestamp, Apply deliberately excludes",
    ("TextOperations", "DateModified"): "modification timestamp, Apply deliberately excludes",
    ("TextOperations", "GenresRC"): _COLL,
    ("TextOperations", "media_uris"): "media files: AddMediaFile owns membership",
    ("VariantOperations", "Bibliography"): "entry field delegated to LexEntryOperations setters",
    ("VariantOperations", "CitationForm"): "entry field delegated to LexEntryOperations setters",
    ("VariantOperations", "Comment"): "entry field delegated to LexEntryOperations setters",
    ("VariantOperations", "DoNotPublishInRC"): _COLL,
    ("VariantOperations", "DoNotShowMainEntryInRC"): _COLL,
    ("VariantOperations", "HideMinorEntry"): "entry flag delegated to LexEntryOperations surface",
    ("VariantOperations", "HomographNumber"): "entry field delegated to LexEntryOperations setters",
    ("VariantOperations", "ImportResidue"): "entry field delegated to LexEntryOperations setters",
    ("VariantOperations", "LexemeForm"): "entry field delegated to LexEntryOperations setters",
    ("VariantOperations", "LiteralMeaning"): "entry field delegated to LexEntryOperations setters",
    ("VariantOperations", "RefType"): "reference type written via SetType",
    ("VariantOperations", "Restrictions"): "entry field delegated to LexEntryOperations setters",
    ("VariantOperations", "SummaryDefinition"): "entry field delegated to LexEntryOperations setters",
    ("VariantOperations", "complex_entry_types_rs"): "reference sequence, Apply override rewires",
    ("VariantOperations", "component_lexemes_rs"): "reference sequence, Apply override rewires",
    ("VariantOperations", "primary_lexemes_rs"): "reference sequence, Apply override rewires",
    ("VariantOperations", "show_complex_forms_in_rs"): "reference sequence, Apply override rewires",
    ("VariantOperations", "variant_entry_types_rs"): "reference sequence, Apply override rewires",
    ("VirtualOrderingOperations", "Field"): "ordering identity (source+field), set at creation",
    ("VirtualOrderingOperations", "Guid"): _IDENTITY,
    ("VirtualOrderingOperations", "MemberGuids"): "ordered members written via Apply/Create",
    ("VirtualOrderingOperations", "SourceGuid"): "ordering identity (source+field), set at creation",
    ("WfiAnalysisOperations", "CategoryRA"): _REF,
    ("WfiMorphBundleOperations", "InflClassRA"): _REF,
    ("WfiMorphBundleOperations", "InflTypeRA"): _REF,
    ("WfiMorphBundleOperations", "MorphRA"): _REF,
    ("WfiMorphBundleOperations", "MsaRA"): _REF,
    ("WfiMorphBundleOperations", "SenseRA"): _REF,
}
del _NO_SETTER[("DataNotebookOperations", "Type")]

# Keys generic/override Apply silently drops today. Each entry is a
# named residual: fixing the drop (override intercept or export
# rename -- the latter changes the sync format, a design ruling)
# means deleting the entry; the stale check enforces that.
_ALIAS_DROP = "alias key != LCM attribute, no Apply override intercept"
_STR_FOR_MULTI = "plain str emitted for a multistring field; generic Apply cannot write it"
_GUID_LIST = "GUID list under a non-RC key; generic RC dispatch cannot see it"

_APPLY_DROPS = {
    ("AnnotationDefOperations", "AllowsMultiple"): _ALIAS_DROP + " (LCM Multi)",
    ("AnnotationDefOperations", "InstanceOf"): _ALIAS_DROP + " (LCM InstanceOfSignature)",
    ("CheckOperations", "Abbreviation"): _STR_FOR_MULTI,
    ("DataNotebookOperations", "Text"): _ALIAS_DROP + " (body is DescriptionOA paragraphs)",
    ("DataNotebookOperations", "Type"): _ALIAS_DROP + " (LCM TypeRA GUID under non-RA key)",
    ("FilterOperations", "criteria"): "dict-backed class has no ApplySyncableProperties at all",
    ("FilterOperations", "filter_type"): "dict-backed class has no ApplySyncableProperties at all",
    ("FilterOperations", "name"): "dict-backed class has no ApplySyncableProperties at all",
    ("LocationOperations", "Abbreviation"): _STR_FOR_MULTI,
    ("MorphRuleOperations", "StratumGuid"): _ALIAS_DROP + " (LCM StratumRA)",
    ("NaturalClassOperations", "PhonemeGuids"): _GUID_LIST,
    ("NoteOperations", "AnnotationType"): _ALIAS_DROP + " (LCM AnnotationTypeRA)",
    ("NoteOperations", "BeginObject"): _ALIAS_DROP + " (LCM BeginObjectRA)",
    ("NoteOperations", "Comment"): _STR_FOR_MULTI,
    ("NoteOperations", "Source"): _ALIAS_DROP + " (LCM SourceRA)",
    ("PersonOperations", "Abbreviation"): _STR_FOR_MULTI + " in default export shape",
    ("PersonOperations", "DateOfDeath"): "GenDate string; generic Apply never parses GenDate",
    ("PersonOperations", "Description"): _STR_FOR_MULTI + " in default export shape",
    ("PersonOperations", "PlacesOfResidence"): _GUID_LIST,
    ("PersonOperations", "Positions"): _GUID_LIST,
    ("PhonologicalRuleOperations", "StratumGuid"): _ALIAS_DROP + " (LCM StratumRA)",
    ("PossibilityItemOperations", "Abbreviation"): "dict keyed by str(wsHandle), Apply resolves ws Ids",
    ("PossibilityItemOperations", "Description"): "dict keyed by str(wsHandle), Apply resolves ws Ids",
    ("PossibilityItemOperations", "Name"): "dict keyed by str(wsHandle), Apply resolves ws Ids",
    ("PossibilityListOperations", "Abbreviation"): _STR_FOR_MULTI,
    ("PossibilityListOperations", "Description"): _STR_FOR_MULTI,
    ("PossibilityListOperations", "Name"): _STR_FOR_MULTI,
    ("AnnotationDefOperations", "HelpString"): _ALIAS_DROP + " (stored in Description, plain str)",
    ("AnnotationDefOperations", "Prompt"): _ALIAS_DROP + " (stored in Description, plain str)",
    ("AnthropologyOperations", "Category"): "always-None placeholder key (no CategoryRA in LCM)",
    ("DataNotebookOperations", "Status"): _ALIAS_DROP + " (LCM StatusRA GUID under non-RA key)",
    ("LocationOperations", "Coordinates"): "tuple value; generic Apply has no tuple branch",
    ("LocationOperations", "Elevation"): _ALIAS_DROP + " (no Elevation LCM member evidenced)",
    ("VirtualOrderingOperations", "SourceGuid"): "identity key; Apply verifies Field only, ignores source",
}


def _rows():
    rows = []
    for class_name in _sync._classes_under_fence():
        path, _fi, cls, _bases = _sync.registry[class_name][0]
        own = _sync.methods(cls)
        if "GetSyncableProperties" not in own:
            continue
        _r, keys, _dyn = _sync.get_keys(class_name)
        for key in sorted(keys):
            rows.append((class_name, key))
    return rows


def _all_methods(class_name):
    names = set()
    seen = set()

    def collect(name):
        if name in seen:
            return
        seen.add(name)
        for _p, _fi, cls, bases in _sync.registry.get(name, []):
            names.update(_sync.methods(cls))
            for base in bases:
                collect(base)

    collect(class_name)
    return names


def _apply_consumes(class_name, key):
    path, _fi, cls, _bases = _sync.registry[class_name][0]
    own = _sync.methods(cls)
    if key.endswith(("RA", "RC")):
        return True
    # Override Apply or a class-level key table mentioning the key.
    for name, fn in own.items():
        if name == "GetSyncableProperties":
            continue
        if name == "ApplySyncableProperties" or name.startswith("_"):
            src = ast.unparse(fn)
            if f'"{key}"' in src or f"'{key}'" in src:
                return True
    tree = ast.parse(path.read_text())
    for node in list(cls.body) + list(tree.body):
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            src = ast.unparse(node)
            if f'"{key}"' in src or f"'{key}'" in src:
                return True
    # Generic Apply: exact LCM attribute name, evidenced by
    # attribute access in the defining file.
    return bool(re.search(r"\." + re.escape(key) + r"\b", path.read_text()))


@pytest.mark.parametrize("class_name,key", _rows())
def test_sync_key_is_writable(class_name, key):
    methods = _all_methods(class_name)
    alias = _SETTER_ALIASES.get((class_name, key))
    if alias is not None:
        assert alias in methods, (
            f"{class_name}.{key}: recorded setter alias {alias} does not exist"
        )
    elif f"Set{key}" not in methods:
        assert (class_name, key) in _NO_SETTER, (
            f"{class_name}.{key}: sync-exported field has no Set{key} "
            f"setter; add one, record a differently-named setter in "
            f"_SETTER_ALIASES, or record why no setter is the right "
            f"shape in _NO_SETTER"
        )
    if (class_name, key) in _APPLY_DROPS:
        return  # named residual, stale-checked below
    assert _apply_consumes(class_name, key), (
        f"{class_name}.{key}: ApplySyncableProperties cannot consume "
        f"this key (alias/GUID-list/shape generic dispatch drops); "
        f"intercept it in an Apply override or record the drop in "
        f"_APPLY_DROPS with its reason"
    )


def test_allowlist_entries_are_live():
    rows = set(_rows())
    for table_name, table in (
        ("_SETTER_ALIASES", _SETTER_ALIASES),
        ("_NO_SETTER", _NO_SETTER),
        ("_APPLY_DROPS", _APPLY_DROPS),
    ):
        stale = set(table) - rows
        assert not stale, (
            f"{table_name} entries no longer name a sync row "
            f"(fixed or renamed?): {sorted(stale)}; remove them"
        )
    # A _NO_SETTER entry for a field that gained a setter is stale.
    gained = [
        (c, k)
        for (c, k) in _NO_SETTER
        if f"Set{k}" in _all_methods(c) or (c, k) in _SETTER_ALIASES
    ]
    assert not gained, f"_NO_SETTER entries now have setters: {sorted(gained)}"
    # An _APPLY_DROPS entry an override now intercepts is stale.
    # (Shape drops keep exact-attr evidence, so only an explicit
    # override/table mention counts as fixed here.)
    fixed = []
    for class_name, key in _APPLY_DROPS:
        _p, _fi, cls, _b = _sync.registry[class_name][0]
        own = _sync.methods(cls)
        fn = own.get("ApplySyncableProperties")
        if fn is not None:
            src = ast.unparse(fn)
            if f'"{key}"' in src or f"'{key}'" in src:
                fixed.append((class_name, key))
    assert not fixed, f"_APPLY_DROPS entries now intercepted: {sorted(fixed)}"
