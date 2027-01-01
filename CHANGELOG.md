# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Future breaking changes go under `[Unreleased]` until the next version cut.

---

## [Unreleased]

Targets 4.14.0.

### Fixed

- **ScrNote type round-trip (#1693).** ``ScrNotes.Create`` now assigns
  ``AnnotationTypeRA`` from the ``type`` token; ``GetType`` returns the
  normalized slug from that definition instead of hardcoding ``"note"``.
  ``None``/``""``/legacy ``"note"`` create an untyped note; unknown tokens
  raise before anything is created. ``ScrAnnotations.Create``'s ``type``
  (no LCM slot on the container) is deprecated and warns.

### Added

- **WS-honoring partials.** GetCellContent baseline fallback,
  GetCustomFieldValue String/StText branches, and name-lookup
  duplicate checks (AnnotationDef.Create,
  PossibilityList.CreateItemInListByName) now honor explicit WS;
  Discourse .pyi wsHandle stubs restored.
- **WS-honoring getters class-wide + ratchet.** Union of slices
  #1657-#1689 (WS-honoring reads, BookAnnotationsOS container,
  ScrNote Create BeginObjectRA, ScrNote Unresolve) plus the
  remaining bare-ITsString getters the audit found
  (GetScientificName, LexEntry GetImportResidue, GetCVPattern,
  GetTone, GetStrucChange, GetBaselineText, GetNumber explicit WS,
  GetShortName, Environment GetStringRepresentation) via a shared
  ``_ReadTsStringForWs`` run-WS filter. New
  ``test_ratchet_ws_honoring_getters.py`` fences every ws/wsHandle
  parameter, bare-getter/setter parity, Scripture FootnotesOS
  misuse, and Resolve/Unresolve parity, per-row from source.
- **Remaining getter/setter parity setters.** Public write helpers
  (with matching getters where none existed) for gettable fields
  callers could only reach via raw LCM: POS ``SetStemNameText`` /
  ``SetStemNameAbbreviation`` (on an existing ``IMoStemName``; no
  stem-name creation); Phoneme ``SetCodeRepresentation`` (in place on
  the ``IPhCode``, preserving references, unlike ``ReplaceCode``);
  Variant ``SetTypeName`` / ``SetTypeDescription`` and
  ``GetHideMinorEntry`` / ``SetHideMinorEntry`` (on the
  ``ILexEntryRef`` itself); InflectionFeature ``FeatureGetName`` /
  ``FeatureSetName``, ``FeatureGetAbbreviation`` /
  ``FeatureSetAbbreviation`` and ``GetCatalogSourceId`` /
  ``SetCatalogSourceId``; Publication ``SetHeaderFooter`` (the
  ``Comment`` multistring); WritingSystem ``SetDisplayName`` (the
  plain-string ``DisplayLabel``); Person ``GetPlaceOfBirth`` /
  ``SetPlaceOfBirth`` (``PlaceOfBirthRA`` assignment, ``None``
  clears). Each follows its class's sibling write guards, validation,
  resolution, wsHandle defaulting and transaction pattern, with
  ``.pyi`` stub and FUNCTION_REFERENCE entries.
- **Setter/getter parity for sync-exported fields (Group 1).** Public
  write helpers (with matching getters where none existed) for fields
  ``GetSyncableProperties``/``Duplicate`` already carried but callers
  could only reach via raw LCM: AnnotationDef
  ``GetAllowsInstanceOf``/``SetAllowsInstanceOf`` and
  ``SetCopyCutPasteAllowed``; Check ``GetAbbreviation``/
  ``SetAbbreviation``; Environment ``GetDescription``/
  ``SetDescription``; Etymology ``GetNote``/``SetNote`` and
  ``GetPrecComment``/``SetPrecComment``; InflectionFeature
  ``InflectionClassSetDescription``; LexReference ``SetName``/
  ``SetComment`` (on the reference item); Media ``SetCopyright`` and
  ``SetOriginalPath``; MorphRule ``GetAdjacency``/``SetAdjacency``
  (ad hoc co-prohibitions only), ``GetFinal``/``SetFinal`` and
  ``GetHeadLast``/``SetHeadLast``; NaturalClass ``GetDescription``/
  ``SetDescription``; POS ``SetCatalogSourceId`` and
  ``GetDescription``/``SetDescription``; Person ``GetDateOfDeath``/
  ``SetDateOfDeath`` and ``GetIsResearcher``/``SetIsResearcher``;
  PhonFeature ``GetCatalogSourceId``/``SetCatalogSourceId``,
  ``GetGlossAbbreviation``/``SetGlossAbbreviation``,
  ``GetRightGlossSep``/``SetRightGlossSep`` and ``GetShowInGloss``/
  ``SetShowInGloss``; PhonologicalRule ``GetStrucChange``/
  ``SetStrucChange`` (metathesis rules only); PossibilityItem base
  ``GetAbbreviation``/``SetAbbreviation`` (inherited by Publications,
  Confidence, Agents, Overlays); Pronunciation ``GetCVPattern``/
  ``SetCVPattern`` and ``GetTone``/``SetTone``; Stratum ``SetName``
  (with Create's duplicate-name guard), ``SetAbbreviation`` and
  ``SetDescription``; Text ``SetAbbreviation`` and
  ``GetDescription``/``SetDescription``; LexSense ``GetUsageNote``/
  ``SetUsageNote``. Each follows its class's sibling write guards,
  validation, resolution and transaction pattern, with ``.pyi`` stub
  and FUNCTION_REFERENCE entries.
- **#1636 SemanticDomainOperations.SetAbbreviation.** Public multistring
  setter matching ``GetAbbreviation`` for updating domain numbers after
  ``Create`` / ``Duplicate`` without raw LCM ``set_String`` calls.
- **`SemanticDomainOperations.SetNumber` (#1642).** Symmetric write helper
  for `GetNumber`; stores the hierarchical number on `Abbreviation` with the
  usual write guards and uniqueness check.
- **#1646 SemanticDomain multistring setters.** ``SetAbbreviation`` and
  ``SetDescription`` now call ``TsStringUtils.MakeString`` before
  ``set_String``, matching ``SetName`` / ``SetNumber``.

- **Custom-field creation and full type matrix (#1274, #1275).**
  ``CustomFields.CreateField`` now creates every field type the FLEx
  dialog can -- String, MultiString/MultiUnicode, Integer, GenDate,
  ReferenceAtom/ReferenceCollection (with ``destination_class`` and
  required ``list_root``), and OwningAtomic multiparagraph ``StText``
  (alias ``"Multiparagraph"``) -- via liblcm ``FieldDescription`` in its
  own non-undoable unit of work, refusing only inside an open UnitOfWork
  (so ``undoable=False`` sessions still cannot create fields).
  ``GetFieldShape`` now returns name/label/help/owner and the list-root
  Guid as ``listRootId`` (the #1369 slice's ``listRootClassId`` int was
  wrong: ``GetFieldListRoot`` returns a Guid). ``GetValue``/``SetValue``/
  ``ClearValue`` cover the same type set, including GenDate and list
  fields; empty-list clears no longer route into the string-only
  ``LexiconClearField``. One spec table drives all verbs, fenced by a
  per-type parametrized ratchet test.

- **Semantic domain scalar code setters (#1634).**
  ``SemanticDomains.SetOcmCodes`` and ``SetLouwNidaCodes`` write the
  scalar ``OcmCodes`` / ``LouwNidaCodes`` fields (siblings of the
  existing getters; #352).

### Documentation

- **Docs arrivals consolidated (#1549/#1553/#1555/#1557).** Segment-note
  write API (#1278) documented across FUNCTION_REFERENCE, MIGRATION_GUIDE,
  and API_ISSUES Category 10; GetFieldShape migration corrected to the
  #1551 shape (``listRootId`` Guid string, ``destination_class`` /
  ``list_root`` CreateField parameters). New
  ``tests/test_ratchet_docs_surface_parity.py`` derives signatures/shape
  keys from source and fences all three doc surfaces against drift.
- **#1549:** ``docs/MIGRATION_GUIDE.md`` documents 4.14.0 migration from raw
  MDC ``GetDstClsId`` / ``GetFieldListRoot`` harvest to
  ``project.CustomFields.GetFieldShape`` (#1369; umbrella #1274).
- **#1553:** ``FUNCTION_REFERENCE.md`` **SegmentOperations** catalogs
  ``project.Segments.AddNote`` / ``CreateNote`` (#1278) and corrects the
  stale ``GetNotes`` row that claimed no write helper in 4.14.0.
- **#1555:** ``MIGRATION_GUIDE.md`` documents migrating raw ``ISegment.NotesOS`` /
  ``ICmBaseAnnotationFactory`` segment-note creation to
  ``project.Segments.AddNote`` / ``CreateNote`` (issue **#1278**, 4.14.0).
- **Class-wide FUNCTION_REFERENCE catalog parity (R4).**
  ``docs/FUNCTION_REFERENCE.md`` now has a catalog section for every
  ``*Operations`` class except the abstract ``BaseOperations`` -- the 23
  previously missing sections (Scripture, constituent-chart, Environment,
  Stratum, GramCat, LocalizedLists, PossibilityItem, Parser,
  VirtualOrdering, AnnotationDef, CustomField, StStyle, and
  MergeOperations, including **#1543** ``ScrBookOperations`` /
  ``project.ScrBooks.*`` and **#1545** ``ScrDraftOperations`` /
  ``project.ScrDrafts.*``) list each class's public methods. Stale rows
  naming non-existent accessors (``project.Overlay``,
  ``project.TranslationType``, ``project.SemanticDomain``,
  ``project.PhonologicalRule``, ``project.PossibilityList``) or
  never-implemented methods were corrected or removed, and the
  PossibilityList catalog was rewritten against the real surface.
  ``tests/test_ratchet_function_reference_parity.py`` fences the class
  as a whole, superseding the per-issue catalog slices.
- **#1343:** ``FUNCTION_REFERENCE.md`` Phase 9 adds a **WfiGlossOperations** catalog (`project.WfiGlosses.*`, Duplicate, sync pair).
- **#1345:** ``FUNCTION_REFERENCE.md`` Phase 9 adds a **WfiMorphBundleOperations** catalog (`project.WfiMorphBundles.*`, Reorder, Duplicate, sync pair).
- **#1347:** ``FUNCTION_REFERENCE.md`` Phase 9 expands **FilterOperations** (`project.Filters.*`, dict-based filters, ApplyFilter, import/export, Duplicate, sync pair).
- **#1349:** ``FUNCTION_REFERENCE.md`` Phase 9 expands **DiscourseOperations** (`project.Discourse.*`, chart ownership via `BasedOnRA`, row/cell APIs, `Duplicate`, sync pair).
- **#1351:** ``FUNCTION_REFERENCE.md`` Phase 8 replaces the **AllomorphOperations** stub with a pointer to the Phase 11 ``project.Allomorphs`` catalog.
- **#1353:** ``FUNCTION_REFERENCE.md`` Phase 2 adds **EtymologyOperations** (`project.Etymology`)
  catalog rows, including the **Source** → ``LanguageNotes`` sync mapping (#325 / #826).
- **#1355:** ``FUNCTION_REFERENCE.md`` Phase 2 adds **LexReferenceOperations** (`project.LexReferences`)
  catalog rows, including sync ``owner_guid`` / ``targets_rs`` (no ``ReferenceTypeRA`` on ``ILexReference``).
- **#1357:** ``FUNCTION_REFERENCE.md`` Phase 12 adds **PublicationOperations** (`project.Publications`).
- **#1360:** ``FUNCTION_REFERENCE.md`` Phase 11 adds **ConfidenceOperations**
  (`project.Confidence`) catalog rows, including notebook-only
  ``GetAnalysesWithConfidence`` and the intentional ``GetGlossesWithConfidence``
  ``FP_ParameterError``.
- **#1362:** ``FUNCTION_REFERENCE.md`` Phase 11 adds **LocationOperations**
  (`project.Location`) catalog rows for the geographic location hierarchy, geo
  search helpers, ``Duplicate``, and the #251 sync export/compare pair.
- **#1364:** ``FUNCTION_REFERENCE.md`` Phase 11 adds **NoteOperations**
  (`project.Notes`) catalog rows for owner-scoped notes, threaded replies,
  and sync export/compare.
- **#1557:** ``API_ISSUES_CATEGORIZED.md`` Category 10 documents segment
  ``NotesOS`` read/write via ``GetNotes`` / ``AddNote`` / ``CreateNote``
  (#1278), distinct from LangProject notebook notes.
### Added

- **VirtualOrdering copy surface completed (#1276).**
  ``VirtualOrderingOperations.GetAll(source=None, field=None)`` filters the
  enumeration; ``CreateOrUpdate(source, field, member_guids=None, guid=None)``
  reproduces a custom ordering in one call (create-or-replace ``ItemsRS``,
  no duplicate-row branch for the caller); the sync bag is self-describing
  (``Guid``/``SourceGuid`` added); ``ApplySyncableProperties`` refuses a bag
  whose ``Field`` differs from the target row, dedupes member GUIDs, and
  returns the GUIDs it skipped. The ``VirtualOrderingOperations``
  FUNCTION_REFERENCE catalog (added by ratchet R4, #1547) gains the new
  rows.
- **Class-wide parity ratchets (export / stub / FLExProject stub).**
  `MergeOperations`, `PossibilityItemOperations`, and
  `ScrAnnotationsOperations` are now top-level exports like the other
  Operations classes; `flexicon/sync/merge_ops.pyi` and
  `flexicon/code/Lists/possibility_item_base.pyi` stubs are new; and the
  legacy `Lexicon*`/`Get*` FLExProject surface is bulk-stubbed in
  `FLExProject.pyi` (`Any` types until individually tightened). Three
  parametrized ratchet tests (`tests/test_ratchet_export_parity.py`,
  `tests/test_ratchet_stub_parity.py`,
  `tests/test_ratchet_flexproject_stub_parity.py`) now fence each class as
  a whole, superseding 68 per-issue ratchet test files.
- **#1540 `ScrNoteOperations` top-level export.** `from flexicon import ScrNoteOperations`
  works like other #257 operations exports (`project.ScrNotes` runtime unchanged).
- **#1538 `ScrTxtParaOperations` top-level export.** `from flexicon import ScrTxtParaOperations`
  works like other #257 operations exports (`project.ScrTxtParas` runtime unchanged).
- **#1536 `ScrSectionOperations` top-level export.** `from flexicon import ScrSectionOperations`
  works like other #257 operations exports (`project.ScrSections` runtime unchanged).
- **#1534 `ScrDraftOperations` top-level export.** `from flexicon import ScrDraftOperations`
  works like other #257 operations exports (`project.ScrDrafts` runtime unchanged).
- **#1532 `ScrBookOperations` top-level export.** `from flexicon import ScrBookOperations`
  works like other #257 operations exports (`project.ScrBooks` runtime unchanged).
- **Segment note write API (#1278).** ``SegmentOperations.AddNote`` (alias
  ``CreateNote``) appends an ``ICmBaseAnnotation`` to a segment's
  ``NotesOS`` with optional GUID preservation for cross-project copy.

### Fixed

- **#1657 Example literal translation API.** ``GetLiteralTranslation`` and
  ``SetLiteralTranslation`` resolve the analysis writing system via
  ``__WSHandle`` instead of calling the nonexistent ``__WSHandleAnalysis``.
- **#1659 Lex sense Find.** ``Senses.Find`` resolves the gloss writing system
  via ``__WSHandleAnalysis`` instead of the undefined ``__WSHandle`` helper,
  so lookups no longer raise ``AttributeError`` before reaching LCM.
- **#1661 ScrNote book annotations container.** ``ScrNoteOperations.Create``,
  ``Find``, and ``GetAll`` use ``TranslatedScriptureOA.BookAnnotationsOS``
  (per ``CanonicalNum``) instead of ``book.FootnotesOS`` (footnote sequence).
- **#1663 ScrAnnotations book annotations container.** ``ScrAnnotationsOperations.Create``
  and ``GetForBook`` use ``TranslatedScriptureOA.BookAnnotationsOS`` (per
  ``CanonicalNum``) instead of ``book.FootnotesOS`` (#1661 sibling).
- **#1665 ScrNotes.Create paragraph anchor.** Sets ``BeginObjectRA`` to the
  resolved ``IScrTxtPara`` after the note is added to the book annotations
  container (docstring already promised paragraph attachment).
- **#1667 ScrNoteOperations.Unresolve.** Adds the missing reopen helper
  paired with ``Resolve`` / ``IsResolved`` (sets ``ResolutionStatus`` back
  to open).
- **#1685 DataNotebook GetContent wsHandle.** ``GetContent`` resolves ``wsHandle``
  and filters ``DescriptionOA`` paragraph ``Contents`` runs by tagged WS, matching
  ``SetContent`` / ``#1681`` ``GetTitle`` (umbrella ``#352``).
- **#1687 LexSense GetSource wsHandle.** ``GetSource`` honors explicit
  ``wsHandle`` for bare ``ITsString`` ``Source`` (run WS match); mismatched
- **#1689 LexSense GetImportResidue wsHandle.** ``GetImportResidue`` honors explicit
  ``wsHandle`` for bare ``ITsString`` ``ImportResidue`` (run WS match); mismatched
  WS returns ``""`` instead of ignoring the parameter (#43 / #352).
- **MakeString write ratchet.** ``tests/test_ratchet_makestring_setters.py``
  fences every ``set_String`` write, bare-``ITsString`` dispatch, and
  raw assignment to a multistring-named attribute: user text must reach
  LCM as ``TsStringUtils.MakeString`` output for the written WS
  (#1646/#1648/#1650/#1652/#1654 class-wide).
- **#1648 PossibilityListOperations.SetItemDescription.** Wraps description
  text with ``TsStringUtils.MakeString`` before ``set_String``, matching
  ``SetItemAbbreviation`` and ``PossibilityItemOperations.SetDescription``.
- **#1650 Lex sense gloss/definition writes.** ``SetGloss`` and
  ``SetDefinition`` wrap user text with ``TsStringUtils.MakeString``
  before ``IMultiString.set_String``, matching ``Create`` on the same
  class and the #348 multistring write standard.
- **#1652 Semantic domain SetQuestions clear path.** Trailing ``QuestionsOS``
  slots cleared when shortening a question list now call
  ``TsStringUtils.MakeString`` before ``set_String``, matching the populate
  loop (#352).
- **#1654 Discourse cell Comment shape.** ``SetCellContent`` /
  ``GetCellContent`` handle bare ``ITsString`` ``Comment`` like ``Label``
  (issue #352).
- **#1669 ScrNote ``GetText`` writing system.** Honors explicit
  ``wsHandle`` for discussion ``ITsString`` contents (run WS match);
- **#1671 ScrTxtPara ``GetText`` writing system.** Honors explicit
- **#1673 Paragraph ``GetText`` writing system.** Honors explicit
  ``wsHandle`` for paragraph ``ITsString`` contents (run WS match);
- **#1675 ScrSection ``GetHeading`` writing system.** Honors explicit
  ``wsHandle`` for heading paragraph ``ITsString`` contents (run WS match);
  mismatched WS returns ``""`` instead of ignoring the parameter.
- **#1677 ConstChart row ``GetLabel`` writing system.** Honors explicit
  ``ws`` for bare ``ITsString`` ``Label`` (run WS match); mismatched WS
- **#1679 ConstChart row ``GetNotes`` writing system.** Honors explicit
  ``ws`` for bare ``ITsString`` ``Notes`` (run WS match); mismatched WS
  returns ``""`` instead of ignoring the parameter (#290).
- **#1681 DataNotebook ``GetTitle`` writing system.** Honors explicit
  ``wsHandle`` for bare ``ITsString`` ``Title`` (run WS match); mismatched WS
  returns ``""`` instead of ignoring the parameter (#352).
- **#1683 Discourse ``GetCellContent`` writing system.** Bare ``ITsString``
  ``Label`` / ``Comment`` fallbacks honor explicit ``wsHandle`` (run WS match);
  mismatched WS returns ``""`` (#352).
- **#1638 Semantic domain Questions sync apply.** ``ApplySyncableProperties``
  rebuilds ``QuestionsOS`` from the ``Questions`` dict that
  ``GetSyncableProperties`` exports instead of silently dropping it.
- **#1640 Semantic domain SetQuestions.** ``SetQuestions`` rebuilds
  ``QuestionsOS`` lines for one writing system (newline-joined text,
  mirroring ``GetQuestions``).
- **Class-wide stub annotation parity (R5).** Every ``.pyi`` return
  annotation now matches the statically evident runtime behaviour:
  ``-> None`` stubs that returned values (``ValidateSegments`` dict,
  ``RemoveAllHumanEvaluations`` int, ``RenameMediaFile`` str,
  ``MoveMediaFile`` bool, ``ReparseParagraph`` collection), ``-> Any``
  stubs whose every return is an evident shape (``Ensure`` /
  ``CreateClosedFeatureWithValues`` / ``SplitSegment`` tuples, the
  ``CompareTo`` tuple family, list/dict/str/bool/int getters),
  always-raising methods annotated with a concrete type (now
  ``NoReturn``), wrong concrete types (``MoveUp``/``MoveDown`` int,
  ``GetDefaultFontSize`` float), and the 65 ``LexEntryOperations.pyi``
  instance methods declared without ``self``. Three delegations that
  returned a ``None``-returning call (``VariantOperations``
  ``ApplyTypeSyncableProperties``, ``TextOperations.SetTitle``,
  ``CustomFieldOperations.ClearField``) no longer ``return`` it, keeping
  their ``-> None`` stubs truthful. ``tests/test_ratchet_stub_annotation_parity.py``
  fences the class per row, superseding the per-issue typing slices
  (#1559, #1561, #1563, #1565, #1567, #1569, #1571, #1573, #1575).
- **R5 evident-precision extension.** The fence now also sees
  unary-signed literals (``CompareTo`` ``-> int``, #1579/#1581), LCM
  collection ``.Count`` reads (``GetRowCount`` / ``GetSenseCount`` /
  ``GetExampleCount`` / ``GetPictureCount`` / ``ObjectCountFor`` /
  ``LexiconGetPublishInCount`` ``-> int``, #1583/#1585), arithmetic on
  evident operands (``GetPageHeight`` / ``GetPageWidth``
  ``-> Optional[float]``), ``str.join`` (``GetQuestions`` ``-> str``,
  was ``List[str]``), and returned locals whose every binding is an
  evident shape (the ``GetSyncableProperties`` family
  ``-> dict[str, Any]``, ``GetDoNotPublishIn``-style list getters).
  ``-> Any`` / ``Optional[Any]`` on a method whose returns are all one
  evident shape now fails the ratchet instead of becoming a slice.
- **R5 reflection/facade extension.** The fence now also sees
  ``ReflectionHelper.GetProperty`` literal reads (LCM ``*Count``
  members ``-> int``, ``SenseNumber`` ``-> str``) and pure facade
  delegates (``return self.Senses.GetSenseNumber(...)`` inherits the
  target stub's family, resolved through ``FLExProject``'s
  operations wiring). 29 stub annotations pinned, incl.
  ``LexiconEntryAnalysesCount`` / ``LexiconSenseAnalysesCount`` /
  ``LexiconNumberOfEntries`` / ``LexiconNumberOfSenses`` ``-> int``,
  ``LexiconGetSenseNumber`` ``-> str``, custom-field getters
  ``-> List[Tuple[int, str]]``, ``LexiconAllEntries`` /
  ``LexiconGetPronunciations`` / ``GetLexicalRelationTypes``
  ``-> EnumerableWrapper[Any]``, and delegate-to-``None`` facades
  (``ImportLocalizedLists``, ``LexiconSetExample``) ``-> None``
  (#1590, #1592, #1594, #1596).
- **R5 helper/member extension.** The fence now resolves package
  helpers by definition instead of by name: a call to an own-class
  private method (incl. bases), ``super()`` method, or imported/local
  module function inherits the shape its body returns given the
  call-site argument shapes, so passthrough helpers
  (``normalize_text``, ``_NormalizeMultiString``) are evident exactly
  when their argument is. Verified LCM scalar members
  (``.Hvo``, ``.Text``, ``HomographNumber``, ...), ``x or ""``
  coalescing, and class constants are evident too; 91 getter/facade
  stubs pinned across 25 stub files (#1604-#1624).
- **R5 builtin-forms extension.** The fence now also sees builtin
  calls whose result type Python semantics fix (``sum(1 for ...)``
  ``-> int`` — ``TextsNumberOfTexts`` pinned, #1601; ``any``/``all``/
  ``isinstance``/``hasattr`` ``-> bool``, ``iter``/``enumerate``/``zip``
  and bare generator expressions ``-> Iterator``, ``sum``/``min``/
  ``max`` over evident elements, ``abs``/``round`` of an evident
  number), evident-branch conditionals including a ``None`` branch,
  container arithmetic (``list + list``, ``str * int``, ``set | set``,
  bit ops), slicing an evident container, methods on an evident
  receiver (``split``/``strip``/``startswith``/``copy``/...), and
  public class constructor returns (``CreateAffixSlot`` ``-> AffixSlot``,
  ``RemoveOrphaned`` ``-> RemoveOrphaned*Result``,
  ``PhonemeOperations.ImportCatalog`` ``-> CatalogImportResult``,
  ``CustomFields.GetFieldType`` ``-> CellarPropertyType``,
  ``ObjectsIn`` ``-> Iterator[Any]``, ``DataNotebook.GetAll``
  ``-> EnumerableWrapper[Any]`` via ``@wrap_enumerable``).
- **R5 member-classification extension (#1628).** The stub-parity
  fence no longer trusts a hand-kept member table to be complete:
  every attribute leaf a paired method returns (direct,
  ``or``-coalesce operands, conditional branches, locals bound to
  such, ``getattr``/``ReflectionHelper.GetProperty`` literals) must
  now be classified -- a verified scalar in the member table, an
  LCM ``*Count``/``*RA``/``*OA``/``*OS``/``*RC`` member, a
  per-method contract pin, or a reasoned residual (``Guid``,
  dates, writing-system objects, multiString members) -- so an
  unclassified member behind a wrong stub fails the ratchet
  instead of passing silently. ``getattr(obj, "<literal>",
  default)`` and reflection literals route through the same table
  (a ``None`` default makes the shape ``Optional[...]``). Stub
  corrections: ``SemanticDomains.GetOcmCodes`` ``List[str]`` ->
  ``str``, ``PhonRules.GetDirection`` /
  ``Wordforms.GetSpellingStatus`` / ``AnnotationDefs.
  GetAnnotationType`` ``Any`` -> ``int``, ``Agents.GetHuman``
  ``Optional[Any]`` -> ``bool``, ``InflectionFeatures.
  GetFeatureType`` ``Any`` -> ``Optional[str]``, and the
  ``ProjectSettings`` writing-system tag getters ``List[Any]`` ->
  ``List[str]``.
- **Sync-completeness exhaust (#1628).** ``GetSyncableProperties``
  and ``Duplicate`` hand-maintain the same field list per class, and
  the lists had drifted in both directions. Clear omissions are now
  copied/exported on the missing side: ``SemanticDomain``
  LouwNidaCodes; ``LexSense`` AnthroNote/UsageNote/DoNotPublishInRC
  (Duplicate) and SemanticDomainsRC/AnthroCodesRC/DomainTypesRC/
  UsageTypesRC (Get, GUID frozensets); ``Example`` Reference and
  DoNotPublishInRC (both); ``Pronunciation`` CVPattern/Tone;
  ``Etymology`` Note/PrecComment/LanguageRS; ``Allomorph``
  MsEnvFeaturesOA (cloned, not assigned) and PhoneEnvRC (Get);
  ``Agent`` Version; shallow ``PhonologicalRule`` Disabled/
  StrucChange; ``POS`` DefaultFeaturesOA/InherFeatValOA (cloned);
  ``LexEntry`` DoNotUseForParsing/ExcludeAsHeadword (Get), with its
  nested allomorph/pronunciation/etymology copies no longer thinner
  than the owning Duplicate; ``Text`` Abbreviation (Get) and
  IsTranslated (both); ``AnnotationDef`` CopyCutPastable (Get);
  ``Environment`` LeftContextRA/RightContextRA, ``Discourse``
  BasedOnRA, ``Overlay`` PossItemsRC (Get); ``WfiMorphBundle``
  InflTypeRA, ``Media`` OriginalPath/Copyright, ``PossibilityItem``
  and ``Check`` Abbreviation, ``Person`` DateOfDeath/IsResearcher
  (both). Generic ``ApplySyncableProperties`` now rebuilds ``*RC``
  reference collections from GUID frozensets/lists (previously
  silently dropped; subclass-intercepted publication fields keep
  their semantics), so the newly exported collections round-trip.
  New ``tests/test_ratchet_sync_completeness.py`` fences the pair
  per class: AST-extracted Get keys vs Duplicate fields must agree
  modulo a reasoned, stale-checked allowlist (owning collections,
  GUID identity, alias keys generic Apply drops, Get-only classes,
  deliberate/design residuals); unenumerable dynamic shapes fail
  closed naming the site.
- **#1530 `StStyleOperations` top-level export.** `from flexicon import StStyleOperations`
  works like other #257 operations exports (`project.StStyles` runtime unchanged).
- **#1528 `VirtualOrderingOperations` top-level export.** Re-export from
  `flexicon/__init__.py` so `from flexicon import VirtualOrderingOperations`
  matches `MediaOperations` / `FilterOperations` (#257); umbrella #1276.
- **#1526 `VirtualOrderingOperations.pyi`.** Hand-written stub for the
  VirtualOrdering read/create/delete and sync pair; completes parity with the
  runtime class added under umbrella #1276 (#1387 accessor-only slice).
- **#1523 `FLExProject.pyi` write-path lifecycle.** Declare `Transaction`,
  `SaveChanges`, undo/abort/refresh helpers, and LCM cache accessors; remove
  the nonexistent `CloseProject(save=)` keyword; align `OpenProject` with
  `undoable` and `strict_transactions`.
- **Custom field multiparagraph clear (#1385 / umbrella #1275).**
  ``CustomFields.ClearValue`` on OwningAtomic ``StText`` fields no longer
  raises via ``LexiconClearField``; it clears paragraphs through
  ``LexiconSetFieldMultiparagraphStText`` (same as ``SetValue`` with an
  empty list).
- **`CustomFieldOperations.pyi` phantom CRUD names (#1389).** The stub no
  longer advertises nonexistent ``Find`` / ``Create`` / ``Delete``; it lists
  ``FindField``, ``CreateField``, ``DeleteField``, and the value/list helpers
  on the runtime class.
- **`ProjectSettingsOperations.pyi` phantom CRUD names (#1391).** The stub no
  longer advertises nonexistent ``Find`` / ``Create`` / ``Delete`` (and related
  generic names); it lists the project-settings getters and setters on the
  runtime class.
- **`CheckOperations.pyi` phantom CRUD names (#1393).** The stub no longer
  advertises nonexistent ``Find`` / ``Create`` / ``Delete`` / ``Exists`` /
  ``GetGUID``; it lists ``FindCheckType``, ``CreateCheckType``,
  ``DeleteCheckType``, run/status helpers, and ``GetGuid`` on the runtime
  class.
- **`WritingSystemOperations.pyi` phantom name lookup (#1395).** The stub no
  longer advertises nonexistent ``Find`` / ``GetName`` / ``SetName`` /
  ``GetGUID``; it lists tag-based ``Create`` / ``Ensure`` / ``Exists`` /
  ``ExistsInStore``, enumeration helpers, and display/font/default-WS
  methods on the runtime class.
- **#1397 EnvironmentOperations typing stub.** ``EnvironmentOperations.pyi`` now
  mirrors the runtime API (notation and context helpers) instead of advertising
  nonexistent ``Find``, ``Exists``, and ``GetGUID`` name/GUID lookups.
- **#1399 AnnotationDefOperations typing stub.** ``AnnotationDefOperations.pyi``
  now mirrors the runtime API instead of advertising nonexistent ``GetGUID``
  and omitting annotation-definition helpers such as ``FindByType`` and
  ``GetUserCreatableTypes``.
- **`OverlayOperations.pyi` phantom GetGUID (#1401).** The stub now lists
  ``GetGuid`` and the runtime overlay helpers (visibility, elements, chart
  lookup, sync snapshot) instead of the misspelled ``GetGUID`` and a minimal
  generic CRUD surface.
- **#1403 AgentOperations typing stub.** ``AgentOperations.pyi`` now mirrors
  the runtime agent API instead of advertising nonexistent ``GetGUID`` and
  omitting parser/human helpers such as ``FindByType`` and
  ``GetHumanAgents``.
- **#1405 `ConfidenceOperations.pyi`.** Stub now lists confidence query helpers
  (`GetAnalysesWithConfidence`, `GetGlossesWithConfidence`, `GetDefault`) and no
  longer advertises the phantom `GetGUID` name.
- **#1407 PublicationOperations typing stub.** ``PublicationOperations.pyi`` now mirrors
  the runtime publication API instead of advertising nonexistent ``GetGUID`` and
  omitting layout, default, and division helpers such as ``GetPageLayout`` and
  ``AddDivision``.
- **#1409 TranslationTypeOperations typing stub.** ``TranslationTypeOperations.pyi`` now mirrors
  the runtime translation-type API instead of advertising nonexistent ``GetGUID`` and
  omitting abbreviation, analysis writing-system, predefined-type, and default helpers such as
  ``GetFreeTranslationType`` and ``FindByWS``.
- **#1411 PossibilityListOperations typing stub.** ``PossibilityListOperations.pyi`` now mirrors
  the runtime list/item API instead of advertising nonexistent ``GetGUID`` and generic
  ``Find``/``Create``/``Delete`` helpers, and documents hierarchy and GUID helpers such as
  ``GetAllLists``, ``FindList``, and ``GetItemGuid``.
- **#1413 NoteOperations typing stub.** ``NoteOperations.pyi`` now mirrors the runtime
  discussion-note API instead of advertising nonexistent ``GetGUID`` and generic
  ``Find``/``Exists``/``GetName``/``SetName`` helpers, and documents content,
  threading, metadata, sync, and ``GetGuid`` helpers callers use.
- **#1415 PersonOperations typing stub.** ``PersonOperations.pyi`` now mirrors the runtime
  people API instead of advertising nonexistent ``GetGUID``, and documents contact,
  position, residence, language, metadata, sync, and ``GetGuid`` helpers callers use.
- **#1417 LocationOperations typing stub.** ``LocationOperations.pyi`` now mirrors the runtime
  locations API instead of advertising nonexistent ``GetGUID``, and documents alias,
  coordinates, elevation, region hierarchy, sublocations, geo lookup, metadata, sync,
- **#1419 AnthropologyOperations typing stub.** ``AnthropologyOperations.pyi`` now mirrors the runtime
  anthropology API instead of advertising nonexistent ``GetGUID``, and documents abbreviation,
  OCM code, category, hierarchy, text and researcher links, catalog import, sync, duplicate,
  and ``GetGuid`` helpers callers use.
- **#1421 DataNotebookOperations typing stub.** ``DataNotebookOperations.pyi``
  now mirrors the runtime notebook API (title helpers and ``GetGuid``) instead
  of advertising nonexistent ``GetName``, ``SetName``, and ``GetGUID`` lookups.
- **#1423 DiscourseOperations typing stub.** ``DiscourseOperations.pyi`` now
  mirrors the runtime chart API (``GetAllCharts``, ``CreateChart``, ``GetGuid``,
  row/cell helpers) instead of advertising nonexistent generic CRUD and
  ``GetGUID`` lookups.

- **#1425 `FilterOperations.pyi`.** Stub now matches the standalone filter API
  (criteria, import/export, `GetGuid`, and related methods) and no longer
  subclasses `BaseOperations` or advertises phantom `GetGUID` / `__getattr__`.
- **#1427 NaturalClassOperations.SetAbbreviation.** Docstrings and examples
  referenced ``SetAbbreviation`` but the method was missing; added the write
  helper and aligned ``NaturalClassOperations.pyi`` with the runtime API.
- **#1429 PhonemeOperations.GetGuid.** Duplicate docstrings referenced
  ``GetGuid`` but the method was missing; add the read helper and align
  ``PhonemeOperations.pyi`` with the runtime public surface.
- **#1431 MorphRuleOperations typing stub.** ``MorphRuleOperations.pyi`` now mirrors the
  runtime morph-rule API instead of advertising nonexistent generic ``Find``/``Exists``/
  ``Create``/``GetGUID`` helpers, and documents compound rules, affix templates, ad hoc
  prohibitions, metadata accessors, duplicate, and sync helpers callers use.
- **#1433 `TextOperations.pyi`.** Stub now lists the full text operations
  surface (title, genre, paragraphs, media, sync/compare) and no longer
  advertises phantom `GetGUID` / `__getattr__`.
- **#1435 `ParagraphOperations.pyi`.** Stub now lists the paragraph text,
  segment, insert, and sync/compare surface and no longer advertises phantom
  `Find`/`Exists`/`GetName`/`SetName`/`GetGUID` / `__getattr__`.
- **#1437 `SegmentOperations.pyi`.** Stub now lists the segment analysis,
  translation, merge/split, and sync/compare surface and no longer advertises
  phantom `Find`/`GetName`/`SetName`/`GetGUID` / `__getattr__`.
- **#1439 `MediaOperations.pyi`.** Stub now lists the media catalog, path,
  label, owner, and sync/compare surface and no longer advertises phantom
- **#1441 `WfiGlossOperations.pyi`.** Stub now lists gloss form, find/exists,
  duplicate/copy, and sync/compare APIs and no longer advertises phantom
  `GetName`/`SetName`/`GetGUID` / `__getattr__`.
- **#1443 `WfiMorphBundleOperations.pyi`.** Stub now lists morph-bundle form/gloss,
  MSA/morph/sense links, reordering, sync/compare, and `GetGuid`; removes phantom
  `GetName` / `SetName` / `GetGUID` and catch-all `__getattr__`.
- **#1445 `WfiAnalysisOperations.pyi`.** Stub now lists approval, gloss/morph,
  category, evaluation, sync/compare, and `GetGuid`; removes phantom
  `GetName` / `SetName` / `GetGUID`, generic `Find`, and catch-all `__getattr__`.
- **#1447 `WordformOperations.pyi`.** Stub now lists form/spelling, analyses,
  occurrences, parser counts, approval, sync/compare, and typed `Duplicate`;
  removes phantom `GetName` / `SetName` / `GetGUID` and catch-all `__getattr__`.
- **#1449 `InflectionFeatureOperations.pyi`.** Stub now lists inflection-class,
  feature-system, structure-type, exception-feature, and sync/compare APIs;
  removes phantom `GetName` / `SetName` / `GetGUID`, generic `*args` CRUD, and
  catch-all `__getattr__`.
- **#1451 `PhonologicalRuleOperations.pyi`.** Stub now matches all 31 public
  rule APIs (including ``WireRule``, constraints, description/stratum/direction,
  and sync/compare); removes phantom ``GetGUID`` and catch-all ``__getattr__``.
- **`ExampleOperations.pyi` runtime API alignment (#1453).** The stub no
  longer advertises phantom `GetGUID`/`GetName`/`SetName`/`Find`/`Exists`
  helpers or a catch-all `__getattr__`; it now declares the real example,
  translation, media, and sync surface including `GetGuid`.
- **`LexSenseOperations.pyi` runtime API alignment (#1455).** The stub no
  longer advertises phantom `GetGUID`/`GetName`/`SetName`/`Exists` or the
  non-runtime `AddSubsense` name; it now declares the full lexical-sense
  surface including `GetGuid` and `CreateSubsense`.
- **`PronunciationOperations.pyi` runtime API alignment (#1457).** The stub no
  longer advertises phantom `GetGUID`/`GetName`/`SetName`/`Find`/`Exists`
  helpers or a catch-all `__getattr__`; it now declares the pronunciation
  form, media, reorder, and sync surface including `GetGuid`.
- **`VariantOperations.pyi` runtime API alignment (#1459).** The stub no
  longer advertises phantom `GetGUID`/`GetName`/`SetName`/`Find`/`Exists`
  helpers or a catch-all `__getattr__`; it now declares the variant-type,
  form, component-lexeme, duplicate, and sync surface.
- **`EtymologyOperations.pyi` runtime API alignment (#1461).** The stub no
  longer advertises phantom `GetGUID`/`GetName`/`SetName`/`Find`/`Exists`
  helpers or a catch-all `__getattr__`; it now declares the real etymology,
  multilingual field, sync, and `GetGuid` surface.
- **`AllomorphOperations.pyi` runtime API alignment (#1463).** The stub no
  longer advertises phantom `GetGUID`/`GetName`/`SetName`/`Find`/`Exists`
  helpers or a catch-all `__getattr__`; it now declares the real allomorph,
  sync, media, and affix-feature surface.
- **`LexReferenceOperations.pyi` runtime API alignment (#1465).** The stub no
  longer advertises phantom `GetGUID`/`GetName`/`SetName`/`Find`/`Exists`
  helpers or a catch-all `__getattr__`; it now declares the reference-type,
  target, complex-form, and sync surface.
- **`SemanticDomainOperations.pyi` runtime API alignment (#1467).** The stub no
  longer advertises phantom `GetGUID` or a catch-all `__getattr__`; it now
  declares the full semantic-domain hierarchy, catalog, property, and sync
  surface.
- **`POSOperations.pyi` runtime API alignment (#1469).** The stub no longer
  advertises phantom `GetGUID` or stale subcategory method names; it now
  declares affix slots, catalog metadata, feature-structure helpers, and sync
  APIs matching `POSOperations.py`.
- **`NaturalClassOperations.pyi` runtime API alignment (#1471).** The stub no longer
  advertises phantom `GetGUID` or a catch-all `__getattr__`; it now declares
  phoneme membership, feature-based classes, abbreviation access, and sync/compare
  APIs matching `NaturalClassOperations.py`.
- **`LexEntryOperations.pyi` runtime API alignment (#1473).** The stub no longer
  advertises phantom `GetGUID`, `GetName`/`SetName`, or template allomorph/variant
  helpers; it now declares complex-form, publication-exclusion, homograph, sync,
  and merge APIs matching `LexEntryOperations.py`.
- **`StratumOperations.pyi` added (#1475).** The grammar stratum Operations
  class now has a hand-written stub matching the runtime public API so IDEs and
  static analyzers see enumerate/create/delete, accessors, and sync helpers.
- **#1477 `StStyleOperations.pyi`.** Hand-written stub for paragraph-style
  operations (`GetAll`, `FindByName`, sync helpers, `CopyFromStyle`) without
  phantom BaseOperations members.
- **#1479 `PhonFeatureOperations.pyi`.** Hand-written stub for phonological-feature
  operations on ``FLExProject.PhonFeatures`` (catalog helpers, values,
  ``MakeFeatStruc``, sync surface) without phantom BaseOperations members.
- **`LocalizedListsOperations.pyi` added (#1481).** The localized-lists
  Operations class now has a hand-written stub matching the runtime import APIs
  so IDEs and static analyzers see ``Import`` and
  ``ImportForAllAnalysisWritingSystems`` return types.
- **#1483 `ReversalIndexOperations.pyi`.** Hand-written stub for reversal-index
  operations on ``FLExProject.ReversalIndexes`` (CRUD, WS lookup, entries,
  LIFT export placeholder) without phantom BaseOperations members.
- **#1485 `ReversalIndexEntryOperations.pyi`.** Hand-written stub for
  reversal-entry operations on ``FLExProject.ReversalEntries`` (CRUD, form
  get/set, sense links, subentries).

- **#1487 `ConstChartOperations.pyi`.** Hand-written stub for constituent-chart
  operations (`GetAll`, `Create`, `Find`, row/template helpers) without phantom
  BaseOperations members.
- **#1489 `ConstChartRowOperations.pyi`.** Hand-written stub for constituent-chart
  row operations (`Create`, label/notes accessors, `GetWordGroups`, `MoveTo`) without
  phantom BaseOperations members.
- **#1491 `ConstChartCellTagOperations.pyi`.** Hand-written stub for per-cell
  constituent chart tag operations (`Create`, `Find`, `GetMarker`, `SetMarker`,
  `GetColumn`) without phantom BaseOperations members.
- **#1493 `ConstChartMarkerOperations.pyi`.** Hand-written stub for project-wide
  chart marker vocabulary operations (`Create`, `Find`, `GetAll`, `GetName`,
  `SetName`, `GetDescription`, `SetDescription`) without phantom BaseOperations
  members.
- **#1495 `ConstChartClauseMarkerOperations.pyi`.** Hand-written stub for
  constituent-chart clause markers (`Create`, `Find`, `GetAll`, `GetWordGroup`,
  dependent-clause helpers) without phantom BaseOperations members.
- **#1497 `ConstChartWordGroupOperations.pyi`.** Hand-written stub for constituent
  chart word group operations (`Create`, `Delete`, `Find`, `GetAll`, segment and column
  accessors) without phantom BaseOperations members.
- **#1499 `ConstChartMovedTextOperations.pyi`.** Hand-written stub for constituent-chart
  moved-text markers (`Create`, `Find`, `GetAll`, preposed flag accessors, `GetWordGroup`)
- **#1501 `ScrBookOperations.pyi`.** Hand-written stub for Scripture books
  (`GetAll`, `Create`, `Find`, `FindByName`, title accessors, `GetSections`)
- **#1503 `ScrDraftOperations.pyi`.** Hand-written stub for Scripture drafts
  (`GetAll`, `Create`, `Delete`, `Find`, description accessors, `GetBooks`)
  without phantom BaseOperations members.
- **#1505 `ScrNoteOperations.pyi`.** Hand-written stub for Scripture notes
  (`GetAll`, `Create`, `Delete`, `Find`, text accessors, `GetType`, `Resolve`,
  `IsResolved`) without phantom BaseOperations members.
- **#1507 `ScrSectionOperations.pyi`.** Hand-written stub for Scripture
  sections (`GetAll`, `Create`, `Delete`, `Find`, `GetHeading`, `SetHeading`,
  `GetContent`, `MoveTo`) without phantom BaseOperations members.
- **#1509 `ScrTxtParaOperations.pyi`.** Hand-written stub for Scripture text
  paragraphs (`Create`, `Delete`, `Find`, `GetAll`, text/style accessors)
  without phantom BaseOperations members.
- **#1511 `ScrAnnotationsOperations.pyi`.** Hand-written stub for Scripture book
  annotations (`Create`, `Delete`, `GetForBook`, `GetNotes`) without phantom
  BaseOperations members.
- **#1513 `BaseOperations.pyi`.** Stub lists only the runtime
  `BaseOperations` surface (reordering and sync/compare helpers), without
  phantom generic CRUD or `GetGUID`.
- **#1515 `FLExProject.pyi` reversal accessors.** Types
  `ReversalIndexes` / `ReversalEntries` as the real
  `ReversalIndexOperations` / `ReversalIndexEntryOperations` classes;
  removes phantom `Reversal` and the nonexistent `ReversalOperations`
  import.
- **#1517 `FLExProject.pyi` import paths.** Types `Allomorphs`,
  `Media`, and `Filters` using `Lexicon.AllomorphOperations` and
  `Shared.MediaOperations` / `Shared.FilterOperations`, matching runtime
  lazy imports (fixes phantom `Grammar` / `TextsWords` stub imports).
- **#1519 `FLExProject.pyi` lazy accessors.** Stub now declares `PhonFeatures`,
  `Strata`, `Features`, `MSA`, `LocalizedLists`, `StStyles`, and constituent-chart
  accessors (`ConstCharts` … `ConstChartClauseMarkers`) with the same
  `*Operations` return types as runtime lazy imports.
- **#1521 typing.** ``FLExProject.pyi`` now declares default vernacular/analysis
  writing-system properties and ``GetDefault*WS*`` helpers (int handles and
  tag/name tuples) matching the runtime ``FLExProject`` API.
- **#826 sync field surface (#872–#882).** ``GetSyncableProperties`` /
  ``ApplySyncableProperties`` now emit grammar and variant **entry-type**
  fields that remained absent after the initial #826 lexicon slice: metathesis
  **StrucChange** on phonological rules (#872), ad hoc co-prohibition
  **Adjacency** on morph rules (#874), phonological feature gloss bracket
  metadata (#876), **LexEntryInflType** gloss brackets, inflection features,
  and template slots (#878, #880), and plain **LexEntryType** multistrings
  (#882).
- **Variant reference owner-entry sync (#826; #884–#1041).**
  ``VariantOperations.GetSyncableProperties`` and
  ``ApplySyncableProperties`` on **ILexEntryRef** now include owning-entry
  fields in variant sync payloads: ref reference-sequence keys (#884),
  **LexemeForm** / **CitationForm** (#886, #888), multistring owner
  notes (**Comment**, **Bibliography**, **LiteralMeaning**,
  **SummaryDefinition**, **Restrictions**; #1029–#1035),
  **HomographNumber** (#1037), publication exclusion collections
  **DoNotPublishInRC** / **DoNotShowMainEntryInRC** (#1039), and
  **ImportResidue** (#1041), delegating writes to ``LexEntryOperations``
  on the typed owner entry.
- **Homograph ``NOT_COPIED`` sync alignment (#1098; #1086 / #1096).**
  Variant merge apply passes owning-entry ``HomographNumber`` through
  ``copy_properties`` (#1086 / #1037) while LexEntry copies still skip source
  homograph scalars (#941). ``DiffEngine`` and ``update_object`` no longer treat
  LexEntry-only ``HomographNumber`` CompareTo drift as actionable MODIFIED;
  Variant homograph drift remains actionable for apply (#1096).
- **LexEntry ``HomographNumber`` CompareTo churn (#1096).**
  ``DiffEngine`` and ``MergeOperations.update_object`` no longer treat
  LexEntry-only ``HomographNumber`` drift as actionable MODIFIED when
  merge apply skips the key via ``NOT_COPIED`` (#941). Variant refs keep
  homograph drift actionable for the owning-entry apply path (#1037).
- **Variant ``HomographNumber`` on sync merge (#1086).**
  ``MergeOperations.copy_properties`` no longer applies the global
  ``NOT_COPIED`` skip to ``HomographNumber`` when the target ops class is
  ``VariantOperations``, so cross-project Variant sync can apply owning-entry
  homograph drift through the merge path (#1037) while LexEntry copies still
  skip source homograph scalars (#941).

- **CompareTo diff honours ``ws_map`` (#1074).** When
  ``DiffEngine`` uses ``Operations.CompareTo()`` (the usual sync-enabled
  path), multistring properties and example ``TranslationsOC`` row text now
  compare through the same ``ws_map`` rules as the getter fallback path
  (#949), so cross-project sync no longer reports false modifications after
  #1064 plumbing alone.

- **CompareTo merge update honours ``ws_map`` (#1076).**
  ``MergeOperations.update_object`` now reconciles CompareTo multistring and
  ``TranslationsOC`` differences through ``ws_map`` before calling
  ``copy_properties``, matching ``DiffEngine`` (#1074) so cross-project sync
  apply no longer runs spurious property copies when only writing-system Ids
  differ.

- **Translation Guid remaps on import create changes (#1078).**
  ``SelectiveImport`` and ``HierarchicalImporter`` now attach per-object
  ``translation_guid_replacements`` to create ``SyncChange.details`` when
  ``create_object`` or lexeme-form ``copy_properties`` regenerated translation
  row identities, matching ``SyncEngine.sync`` (#1071).

- **Lexeme-form import translation Guid bucket (#1080).**
  ``HierarchicalImporter`` now calls
  ``MergeOperations.begin_per_object_translation_guid_capture`` before the
  lexeme-form ``copy_properties`` shortcut, matching ``create_object`` and
  ``update_object`` (#1071) so per-object remap metadata cannot inherit a
  prior import's translation-row ``Guid`` remaps.

- **CompareTo ``guid_only_keys`` honoured on sync gates (#1082).**
  ``DiffEngine`` and ``MergeOperations.update_object`` now treat CompareTo
  payloads whose only drift is listed in ``guid_only_keys`` as unchanged,
  avoiding false MODIFIED reports and spurious ``copy_properties`` when only
  translation-row Guids differ (#1007, #1012).

- **Shared translation-row compare (#1048).**
  ``translation_rows_equal_modulo_guid`` in
  ``flexicon.code.Shared.compare_to`` centralizes example
  ``TranslationsOC`` equality modulo per-row ``Guid`` for
  ``ExampleOperations.CompareTo`` and ``DiffEngine``, so the sync layer no
  longer reaches into an ``ExampleOperations`` private compare helper
  (#1057).
- **Translation Guid remaps on merge update CompareTo gate (#1084).**
  ``MergeOperations.update_object`` and ``SyncEngine.sync`` now honour
  ``translation_guid_replacements`` when CompareTo reports only
  ``TranslationsOC`` drift explained by a prior sync's remap table, matching
  ``DiffEngine`` (#1012).

- **Hierarchical import writing-system map (issues #929, #1062).**
  ``HierarchicalImporter.import_with_dependencies`` and ``import_related``
  accept optional ``ws_map`` and pass it through to ``MergeOperations``
  ``create_object`` / ``copy_properties``, matching ``SyncEngine.sync`` and
  ``SelectiveImport``. Hierarchical import demos document the parameter.

- **C4 feature-spec apply preserves ``SpecGuid`` (#998).**
  ``_ApplyFeatureStrucSpecMap`` honors ``SpecGuid`` on closed/complex C4
  feature-spec rows when applying sync payloads (via ``_CreateWithGuid``),
  with legacy bare value-GUID strings still accepted (#1025). Complements
  #1026 apply support and #1068 export.

- **C4a feature-spec export (issue #1068).** `NaturalClassOperations` and
  `PhonemeOperations` `GetSyncableProperties` now include ``SpecGuid`` (the
  ``IFsClosedValue`` row GUID) on each ``Features`` list entry so flat-list
  sync payloads can preserve closed-spec identity alongside #1026 apply
  support.

- **Translation Guid remaps on sync creates (#1071).** ``SyncEngine.sync``
  now attaches ``translation_guid_replacements`` to create
  ``SyncChange.details`` when ``create_object`` regenerated translation
  row identities, matching the update path (#1019). ``MergeOperations``
  resets the per-create remap bucket before ``copy_properties`` so one
  create cannot inherit another object's remaps.

- **Writing-system store vs active union (issue #997).** `ExistsInStore`,
  `_GetWSByTag`, and related lookups now read the LDML store through
  `WritingSystemManager.WritingSystems`. Live LCM's
  `AllWritingSystems` is only the active vernacular/analysis union, so
  stored-but-inactive tags (for example inactive ``fr.ldml``) were
  invisible to `ExistsInStore` and broke Ensure/Create discrimination.
  `GetAll()` is unchanged. New `GetAllInStore()` lists every stored tag.
  `GetSyncableProperties(..., include_stored_inactive=True)` and
  ``FLExProject.GetMultiStringDict(..., include_stored_inactive=True)``
  opt-in exports text in inactive store writing systems for sync;
  capability ``sync-stored-writing-systems`` is advertised on
  ``flexicon.CAPABILITIES``.
- **SyncEngine ``ws_map`` on compare and field matching (#1064 / #1066).**
  ``SyncEngine.compare`` and ``sync`` forward ``ws_map`` to
  ``DiffEngine.compare``. When the match strategy is a
  ``FieldMatchStrategy`` without its own map, the compare-level ``ws_map``
  is applied so field-based matching aligns writing-system Ids across
  projects (not only the property-diff fallback path).

### Added

- **FUNCTION_REFERENCE reversal catalog (#1333).** Phase 3 documents
  ``project.ReversalIndexes`` and ``project.ReversalEntries`` (analysis-WS
  guard **#605**, WS tag storage **#619**, HVO-safe sense unlink **#716**).
- **FUNCTION_REFERENCE TextOperations catalog (#1335).** Phase 1 documents
  ``project.Texts.Find``, title/source/genre helpers, ``Duplicate``,
  translation-status flags, and the sync trio (``GetSyncableProperties`` /
  ``ApplySyncableProperties`` / ``CompareTo``, incl. ``media_uris`` and
  ``IText.Source`` -- issues **#251**, **#325**, **#826**).
- **FUNCTION_REFERENCE Paragraph/Segment catalog (#1337).** Phase 1 documents
  ``project.Paragraphs`` CRUD, ``Duplicate``, sync export/compare (issue **#251**),
  verbatim-whitespace ``Create`` contract (**#242**), and ``project.Segments``
  ``AppendSentence``, split/merge, translations, and sync helpers.
- **Paragraph blank-content opt-in (issue #1280).** ``ParagraphOperations.Create``
  accepts ``allow_blank=True`` to create empty or whitespace-only paragraphs
  with content preserved verbatim; the default guard against accidental empty
  content is unchanged.
- **Reversal subentry create (#1277).** ``ReversalIndexEntryOperations.CreateSubentry``
  creates a reversal entry under a parent entry's ``SubentriesOS`` with the
  same form, sense-link, and optional ``guid`` behaviour as top-level ``Create``.
- **Text markup tag operations (issue #1279).** ``TextOperations.GetTags``,
  ``GetTagDescriptor`` / ``GetTagDescriptors``, and ``AddTag`` (alias
  ``CreateTag``) on ``IStText.TagsOC`` via ``ITextTagFactory.CreateOnText``
  and optional GUID-preserving create.
- **Custom field shape metadata (#1369; umbrella #1274).**
  ``CustomFieldOperations.GetFieldShape`` returns writing-system selector,
  list-root class id, and destination class id/name via the metadata cache so
  consumers can read schema shape without raw ``IFwMetaDataCacheManaged``
  calls.
- **Custom field multiparagraph read (#1371 / umbrella #1275).**
  ``GetCustomFieldValue`` / ``CustomFields.GetValue`` return a ``list`` of
  paragraph plain texts for OwningAtomic ``StText`` custom fields.
- **VirtualOrdering read surface (#1373; umbrella #1276).** ``FLExProject.VirtualOrdering``
  enumerates ``IVirtualOrdering`` objects and exposes ``GetDescriptor`` /
  ``GetBySource`` so consumers can read source owner GUID, field name, and
  ordered member GUIDs without census or raw repository access.
- **Custom field multiparagraph write (#1375 / umbrella #1275).**
  ``CustomFields.SetValue`` and ``LexiconSetFieldMultiparagraphStText`` accept
  a ``list`` of paragraph plain texts for OwningAtomic ``StText`` custom fields.

- **VirtualOrdering sync props (#1377; umbrella #1276).** ``VirtualOrderingOperations``
  adds ``GetSyncableProperties`` / ``ApplySyncableProperties`` for ``Field`` and
  ordered ``MemberGuids`` (``ItemsRS``) so cross-project transfer can restore custom
  sequence without raw LCM.

- **VirtualOrdering create (#1379; umbrella #1276).** ``VirtualOrderingOperations.Create``
  uses ``IVirtualOrderingFactory`` to add a new manual-order row with ``SourceRA`` and
  ``Field`` set, rejecting duplicates for the same source and field name.

- **VirtualOrdering delete (#1381; umbrella #1276).** ``VirtualOrderingOperations.Delete``
  removes a manual-order row via ``ICmObject.Delete()`` after validating repository
  membership by HVO.

- **VirtualOrdering lookup by field (#1383; umbrella #1276).** ``VirtualOrderingOperations.GetByField``
  returns the single manual-order row for a ``(source, field)`` pair (or ``None``),
  matching the uniqueness rule enforced by ``Create``.

- **VirtualOrdering stub typing (#1387; umbrella #1276).** ``FLExProject.pyi``
  types ``FLExProject.VirtualOrdering`` as ``VirtualOrderingOperations`` so
  accessors resolve in static analysis and docstring tooling.

- **Paragraph style operations (issue #1045).** ``FLExProject.StStyles``
  enumerates ``LangProject.StylesOC``, finds styles by name, exposes
  ``GetSyncableProperties`` / ``ApplySyncableProperties`` for scalar fields
  and style-reference GUIDs, and ``CopyFromStyle`` for GUID-preserving
  in-process copies (including ``Rules`` via ``clone_properties``) when
  ``IStStyleFactory`` is available on the LCM build.

- **Translation GUID remaps after ``ApplySyncableProperties`` (#1012).**
  When a create-row translation ``Guid`` is regenerated (#1008),
  ``ExampleOperations.GetLastTranslationGuidReplacements()`` reports each
  payload ``Guid`` to the identity LCM assigned. Remap state is thread-local
  on ``ExampleOperations`` so concurrent syncs do not race (#1047); reading
  from a thread other than the one that performed the apply returns ``{}``
  (#1050 documents this contract).
  ``ExampleOperations.TakeLastTranslationGuidReplacements()`` clears per-call
  ops state for merge consumers (#1019). ``flexicon.sync`` merge and import
  paths accumulate remaps on ``MergeOperations`` and
  ``SyncResult.translation_guid_replacements``; ``SyncEngine`` feeds prior
  remaps into ``compare()`` on the next diff/sync so ``DiffEngine`` can treat
  explained ``TranslationsOC`` guid-only drift as unchanged.
  ``HierarchicalImporter`` creates a dedicated ``sync_engine`` when none is
  passed (#1051) or accepts an optional engine and merges each import run into
  that engine's cumulative map (#1046). ``SelectiveImport`` does the same for
  ``import_new_objects`` and ``import_by_filter`` (#1060). Pass an existing
  ``SyncEngine`` to share remap state across import and sync. ``MergeOperations``
  discards any stale ops remap at the start of ``update_object`` (#1047).
  ``SyncEngine.sync`` accepts a translation-guid remap map and forwards it to
  ``compare`` so later diffs treat explained ``TranslationsOC`` drift as
  unchanged.

### Changed

- **Translation Guid remap reads are thread-local (#1050).**
  ``ExampleOperations.GetLastTranslationGuidReplacements`` and
  ``TakeLastTranslationGuidReplacements`` document that remap state lives
  per thread: reading from a thread that did not run the apply returns
  ``{}``. The #1012 Added note already described thread-local storage for
  concurrency; this spells out the caller contract.

- **Public object-or-HVO parameters resolve through `_Resolve` (#922).**
  Operations methods that accepted bare HVOs via inline `project.Object`
  now use `self._Resolve` so GUIDs, wrappers, and wrong-type arguments are
  handled consistently (`FP_ParameterError` on mismatch). Internal
  `BaseOperations` feat-struc operands and `__FeatStrucLabel` display
  lookups still use bare `project.Object` (keys from LCM data, not callers).
- **Example translation create rows recover from unusable GUIDs (#1008).**
  When ``ApplySyncableProperties`` would create a new ``ICmTranslation``,
  a malformed ``Guid``, a duplicate ``Guid`` within the payload, or a
  ``Guid`` already used elsewhere in the project is logged and a fresh
  identity is assigned. Updates still match translations this example
  already owns by GUID (#985). Sync callers such as ``merge_ops`` no longer
  see an escaping ``FP_ParameterError`` on cross-example or same-project
  copies.
- **`VariantOperations.Delete` raises when the reference is not in
  `EntryRefsOS`.** Passing an `ILexEntryRef` that is not a member of its
  owning entry's `EntryRefsOS` used to return silently and delete nothing;
  it now raises `FP_ParameterError` before opening a transaction. Not
  breaking: the silent no-op was a bug (API rule 5).
- **Collection membership is decided by HVO in one place.** Every find,
  test, insert, move and remove of an owning or reference collection
  member (`...OS` / `...OC` / `...RS` / `...RC`) now goes through
  `flexicon/code/Shared/collection_membership.py` (`Members`, reached from
  operations classes as `self._Members(owner, "PropertyName")`). It replaces
  the per-method HVO loops added in 4.13.1, and it also covers the generic
  fallback in `FLExProject.LexiconDeleteObject`, which still compared Python
  proxies.
  Apart from `VariantOperations.Delete`, public behaviour is unchanged. An
  AST check in the offline suite
  (`tests/collection_membership/test_membership_contract.py`) rejects new
  hand-rolled membership code.

- **A wrong-type object argument raises `FP_ParameterError`.** An
  Operations parameter that takes an object or an HVO now checks the
  object's class as it resolves it. An object of the wrong class raises
  `FP_ParameterError` ("Expected a LexEntry; got a LexSense."), and so
  does a value that is not an object, HVO or GUID ("Expected a <Class>
  (object, HVO or GUID); got ..."); an unknown HVO or a deleted object
  raises too. Before, the wrong object failed later with a raw
  `AttributeError` deep in the method, or was silently used:
  `TextOperations.SetGenre` cleared the text's existing genres before
  failing on a bad one, and `WfiMorphBundleOperations.SetInflType`
  accepted any object. The same check now covers `MediaOperations` and
  `CheckOperations`, among others. Subclasses still match: a part of
  speech is accepted wherever a possibility is. `None` still raises
  `FP_NullParameterError` where the method documents it.
  `ParagraphOperations.GetOwningText` and
  `DiscourseOperations.GetOwningText` now raise `FP_ParameterError` when
  the `StText` is not owned by a `Text` (e.g. a Scripture `ScrSection`);
  they used to return that owner. Not breaking: accepting the wrong
  object was a bug (API rule 5).
- **Object arguments also accept a GUID.** Wherever an Operations method
  takes an object or an HVO, it now also takes the object's GUID, as a
  `str` or a `System.Guid`. A string that is not a GUID raises
  `FP_ParameterError` and points to the matching `Find` method.
- **Object resolution lives in one place.** The 110 private resolvers
  (`__Resolve*` / `__Get*Object`) are replaced by
  `flexicon/code/Shared/object_resolution.py`, which operations classes
  reach as `self._Resolve(x, "LcmClass")`. The concrete interface comes
  from the class name (`"I" + ClassName`) instead of a hand-kept table,
  so `cast_to_concrete` now casts every LCM class; it stays public and
  total (it never raises, and returns an unrecognised object unchanged).
  An AST check in the offline suite
  (`tests/object_resolution/test_resolution_contract.py`) rejects new
  private resolvers and hand-written interface casts.

- **BREAKING (behavioural): `project.Transaction()` opens a real unit of
  work when the project is undoable and write-enabled.** It used to return
  a label that opened nothing, so a raw LCM write inside
  `with project.Transaction(...)` failed with `InvalidOperationException:
  Not in the right state to register a change`. It now behaves like
  `UndoableOperation()`: one named Ctrl+Z step on a clean exit, rollback of
  everything written inside the block when an exception leaves it, and a
  `Transaction()` nested in an open unit of work joins it. Read-only and
  `undoable=False` projects, and views from `FromOpenProject()`, keep the
  old no-rollback label. What changes for existing `undoable=True` code:
  `SaveChanges()` inside the block now raises `FP_TransactionError`
  (call it after the block); an exception leaving the block now undoes
  the Operations calls made earlier in it, which used to commit one by
  one; and the block is one Ctrl+Z step instead of one per call. See
  `docs/MIGRATION_GUIDE.md`, "`Transaction()` is a real unit of work".
- **`Phonemes.Create()` gives the new phoneme one code equal to its
  representation**, as the FieldWorks UI does. A phoneme with no code is
  invisible to HermitCrab. `Phonemes.ImportCatalog()` creates its phonemes
  through `Create()`, so catalog-imported phonemes now carry that code too.
  Behaviour change: `Create(x)` followed by `AddCode(phoneme, x)` now leaves
  a duplicate code; call `AddCode` only for further allophones.

- **`MergeOperations` errors keep their own type (#954).**
  `create_object`, `update_object` and `delete_object` used to re-raise
  every exception as a plain `RuntimeError` ("Object creation failed: ...";
  `delete_object` also dropped the chain). They now log and re-raise the
  original exception, so a `TypeError` from a bug is no longer
  indistinguishable from a data error. The data condition `merge_ops`
  raised as a bare `RuntimeError` (Create() text stuck in a writing system
  the source has no text for) is now `FP_RuntimeError`. Callers that caught
  `RuntimeError` around these calls should catch `FP_RuntimeError` (data
  errors), or `Exception` as `SyncEngine` and `SelectiveImport` do; see the
  migration guide. `HierarchicalImporter` no longer unwraps `__cause__`,
  and a plain `RuntimeError` is no longer classed as a data error.

### Added

- **`FP_FieldWorksNotFoundError`** (a subclass of `FP_ProjectError`).
  Raised when FieldWorks cannot be located or is unusable: no registry
  entry, a missing, unreadable or non-FieldWorks `FLEXICON_FW_DIR`, or no
  `FieldWorks.exe` in the directory found. It carries `path` and `source`
  and a message that says how to fix it. Existing `except Exception` and
  `except FP_ProjectError` callers keep working.

### Fixed

- **Example translations keep their GUID when synced (#985).**
  `ExampleOperations.GetSyncableProperties` now gives each `TranslationsOC`
  row a `Guid`, and `ApplySyncableProperties` creates the translation with it.
  Apply matches by GUID: a translation the example already owns is updated in
  place, a missing one is created, any other is removed. It used to clear the
  collection and recreate everything under new GUIDs. A GUID that another
  object in the target already uses raises `FP_ParameterError`; to copy an
  example within one project, remove the `Guid` keys first. Rows without
  `Guid` still work and get a new one. Examples copied by an earlier version
  can show translation drift (GUID-only) until they are synced again.
- **`ExampleOperations.CompareTo` marks GUID-only translation drift (#995).**
  When ``TranslationsOC`` differs only by per-row GUIDs (same text and type at
  each index), ``CompareTo`` still reports the difference and lists the
  property on ``differences.guid_only_keys`` (``CompareToDifferences`` dict)
  so sync callers can filter cosmetic drift without breaking
  ``for k, (a, b) in differences.items()`` (#1007).
- **Example translations are no longer dropped for lack of a type (#986).**
  `ExampleOperations.ApplySyncableProperties` keeps an untyped translation as
  untyped, and finds types nested under another type. A type the target
  project lacks now raises `FP_ParameterError` instead of skipping the
  translation with a log warning; add the type, or set the row's `TypeRA` to
  None to keep the text without one. All rows are checked before anything is
  written, so a rejected payload leaves the example as it was.
- **`HierarchicalImporter` keeps source order and source GUIDs (#972,
  #973).** Sibling senses, subsenses and examples used to be created in
  GUID order, so an imported entry's senses could come out renumbered;
  `DependencyGraph.get_import_order` now breaks ties by the order objects
  were added to the graph, which is source order. Entries, senses,
  examples, parts of speech and semantic domains the importer creates now
  keep their source GUID, so a later import run finds them and creates
  nothing twice. For this, `LexEntry.Create`, `Senses.Create`,
  `Examples.Create`, `POS.Create`, `SemanticDomains.Create`,
  `Allomorphs.Create`, `Pronunciations.Create`, and `Etymology.Create`
  take an optional `guid=` (default None: a new GUID, as before). With
  `skip_existing=False`, owned children already in the target are skipped;
  a later pass may still create referenced objects that were missing after
  a partial first import (for example an MSA or POS), without duplicating
  alternate forms, pronunciations or etymologies (#978).
- **Assigning an LCM property on a wrapper writes through (#968).**
  `LCMObjectWrapper` had no `__setattr__`, so `wrapped.Adjacency = 2` (on
  any wrapper: `AdhocProhibition`, `Allomorph`, `PhonologicalRule`, ...)
  created a Python attribute that shadowed the LCM property; the LCM never
  changed but later reads on the same wrapper returned the new value. A
  name the wrapped object has is now set on it (concrete type first, then
  base interface, matching reads); LCM errors such as a read-only property
  propagate. Names neither the wrapper nor the LCM object has now raise
  `AttributeError` instead of landing on the wrapper. `_`-prefixed names
  and the wrapper's own properties are unchanged.

- **`MorphRuleOperations` Get/SetName and Get/SetDescription no longer raise
  on morpheme or allomorph ad hoc prohibitions (#967).** Those LCM types have
  no Name/Description fields; getters now return an empty string and setters
  no-op (same guard pattern as `SetDisabled`). Grammatical prohibitions
  (`MoAdhocProhibGr`) are unchanged. `GetAllAdhocCoProhibitions` docstring
  corrected: only the grammatical kind has Name/Description.
- **`AdhocProhibition` reads the real LCM members (#937).** The wrapper,
  `ProhibitionCollection` and `docs/USAGE_PROHIBITIONS.md` described
  members that no ad hoc prohibition interface has (`FeatureRA`,
  `MorphemeRA`, `ProhibitedMorphemeRA`, `AllomorphRA`,
  `ProhibitedAllomorphRA`, ...). The wrapper now exposes `adjacency`,
  `disabled`, `name`, `description` and `members` (group only), and
  `first_item` / `items` (`FirstMorphemeRA` + `RestOfMorphsRS` or
  `FirstAllomorphRA` + `RestOfAllosRS`). `ProhibitionCollection` now wraps
  raw objects, so `ProhibitionCollection(project.MorphRules.GetAllAdhocCoProhibitions())`
  works; the docs no longer claim `GetAllAdhocCoProhibitions()` returns a
  collection. New offline contract test
  `tests/test_adhoc_prohibition_contract.py` checks every member and class
  name against `liblcm_baseline.json`.

- **Grammar Operations LCM class names match the contract baseline
  (#960).** New offline test
  `tests/test_grammar_lcm_class_names_contract.py` scans every
  `*Operations.py` module under Grammar for resolver and `ClassName`
  discriminator strings and fails on any name absent from
  `liblcm_baseline.json` (plus the known abstract bases
  `MoAdhocProhib`, `MoCompoundRule`, `PhSegmentRule`, `PhPhonRule`,
  `CmObject`). Removed `FsOpenFeature` from `_FEAT_DEFN_CLASSES` in
  inflection and phonological feature operations; the LCM has no
  `IFsOpenFeature`.

- **`ApplySyncableProperties` resolves references, writes the lexeme form,
  and keeps single strings in their writing system (#955, #956, #957).**
  - `*RA` references given as GUID strings (an allomorph's `MorphTypeRA`,
    a sense's `StatusRA` and `MorphoSyntaxAnalysisRA`, a pronunciation's
    `LocationRA`, a morph bundle's `SenseRA` / `MsaRA` / `MorphRA`, ...)
    are now resolved in the target project and assigned by the base
    `ApplySyncableProperties`. They used to be skipped silently unless the
    class override handled them, so a direct caller got no reference
    (#955). A GUID the target lacks, an object of the wrong type, a morph
    type that would turn a stem allomorph into an affix one or the
    reverse, and an MSA of another entry are skipped with a WARNING.
    `None` still never clears a reference; under `fill_gaps` an existing
    reference is kept.
  - `LexEntryOperations.ApplySyncableProperties` writes the `LexemeForm`
    key to the entry's `LexemeFormOA.Form`, per writing system, honouring
    `ws_map` and `fill_gaps` (#956). It matched no ILexEntry attribute and
    was dropped, so a sync update never brought a lexeme-form change
    across. An entry with no lexeme-form allomorph is skipped with a
    WARNING.
  - **Shape change:** `GetSyncableProperties` now returns the
    single-string (`ITsString`) fields a sense's `Source`,
    `ScientificName` and `ImportResidue`, an entry's `ImportResidue` and
    an example's `Reference` as `{ws_id: text}` (`{}` when empty) instead
    of a plain `str`, and `ApplySyncableProperties` writes them in that
    writing system, through `ws_map` (#957). They used to land in the
    target's default analysis writing system whatever their language.
    A plain `str` is still accepted on apply and goes to the default
    analysis writing system, as before. `ExampleOperations` no longer
    special-cases `Reference`, so it now honours `fill_gaps` like any
    other single string. The base loop also writes any other
    `{ws_id: text}` value whose target field is a single `ITsString`
    (e.g. a paragraph's `Contents`) instead of failing on `set_String`.
  - The same `{ws_id: text}` read shape now covers pronunciation
    `CVPattern` and `Tone` and notebook record `Title` (#970).

- **`HierarchicalImporter`'s default validation accepts real entries
  (#962).** With `validate_references=True` (the default) the validator
  checked a sense's MSA, which is owned by the entry and is never in the
  target, and counted references the same run imports as missing. It now
  checks the part of speech behind the MSA (`PartOfSpeechRA`, or
  `From`/`ToPartOfSpeechRA` on a derivational MSA), and
  `LinguisticValidator.validate_before_create` takes an optional
  `importing_guids`: references, owners and owned examples/subsenses among
  them are satisfied. `HierarchicalImporter` passes the importable objects
  of its dependency graph; a morph type has no import path and must be in
  the target. `SelectiveImport` passes nothing and keeps its one-object
  checks. The existence check now treats `FP_ParameterError` (unknown GUID)
  as "not in target"; before, it escaped to a catch-all that turned the
  first missing reference into a WARNING and skipped the remaining checks.
  That catch-all now records only data errors; programming errors
  propagate. The bogus `PhonologicalEnvironments` check is gone, and
  `summary()` prints `[FAIL]` / `[WARN]` / `[OK]` instead of emoji.
- **`HierarchicalImporter` links imported senses to their part of speech
  and semantic domains (#953).** After the objects are created, each new
  sense gets an MSA on its new entry of the source MSA's class (stem,
  inflectional, unclassified or derivational affix), naming the target
  part(s) of speech made from (or shared with) the source's. Senses that
  shared a source MSA share the new one. Semantic domains are added the
  same way. A reference that is neither in the target nor imported is left
  unset (WARNING); a refused link is recorded as a `link` error and the
  sense is kept. Only the part of speech is carried over, not inflection
  class, slots or features. `DependencyResolver` now adds the owner chain
  of a referenced sub-category or sub-domain, so it is created under its
  owner instead of failing with "Owner ... is not in the target".

- **Sync copies every syncable field, and an allomorph's morph type
  (#941, #952).** `MergeOperations.copy_properties` (used by
  `SyncEngine.sync`, `SelectiveImport` and `HierarchicalImporter`) copied
  only the keys in its own six-entry setter table, so a sense's
  `DiscourseNote`, `GeneralNote` or `EncyclopedicInfo`, bools such as
  `IsAbstract`, and references were silently not synced. It now passes
  the source's `GetSyncableProperties` to the target ops'
  `ApplySyncableProperties` (overwrite mode, one transaction), sending
  only the keys whose value differs from the target's. An allomorph's
  `MorphTypeRA` came through as a GUID string and was handed to
  `SetMorphType`, which raised `TypeError`, so a morph type was never
  copied; a `*RA` GUID that the class's override does not resolve is now
  looked up in the target project and assigned, or skipped with a
  WARNING if the target has no such object (an MSA only if it belongs to
  the target object's own entry).
  - Not copied on LexEntry merge: `HomographNumber` (each target project
    numbers its own homographs, #941). Variant ref sync payloads still
    include the owning entry's `HomographNumber` (#1037); merge apply
    dropped that key for every ops type via global `NOT_COPIED` until
    #1086 / #1098. A `None` or `""` source value (an empty source value
    never clears the target's); a morph type that would turn a stem
    allomorph into an affix one or the reverse (WARNING). A feature
    structure and its `...Guid` key are always sent together.
  - Now reachable on update: fields the class overrides clear and rebuild
    -- an entry's or sense's publication settings, an etymology's
    languages, an example's translations -- are replaced by the source's;
    a publication, language or translation type the target lacks is
    dropped with a WARNING.
  - An error from `ApplySyncableProperties` (for example an allomorph
    feature GUID missing from the target) now propagates instead of being
    logged per property; `create_object` deletes the object it just
    created before raising.
  - New `ws_map` keyword ({source ws_id: target ws_id}) on
    `SyncEngine.sync`, `SelectiveImport.import_new_objects` /
    `import_by_filter`, and `MergeOperations.create_object` /
    `update_object` / `copy_properties` / `has_placeable_text`. It applies
    to create-time text as well as copied fields.
    `HierarchicalImporter.import_with_dependencies` /
    `import_related` accept the same keyword (#929, #1062).

- **`AllomorphOperations.Delete` on a lexeme form with alternates promotes
  the first alternate (#945).** It removed the first alternate from
  `AlternateFormsOS` before assigning it to `LexemeFormOA`; removing an
  object from an owning sequence deletes it, so the assignment always
  raised `LcmObjectDeletedException`. The alternate is now assigned
  directly: LCM moves it into the lexeme form and deletes the old lexeme
  form, as the docstring describes.

- **`HierarchicalImporter` creates owned objects under their owner (#926,
  #932).** Senses, subsenses, examples, allomorphs and pronunciations are
  now created under the target object made from their source owner,
  instead of with no owner. `MergeOperations.create_object` picks each
  type's `Create()` arguments from an explicit per-class table
  (`CREATE_STRATEGIES`) instead of guessing from `GetForm` / `GetName`.
  It refuses unsupported types and owned types without `parent_obj` with
  `FP_ParameterError`, and an empty required value (a gloss or form
  missing in the default writing system) fails before `Create()` with an
  error naming the field. Imported entries no longer gain a blank
  sense or a duplicate lexeme-form allomorph. Graph type names (`LexSense`,
  `MoForm`, ...) now resolve to their FLExProject accessors (`Senses`,
  `Allomorphs`). Root objects fetched by GUID are cast to their concrete
  interface: `FLExProject.Object()` returns a bare `ICmObject`, so the
  resolver found no owned objects and an entry was imported without its
  senses, with no error (found by the live run). For `SyncEngine` /
  `SelectiveImport`, which pass no parent, owned types now fail with a
  clear error instead of an LCM one.

- **Sync writes each writing-system alternative to its own writing
  system (#891).** `MergeOperations.copy_properties` (reached from
  `SyncEngine.sync`, `SelectiveImport` and `HierarchicalImporter`) wrote
  every alternative of Form, Name, Gloss, Definition, Comment and
  CitationForm into the target's default writing system, so the target
  kept whichever alternative was copied last, under the wrong language.
  Each alternative now goes to the target writing system with the same
  Id: exact match first, then case/separator-tolerant. An alternative
  whose writing system the target lacks is skipped and logged at WARNING;
  it is never written to the default. An Id that matches two distinct
  target writing systems raises `FP_ParameterError`, which
  `create_object` / `update_object` surface as `RuntimeError`. A property
  that cannot be copied is now logged at WARNING instead of DEBUG, and
  `update_object` no longer retries the copy when it fails. Alternatives
  that are already equal are no longer rewritten.
- **The remaining sync paths also keep writing systems apart (#939,
  #928).** Three `MergeOperations` paths still copied the source's
  default-writing-system text into the target's default writing system,
  a different language when the projects' defaults differ (Sena 3 `pt`
  vs Target `en`): the Get*/Set* fallback in `copy_properties` (ops
  without `GetSyncableProperties`), `update_object(fields=[...])`, and the
  text `create_object` passes to `Create()`. All three now read the field
  once per source writing system and write each alternative with the
  #891 rules.
  - `create_object`: each `CREATE_STRATEGIES` entry names its create-time
    text fields. `Create()` gets an alternative whose writing system the
    target has, with that writing system's target handle when `Create()`
    accepts one; the other alternatives are then copied, including a
    LexEntry's lexeme form. A `Create()` without a writing-system parameter
    (POS, Environment, NaturalClass, ...) gets FLEx's `***` placeholder in
    its default slot when the source has no text for that writing system.
    Etymology Form and Gloss are no longer passed to `Create()`; they are
    copied per writing system afterwards.
  - When none of an object's text is in a writing system the target has,
    it is not created (WARNING, `create_object` returns None, importers
    count it as skipped, not as an error) unless something being imported
    relies on it: then it is created with `***` in its default slot.
    `HierarchicalImporter` decides "relies on" from the dependency graph
    (an imported child with text the target can hold, or a reference) and
    passes the new `needed_by_others` argument. This also resolves the
    open finding in the #932 evidence, where example, lexeme-form and gloss
    text landed in Target's `etu` instead of Sena 3's `seh`.
  - A getter that takes no writing system (ConstChart, ConstChartMarker
    and Filter `GetName`) is no longer copied by the fallback and is logged
    at WARNING.

- **`DependencyResolver` maps checked against the LCM (#933).** With
  `resolve_references=True` the resolver typed a sense's
  `MorphoSyntaxAnalysisRA` (an entry-owned MSA) as a part of speech, so the
  import tried to create the MSA as a POS. It now reads the POS through the
  MSA (`PartOfSpeechRA`, or `FromPartOfSpeechRA` / `ToPartOfSpeechRA` on a
  derivational MSA), and the MSA itself stays out of the graph. Three map
  entries were never read and have been removed: `VariantEntryTypesRS`
  (an `ILexEntryRef` property, listed under the entry),
  `PhonEnvironmentsRC` (no such property; the real one is `PhoneEnvRC`) and
  `VariantFormEntryBackRefs` (back-references to `ILexEntryRef`, not
  entries). Entry refs, MSAs, pictures and environments are not followed,
  because the importer cannot create them faithfully; the map comments say
  why. Each object is cast to its concrete interface before it is read:
  collection items and atomic references come back typed as a base
  interface (`IMoForm`, `IMoMorphSynAnalysis`), which hides the derived
  members. A map entry with a suffix the resolver cannot read now raises at
  construction instead of being silently skipped. (Linking imported senses
  to the imported POS / domains, #953, and the default validation, #962,
  are fixed above.)
- **`HierarchicalImporter` no longer hides programming errors (#934).**
  `import_with_dependencies`, `import_related` and the per-object loop
  record only data errors in the `SyncResult`: `FP_RuntimeError`
  subclasses except `FP_ReadOnlyError`, `ValueError`, .NET exceptions
  from the LCM, and the bare `RuntimeError` that `merge_ops` raises for
  data conditions. `TypeError`, `AttributeError` and other errors now
  propagate. `MergeOperations.create_object` re-raises everything as
  `RuntimeError`, so the importer classifies the original `__cause__`
  (#954). The target-existence checks (`_lookup_in_target`,
  `DependencyResolver._exists_in_target`) treat only "unknown GUID" as
  "not in target"; before, any failure there read as absent and could
  cause a duplicate create.
- **A `HierarchicalImporter` dry run reports "would create", not
  "skipped" (#934).** `SyncResult` has a new `num_would_create` counter and
  `would_create()` method. `summary()` shows it only when it is non-zero,
  and it is not part of `total`. A dry run now also reports an unsupported
  type as an error, as a real run would. `SyncResult.summary()` prints
  `[OK]` / `[WARN]` instead of emoji.
- **`HierarchicalImporter` follow-ups (#927).** `import_related` takes an
  optional `config` and honours `allow_cycles` and `validate_all`; it shares
  one planning step with `import_with_dependencies`, which also logs the
  graph summary. Cycle breaking closes an open cycle list, so the edge back
  to the start is considered. `CircularDependencyError` messages use `->`.

- **`flexicon.sync.HierarchicalImporter` can be constructed again (#892).**
  `__init__` passed two arguments to `MergeOperations`, which takes only the
  target project, so construction always raised `TypeError`. Source and
  target objects are now resolved through `project.Object(guid)` (the
  operations classes have no `Object` method), and an unknown GUID, for
  which `FLExProject.Object` raises `FP_ParameterError`, is reported as a
  "not found" result error. `import_related` now honours
  `validate_references`. Creating objects through the importer is still
  broken for owned objects and several types; see #932.

---

## [4.13.1] - 2026-11-02

Patch release: a sweep of HVO-identity fixes (issues 640 and 642-820), plus
repairs to surfaces that never worked (#828, #829, #830, #831, #832).

> **Contains breaking changes** (#828, #830, #831, #832). Read the entries
> below and `docs/MIGRATION_GUIDE.md` before upgrading.
>
> - #828: `PronunciationOperations.AddMediaFile` now returns an `ICmMedia`
>   instead of an `ICmFile`, and `RemoveMediaFile` raises `FP_ParameterError`
>   instead of returning silently. `DataNotebookOperations` media on
>   `IRnGenericRec.MediaFilesOS` follows the same `ICmMedia` contract (#1259).
> - #830: `Allomorphs.GetInflectionClasses` / `AddInflectionClass` /
>   `RemoveInflectionClass` now act on affix allomorphs only; stem allomorphs
>   still return `[]` (Add / Remove raise `FP_ParameterError`).
> - #831: the five `Examples` media methods are withdrawn (deprecated; the
>   writers now raise, the readers return `[]` / `0`; removal in 5.0).
> - #832: `ConstChartClauseMarkers.AddDependentClause` /
>   `InsertDependentClause` take a chart row (`IConstChartRow`) instead of a
>   marker; the second argument is renamed `row_or_hvo`.

### Deprecated

- **`Examples` media methods are withdrawn (#831).**
  `ExampleOperations.GetMediaFiles`, `GetMediaCount`, `AddMediaFile`,
  `RemoveMediaFile` and `MoveMediaFile` targeted `ILexExampleSentence.MediaFilesOS`,
  which does not exist; example audio appears to be a file name stored in the
  audio writing-system alternative of `Example` (observed in surveyed projects;
  not yet exercised by flexicon tests). All five now emit a
  `DeprecationWarning`. **Breaking:** the three writers raise
  `FP_ParameterError` unconditionally, before copying a file or opening a
  transaction; `GetMediaFiles` returns `[]` and `GetMediaCount` returns `0`.
  Removal is planned for 5.0. Possible replacement (untested): write the file name
  into the audio writing-system alternative with `Examples.SetExample`. There is
  no dedicated example-audio Operations API in 4.14.0.

### Fixed

- **Owning/reference collection access now matches by HVO, not Python
  identity.** pythonnet can yield bare interface views from `...OS` / `...OC`
  / `...RS` collections whose identity differs from the object a caller
  holds, so `IndexOf`, `Remove`, `in` and `MoveTo` silently missed. Fixed in:
  - **`Delete`**: `LexSense`, `Example`, `Pronunciation`, `Etymology`,
    `Allomorph`, `LexReference`, `Variant`, `POS`, `Phoneme`, `NaturalClass`,
    `Environment`, `Stratum`, `MorphRule`, `PhonFeature`, `InflectionFeature`
    (issue 820), `Paragraph`, `Segment`, `WfiAnalysis`, `WfiGloss`,
    `WfiMorphBundle`, `Agent`, `Overlay`, `Note`, `Person`, `Location`,
    `Anthropology`, `DataNotebook` (issue 818), `SemanticDomain`,
    `PossibilityItem`, `PossibilityList`, `AnnotationDef`, `CheckType`, and
    discourse `DeleteChart` / `DeleteRow`.
  - **`Reorder` / `Move*`**: `LexSense`, `Example`, `Pronunciation`,
    `Etymology`, `WfiMorphBundle`, `ReorderAffixTemplates`, picture and
    media-file moves, Scripture `MoveTo`, and the `BaseOperations` move
    helpers.
  - **Add/Remove on reference collections**: `LexEntry`/`LexSense`
    `DoNotPublishIn` and related lists, `SemanticDomains`, `UsageTypes`,
    `DomainTypes`, `AnthroCodes`, `Variant` component lexemes, `Overlay`
    elements, `DataNotebook` researchers/locations/sources/participants/media,
    `NaturalClass` phonemes, `Phoneme` codes, reversal `AddSense`/`RemoveSense`,
    and MSA exception-feature membership (issues 770, 778).
  - **`Duplicate(insert_after=...)`**: `Etymology`, `Pronunciation`,
    `Allomorph`, `POS`, `DataNotebook`, `Location`, `Person`, `Note`,
    `SemanticDomain`, `Anthropology`, `PossibilityList`.
- **`WritingSystems.GetBestString` accepts live multistrings** (issue 640).
- **Pronunciation media now uses `ICmMedia`, the element type of
  `MediaFilesOS` (#828).** `PronunciationOperations.AddMediaFile`,
  `RemoveMediaFile`, `MoveMediaFile` and the deep `Duplicate` path, plus
  `LexEntryOperations.Duplicate` (deep pronunciation media), previously used
  `ICmFile`. `AddMediaFile` now returns the `ICmMedia` (use `.MediaFileRA` for
  the `ICmFile`); `RemoveMediaFile` and `MoveMediaFile` also accept an
  `ICmFile` or an HVO. `RemoveMediaFile` now raises `FP_ParameterError`
  instead of returning silently when the object has no media collection, and
  a rejected `AddMediaFile` no longer copies the file.
- **DataNotebook record media uses `ICmMedia` on `MediaFilesOS` (#828,
  #1259).** `DataNotebookOperations.GetMediaFiles`, `AddMediaFile`, and
  `RemoveMediaFile` previously treated `MediaFilesOS` as holding bare
  `ICmFile` entries. `GetMediaFiles` returns `ICmMedia` elements;
  `AddMediaFile` wraps a catalog `ICmFile` via `ICmMediaFactory` and
  `MediaFileRA` (or links an existing `ICmMedia`); `RemoveMediaFile` accepts
  `ICmMedia`, its HVO, or the referenced `ICmFile`.
- **`LexReferences.GetAll` works (#829).** It read the non-existent
  `ReferringLexReferences` and raised on every call. It now returns references
  project-wide (walking `ReferencesOA` and each type's `MembersOC`), per sense
  (`LexSenseReferences`) and per entry (`LexEntryReferences` plus the
  references of the entry's senses and subsenses), deduplicated by HVO.
- **Allomorph inflection classes target affix allomorphs (#830).**
  `AllomorphOperations.GetInflectionClasses` / `AddInflectionClass` /
  `RemoveInflectionClass` read and wrote `InflectionClassesRC` on stem
  allomorphs, but that collection exists only on `IMoAffixForm`
  (`MoAffixAllomorph`, `MoAffixProcess`). **Breaking:** the methods now operate
  on affix allomorphs; on a stem allomorph `GetInflectionClasses` still
  returns `[]` (as it did for every allomorph in 4.13.0), and
  `AddInflectionClass` / `RemoveInflectionClass` raise `FP_ParameterError`
  naming `project.MSA.SetInflectionClass` (a stem's class lives on its MSA). Add is
  idempotent by HVO; Remove is a no-op when absent.
- **Dependent clauses take chart rows (#832).**
  `ConstChartClauseMarkerOperations.DependentClausesRS` holds `IConstChartRow`,
  not markers. **Breaking:** `AddDependentClause(marker_or_hvo, row_or_hvo)` and
  `InsertDependentClause(marker_or_hvo, index, row_or_hvo)` take an
  `IConstChartRow` or its HVO (second argument renamed; positional calls are
  unaffected) and raise `FP_ParameterError` for anything else, including a
  marker. `GetDependentClauses` returns `IConstChartRow`. These methods write
  only `DependentClausesRS`; FLEx also sets the row's `ClauseType` and the
  Start/End dependent-clause group flags, so a row left `Normal` with both
  flags `False` is a state FLEx essentially never produces. A warning is
  logged when the added row is `Normal`. No Operations helper sets those row fields
  in 4.14.0; set `ClauseType` and the Start/End group flags via raw LCM.

### Internal

- Contract extractor ignores `System.Type` members (`IsInstanceOfType`) reached
  through the pythonnet type proxy.
- `MorphRuleOperations` find-by-HVO helper no longer calls `.Remove` outside a
  transaction bracket; offline mocks updated for HVO lookup.

### Verification

Sweep recorded in `specs/4.13.1-release-gate/evidence/live-full-sweep-cycle6.md`
(HEAD 7668f58f plus uncommitted work):

- Offline (`-m "not requires_live_project"`): 4006 passed, 0 failed
  (1301 deselected). Some offline tests are source-text ratchets rather than
  behavioural tests.
- Live (`FLEXLIBS_REQUIRE_LIVE=1`, `run_mode` `live`, sandbox fixtures):
  127 passed, 0 failed, 0 skipped of 127 collected, across 99 live test files
  (the live files changed since v4.13.0; one item deselected). This is not a
  run of every live test in the repository.
- Verified offline only: `MoAffixProcess` handling in #830 (the Sena 3 sandbox
  holds no `MoAffixProcess`).
- #831 is verified as inert: the live test shows no change to the `ICmFile`
  count or to the example's text. No audio writing-system fixture exists, so
  the audio route named in the error message was not exercised.

### Known gaps

- The FLEx user-interface label for affix-allomorph inflection classes was not
  verified (`MetaDataCache.GetFieldLabel` returned nothing); the #830
  docstrings do not state a label.
- `cast_to_concrete` returns a bare `ICmObject` for `CmMedia` (#836, open).

---

## [4.13.0] - 2026-10-09

> **Contains one behavioural breaking change**: `InflectionClassCreate`
> now needs `pos=` or `parent=`. See `docs/MIGRATION_GUIDE.md`.

### Changed (breaking)

- **`InflectionClassCreate(name)` with no `pos=` / `parent=` now raises
  `FP_ParameterError`** (issue 631). Inflection classes are owned by
  `IPartOfSpeech.InflectionClassesOC` (or a parent class's `SubclassesOC`),
  not by `MorphologicalDataOA.ProdRestrictOA`, which holds exception features
  (LCM ProdRestrict). Before: `InflectionClassCreate("First Declension")`.
  After: `InflectionClassCreate("First Declension", pos=noun)` or
  `parent=<class>`. When both are given, `parent` wins and a warning names both
  if the parent is not owned by that `pos`. See `docs/MIGRATION_GUIDE.md`.

### Fixed

- `InflectionClassGetAll` no longer raises when exception features exist
  (issue 631); new `ExceptionFeatureGetAll/Find/Create` helpers.
- `MSAOperations` exception-feature wrappers work on affix MSAs and accept
  `side="from"|"to"` (issue 630). `GetExceptionFeatures` warns and returns `[]`
  for unclassified affixes and inflectional `side="to"`. `ChangeAffixVariant`
  copies "from" exception features between inflectional and derivational
  affixes and warns only about what is actually lost.

---

## [4.12.0] - 2026-10-02

### Added

- **Allomorph, MSA and POS wrappers for morphology scripts** (#573, #574,
  #575, #580, #581, #583). `MSAOperations.GetInflectionClass` /
  `SetInflectionClass` (class validated against the MSA's POS or an ancestor
  before any write) and an optional `keep_inflection_class` on
  `SetStemMsaPos`; `MSAOperations.GetExceptionFeatures` /
  `AddExceptionFeature` / `RemoveExceptionFeature` over `ProdRestrictRC`;
  `MSAOperations.GetLongName` / `GetMSAType` / `GetOwningEntry` and
  `LexSenseOperations.GetGrammaticalInfoText`;
  `AllomorphOperations.GetInflectionClasses` / `AddInflectionClass` /
  `RemoveInflectionClass`, `GetRequiredFeatures` / `SetRequiredFeatures`, and
  `GetStemName` / `SetStemName`; `POSOperations.GetStemNames` /
  `GetStemNameText` / `GetStemNameAbbreviation` / `GetStemNameRegionCount`,
  inflection-class abbreviation accessors, and
  `GetInflectionClasses(recursive=True)` to walk subclasses; an
  affix-template reorder wrapper; `LexEntryOperations.GetMorphTypeName`.
- **`InflectionFeatureOperations.GetInflectableFeatures` / `GetFeatureType`**
  (#577), **`PhonFeatureOperations.DescribeFeatStruc` / `GetFeatureSpecs`**
  and **`PhonemeOperations.GetCodeRepresentation`** (#578).
- **`WordformOperations.GetParserCount` / `GetUserCount` / `IsParsed`**
  (#576). `IsParsed` means "has parser evaluations", not "has
  computer-approved analyses".
- **`WfiAnalysisOperations.GetEvaluationsForAgent` / `ClearEvaluation` /
  `RemoveAllHumanEvaluations`** (#582): remove human evaluations through the
  ownership-safe `SetEvaluation` path; parser evaluations are preserved.

- **Peer schema guard: `FLExProject.SetPeerSchemaGuard()` /
  `PeerSchemaGuard`, `FP_ExclusiveAccessRequiredError`, capability
  `"peer-schema-guard"`.** When FieldWorks holds a project open in shared
  mode, writing-system changes made by another process crash that FieldWorks
  session. With the guard on, the writing-system mutators (`Create`, `Ensure`,
  `Delete`, `SetFontName`, `SetFontSize`, `SetRightToLeft`,
  `SetDefaultVernacular`, `SetDefaultAnalysis`) raise
  `FP_ExclusiveAccessRequiredError` before writing anything. `Ensure()` checks
  first: on a tag already active in the requested category it is still a
  no-op and does not raise, so an `Ensure()` pre-pass keeps working while
  FieldWorks is open. The guard is off by default, and flexicon cannot detect
  shared mode itself, so the caller turns it on (FlexToolsMCP does so from
  its access probe). It covers the wrappers only, not raw LCM. Live-verified
  on Sena 3 held open by FieldWorks (`evidence/peer_schema_guard_live.py`).
- **`PhonologicalRuleOperations.GetLeftContext` / `GetRightContext` /
  `GetInputPOSes` / `GetRequiredRuleFeatures` / `GetExcludedRuleFeatures` /
  `IsDisabled` / `SetDisabled` / `DescribeRule`** (#572). A rule describes
  itself with `flexicon` only: the environment readers return
  `PhonologicalContext` wrappers (or `None` where the rule has no
  environment on that side), `GetInputPOSes` returns the `IPartOfSpeech`
  objects from `InputPOSesRC` (`[]` when unset), and the rule-feature
  readers return a `RuleFeatureCollection` (always a collection, empty
  never `None`). A metathesis rule yields `None` from `GetLeftContext` /
  `GetRightContext` silently -- it has no `RightHandSidesOS`, hence no
  environment; `has_environments` is the documented way to ask first.
  An out-of-range `rhs_index` raises `IndexError`, not `None`, so a bad
  index is diagnosable. `DescribeRule` is total: it renders
  `input -> output / left _ right` for any rule shape (including a rule
  with no RHS, a metathesis rule rendered from `metathesis_parts`, and
  iteration contexts rendered `(member){min,max}` with `*` for
  unbounded) and never raises, returning a non-empty string even for
  `None`. Live-verified read-only against `morphboundary` and on Target
  with constructed rules, POSes and rule features re-queried by GUID.
- **`"Disabled"` key in
  `PhonologicalRuleOperations.GetSyncableProperties`** (#572), a scalar
  bool beside `Name` / `Description` / `Direction` / `StratumGuid`,
  applied by the existing bool/int path with no base change. Without it
  `IsDisabled` would report `True` in the source project while the
  synced copy parses with the rule still enabled.

### Fixed

- **`Duplicate(insert_after=True)` on variants indexes by HVO** (#597): a raw
  `project.Object(hvo)` source now inserts after itself on `EntryRefsOS`
  instead of failing the `IndexOf` lookup.
- **`SemanticDomainOperations.GetAll(recursive=False)`,
  `AnthropologyOperations.GetAll` and `LocationOperations.GetAll` return only
  the top-level items** (#603). The non-recursive path used to return nested
  Python lists interleaved with items.
- **`ReversalIndexOperations.Create` stores the language tag in
  `IReversalIndex.WritingSystem` (#619)** instead of a stringified handle that
  matched no writing system; `FindByWritingSystem` accepts a handle or a
  (case/underscore-variant) tag. Indexes created by earlier versions with a
  junk tag are still locatable and deletable.
- **Wrong-type arguments raise `FP_ParameterError` instead of a raw
  `AttributeError`** (#600, #618). `WordformOperations` (a `str` wordform)
  and every Operations resolver that used to pass any non-int argument
  through now raise `FP_ParameterError` ("Expected <type> object or an int
  HVO, got <type>"). Wrappers, raw pythonnet objects and HVOs are unaffected.
- **Docs corrected** (#602, #606, #579): `CreateField`'s refusal inside a unit
  of work, what reversal `SetName` / `GetName` / `Create` actually write, and
  the rollback caveat for `UndoableOperation`. #599 (affix allomorph cast)
  needed no source change; the cases are now locked by tests.

- **`WritingSystems.Create` / `Ensure` now save the writing-system store
  immediately (#625).** They used to add the writing system to the LCM but
  leave `WritingSystemStore/<tag>.ldml` and the `idchangelog.xml` `<Add>`
  entry unwritten until the next store save or `CloseProject`, so a crash
  lost the `.ldml` and other readers (a second process, FieldWorks,
  Send/Receive tooling) could not see it. They now save the store after the
  unit of work closes, as `Delete` does. `Ensure` on a tag already active in
  the requested category is still a no-op and does not save.
- **`FLExProject.FromOpenProject` attributes writing-system change-log
  entries to flexicon (#626).** Follow-up to #608: projects a host such as
  FlexTools hands over already open were still logged as `Producer="???"
  ProducerVersion="unknown"`. A write-enabled donor now gets the same
  best-effort stamp as `OpenProject`. A change-log mapper the host installed
  itself is left alone, and a failure to stamp never breaks the attach.
- **Possibility-list Operations name paths no longer resolve through the default analysis WS** (#624, siblings of #604 / #183). `PossibilityListOperations` (`GetListName`, `GetItemName`, `GetItemAbbreviation`, `GetItemDescription`, `FindList`, `FindItem`, `GetSyncableProperties`), the shared item base behind `Publications`, `TranslationTypes` and `Agents` (`GetName`, `GetDescription`, `Find`, `CompareTo`, `GetPageLayout`, `GetHeaderFooter`, `GetAbbreviation`), `Anthropology`, `Location` and `Person` now return the best analysis alternative (best vernacular, then analysis, for `Person.GetName`) when no `wsHandle` is given, and `Find`/`FindList`/`FindItem` match the best alternative plus every current analysis writing system (`Person.Find` also the vernacular ones). `Find`, `FindList` and `FindItem` gain an optional `wsHandle` that restricts the match to that one alternative. Previously a project whose default analysis WS held no list text (e.g. Sena 3: default `pt`, list text only in `en`) got empty names and missed lookups. An explicit `wsHandle` is still honoured exactly. `Create`, `SetName`, `SetDescription` and the other setters keep their signatures: they write one explicit alternative, the default analysis WS (default vernacular WS for `Person`) when `wsHandle` is omitted (documented). New shared helpers in `flexicon/code/Shared/ws_text.py`. The ~30 non-list Operations classes with the same private `__WSHandle` default are not covered by this change.
- **`SemanticDomainOperations` name paths no longer resolve through the default analysis WS** (#604, follow-up to #183). `GetName`, `GetDescription`, `GetAbbreviation` and `GetQuestions` now return the best analysis alternative when no `wsHandle` is given, and `FindByName` matches the best analysis alternative plus every current analysis writing system (new optional `wsHandle` restricts it to one WS). Previously a project whose default analysis WS held no semantic-domain text (e.g. Sena 3: default `pt`, catalog text only in `en`) got empty names / missed lookups. An explicit `wsHandle` is still honoured exactly. `SetName`, `SetDescription` and `Create` signatures are unchanged: they write one explicit alternative, the default analysis WS when `wsHandle` is omitted (documented).
- **`WritingSystems.Delete` now removes the writing system from the store
  (#607).** It used to only drop the writing system from the vernacular and
  analysis lists, leaving `WritingSystemStore/<tag>.ldml` on disk
  (`ExistsInStore()` stayed True) and no `<Delete>` change-log entry. It now
  uses LCM's `WritingSystemServices.DeleteWritingSystem` and saves the store,
  as FieldWorks does: the `.ldml` moves to `trash/` and `idchangelog.xml`
  records the delete. **Behaviour note:** like FieldWorks, this also purges
  data stored in that writing system.
- **Writing-system change-log entries are attributed to flexicon (#608).**
  Entries written through flexicon read `Producer="flexicon"
  ProducerVersion="<version>"` instead of `Producer="???"
  ProducerVersion="unknown"`. Applied when a project is opened write-enabled.
- **`FLExProject.LexiconSetListFieldSingle` accepts every `CmPossibility`
  subclass (follow-up to #448).** It compared `ClassName` to `"CmPossibility"`,
  but `ClassName` is the concrete class, so passing a `PartOfSpeech`,
  `CmSemanticDomain`, `CmAnthroItem`, `CmLocation`, `CmPerson` or
  `CmCustomItem` object raised `FP_ParameterError`. It now casts via
  `ICmPossibility`; non-possibility objects are still rejected. Live-verified
  (`specs/448-setlistfield-subclass/evidence/live-448-followup.md`).

- **`PhonologicalContext` now describes itself** (#572). `context_name`
  returns the real name text instead of a .NET type name,
  `description` returns the description text instead of `""` always,
  and `is_boundary_context` / `as_boundary_context()` recognise the
  real boundary-context class. New members: `boundary_marker` (the
  `IPhBdryMarker` behind `FeatureStructureRA`, or `None`) and
  `boundary_name`; iteration members `is_iteration_context` /
  `min_count` / `max_count` (`None` for the LCM's unbounded `-1`) /
  `member`; and sequence members `is_sequence_context` / `members`
  (references into the project's context pool). `ContextCollection`
  `boundary_contexts()` filters the real class, and the copied
  docstring examples that printed `seg.Name` / `nc.Name` /
  `wrapped.stratum.Name` / `slot.owner_pos.Name` raw now read through
  `best_analysis_text`. `docs/USAGE_CONTEXTS.md` is updated to the
  same names in the same change.

### Changed

- **`ReversalIndexOperations.Create` rejects non-analysis writing systems**
  (#605). It documented the requirement but never checked, so a vernacular
  writing system was accepted; it now raises `FP_ParameterError` before any
  mutation. It also accepts a language tag as well as an int handle. Not
  breaking: a reversal index on a vernacular WS is not a valid FLEx state.

- **Internal `PhonologicalContext.boundary_type` retired** (#572),
  replaced by `boundary_marker` / `boundary_name`. The name was the
  defect: it promised a discriminator the LCM type does not have. The
  retirement is silent (no `DeprecationWarning`): the class is
  internal-only (absent from `flexicon.__all__`), so no public caller
  can name it.

---

## [4.11.0] - 2026-09-27

> **New readers, HVO-everywhere duplicates, and the chart path rebuilt on
> the real ownership model.** Also completes the record: two dozen changes
> merged since 4.10.0 shipped with no entry and are documented here, in
> the release they ship in.
>
> **Contains a `BREAKING (behavioural)` entry -- read it before upgrading.**
> Ships as a **minor** bump, not `v5.0.0`, per the precedent set by 4.4.0,
> 4.6.0, 4.7.0, 4.8.0 and 4.10.0: no signature changes, no default's meaning
> changes for a caller that passes it explicitly.

### Added

- **`POSOperations.GetSlotName`/`SetSlotName`/`IsSlotOptional`/
  `SetSlotOptional`/`GetAffixesInSlot`, and an `AffixSlot` wrapper**
  (#542). `AffixTemplate.prefix_slots`/`suffix_slots`/`proclitic_slots`/
  `enclitic_slots`, `POSOperations.GetAffixSlots`, and
  `POSOperations.CreateAffixSlot` now return `AffixSlot` wrappers
  (`.name`, `.optional`, `.affixes`) instead of raw `IMoInflAffixSlot`
  objects, so the slot name is readable text instead of an
  `IMultiUnicode`. `GetAffixesInSlot` reads the direct
  `IMoInflAffixSlot.Affixes` back-reference -- the inverse of
  `MSAOperations.GetInflAffMsaSlots` (#543). `AffixSlot` still proxies raw
  LCM member access, so existing callers passing a returned slot into
  `MSAOperations.SetInflAffMsaSlots` / `MorphRuleOperations.AddSlotToTemplate`
  are unaffected. See the Migration Guide's "AffixSlot wrapper" section
  for code that did `IMoInflAffixSlot(slot)` or an `isinstance` check
  against the raw slot.
- **`LexSenseOperations.GetDoNotPublishIn` / `AddDoNotPublishIn` /
  `RemoveDoNotPublishIn`** (#545), with the same signatures and semantics
  as the `LexEntry` and `Examples` versions. Sense-level publication
  exclusion previously needed raw LCM (`sense.DoNotPublishInRC.Add(pub)`).
- **`MSAOperations.GetInflAffMsaSlots`** (#543), the read-side pair for
  `SetInflAffMsaSlots`: pass a sense or an infl-aff MSA (or HVO) and get
  `SlotsRC` order back as a list, empty when not inflectional.
- **`MSAOperations.GetStemFeatures` / `GetInflAffFeatures` /
  `GetDerivFromFeatures` / `GetDerivToFeatures`, and a dispatching
  `GetFeatures(sense_or_msa, slot=None)`** (#544). These are the reverse
  of `InflectionFeatures.MakeFeatStruc`: each returns a plain recursive
  `{featureGuid: valueGuid | {...}}` dict in exactly the shape
  `MakeFeatStruc` accepts back. `None` for a missing MSA, `{}` for a
  present-but-empty struct.
- **`AllomorphOperations.GetIsAbstract` / `SetIsAbstract`** (#546) over
  `IMoForm.IsAbstract` (the FLEx "Abstract form" checkbox), resolving
  through `__GetAllomorphObject` so object, HVO, and wrapper inputs all
  work, including the lexeme form. `Duplicate` now copies `IsAbstract`
  so an abstract form stays abstract.
- **`POSOperations.AddSubcategory` accepts `catalogSourceId`** (#547),
  like `Create` already did.
- **`InflectionFeatures.DescribeFeatStruc(fs_or_spec, slot=None)`**
  (#557), a display helper rendering a feature structure (or a
  MakeFeatStruc-style spec dict, including the bare-feature C4 envelope)
  as readable text.
- **`Paragraphs.GetOwningText`** (#519): the StText-to-IText link,
  resolving object, HVO, and raw `project.Object(hvo)` views.
- **`LexSenseOperations.Create` over an entry-or-sense parent** (#567):
  pass a sense to create a subsense through the same call; notebook
  (`#569`) and POS `Create` are canonicalised the same way with
  `CreateSub*` delegating.

### Fixed

- **BREAKING (behavioural): new entries, senses, subsenses and examples
  are published in every publication again** (#545). This backs out the
  #338 default, which seeded `DoNotPublishInRC` with every publication
  on each new item, so flexicon-created lexicon data was hidden from
  every dictionary until a caller opted it back in. For senses there was
  no flexicon call to do that at all. Like the FLEx GUI, exclusion is
  now a specialty flag set explicitly with `AddDoNotPublishIn`. The
  `BaseOperations._DefaultExcludeFromAllPublications` helper is removed.
- **Discourse charts rest on the real LCM ownership model**
  (#510, #513, #515, release gate). Charts are owned project-level by
  `lp.DiscourseDataOA.ChartsOC` -- texts carry no chart collection -- and
  link to their text through the chart's `BasedOnRA` reference to the
  text's StText contents (all live-proven, including that `BasedOnRA`
  wants the StText, not the text, and that `ChartsOC` yields a limited
  view on which `BasedOnRA` is not projected until cast). Consequences:
  `Discourse.CreateChart` works for the first time (it raised `NameError`
  on a stale factory name, then `FP_ParameterError`, on every call);
  `GetAllCharts` returns the text's charts instead of always yielding
  nothing; `GetOwningText` reads the `BasedOnRA` link for object, HVO,
  and raw views; `Duplicate` preserves the link and raises instead of
  orphaning when the parent has no chart collection. `chart_type=
  "discourse"` now raises `FP_ParameterError`: the LCM exposes no
  discourse-chart factory, so only constituent charts can be created.
  `DsDiscourseData` is registered in `cast_to_concrete`, which also
  un-breaks chart delete/duplicate owner routing.
- **Segment owner chain and HVO membership** (#521, #523, #525, #528):
  `GetOwningParagraph` / `MergeSegments` route through the typed owner
  chain; `Exists`, `MergeSegments`, and `ReplaceAnalysis` match by HVO
  instead of Python identity, so raw `project.Object(hvo)` views and
  HVO ints work. `ReplaceAnalysis` additionally skips elements without
  an HVO instead of raising `AttributeError` on them.
- **`Duplicate(insert_after=True)` looks the source up by HVO** in eight
  more operations, so a raw `project.Object(hvo)` source inserts after
  itself instead of appending: Paragraph (#531), WfiMorphBundle (#533),
  NaturalClass (#535), MorphRule (#537), PhonologicalRule (#540),
  Environment (#548), LexSense (#550), Example (#552).
- **Discourse chart/row pass-through resolvers cast before returning**
  (#510), and chart/row delete and duplicate route through
  `_GetTypedOwner` (#513).
- **MorphRule `__ResolveObject` casts every resolved type** (#561):
  only `PartOfSpeech` was cast, so an HVO/raw view of an affix template
  or compound rule came back a bare `ICmObject` and raised
  `AttributeError` on the first subtype member.
- **Paragraph `Duplicate` routes the parent text through
  `__GetTextObject`** (#517), so HVO and raw views resolve.

---

## [4.10.0] - 2026-09-25

> **A repair release: HVO callers get the same concrete object as
> everyone else, and moves/reorders stop deleting what they move.** The
> #455-#508 resolver fixes only took effect once 16 missing ClassNames
> were registered in `cast_to_concrete` at the release gate -- see the
> first Fixed entry. Two pre-existing failures ship as Known issues.
>
> **Contains a `BREAKING (behavioural)` entry -- read it before upgrading.**
> Ships as a **minor** bump, not `v5.0.0`, per the precedent set by 4.4.0,
> 4.6.0, 4.7.0 and 4.8.0: no signature changes, no default's meaning
> changes for a caller that passes it explicitly.

### Added

- **Live gate for ``Allomorphs.RemoveOrphaned`` duplicate-lexeme purge**
  (#231, slice 3) -- **skipped, not proven.** The gate injects the lexeme
  form into ``AlternateFormsOS``, but that is an owning sequence: ``Add``
  moves the lexeme (``LexemeFormOA`` becomes ``None``) instead of
  duplicating it (live-proven 2026-09-25). The duplicate state cannot be
  built through the LCM API, so the gate is skipped until a fixture
  carrying real #231 data exists. The slice 1--2 logic is covered offline
  only.
- **Live regression for ``Allomorph.stem_name`` / ``StemNameRA`` round-trip**
  (#377 item 1). Sena 3 sandbox tests assign a catalog ``IMoStemName`` and
  re-read by HVO so the #352 read path is proven on set-valued data, not only
  the unset case on Target.
- **Opt-in ``strict_transactions`` on ``OpenProject()``** (#210). When
  ``True`` on a write-enabled session, entering ``Transaction()`` without a
  wired LCM rollback API raises ``FP_TransactionError`` instead of proceeding
  with degraded Phase 1 behaviour. Default remains warn-and-continue.
- **Live HVO-entry gates for three more shared-resolver read paths** (#268,
  slice 2). ``POSOperations.GetInflectionClasses``, ``GetAffixSlots``, and
  ``AllomorphOperations.GetFormAudio`` now have the same int-HVO live tests as
  slice 1, pinning the ClassName cast axis where silent ``hasattr`` drops
  would otherwise regress.

- **`FLExProject.SyncForeignChanges()` for mid-session foreign ingest**
  (#292). Under `OpenProject(undoable=False)`, temporarily ends the
  session-long non-undoable envelope, calls `IUndoStackManager.Save()` so
  shared backends can reconcile peer commits, then reopens the envelope in
  a `finally`. Refuses attached views, read-only sessions, and
  `undoable=True` (use `SaveChanges()` at depth 0 there). Complements
  `RefreshFromDisk()`, which clears reconciliation wedges but does not
  drive this save path.

- **`POSOperations.CreateAffixSlot` / `MorphRuleOperations.AddSlotToTemplate`**
  (#255). New wrappers create an `IMoInflAffixSlot` owned by a part of
  speech and insert it into a template's `PrefixSlotsRS` /
  `SuffixSlotsRS` / `ProcliticSlotsRS` / `EncliticSlotsRS`. A slot is
  obligatory (`optional=False`) unless the caller opts in; a slot may be
  added to any template belonging to its owning category or a descendant
  category (`IPartOfSpeech.AllAffixSlots`), not only the exact same
  category.

- **`LexEntryOperations.GetAllComplexFormTypes` / `FindComplexFormType`**
  (#305). Wrappers over `LexDbOA.ComplexEntryTypesOA` so callers can list
  or look up complex-form types (compound, idiom, ...) without reaching
  through `project.lexDB` directly.

- **`FLExProject.GetMultiStringDict`** (#346). Reads a multilingual string
  field into `{ws_id: text}` across every writing system in the project,
  skipping empty alternatives. Added alongside a regression guard so
  `Operations` classes cannot call a `Get*Dict` helper that does not
  exist on `FLExProject`.

- **`PhonemeOperations.GetName`** (#343). Sibling alias for
  `GetRepresentation`, for callers used to a `GetName` accessor on other
  `*Operations` classes.

- **`LexSenseOperations.GetMSA`** (#343). Returns the sense's attached
  `IMoMorphSynAnalysis` (`MorphoSyntaxAnalysisRA`), or `None`.

- **`POSOperations.GetDefaultFeatures` / `SetDefaultFeatures` and the
  inherent-feature-value counterparts** (#294). Public Get/Set wrappers
  over `DefaultFeaturesOA` delegate to the same C4 feature-struct
  machinery already used by `GetSyncableProperties` /
  `ApplySyncableProperties`, so callers no longer need raw LCM access to
  read or write a part of speech's default/inherent feature structure.

- **`FLExProject.ScrNotes` / `ScrSections` / `ScrTxtParas` /
  `ScrAnnotations`** (#310). Four lazy accessor properties, matching the
  existing `ScrBooks` / `ScrDrafts` pattern, so Scripture note, section,
  paragraph, and annotation operations are reachable the same way as the
  rest of the Scripture module.

- **`FLExProject.DefaultVernacularWs` / `DefaultAnalysisWs`** (#314).
  Int-handle properties aliasing `GetDefaultVernacularWSHandle()` /
  `GetDefaultAnalysisWSHandle()`, fulfilling the `core.types.FlexProject`
  protocol (now `@runtime_checkable`) for callers that need the raw WS
  handle used by multistring APIs.

### Changed

- **BREAKING (behavioural): `PhonemeOperations.__ApplyFeatures` now
  defaults to `on_unresolved="raise"`.** Task T9 of
  `specs/_archive/closed/feature-structure-sync-gap`, closes #253. A feature or value
  GUID that does not resolve to an object in the target project now
  raises `FP_ParameterError` (naming the GUID) during
  `PhonemeOperations.ApplySyncableProperties`, instead of being silently
  skipped and leaving the synced `FeaturesOA` quietly incomplete. This
  aligns phonemes with `NaturalClassOperations` (contract C7) and with
  the policy T6/T7/T8 already shipped for MSAs, POSes and allomorphs;
  `on_unresolved="skip"` remains available as an explicit opt-in for
  callers that genuinely want best-effort application.

  Shipped together with the two enablers the silent path depended on:
  `__GetPhonemeObject` now casts the `project.Object(...)` result to
  `IPhPhoneme` (a bare base-interface view has no `FeaturesOA`), and
  `ApplySyncableProperties` gates on key presence of `Features`/
  `FeaturesGuid` rather than truthiness -- threading `FeaturesGuid`
  through so the newly-created structure preserves its identity.

  **Behaviour change.** A sync run against a target whose feature
  system lacks a referenced feature/value GUID now fails loudly instead
  of writing a silently-incomplete feature structure. Callers relying
  on the old silent-skip must pass `on_unresolved="skip"` explicitly,
  or catch `FP_ParameterError`.

  Live-verified on the Target sandbox in
  `specs/_archive/closed/feature-structure-sync-gap/evidence/live-T9.md`.

- **BREAKING (behavioural): `PhonologicalRule.metathesis_parts` now reads
  the real LCM model** (#326). The property previously read nonexistent
  `LeftPartOfMetathesisOS` / `RightPartOfMetathesisOS` fields and returned
  `([], [])` unconditionally. Live reflection confirmed the real structure:
  a single `StrucDescOS` sequence sliced by four switch index/limit fields
  (`LeftSwitchIndex`, `LeftSwitchLimit`, `RightSwitchIndex`,
  `RightSwitchLimit`). Now reads `StrucDescOS` and extracts the two parts
  using those indices. Returns `(left_parts, right_parts)` tuple of
  `ContextCollection` items. **No signature change; same-name property, new
  return value.** Code relying on the property returning empty collections
  will now receive populated ones. Code calling `has_metathesis_parts` and
  then iterating `.metathesis_parts` will now see real contexts instead of
  none.

  Similarly, `PhonologicalContext.segment` and `.natural_class` now read
  the real `FeatureStructureRA` field (instead of nonexistent `SegmentRA` /
  `NaturalClassRA`) and cast/return `IPhPhoneme` / `IPhNaturalClass`
  respectively. **No signature change.** Code using these properties will now
  receive real phoneme and natural-class objects instead of `None`.

  **Behaviour change, not a signature change;** ships as a minor bump per
  the 4.4.0+ precedent. Live-verified on Target sandbox and installed FLEx
  projects; evidence in `specs/_archive/closed/326-phonological-wrapper-members/evidence/`.

### Fixed

- **HVO resolvers now actually cast: 16 ClassNames registered in the
  `cast_to_concrete` interface cache.** The #455-#508 resolver series routed
  `project.Object(hvo)` through `cast_to_concrete()`, but `CmPossibilityList`,
  `CmBaseAnnotation`, `FsClosedFeature`, `FsFeatureSystem`,
  `LexExampleSentence`, `LexPronunciation`, `LexReference`, `LexEtymology`,
  `PhCode`, `PhFeatureConstraint`, `RnResearchNbk`, `ScrBook`, `ScrSection`,
  `ScrTxtPara`, `ScrScriptureNote` and `Segment` were never registered, so
  the cast was a silent miss and those resolvers still returned a bare
  `ICmObject` (`AttributeError` on `Form`, `AnalysesRS`, `Name`,
  `SectionsOS`, `FootnotesOS`, ...). Found by the live HVO gates; the set was
  taken from cache misses logged across the full live suite plus a static
  sweep of every resolver. `cast_to_concrete()` itself now also returns the
  concrete interface for these types.
- **`ScrDrafts.Create` raised `AttributeError` on every call** (#377
  follow-up). The LCM `ScrDraftType` enum has only `SavedVersion` and
  `ImportedVersion`; the type map named nonexistent `ConsultantCheck` /
  `BackTranslation` members. Adds the `"imported_version"` label.
  `"consultant_check"` / `"back_translation"` are deprecated (see below).
- **`MakeFeatStruc` name operands raised `ImportError`** (#265 follow-up).
  The name resolvers imported `ITsString` from `SIL.LCModel` instead of
  `SIL.LCModel.Core.KernelInterfaces`; value names on closed features also
  depended on the `FsClosedFeature` cache entry above. Now covered live.
- **Note replies and `Notes.GetAll` raised `ActivationException`** (#323
  follow-up). Both asked the service locator for `ICmBaseAnnotation` (an
  object interface) instead of `ICmBaseAnnotationRepository`.
- **`PossibilityLists.GetParentItem` always returned `None`** (#448
  follow-up). The owner check probed `SubPossibilitiesOS` on the bare
  `.Owner` view; it now casts first, which also fixes list lookup for
  nested items.
- **`LexEntry.Duplicate(deep=True)` raised `AttributeError` on entries with
  allomorphs.** `AlternateFormsOS` items are cast before `PhoneEnvRC` is
  copied.
- **`_ApplySequenceOrder` (#470) and note-reply attachment (#323) mutated
  the LCM outside a `_TransactionCM` bracket.** Both now bracket (joining
  the caller's transaction), per the write-path ratchet.
- **`strict_transactions` guard** only fires for a real `True` (a Mock
  test double no longer trips it). No behaviour change for real projects.
- `Texts.GetSyncableProperties`: `media_uris[].file_guid` is always `None`
  on this LCM (`ICmMediaURI` exposes only `MediaURI`).

- **``PhonFeatureOperations.__ResolveObject`` casts to concrete** (#490).
  HVO int callers no longer receive a bare ``ICmObject`` view from
  ``project.Object(hvo)``, so ``GetName`` / ``GetValues`` and related read
  paths work when callers pass an HVO int (promoted from #284 re-triage).

- **``PhonemeOperations.__GetCodeObject`` casts to concrete** (#488).
  HVO int callers no longer receive a bare ``ICmObject`` view from
  ``project.Object(hvo)``, so ``RemoveCode(phoneme_hvo, code_hvo)`` can
  resolve ``CodesOS`` membership (promoted from #284 re-triage).

- **``InflectionFeatureOperations`` HVO resolvers cast to concrete interfaces** (#486).
  ``__ResolveInflectionClass``, ``__ResolveFeatureStructure``, ``__ResolveFeature``,
  and ``__ResolveFeatureSystem`` no longer return a bare ``ICmObject`` view from
  ``project.Object(hvo)``, so inflection-class name helpers and feature read paths
  work when callers pass an HVO int (promoted from #284 re-triage).

- **``PhonologicalRuleOperations.__ResolveObject`` casts to concrete** (#461).
  HVO int callers no longer receive a bare ``ICmObject`` view from
  ``project.Object(hvo)``, so ``GetName``, ``SetName``, ``GetDescription``,
  and related rule accessors work when callers pass an HVO int (promoted from
  #284 re-triage).

- **``AllomorphOperations.__GetEntryObject`` casts to concrete** (#463).
  HVO int callers no longer receive a bare ``ICmObject`` view from
  ``project.Object(hvo)``, so ``GetAll(entry_hvo)`` and ``Create(entry_hvo, ...)``
  can read ``LexemeFormOA`` and ``AlternateFormsOS`` (promoted from #284
  re-triage).

- **``PronunciationOperations`` HVO resolvers cast to concrete interfaces** (#459).
  ``__GetPronunciationObject`` and ``__GetEntryObject`` no longer return a bare
  ``ICmObject`` view from ``project.Object(hvo)``, so form, media, location, and
  entry-collection helpers work when callers pass an HVO int (promoted from #284
  re-triage).

- **``ExampleOperations`` HVO resolvers cast to concrete interfaces** (#455).
  ``__GetExampleObject`` and ``__GetSenseObject`` no longer return a bare
  ``ICmObject`` view from ``project.Object(hvo)``, so publication helpers
  that read ``DoNotPublishInRC`` work when callers pass an HVO int
  (promoted from #284 re-triage).
- **``LexSenseOperations`` HVO resolvers cast to concrete interfaces** (#457).
  ``__GetSenseObject``, ``__GetEntryObject``, and ``__GetSemanticDomainObject``
  no longer return a bare ``ICmObject`` view from ``project.Object(hvo)``, so
  gloss, definition, MSA, and semantic-domain helpers work when callers pass
  an HVO int (promoted from #284 re-triage).

- **`LocationOperations`` geo helpers fail loud instead of silent no-op** (#453).
  ``ICmLocation`` / ``CmLocation`` has no coordinate or elevation fields in the
  LCM; ``SetCoordinates`` and ``SetElevation`` now raise ``FP_ParameterError``
  rather than opening a transaction that only bumps ``DateModified``. Reads
  return ``None`` without probing phantom ``DateOfEvent`` / ``Elevation``
  members.

- **Spurious allomorphs can be removed from ``AlternateFormsOS``** (#231).
  ``project.Allomorphs.RemoveOrphaned(entry=None, progress=None)`` drops
  alternates whose ``Hvo`` matches the owning entry's ``LexemeFormOA``
  (lexeme-form promotion artifact) and purges invalid stale list entries
  (``IsValidObject`` false). MorphRA-aware unused-allomorph sweeps and the
  other #231 cleanup families remain open.
- **`HeadlessLcmUI.SynchronizeInvoke` no longer returns ``None``** (#441).
  HermitCrab's ``HCParser`` registers an LCM change listener; with a null
  invoker every write after parsing raised ``NullReferenceException`` in
  ``SendPropChangedNotifications``. The default headless UI now exposes
  ``SingleThreadedSynchronizeInvoke`` (``InvokeRequired`` is ``False``), so
  notifications run inline on the calling thread without reviving the
  ``FwLcmUI`` deadlock path (#238).
- **Duplicate lexeme-form allomorphs can be removed from ``AlternateFormsOS``**
  (#231, slice 1). ``project.Allomorphs.RemoveOrphaned(entry=None, progress=None)``
  drops alternates whose ``Hvo`` matches the owning entry's ``LexemeFormOA``
  (lexeme-form promotion artifact). MorphRA-aware unused-allomorph sweeps and
  the other #231 cleanup families remain open.
- **`MakeFeatStruc` accepts plain feature and value names** (#265). Non-GUID
  strings resolve in the owner-appropriate feature system (morphological vs
  phonological) using the same analysis-WS casefold rules as ``Find``; ambiguous
  names raise ``FP_ParameterError`` instead of picking silently.
- **`ConstChartClauseMarkerOperations` exposed add-only `DependentClausesRS`**
  (#230). Added `InsertDependentClause` and `RemoveDependentClause` so callers
  can reorder or drop dependent clause markers without raw LCM (mirrors
  `SegmentOperations` AnalysesRS writers from #215).
- **``POSOperations.Duplicate`` OS placement regression coverage** (#295). Mock
  tests pin ``SubPossibilitiesOS`` / ``PossibilitiesOS`` ``IndexOf`` +
  ``Insert`` for ``insert_after=True`` and ``Add`` for append, plus deep
  subcategory recursion -- guarding the last legitimate #163-shaped OS site
  against an OC-style "fix" that would silently drop positional insert.
- **Possibility creation no longer requires raw ``CmPossibilityFactory`` overload
  guessing** (#341). ``PossibilityListOperations.CreateItemInListByName`` wraps
  ``FindList`` + ``CreateItem``; docstrings document the parameterless
  ``factory.Create()`` pattern and specialized ``PossibilityItemOperations.Create``
  entry points (e.g. ``Publications.Create``).
- **BasicIPA import no longer materializes tone rows as featureless phonemes**
  (#202). ``PhonemeOperations.ImportCatalog`` skips catalog segments whose
  ``<Features/>`` branch is empty by default (``skip_tones=True``); pass
  ``skip_tones=False`` to restore the legacy behaviour.
- **`CompoundRule` exposed phantom phonological context on compound rules**
  (#327). `IMoEndoCompound` / `IMoExoCompound` have no `LeftContextOA` /
  `RightContextOA`; removed `left_context`, `right_context`, and `contexts`
  (always `None`) and added `head_last`, `overriding_msa`, and `to_msa` for
  the live-confirmed type-specific members.
- **Notebook text links and record types used phantom LCM members** (#322).
  `DataNotebookOperations` now reads record types from
  `ResearchNotebookOA.RecTypesOA` (not `ILangProject.RecTypesOA`) and links
  texts through `IRnGenericRec.TextRA` instead of a nonexistent `TextsRC`.
  `AnthropologyOperations.AddText` / `RemoveText` raise `FP_ParameterError`
  because `ICmAnthroItem` has no text-link surface, replacing silent no-ops.
- **Note reply threading used phantom `RepliesOS` on `ICmBaseAnnotation`**
  (#323). General discussion replies now attach via `LangProject.AnnotationsOC`
  with `BeginObjectRA` pointing at the parent note; scripture notes use
  `ResponsesOS`. `GetReplies`, `AddReply`, `Duplicate`, `Delete`, and
  `annotation.replies` follow the same two-path model instead of silent no-ops.
- **`from flexicon import MSAOperations` / `PhonFeatureOperations` regression
  guard** (#339). Added an AST ratchet so the #257 public exports for morphological
  slot and phonological-feature Operations cannot disappear from `__init__.py` or
  the type stub without failing CI.
- **`cast_to_concrete` silently no-opped on four #270 remainder types**
  (#279). `LexEntryInflType`, `CmCustomItem`, `ChkTerm`, and
  `ConstituentChartCellPart` are now registered in
  `lcm_casting._interface_cache` with an updated LCM contract baseline.
  **Gap 2 (API policy):** ``ListFieldPossibilities`` / ``ListFieldLookup`` keep
  returning live LCM interfaces; docstrings now document ``cast_to_concrete``
  for callers who need concrete types (#279 close-out).
- **`lcm_casting.py` had no module logger** (#281). A stray `import logging`
  line inside the module docstring never executed; the import and
  `logger = logging.getLogger(__name__)` now live at module scope, and
  unregistered `ClassName` no-ops in `cast_to_concrete` emit `logger.debug`
  to aid diagnosis of silent cast skips (#279).
- **`DataNotebookOperations` record CRUD was broken on first use** (#302,
  #328, #261). Top-level records now attach to
  `ResearchNotebookOA.RecordsOC` (not the repository service), HVO
  resolution uses `FLExProject.Object()`, `Title` is written as a bare
  `ITsString` assignment, and body content uses `DescriptionOA` instead of
  a nonexistent `Text` member. Offline ratchets pin the remediated paths.
- **`OverlayOperations` inherited reorder on project overlays** (#303 close-out).
  ``ILangProject.OverlaysOC`` is an unordered owning collection; ``_GetSequence``
  now raises ``NotImplementedError`` so ``Sort`` / ``MoveUp`` / ``MoveDown`` /
  ``MoveToIndex`` fail honestly instead of no-oping via ``PossibilitiesOS``.
  Docstrings for chart helpers now state project-scoped lookup (#303).
- **`MSAOperations` had no wrapper to edit `SlotsRC` on an existing
  inflectional-affix MSA** (#258). Added `SetInflAffMsaSlots(sense, slots,
  replace=True)` so callers can replace or append template slots without raw
  LCM `SlotsRC` access.
- **`DataNotebookOperations` status/type/confidence getters always returned
  `None` and setters never reached the LCM** (#329). `IRnGenericRec` exposes
  `StatusRA`, `TypeRA`, and `ConfidenceRA`, not bare `Status`/`Type`/`Confidence`;
  all read/write/sync/duplicate sites now use the real RA members.
- **`DataNotebookOperations.GetSyncableProperties` sync keys verified against
  `IRnGenericRec`** (#360). Offline ratchets confirm GSP guards
  `TypeRA` / `StatusRA` / `ConfidenceRA` / `DateOfEvent` (not the phantom bare
  names flagged in the #325 pattern audit); live smoke reads every notebook record
  when a populated project is available.
- **`ConfidenceOperations` phantom `ConfidenceRA` scans on wordform types**
  (#363). `GetAnalysesWithConfidence` now matches `ConfidenceRA` on research
  notebook records (`DataNotebook.GetAll()`); interlinear `IWfiAnalysis` has
  no confidence field. `GetGlossesWithConfidence` raises `FP_ParameterError`
  because `IWfiGloss` has no confidence field (replacing a silent empty list).
- **`PersonOperations.GetSyncableProperties` never emitted person languages**
  (#362). `ICmPerson` has no `LanguagesRC`; the phantom `hasattr` guard was
  always false, so `Languages` never entered the sync payload. The dead guard
  is removed; real RC fields (`Positions`, `PlacesOfResidence`) are unchanged.
- **`AgentOperations.GetSyncableProperties` raised `AttributeError` on every
  agent** (#350). `ICmAgent` has `Name` but no `Description`; the method now
  reflects agent fields (`Human`, `Version`) instead of inheriting the
  possibility-shaped reader. `GetDescription` / `SetDescription` are overridden
  so they no longer touch a nonexistent `Description` member.
- **`DataNotebookOperations.SetDateOfEvent` raised `TypeError` on every call**
  (#330). `IRnGenericRec.DateOfEvent` is a GenDate field; the method now
  assigns a normalized date string (same pattern as
  `PersonOperations.SetDateOfBirth`) instead of a `System.DateTime`.
- **`PhonFeatureOperations.ApplySyncableProperties` silently minted a random
  GUID when `Values[].Guid` was present but empty** (#336). An explicit empty
  string now raises `FP_ParameterError`; omit the key to request a minted GUID.
- **`OpenProject` no longer constructs `ProgressDialogWithTask` on every
  open** (#289). The default progress object is now
  ``HeadlessThreadedProgress`` (no WinForms handle, no per-open leak).
  Callers may inject ``progress=`` explicitly; a passed
  ``ProgressDialogWithTask`` is disposed after ``CreateCacheFromExistingData``
  returns. Exported at the package top level as ``HeadlessThreadedProgress``.
- **`AnnotationDefOperations.GetSyncableProperties` guarded phantom LCM
  members** (#361). `ICmAnnotationDefn` exposes `InstanceOfSignature`,
  `AllowsInstanceOf`, and `Multi`, not `InstanceOf`, `AllowsMultiple`, or
  `AnnotationType`; sync now reads the real fields and drops the nonexistent
  `AnnotationType` key.
- **`AnthropologyOperations.GetSyncableProperties` guarded phantom OCM/category
  members** (#359). `ICmAnthroItem` has no `AnthroCode` or `CategoryRA`; the
  sync payload now sets `AnthroCode` from `Abbreviation` and keeps `Category`
  as `None` without dead guards.

- **`VariantOperations` sync/duplicate used phantom `ShowComplexFormsIn`** (#358).
  `ILexEntryRef` exposes `ShowComplexFormsInRS`; `GetSyncableProperties` now
  emits `show_complex_forms_in_rs` (ordered target GUIDs) and `Duplicate`
  copies the reference sequence.

- **`GetSyncableProperties` / `ApplySyncableProperties` used phantom or
  wrong-suffix LCM members** (#325). Sync and duplicate paths guarded on
  members that do not exist on the typed interface (always-false `hasattr`,
  permanently empty keys) or used the wrong collection name. Wave-1 fixes:
  etymology `language_rs` from `LanguageRS` (replacing `LanguageRA`);
  removal of dead `LanguageNotesRA` sync/duplicate blocks; lexical reference
  `owner_guid` and `targets_rs` (replacing `ReferenceTypeRA`); text
  `media_uris` via concrete `MediaFilesOA` to `MediaURIsOC` (replacing
  `MediaFilesRC`); text `Name` in the sync payload; removal of
  `DoNotShowMainEntryInRC` from sense sync; moved-text marker create via
  `row.CellsOS` and `WordGroupRA` navigation; deprecated etymology
  `GetLanguage` / `SetLanguage` in favour of `GetLanguages` / `SetLanguages`.
  `TextOperations.ApplySyncableProperties` for `media_uris` uses
  `ICmMediaContainerFactory` + `ICmMediaURIFactory` and owns the URI in
  `MediaURIsOC` before `set_MediaURI` (the prior `ICmFolderFactory` /
  `ICmMediaFactory` path could not create a valid container or URI).
  Live T3 re-run covers LanguageRS Apply with seeded LanguagesOA,
  media_uris GSP/Apply LCM read-back in `target_sandbox`, and mutating
  `targets_rs` Clear+Add. Migration notes in
  `docs/MIGRATION_GUIDE.md` and Category 8 in
  `docs/API_ISSUES_CATEGORIZED.md`.

- **Four `System.Guid()` parses leaked a raw CLR exception for a
  malformed GUID** (#334). A malformed GUID string surfaced a bare
  `System.FormatException` out of a public method instead of an `FP_*`
  exception: `PhonFeatureOperations.__CreateValueWithGuid` (reached from
  the public `ApplySyncableProperties`), the two near-duplicate
  `_CreateValueFromEntry` catalog paths in `PhonFeatureOperations` and
  `InflectionFeatureOperations`, and `catalog_backed._create_from_entry`
  (reached from `ImportCatalog()` and `CreateFromCatalog()`).

  All four now raise `FP_ParameterError`, preserving the original CLR
  exception as `__cause__`. They catch `System.ArgumentNullException`
  as well as `System.FormatException`: a live probe confirmed that a
  malformed, empty, whitespace or truncated string raises
  `FormatException` but `None` raises `ArgumentNullException`, which
  would otherwise have leaked as the very bug being fixed.

  The messages deliberately differ in framing, because the provenance
  does. The props-dict site is caller error and says so. The three
  catalog sites parse a GUID out of the shipped MGA catalog XML, where a
  malformed value is a data or packaging defect rather than a bad
  argument, so those messages name it as malformed catalog data and
  identify the offending entry. All three keep their parse *before*
  `_TransactionCM` opens, per the convention in `BaseOperations`, so a
  bad catalog GUID still never marks the undo stack -- confirmed live.

  **Behaviour change.** Code catching `System.FormatException` around
  these four entry points will stop catching anything and must catch
  `FP_ParameterError`. This is the carve-out from #262, which fixed the
  same shape at the object-lookup boundary.

- **`FLExProject.Object()` leaked a raw CLR exception for a stale id**
  (#262). A well-formed but stale or deleted Hvo/Guid surfaced a bare
  `System.Collections.Generic.KeyNotFoundException` through the wrapper
  boundary, while a *malformed* guid string two lines above was already
  translated into `FP_ParameterError` -- an intent to wrap left half
  done. Callers who followed the "not found -> `None`" idiom got an
  unhandled CLR type instead.

  `Object()` now raises `FP_ParameterError`, preserving the original CLR
  exception as `__cause__`. The same wrap was applied to the six sites
  that bypass it: the `ReferenceAtom` and `ReferenceCollection` branches
  of `GetCustomFieldValue()`, and `pos`/`from_pos`/`to_pos` resolution in
  `LexSenseOperations.SetPartOfSpeech()` (the latter two inside an open
  transaction, where the leak also aborted a partially-opened undo task).
  Roughly 146 `self.project.Object()` call sites are covered transitively
  through the chokepoint.

  `Object()` deliberately does **not** return `None` for a stale id. It
  resolves an identity the caller already holds, not a search, and its
  result is routinely passed straight into a write -- returning `None`
  would convert a loud failure into a silent no-op.

  **Behaviour change, and a deliberate divergence from upstream
  `cdfarrow/flexlibs`**, whose `Object()` is byte-identical to the
  pre-fix version and still leaks the CLR type. Code doing
  `except KeyNotFoundException:` around `project.Object(...)` will stop
  catching anything and must catch `FP_ParameterError` instead;
  `docs/EXCEPTION_HANDLING.md`, which previously documented the raw CLR
  type as the contract, has been updated.

- **BREAKING (behavioural): `LexEntryOperations.MergeObject()` /
  `LexSenseOperations.MergeObject()` auto-deduplication never actually
  removed anything** (#318). The three private dedup helpers
  (`__DeduplicatePronunciationsInEntry`, `__DeduplicateAllomorphsInEntry`,
  `__DeduplicateExamplesInSense`) all called `dupe.OwningList.Remove(dupe)`
  to remove a detected duplicate. `OwningList` exists only on
  `ICmPossibility` in LCM 11 -- not on `ILexPronunciation`, `IMoForm`, or
  `ILexExampleSentence` -- so every removal attempt raised `AttributeError`,
  which a broad `except Exception: logger.warning(...)` swallowed. Dedup
  has never functioned; `removed_count` stayed 0 and the merge appeared to
  succeed. Fixed by removing via the correct owning sequence
  (`entry.PronunciationsOS`/`entry.AlternateFormsOS`/`sense.ExamplesOS`) --
  `.Remove()` on an LCM owning sequence *is* the deletion path (owned
  objects cannot be orphaned), so no separate `Delete()` call is made.

  **Behaviour change:** the inner per-item `except Exception` is narrowed
  so `AttributeError`/`TypeError` (and everything else -- no genuinely
  benign LCM-side removal failure was identifiable) now propagate instead
  of being logged and swallowed, and a new `FP_DeduplicationError` is
  raised whenever duplicates were detected but not all of them could be
  removed -- "0 removed because there were 0 duplicates" and "0 removed
  because every removal failed" must not collapse into the same silent
  return (the exact collapse issue #291 identified as a defect). Because
  `MergeObject(auto_deduplicate=True)` is the **default**, this new
  exception can now surface at call sites that never mentioned
  deduplication at all. Pass `auto_deduplicate=False` to opt out while
  migrating.

- **`OverlayOperations.GetElements()`/`AddElement()`/`RemoveElement()` were
  unconditional no-ops** (#320). All three branched on `overlay.InstancesOS`
  and `overlay.Elements`, neither of which exists anywhere on `ICmOverlay`
  in LCM 11 (`ICmOverlay`'s complete property surface is `Name`,
  `PossItemsRC`, `PossListRA`) -- both `hasattr` guards were always
  `False`, so `GetElements()` always returned `[]` and `AddElement()`/
  `RemoveElement()` silently did nothing, regardless of the overlay's
  actual contents. Fixed by rewriting all three against `PossItemsRC`
  (a reference collection: add/remove only link/unlink, never affecting
  the underlying `ICmPossibility`'s lifetime), mirroring the already-correct
  `GetPossItems()` in the same file. The dead `hasattr` branches are
  deleted, not kept as fallbacks. `AddElement()` now also raises
  `FP_ParameterError` if the element is not a member of the possibility
  list the overlay is bound to (`overlay.PossListRA`) -- a defensive
  guard added because whether FLEx's UI enforces this is not derivable
  from static reflection.

- **`FLExProject.pyi` declared the wrong `writeEnabled` casing** (#263).
  The stub said `WriteEnabled: bool`; runtime `FLExProject.writeEnabled`
  is lowercase (per this project's own convention). Type checkers and IDE
  autocomplete now match the real attribute; no runtime alias was added.

- **`DataNotebookOperations.GetResearchers` / `AddResearcher` /
  `RemoveResearcher` guarded a phantom `Researchers` name, and
  `GetParticipants` / `AddParticipant` read a phantom `Participants`
  collection** (#319). `IRnGenericRec` has `ResearchersRC` (not
  `Researchers`), so the `hasattr` guards were always false and every
  researcher read/write silently no-oped. Participants are not a direct
  collection on the record at all: they live on `ParticipantsOC`
  (`IRnRoledPartic` groups), each with its own `ParticipantsRC`;
  `GetParticipants` now flattens and de-dupes people across every role
  group, and `AddParticipant` targets the record's default
  (no-specific-role) group. Role information (`RoleRA`) is not yet
  surfaced by the flattened read.

- **`clone_properties()` cloned derived, rebuilt-per-access LCM
  properties as if they were real collections** (#321). The old predicate
  was pure duck-typing (`hasattr(value, "Count") and hasattr(value,
  "Add")`), which also matches computed views such as
  `ILexEntry.AllSenses`, `.MorphTypes`, `.PublishIn`,
  `.ShowMainEntryIn`, `.MinimalLexReferences`, and the universal
  `ICmObject.ReferringObjects` -- `Clear()` against any of these silently
  no-ops because they have no backing store to clear. The collection-clone
  branch now additionally requires an `OS` / `OC` / `OA` / `RS` / `RC` /
  `RA` name suffix (LCM's own naming convention for genuine owned/
  reference members), structurally excluding the derived properties
  instead of relying on duck-typing alone. This is the mechanism behind
  the 29 live `Duplicate()` failures across natural classes, phonological
  features/rules, and phonemes that the #318-#321 cycle 3 review flagged
  as needing a live re-run.

- **`WfiAnalysisOperations` / `PhonemeOperations` reorder helpers claimed
  an order that does not exist** (#301). `IWfiWordform.AnalysesOC` and
  `IPhPhonemeSet.PhonemesOC` are unordered `ILcmOwningCollection`s, not
  `...OS` sequences; `_GetSequence` now raises `NotImplementedError` for
  `Sort` / `MoveUp` / `MoveDown` / `MoveToIndex` on both instead of
  silently reading a nonexistent `AnalysesOS` / `PhonemesOS`.

- **`OverlayOperations.Create` always raised** (#309). It inherited
  `PossibilityItemOperations.Create`, whose `_get_list_object()` always
  returned `None` for project-scoped overlays. `Create`, `GetAll`,
  `Delete`, `Find`, and plain-string `GetName` / `SetName` are re-rooted
  on `ILangProject.OverlaysOC` / `ICmOverlayFactory`, and `Create` now
  takes an explicit `poss_list` (`PossListRA`).

- **`ConstChartClauseMarkerOperations.Create` / `Find` / `GetAll` used a
  nonexistent `IConstChartRow.ClauseMarkersOS`** (#324). Every `Create`
  call silently failed to attach the new marker, and `Find` / `GetAll`
  always returned empty. Markers are now added to `row.CellsOS`, the same
  cell-part model already used for word groups, tags, and moved-text
  markers, with `ColumnRA` copied from the associated word group.

- **`WfiMorphBundleOperations.GetMSA` / `GetInflectionClass` raised
  `AttributeError` when reached through an HVO** (#345). The bundle,
  analysis, sense, morph, and MSA resolvers now route their HVO path
  through `cast_to_concrete()` instead of returning the bare
  `project.Object()` view.

- **`DataNotebookOperations.GetParentRecord` / `Duplicate` sub-record
  detection never matched a real owner** (#347). Both did
  `isinstance(record.Owner, IRnGenericRec)` on the raw, uncast `.Owner`,
  which pythonnet always types as the base `ICmObject` -- the check was
  always false, so every `Duplicate()` (top-level or sub-record) inserted
  into `ResearchNotebookOA.RecordsOC` instead of the correct parent's
  `SubRecordsOS`. Both now resolve the owner through the same
  `_GetTypedOwner()` helper `Delete()` already used for the identical
  shape under issue #133.

- **`ParagraphOperations.GetSyncableProperties` raised `AttributeError`
  on every non-empty paragraph** (#351). It called
  `item.Contents.get_WritingSystemAt(0)`; `IStTxtPara.Contents` is a bare
  `ITsString` with no such accessor (measured live: 205 of 205 `StTxtPara`
  failed on a populated project). The writing system now comes from run
  0's text properties (`get_Properties(0).GetIntPropValues(1, 0)[0]`),
  the same idiom already used by `SegmentOperations.GetSyncableProperties`.

- **`TextOperations.GetMediaFiles` / `AddMediaFile` used a phantom
  `MediaFilesOC`** (#356). Realigned with the R4 sync path:
  `cast_to_concrete(text).MediaFilesOA.MediaURIsOC` /
  `ICmMediaContainerFactory` + `ICmMediaURIFactory`, replacing the
  nonexistent collection and the `ICmFolderFactory` / `ICmMediaFactory`
  construction path.

- **`ConstChartClauseMarkerOperations.GetWordGroup` read a nonexistent
  `WordGroupRA`** (#357). `IConstChartClauseMarker` has no `WordGroupRA`
  (that member belongs only to `IConstChartMovedTextMarker`); the method
  now navigates the marker's owning row `CellsOS` to find the word group
  whose `ColumnRA` matches the marker's, the same association `Create`
  already relies on (#324).

- **`OverlayOperations.GetVisible` / `SetVisible` / `GetChart` guarded
  phantom `IsVisibleRA` and `ChartRA` members** (#364). `ICmOverlay` has
  neither; the dead `hasattr` branches are removed, `SetVisible` no-ops
  (with a debug log) when the project's `ICmOverlay` has no `Hidden`
  member instead of silently succeeding, and `GetChart` walks the
  ownership chain via `OwnerOfClass` only.

- **New lexicon entries, senses, subsenses, and examples were publishable
  everywhere by default** (#338). FLEx models publication membership as
  an exclusion collection (`DoNotPublishInRC`); a freshly created item
  has an empty exclusion set and is therefore visible in every
  publication until a caller opts it out. A new
  `BaseOperations._DefaultExcludeFromAllPublications` helper seeds every
  new entry, blank sense, added sense, subsense, and example with every
  known publication excluded, so callers opt an item into the
  publication(s) they intend instead of having to remember to opt
  everything else out.

  **Behaviour change:** newly created lexicon items that are not
  explicitly added back to a publication no longer appear there, matching
  FLEx's own hidden-until-published default.

- **`AnthropologyOperations.GetSyncableProperties` raised `AttributeError`
  on every call** (#349). It called `self.__ResolveObject(item)`, a
  helper `AnthropologyOperations` never defines (name-mangled to a
  nonexistent `_AnthropologyOperations__ResolveObject`); switched to the
  class's existing `__GetItemObject` resolver.

- **`PossibilityListOperations.MoveItem`, `PublicationOperations.SetIsDefault`,
  notebook region assignment, section moves, and chart-row moves deleted
  the item they were meant to relocate** (#448, #471, #472, #473).
  Several move/re-parent paths did `old_owning_sequence.Remove(item)`
  followed by `new_owning_sequence.Add(item)`; on an LCM owning sequence,
  `Remove()` deletes the ownee rather than detaching it, so the "move"
  destroyed the object instead of relocating it. Affected:
  `PossibilityListOperations.MoveItem` (POS subclasses and other
  `CmPossibility` subitems, #448), `ExampleOperations.MoveMediaFile` /
  `LexSenseOperations.MovePicture` (#471), `PublicationOperations.SetIsDefault`
  and DataNotebook region assignment (#472), and cross-book
  `ScrSectionOperations` section moves plus cross-chart
  `ConstChartRowOperations` row moves (#473). All now re-parent with a
  single `Add` / `Insert` into the destination sequence (or `MoveTo`
  within the same sequence), never `Remove`-then-`Add`.

- **Five `Reorder()` methods used `Clear()` on an owning sequence, which
  deletes every child** (#470). `BaseOperations._ApplySequenceOrder` now
  reorders in place via `MoveTo` only, validating that `desired_order`
  contains exactly the sequence's current members. `LexSense`'s partial
  reorder keeps any unlisted senses at the end instead of dropping them.

- **Items returned by `GetAll()` on `AllomorphOperations`,
  `MSAOperations`, `MorphRuleOperations` (and its `GetAllCompoundRules` /
  `GetAllAffixTemplates` / `GetAllAffixTemplatesForPOS` siblings), and
  `PhonologicalRuleOperations` could not be passed back into another
  Operations method** (#449). Those `GetAll()` methods return
  `LCMObjectWrapper` / `PythonicWrapper` items; feeding one into a sibling
  resolver raised `TypeError: object does not implement I<Interface>`
  (pythonnet cannot cast a Python wrapper) or silently failed an
  equality-based lookup (`sequence[i] == item`, `IndexOf(item)`,
  `Remove(item)`). Shared `_UnwrapLcmObject` / `_UnwrapLcm` helpers now
  peel the wrapper back to the raw LCM object at every affected resolver,
  including `BaseOperations._GetObject` / `MoveUp` / `MoveDown` /
  `MoveToIndex` / `MoveBefore` / `MoveAfter` / `Swap` /
  `_FindCommonSequence` and `LexSenseOperations.SetGrammaticalInfo`.

- **`LCMObjectWrapper` / `PythonicWrapper` equality and hashing compared
  Python object identity, not the underlying LCM record** (#468). A
  wrapper returned from `GetAll()` never compared equal to the raw LCM
  object it wrapped, so `wrapper in sequence` / index-based lookups
  failed even when the wrapper and the raw object were the same
  repository entry. Both wrapper classes now implement `__eq__` /
  `__hash__` on the object's `Hvo` (via a shared `lcm_identity_hvo()` helper).

- **HVO resolvers across eleven more `Operations` classes route through
  `cast_to_concrete`** (#465, #467, #481, #483, #492, #493, #500, #502,
  #504, #506, #508), continuing the #284 promotion sweep already covered
  above (#455-#490): `SegmentOperations` (#465), the affix-template owner
  resolution in `MorphRuleOperations.Delete` / duplicate (#467),
  `LexReferenceOperations` (#481), the phoneme resolver in
  `NaturalClassOperations.AddPhoneme` (#483), `PossibilityListOperations`
  (#492), four Scripture resolvers across `ScrAnnotationsOperations`,
  `ScrNoteOperations`, `ScrSectionOperations`, and `ScrTxtParaOperations`
  (#493), `WordformOperations` (#500), `WfiGlossOperations` (#502),
  `ScrNoteOperations.__ResolveParagraph` (#504), `FindByHvo` on
  `ConstChartOperations` / `ReversalIndexEntryOperations` (#506), and the
  Paragraph / Discourse text resolver aligned with `TextOperations`
  (#508). As with the earlier entries in this series, HVO int callers no
  longer receive a bare `ICmObject` view from `project.Object(hvo)`.

- **`NaturalClassOperations.AddPhoneme` / `RemovePhoneme` guarded a
  feature-based class with a bare `hasattr(nc, "SegmentsRC")` check and no
  way for a caller to branch first** (#340). Added
  `IsFeatureBased(nc_or_hvo)` / `IsSegmentBased(nc_or_hvo)` capability
  checks; `AddPhoneme` / `RemovePhoneme` now route their guard through
  `IsSegmentBased` and name the alternative (`SetFeatures` /
  `CreateFeatureBased`) in the error message instead of just rejecting.

### Deprecated

- **`ScrDrafts.Create` type labels `"consultant_check"` and
  `"back_translation"` are deprecated and will be removed in v5.0.0.**
  The LCM `ScrDraftType` enum has no such members. Before 4.10.0 the
  labels were a silent no-op that created a saved version; they still do,
  now with a `DeprecationWarning`. Pass `"saved_version"` instead.

- **Four phonological rule symbols are deprecated and will be removed in
  v5.0.0** (#326): `PhonologicalRule.has_redup_parts`, `.redup_parts`,
  `.as_reduplication_rule()`, and `RuleCollection.redup_rules()`. Live
  reflection across 89 FLEx projects found **zero** instances of
  `PhReduplicationRule` -- the type does not exist in the supported LCM.
  All four symbols return empty/`None` values unconditionally on live data.
  
  Using any of these four now raises a `DeprecationWarning` naming v5.0.0
  removal. Code relying on them should be rewritten to check
  `PhonologicalRule.has_output_specs` (for regular rules) or
  `has_metathesis_parts` (for metathesis rules) instead.

  The internal `IPhReduplicationRule` slot was removed from the LCM
  interface cache in `lcm_casting`; it never resolved on this LCM.

  Aliases and `cast_to_concrete()` exceptions referencing the nonexistent
  type are similarly scheduled for removal at v5.0.0 but are tracked
  separately in the main flexlibs2 alias removal.

### Known issues

Pre-existing (present in 4.9.0 and earlier), not regressions:

- `InflectionFeatures.InflectionClassCreate` adds the class to the
  production-restrictions list instead of a part of speech's
  `InflectionClassesOC`, and fails on every call.

---

## [4.9.0] - 2026-09-19

> **Adds `project.Parser` -- a read-only view of the FieldWorks parser --
> plus three read accessors and a new `"parser"` capability token.**
> Everything here is additive: nothing is removed, no signature changes,
> and no default changes meaning.
>
> Two things to know before you call the parser surface:
>
> 1. **`"parser" in flexicon.CAPABILITIES` does not mean a parser is
>    reachable.** The token means *this build ships the surface*. Whether
>    the machine running your code can actually reach a parser is a
>    separate question, answered only by
>    `project.Parser.GetAvailability()`. Inferring availability from the
>    token is the one misreading that turns a graceful degrade into a
>    crash.
> 2. **Asking never raises; calling does.** On a machine with no parser
>    component -- or a relocated or foreign one -- `GetAvailability()`
>    returns `available=False` with a reason, and `import flexicon` still
>    succeeds. Only calling an operation raises, and it carries that same
>    reason.
>
> Also in this cut, and worth reading even if you never touch the parser
> API directly: an unrestricted trace passed an *empty* restriction to the
> parser component instead of a null, silently zeroing every later parse
> of the same word. See **Fixed**.

### Added

- **`project.Parser` -- a read-only parser surface** (new package
  `flexicon/code/Parser/`). `ParserOperations` exposes exactly six public
  methods: `GetAvailability`, `ParseWord`, `ParseWordXml`, `TraceWordXml`,
  `Reload` and `IsUpToDate`. The class is exported top-level as
  `flexicon.ParserOperations`.

  **No operation records, files or writes a parse result.** Parsing in
  FLEx normally deposits analyses in the database; nothing here does. That
  is enforced by a test asserting the public surface by *set equality*,
  so a future write method cannot be added without the test failing --
  a reviewer reading method names is not the guarantee.

- **`ParserAvailability`** -- a value object with `available`, `reason`
  and `version`, returned by `project.Parser.GetAvailability()`. This is
  the package's first degrade-with-a-reason return: where the rest of
  flexicon raises on a missing prerequisite, asking about the parser is
  always safe and the reason travels with the negative answer.

  The parser component is loaded **by use, never by import**, so
  `import flexicon` works unchanged on a machine with no parser
  component at all.

  Availability is two checks, and **neither reads a version number**: the
  component must resolve from the same directory the loaded data model
  came from, and every member this class calls must be present on it. The
  detected version is reported in `ParserAvailability.version` and never
  compared against anything. Note the honest limit of the first check --
  it is **directory equality only**. It catches two FieldWorks
  installations accidentally mixed in one process; it does not detect a
  substituted file in the right directory.

- **`Reload()` is reset-then-update, in two steps.** The component's bare
  update short-circuits when it believes nothing has changed, so a
  one-step reload would have silently served the next parse from the very
  grammar the caller asked to discard. Verified live: the bare update does
  not replace the internal morpher; the two-step reload does.

  At most one grammar is held at a time, for the project in use, and its
  currency is asked of the parser before every reuse -- never cached in a
  local flag that can drift from the component's own answer.

- **`project.Texts.GetGenres(text)`** -- every genre assigned to a text,
  as a list, empty when the text has none. The existing singular
  `GetGenre` is unchanged.

- **`project.Allomorphs.GetOwningEntry(allomorph_or_hvo)`** -- the owning
  `ILexEntry`, or `None`. It resolves through the ownership chain with a
  null guard rather than taking a single `.Owner` hop, which is what a
  caller writing the hop by hand usually gets wrong.

- **`project.MSA.GetAll(entry_or_hvo=None)`** -- reads
  `MorphoSyntaxAnalyses` and returns the existing `MSACollection` of
  `MorphosyntaxAnalysis` wrappers. Callers never see a `ClassName` or
  write a cast.

  These three accessors are plain LCM reads and work on any machine,
  including one with no parser component.

- **`flexicon.CAPABILITIES` gains `"parser"`.** The token is
  **build-dependent, not machine-dependent**: it says this build ships
  the parser surface, *not* that the process reading it can reach a
  parser. Probe `project.Parser.GetAvailability()` for that; see the
  release preamble above.

### Deprecated

- **`project.Parsers`** is a deprecated alias for **`project.Parser`**.
  It still works; prefer the singular.

### Fixed

- **An unrestricted trace poisoned every later parse of the same word**
  -- found by live verification. `TraceWordXml` passed an *empty*
  restriction to the parser component where it should have passed a null.
  The component reads those as near-opposites: null means "no
  restriction", empty means "admit nothing". Worse, the setting outlives
  the call and a plain parse never resets it, so the failure was silent
  and sticky -- a word that parsed with one analysis returned **zero**
  analyses from then on, indefinitely, with no error anywhere.

  Now: `None` passes a null; an empty sequence is **refused** with
  `FP_ParameterError` rather than quietly widened into "no restriction",
  because the two intents are not interchangeable and guessing is how
  this bug happened; and a real restriction is cleared before the next
  plain parse.

- **`TextOperations.Delete()` never deleted anything** (#317). It called
  `lp.Texts.Remove(text_obj)`, but `ILangProject.Texts` is a derived
  read-only `IList<IText>` rebuilt on each access -- texts are *unowned*
  in LCM 11 -- so the removal mutated a throwaway list. No LCM change, no
  exception, and the caller's own loop counter happily reported N
  deletions. Now calls `text_obj.Delete()`, matching the idiom
  `WordformOperations.Delete()` already used for unowned objects.

  Reported from the field: a delete-all-texts run reported "Deleted 152
  of 152" three times, under both the MCP runner and the FlexTools GUI,
  leaving all 152 texts in place.

  The `lp.Texts.Add(new_text)` in `Create()` was the same no-op, but
  harmless -- `ITextFactory.Create()` already registers the unowned
  object -- and has been removed so it stops implying `lp.Texts` is
  writable. Issue #22 read the disappearance of `TextsOC` as a rename; it
  was an ownership-model change.

- **`EnvironmentOperations` context accessors read a property name that
  does not exist on `IPhEnvironment`** (#283). `GetLeftContextPattern()` /
  `GetRightContextPattern()` read `LeftContextOA`/`RightContextOA`, and
  `Duplicate()`'s deep-copy block wrote the same names -- but
  `IPhEnvironment` has no Owning Atomic context member under either name;
  the real properties are `LeftContextRA`/`RightContextRA` (Reference
  Atomic). Every `hasattr()` guard against the old names was silently
  `False`, so the getters always returned `None` and `Duplicate` silently
  dropped both contexts on every call, for every environment, regardless
  of the `deep` argument.

  Now fixed to read/write the real names. `Duplicate()` copies
  `LeftContextRA`/`RightContextRA` by **reference, unconditionally** --
  under Reference Atomic there is nothing to clone, so the duplicate
  environment points at the same `IPhPhonContext` objects as the source.
  The `deep` parameter stays in the signature (it is pinned surface,
  `EnvironmentOperations.pyi:18`) but is now **inert** for context
  copying; no caller in this codebase ever passed `deep=False` to this
  method (the only prior `deep=False` reference was a docstring example).
  The `clone_properties`/`ObjectRepository.NewObject(ClassID)` machinery
  and its two bare `except Exception: pass` swallows have been removed.

---

## [4.8.0] - 2026-09-10

> **Contains two behavioural breaking changes -- read the two
> `BREAKING (behavioural)` entries under Fixed before upgrading.**
> Neither removes a signature or changes the meaning of a default a
> caller passes explicitly, so this ships as a minor bump per the
> precedent set by 4.4.0, 4.6.0 and 4.7.0; `v5.0.0` stays reserved for
> the `flexlibs2` alias removal.
>
> 1. **`WritingSystemOperations.Exists()` is now active-only**, matching
>    the contract its docstring already stated three times. A caller
>    relying on the old whole-store answer wants the new
>    `ExistsInStore()`.
> 2. **`LexiconSetComplexFormType()` / `LexiconGetComplexFormType()` now
>    raise instead of failing silently** on an object that is not a
>    `LexEntryRef`. The setter previously did nothing and reported
>    success; the getter previously returned `None`.
>
> The theme is **silent failure**. The largest single change is #275: ~44
> `__ResolveObject`-family resolvers across 24 Operations classes never
> cast, so any object arriving as a bare `ICmObject` from a polymorphic
> LCM collection raised `AttributeError` on the next attribute access,
> while the HVO branch's `isinstance` guard rejected genuine objects. Two
> writing-system-alt drops (#266, #267) that discarded user data without a
> word are closed, and every remaining legitimate drop is now
> unconditionally logged rather than silent.
>
> Separately, the **importable surface is now honest**: 13 fully-wired
> Operations classes that the API index advertised but that
> `from flexicon import ...` could not actually import are exported
> (#311, #257), and `__init__.pyi` declares the full public surface, so a
> correctly-typed downstream project no longer sees a Pyright error on
> every one of those imports (#297).
>
> Also of note for anyone comparing suite numbers across cuts: #264 fixed
> a duplicated `Sldr.Initialize()` that made the offline suite's pass/fail
> count **order-dependent** -- an ~1270-result discrepancy was observed
> between two runs of the identical command on the identical commit. Counts
> recorded before this cut are not reliable baselines.
>
> Offline suite at this cut: **1883 passed / 777 deselected**, superseding the
> 1795/716 recorded for 4.7.0.

### Fixed
- **BREAKING (behavioural): `LexiconSetComplexFormType()` and `LexiconGetComplexFormType()` no
  longer no-op silently on a base-typed `entry_ref`** (issue #280). Both
  methods gated their entire body on `hasattr(entry_ref,
  "ComplexEntryTypesRS")` with no `else`. pythonnet surfaces only the
  static type's attributes, so that check is `False` for any `entry_ref`
  that arrived as a bare `ICmObject` -- from an HVO, or any other
  round-tripped path -- regardless of the concrete object. The setter
  therefore did nothing at all and reported success, and the getter
  returned `None` as though no complex form type were set. The common
  path happened to work only because `entry.EntryRefsOS` is a typed
  owning sequence whose elements come back concrete. Both methods now
  cast via `cast_to_concrete()` first and raise
  `FP_ParameterError("Object is not a LexEntryRef")` when the object
  genuinely is not a `LexEntryRef`. **Behaviour change:** a call that
  previously failed silently now either succeeds or raises; a getter that
  previously returned `None` for a wrong object type now raises.
- **`cast_to_concrete()` now recognises `LexEntryRef`** (issue #280).
  `"LexEntryRef"` was never registered in `lcm_casting.py`'s interface
  cache, so `cast_to_concrete()` returned such objects unchanged and the
  `ComplexEntryTypesRS` / `ComponentLexemesRS` / `PrimaryLexemesRS` /
  `VariantEntryTypesRS` members stayed unreachable on a base-typed or
  HVO-resolved entry ref.
- **~44 `__ResolveObject`-family resolvers across 24 Operations classes
  now cast before returning** (issue #275, generalising the
  `LexEntryOperations` fix in #269). Each carried the same two defects:
  the non-int branch returned the object uncast, so an object arriving as
  `ICmObject` from a polymorphic LCM collection raised `AttributeError`
  on the very next attribute access; and the HVO branch guarded with
  `isinstance(obj, ISomething)` against `FLExProject.Object()`, which is
  declared to return `ICmObject` and so failed even for genuine
  instances, raising a spurious `FP_ParameterError`. Both branches now
  dispatch on `ClassName` and cast, keeping the original `isinstance`
  leg as a fallback. This is a **strict widening** -- it accepts
  everything the previous guards accepted, plus the genuine objects they
  falsely rejected -- and legitimate rejections (e.g. an `ILexSense` HVO
  passed where an `ILexEntry` is required) are preserved. Affected:
  `EtymologyOperations`, `VariantOperations`, `SemanticDomainOperations`,
  `MediaOperations`, the seven `Discourse/ConstChart*` classes,
  `LocationOperations`, `PersonOperations`, the two `Reversal/*` classes,
  the six `Scripture/*` classes, `StratumOperations`, `TextOperations`,
  and `WfiAnalysisOperations`.
- **`PhonemeOperations.__ApplyBasicIPASymbol`'s miss-case drop is now
  logged** (issue #250 Defect 3, applied to the #266 site). Kept in step
  with `_apply_props_loop`'s warning so a single sync of a single phoneme
  cannot report two different outcomes for `BasicIPASymbol` versus
  `Name`/`Description`.
- **BREAKING (behavioural): `WritingSystemOperations.Exists()` now honours its own documented
  "active only" contract instead of scanning the whole LDML store**
  (issue #250 Defect 1). The docstring said "active only" three times, but
  the body delegated to `_GetWSByTag()`, which walks the unfiltered
  `ServiceLocator.WritingSystems.AllWritingSystems` -- so `Exists()`
  returned `True` for a writing system that was present in the project's
  LDML store (e.g. deactivated via the FLEx UI, or inherited from a
  template) but absent from `CurVernWss`/`CurAnalysisWss`, in direct
  contradiction of `GetAll()`, which every other consumer of "does this
  writing system exist" implicitly treats as the ground truth. This is a
  **behaviour change to a public predicate**: any internal or external
  caller that was (perhaps unknowingly) relying on the old whole-store
  answer will now see `False` for a store-present-but-inactive tag. The
  one internal caller that did -- `Create()`'s own "already exists" guard
  -- is addressed by the Defect 2 fix below; no other internal caller was
  found (swept via `git grep` for `WritingSystems.Exists` and
  `self.Exists` inside `WritingSystemOperations.py`). The whole-store
  question this replaces is still answerable, under its own name:
  **`WritingSystemOperations.ExistsInStore(language_tag)`** (new method).
- **`WritingSystemOperations.Create()` no longer refuses to activate a
  writing system that is present in the store but not currently active**
  (issue #250 Defect 2). Previously, `Create()` was the *only* route to
  `AddToCurrentVernacularWritingSystems`/`AddToCurrentAnalysisWritingSystems`,
  and it raised `FP_ParameterError("... already exists")` for ANY tag
  `Exists()` reported as present -- which, per Defect 1, included inactive
  store entries. That made a store-present-but-inactive writing system
  permanently unreachable through the public API: `Exists()` said "yes"
  (so callers could not safely `Create()` it) and `Create()` refused to
  activate it (so there was no other way to make it usable). `Create()`
  now checks store-presence directly: if the tag already has an LDML, it
  reuses that definition and only activates it (`name` is ignored in that
  path, since the writing system's `DisplayLabel` already exists); a
  genuinely new tag is created exactly as before. The "already active"
  guard is unchanged in effect (now correctly scoped to *active* tags only,
  per the Defect 1 fix), so no currently-succeeding call to `Create()`
  changes behaviour.
- **`BaseOperations._apply_props_loop`'s silent writing-system drop is now
  logged** (issue #250 Defect 3). When a multistring alt's target writing
  system is genuinely absent from the target project (absent under both
  exact and normalized matching -- the ambiguous case already raises, per
  Defect 4/#250), the alt is still dropped -- this is ordinary,
  correct behaviour for a cross-project sync between projects with
  different writing-system coverage, and turning it into a raise would
  fail every such sync outright, a worse regression than the silent drop
  it replaces. What changes is observability: the drop now always emits a
  `logging.getLogger("flexicon").warning(...)` naming the property, the
  source and resolved writing-system ids, and the target object's type and
  Hvo. This is **unconditional**, not gated behind a `strict=` kwarg whose
  `False` default would have preserved the silent behaviour (see
  `CLAUDE.md`, "Don't Add a Flag for Behaviour That Should Be
  Unconditional") -- every caller gets the diagnostic, all the time. The
  previous docstring advice ("callers wanting strict mapping should
  pre-validate ws_map") is superseded: pre-validation is now possible via
  `WritingSystemOperations.Ensure()` (see Added below), not `Exists()`
  alone, since `Exists()` cannot distinguish "will resolve" from "will
  drop".
- **`PhonemeOperations.__ApplyBasicIPASymbol` now resolves a case- or
  separator-divergent writing-system tag instead of silently dropping the
  `BasicIPASymbol` alt** (issue #266, closing one of the two sites #250
  Defect 4 deliberately left open). This site ran its own exact-case
  `{ws.Id: ws.Handle}` lookup in parallel with `BaseOperations
  ._apply_props_loop`'s already-fixed one, so syncing a phoneme whose
  writing-system ids differed only by case or separator saved its
  `Name`/`Description` (which delegate to `_apply_props_loop`) while
  silently discarding its `BasicIPASymbol` alt under the identical
  divergent spelling. The lookup now routes through the same
  `BaseOperations._resolve_ws_handle` helper Defect 4 introduced
  specifically for this one-line substitution (spec 250 C-D4-7), reusing
  one normalized side-index per `ApplySyncableProperties` call
  (C-D4-4). This is a **bug fix, not a breaking change**: no
  currently-succeeding write changes behaviour. **New failure mode:** if
  two or more distinctly cased/separated writing-system spellings in the
  target project normalize to the same form but resolve to *different*
  handles, `SetBasicIPASymbol` (via `ApplySyncableProperties`) now raises
  `FP_ParameterError` naming both ambiguous spellings, rather than
  guessing which one the caller meant -- where it previously always
  degraded silently. `Lexicon/ExampleOperations.ApplySyncableProperties`'s
  `TranslationsOC` loop remains the one still-open sibling site, tracked
  separately as issue #267 because its loop creates and attaches the
  `ICmTranslation` before resolving any writing system, so introducing a
  resolver that can raise needs the loop reordered or a proven rollback
  first.
- **`ExampleOperations.ApplySyncableProperties`'s `TranslationsOC` loop now
  resolves a case- or separator-divergent writing-system tag instead of
  silently dropping the `ICmTranslation.Translation` alt** (issue #267,
  closing the last of the three sibling sites #250 Defect 4 deliberately
  left open). Unlike #266's one-line substitution, this site could not be
  fixed by swapping in `BaseOperations._resolve_ws_handle` alone: the loop
  created and attached the `ICmTranslation` to `TranslationsOC` *before*
  resolving any of its alts' target writing systems, so a resolver that
  can raise `FP_ParameterError` on an ambiguous normalized spelling
  (C-D4-3 step 2b) would have left a zero-alt `ICmTranslation` orphaned on
  the example -- a malformed object, arguably worse than the drop being
  fixed. The loop is now restructured to resolve every alt's target
  writing-system handle *before* `ICmTranslationFactory.Create` /
  `TranslationsOC.Add` run, so an ambiguous spelling raises before
  anything is attached and the operation stays total by construction
  (verified: `BaseOperations._TransactionCM`'s own docstring states
  neither of its two phases auto-rolls-back a partial write in the
  current build, so this could not have been left to the enclosing
  transaction). One normalized side-index (`_ws_resolve_cache`) is built
  at most once per `ApplySyncableProperties` call and shared across every
  translation and every alt within it (C-D4-4), mirroring #266's cache
  discipline. This is a **bug fix, not a breaking change**: no
  currently-succeeding write changes behaviour. **New failure mode:**
  syncing an example's translations can now raise `FP_ParameterError`
  naming both ambiguous spellings when the target project has two or more
  distinctly cased/separated writing systems that normalize to the same
  form, where it previously always degraded silently. A target writing
  system genuinely absent under both exact and normalized matching still
  falls through to a skip -- but, mirroring `BaseOperations
  ._apply_props_loop`'s own Defect 3 fix above, that skip is now
  unconditionally logged too (`logging.getLogger("flexicon.code.Lexicon
  .ExampleOperations").warning(...)`, naming the source and resolved
  writing-system ids and the owning example's type/Hvo -- the
  `ICmTranslation` itself does not exist yet at the point the miss is
  detected, since resolution now happens before creation), not gated
  behind a `strict=` kwarg (CLAUDE.md "Don't Add a Flag for Behaviour
  That Should Be Unconditional"). Without this, the site would have
  reintroduced the exact "one sync operation, two different outcomes"
  asymmetry #250's own coverage-boundary note called out: the shared
  multistring path warns on a miss, this site silently would not have.
- **`tests/conftest.py` no longer makes a second, unguarded `Sldr.Initialize()`
  call, which made the offline suite's pass/fail count order-dependent**
  (#264). The session-scoped `initialize_flex_for_tests` fixture called
  `Sldr.Initialize(True)` directly, ten lines before calling
  `FLExInitialize()` -- which already performs the identical call behind
  the `IsInitialized` guard added for #249. Whichever module initialized
  SLDR first (conftest, or a `setUpModule()` elsewhere in the tree) decided
  pass/fail for hundreds of tests: the loser's raw call threw
  `System.InvalidOperationException: The SLDR has already been
  initialized`, uncaught, failing the fixture and cascading an ERROR into
  every dependent test. This was concretely observed as an ~1270-result
  discrepancy between two runs of the identical offline command on the
  identical commit. `tests/conftest.py` now leaves SLDR initialization
  entirely to `FLExInitialize()`'s guarded path; nothing else in the test
  tree may call `Sldr.Initialize` directly, and
  `tests/test_264_sldr_single_init_path.py` ratchets that statically.

  **Second, independent fix in the same issue:**
  `flexicon/sync/tests/test_base_operations.py` opened a real,
  write-enabled "Sena 3" project in `setUpModule()` without a
  `requires_live_project` marker, so it ran unguarded during the offline
  `-m "not requires_live_project"` selector -- the same asymmetry its
  sibling `test_duplicate_operations.py` was already marked against. It
  now carries `pytestmark = pytest.mark.requires_live_project`.

  No new SLDR-init helper was added. `FLExInitialize()` is already the
  single guarded init path; a second helper would only be one more seam to
  keep in sync with it.

- **`_GetSequence` now names the collection that actually exists in
  `TextOperations`, `ParagraphOperations`, `SegmentOperations`,
  `WfiMorphBundleOperations` and `DataNotebookOperations`** (issues #299,
  #300). Every reorder entry point on these classes -- `Reorder`,
  `MoveUp`, `MoveDown`, `MoveToIndex`, all of which route through
  `BaseOperations._GetSequence(parent)` -- raised `AttributeError` or
  `ValueError` on first use. Three classes reached one level too deep into
  the owning object, and two named a sequence that does not exist
  (`MorphsOS` for the morph bundle, `RecordsOS` for the notebook). A
  redundant `TextOperations` override was deleted rather than repaired, so
  the class now inherits the corrected base behaviour.
- **`ConstChartRowOperations.Create()` and `SetLabel()` no longer call
  `set_String` on a bare `ITsString`** (issue #290). `IConstChartRow.Label`
  is an `ITsString`, not an `IMultiString`, so both methods raised
  `AttributeError` on first use. Both now route through the project's
  `ITsString` helpers. This is the `Source`-shaped defect class described
  in `CLAUDE.md`: a working multilingual-write pattern was copied to a
  target interface whose same-named field has a different LCM type.
- **`flexicon/__init__.pyi` now declares the full public surface**
  (issue #297). The stub omitted every exported Operations class, so
  Pyright flagged `from flexicon import XOperations` as an error for every
  one of them in a correctly-typed downstream project. Parity between
  `__init__.py` and the stub is now pinned by
  `tests/test_297_init_stub_parity.py`.

### Added
- **13 wired Operations classes are now importable from the package top
  level** (issue #311, and issue #257 with it):
  `ConstChartCellTagOperations`, `ConstChartClauseMarkerOperations`,
  `ConstChartMarkerOperations`, `ConstChartMovedTextOperations`,
  `ConstChartOperations`, `ConstChartRowOperations`,
  `ConstChartWordGroupOperations`, `LocalizedListsOperations`,
  `MSAOperations`, `PhonFeatureOperations`,
  `ReversalIndexEntryOperations`, `ReversalIndexOperations` and
  `StratumOperations`. Each was fully implemented and reachable through
  its `FLExProject` property, but `from flexicon import MSAOperations`
  raised `ImportError` even though the API index advertised it.
- **`WritingSystemOperations.ExistsInStore(language_tag)`** -- the
  whole-store writing-system predicate that `Exists()` used to answer by
  accident (issue #250 Defect 1). Returns `True` for a tag present
  anywhere in the project's LDML store, active or not.
- **`WritingSystemOperations.Ensure(language_tag, name, is_vernacular=True)
  -> (ws, created: bool)`** -- an idempotent activate-or-create call
  (issue #250 Defects 1-3). Collapses the previous two-call,
  two-collection `Exists()`-then-`Create()` dance -- which could not be
  written correctly, since the two methods disagreed on what "exists"
  meant -- into one call that: no-ops if the tag is already active;
  activates (without creating a duplicate LDML) if the tag is present in
  the store but inactive; creates a genuinely new writing system
  otherwise. `created` is `True` only in the last case. See the method's
  docstring for the documented divergence between the issue's suggested
  2-tuple return shape and the finer 3-way state (already-active /
  activated-from-store / genuinely-new), which is additionally observable
  via `logging.getLogger("flexicon.code.System.WritingSystemOperations")`
  at INFO level.

---

## [4.7.0] - 2026-09-09

> **Contains two behavioural breaking changes, both in `GramCat` (#276) --
> read the **Changed (Breaking)** section before upgrading.** Neither is
> an API-signature break: `project.GramCat` now addresses the Part of
> Speech list it always claimed to address, instead of the
> feature-structure type list it actually walked, and
> `GramCatOperations.Create()` refuses rather than writing a stray
> `IFsFeatStrucType` into the feature system. Versioned as a minor bump
> per the precedent set by 4.4.0 and 4.6.0; `v5.0.0` stays reserved for
> the `flexlibs2` alias removal.
>
> The headline addition is **`FLExProject.FromOpenProject(donor)`**, which
> makes one module source work unchanged under both FlexTools and the
> FlexToolsMCP runner by attaching the full flexicon facade to a cache the
> host already opened. It is the first time
> `from flexicon import FLExProject` is load-bearing: the template's
> long-standing advice to import from flexicon could not previously do
> what it claimed, because importing a *class* has no effect on the
> *instance* FlexTools constructs and passes in.
>
> Offline suite at this cut: **1795 passed / 716 deselected**,
> superseding the 1732/695 recorded for 4.6.0.

### Changed (Breaking)

- **`project.GramCat` now addresses the Part of Speech list, not the
  feature-structure type list** (#276). `GramCatOperations` walked
  `LangProject.MsFeatureSystemOA.TypesOC`, whose elements are
  `IFsFeatStrucType` -- a structural template for feature structures, never a
  grammatical category. At list level a grammatical category *is* a Part of
  Speech (`IPartOfSpeech` in `PartsOfSpeechOA`), a list `POSOperations` already
  owns completely, so `GramCatOperations` is now a deprecated subclass of
  `POSOperations` and `project.GramCat` returns a lazily-created, cached
  instance of it. That instance is **not** `project.POS`
  (`project.GramCat is project.POS` is `False`); it addresses the same list and
  inherits the same behaviour, but stays distinct so that its raising `Create`
  override is reachable on the path real callers take. `GetAll` / `Find` /
  `GetName` / `SetName` / `GetSubcategories` / `Delete` / `Duplicate` therefore
  return and address POS data instead of feature types, and
  `GetAll(recursive=True)` descends the category hierarchy instead of silently
  truncating (the old elements were not possibilities and had no
  `SubPossibilitiesOS`). Callers who wanted the feature-structure types want
  `project.InflectionFeatures.TypeFind` / `TypeCreate`; callers who wanted a
  sense's "Grammatical Info." want `project.Senses.GetGrammaticalInfo`. See
  `docs/MIGRATION_GUIDE.md` for migration steps.
- **`GramCatOperations.Create()` now raises `FP_ParameterError` and writes
  nothing** (#276). The old signature `Create(name, parent=None)` is retained
  only so an existing caller gets an explanatory error rather than a bare
  `TypeError` about a missing `abbreviation`. `project.GramCat.Create("x")`
  raises it directly -- verified live -- which is precisely why the property
  returns a distinct `GramCatOperations` rather than `project.POS`: had it
  returned `project.POS`, the same call would have reached
  `POSOperations.Create(name, abbreviation)` and produced the bare `TypeError`
  the override exists to prevent. There was no correct behaviour to preserve:
  every call added a stray `IFsFeatStrucType` to the feature system, which
  surfaces in FLEx under Grammar > Features. The message names
  `project.POS.Create(name, abbreviation)`,
  `project.POS.AddSubcategory(parent, name, abbreviation)` and
  `project.InflectionFeatures.TypeCreate(name, abbreviation)`. Projects written
  to by the old `Create` have strays to hand-clean; no automatic cleanup is
  offered, because a stray is indistinguishable from legitimate `TypeCreate`
  output and may since have been referenced via `TypeRA`.

### Added

- **`FLExProject.FromOpenProject(donor)`** -- a classmethod returning the full
  flexicon facade over a cache the host **already opened**, so one module source
  works unchanged under both FlexTools and the FlexToolsMCP runner:

  ```python
  from flexicon import FLExProject

  def Main(project, report, modifyAllowed):
      fx = FLExProject.FromOpenProject(project)
      lex, variants = fx.LexEntry, fx.Variants
  ```

  Under FlexTools the donor is a *flexlibs* `FLExProject` (the shallow stable
  wrapper), and the call attaches a flexicon view to its live cache. Under the
  MCP the donor is already a flexicon `FLExProject`, so the call returns it
  unchanged -- `FromOpenProject(x) is x`, with the donor's `_undoable` mode and
  cached operations left untouched and `_attached_donor` **not** set on it.
  Opens nothing, closes nothing, and never mutates the donor.

  This makes `from flexicon import FLExProject` load-bearing for the first
  time. The template's long-standing advice to import from flexicon explicitly
  could not do what it claimed: importing a *class* has no effect on the
  *instance* FlexTools constructed and passed in, so the import bound a name
  nothing used, and `project.LexEntry` still resolved against flexlibs. Scripts
  touching only the ~40 functions the wrappers share appeared to work; the rest
  failed in ways that looked like missing APIs rather than a wrong object. See
  `docs/MIGRATION_GUIDE.md`, "the portable module shape".

  Attaching borrows `project`, `lp`, `lexDB` and `writeEnabled` (verbatim,
  including `False`), sets `_undoable = False` unconditionally, and records
  `_attached_donor`. A donor lacking `project` or `writeEnabled` raises
  `FP_ParameterError` naming **every** absent attribute plus the donor's
  module -- the module being the discriminator, since both candidate classes are
  named `FLExProject` -- instead of an `AttributeError` deep inside an
  operation. No new export: `FLExProject` was already exported and the
  classmethod rides along.

- **Lifecycle refusals on an attached view** -- a view cannot destroy the host's
  project, nor report a save it did not make:

  | Call | On an attached view |
  |---|---|
  | `Transaction()` | Supported |
  | `UndoableOperation()` | `FP_TransactionError` -- the host holds a session-long non-undoable envelope; use `Transaction()` |
  | `SaveChanges()` | `FP_RuntimeError` -- the host owns the save; just return |
  | `AbortSession()` | `FP_RuntimeError` -- the host owns the unit of work; let the error propagate |
  | `CloseProject()` | Silent no-op: returns `None`, never raises |

  `CloseProject()` returns before reaching `EndNonUndoableTask`, `usm.Save()` or
  `self.project.Dispose()`, and does not raise, because a defensive close in an
  otherwise-correct module is not an error. `SaveChanges()` is guarded **before**
  the write-enabled check and before the issue-#243 transaction-depth guard, so a
  write-enabled donor hears "the host owns the save" rather than a depth message,
  and a read-only donor does not slip into `FP_ReadOnlyError`; its message also
  deliberately omits the usual "use `CloseProject()` instead" advice, which on a
  view is a silent no-op and would yield a green run that wrote nothing.

  `UndoableOperation()` is the deliberate exception to that ordering: it checks
  write-enabledness first, so a *read-only* view correctly reports
  `FP_ReadOnlyError` rather than being pointed at `Transaction()`, which would
  fail too. Pinned by
  `test_read_only_attached_view_reports_read_only_not_attached_view`.

  `AbortSession()` is refused for the same ownership reason, and like
  `SaveChanges()` the guard sits **before** the write-enabled check: a view is
  unconditionally `_undoable = False`, so without it the call would take the
  `undoable=False` branch and `Rollback(0)` the host's session-long envelope --
  discarding unsaved edits the host made before the module was ever called, then
  replacing that envelope with one the facade opened. Its message deliberately
  does **not** offer `Transaction()` as the remedy the way the
  `UndoableOperation()` refusal does: a view is always Phase 1, where
  `Transaction()` has no rollback at all (#236), so pointing a caller who asked
  to *discard* work at it would be a wrong answer in the shape of a helpful one.
  There is no module-side discard on a view; the supported move is to let the
  exception leave `Main()` and leave the keep-or-discard decision to the host.
  Verified live against a real `IActionHandler`: the host's uncommitted edit and
  its `CurrentDepth` are both untouched, the host stays writable, and the
  owned-project rollback path on the same cache still discards and still reopens
  -- see `specs/_archive/closed/flexicon-project-bridge/evidence/live-abort-session-guard.md`.

  Verified live: a `Transaction()` write through an attached view reaches the
  `.fwdata` on the host's save, on both a scratch project and Sena 3, with no
  explicit `MainCacheAccessor` flush -- see
  `evidence/t3_2_persistence_gate_scratch_2026-09-09.txt` and
  `evidence/t3_2_persistence_gate_sena3_2026-09-09.txt`. Read results through a
  view are byte-identical to the same reads made directly
  (`evidence/t3_1_from_open_project_mcp_parity_2026-09-09.txt`).

- **`POSOperations.GetParent(pos_or_hvo)`** (#276) -- returns the owning
  `IPartOfSpeech` for a subcategory, or `None` for a top-level category (whose
  owner is the `PartsOfSpeechOA` list, not a possibility). Backfilled so that
  the hierarchy capability `GramCatOperations` advertised survives the
  delegation; it is the inverse of `AddSubcategory`.

### Changed

- **`UndoableOperation()`'s refusal message now tells the truth on an attached
  view.** On a view the old wording -- "Project must be opened with
  `undoable=True` […] Current project was opened with `undoable=False`" -- blamed
  an argument nobody passed: the module never opened the project at all, the
  host did. Views now get a message naming `FromOpenProject()`, stating that the
  host holds a session-long non-undoable envelope, and pointing at
  `Transaction()` as the supported construct. The exception type is unchanged
  (`FP_TransactionError`), and owned projects keep the existing wording.
- **`SaveChanges()`'s docstring** now scopes its "use `CloseProject()` instead"
  note to *owned* projects, and documents the attached-view refusal beside it, so
  the docstring can no longer be read as advice a view should follow.

### Deprecated

- **`GramCatOperations` and `project.GramCat`** (#276) -- retained as a
  discoverability spelling for callers thinking in FLEx UI terms (Grammar >
  Categories). `GramCatOperations` is now a thin subclass of `POSOperations`
  that emits a `DeprecationWarning` on construction; because `project.GramCat`
  caches the instance it builds, that warning fires once per project, on first
  access, rather than on every attribute access. Removal is scheduled for the
  v5.0.0 boundary. Use `project.POS` / `POSOperations` in new code.

### Fixed

- **`GramCatOperations.pyi` no longer advertises methods that did not exist**
  (#276). The stub declared `Find` and `Exists`, which the implementation never
  defined, so both raised `AttributeError` at runtime. The stub now declares
  only `__init__` and the `Create` override; both `Find` and `Exists` genuinely
  resolve, inherited from `POSOperations`. Docstrings that steered callers to
  `project.GramCat.Find("Verb")` (in `FLExProject` and `MSAOperations`) now
  spell it `project.POS.Find("Verb")`; the one remaining `project.GramCat.Find`
  example sits inside the deprecated property's own docstring, where it
  documents the equivalence.

- **`EnvironmentOperations` reordering now works at all** (#277).
  `_GetSequence` read `parent.EnvironmentsOA.PossibilitiesOS`, but `IPhPhonData`
  owns `EnvironmentsOS` directly -- there is no `EnvironmentsOA` on the type and
  no intervening possibility list to hop through. Every `BaseOperations`
  reordering method (`Sort`, `MoveUp`, `MoveDown`, `MoveToIndex`) therefore
  raised `AttributeError` for environments. The wrong form was copied from
  `InflectionFeatureOperations._GetSequence`'s `FeaturesOA.PossibilitiesOS`,
  which is correct for *that* parent type and never for this one -- the
  same-name/different-type hazard catalogued as Category 8 in
  `docs/API_ISSUES_CATEGORIZED.md`.

- **`OverlayOperations.GetPossItems` no longer returns `[]` for every overlay**
  (#277). It guarded on `hasattr(overlay, "SubPossibilitiesOS")`, but
  `ICmOverlay`'s property surface is exactly `Name`, `PossItemsRC`,
  `PossListRA`, so the guard was always `False` and the method returned an empty
  list unconditionally, silently. It now reads `PossItemsRC`, a reference
  collection. Live-verified on Sena 3: the one pre-existing overlay returned
  `[]` on the old code and all 859 `PossItemsRC` items on the fix.

- **`flexicon.APIHelpFile` now points at a file that exists** (#240). It named
  `docs\flexiconAPI\flexicon.html`, which was never generated -- an earlier
  repair moved it off the pre-rename `flexlibs2.html` but landed on a second
  dead path, so the documented entry point stayed broken. It is now
  `docs\flexiconAPI\index.html`, the Sphinx root, confirmed present in a built
  wheel via `MANIFEST.in`'s `graft flexicon/docs`.

- **The Sphinx documentation build no longer aborts the process.**
  `HeadlessLcmUI` subclasses an LCM interface *and* sets `__namespace__`, so
  pythonnet emits a real derived .NET type whose IL emitter never calls
  `MethodBuilder.DefineParameter`; autodoc reading `__signature__` then passed a
  null parameter name to `inspect.Parameter()`, and because the raise happened
  inside the native `tp_getattro` slot it escaped as an unhandled CLR exception
  and killed the build -- exit 127, no traceback, no warning.
  `docs/sphinx/conf.py` now skips members whose type lives in pythonnet's `CLR`
  pseudo-module (`Equals`, `GetHashCode`, `GetType`, `ToString`,
  `MemberwiseClone`, `Finalize`); `HeadlessLcmUI` and all 15 of its real
  `ILcmUI` members still render. Pinned by `tests/test_sphinx_conf_clr_skip.py`.
  **The documentation site is still not published**: `publish-docs.yml` targets
  a `[self-hosted, windows, fieldworks]` pool with zero runners registered. See
  `docs/RELEASING.md`.

  **Correction, made after 4.7.0 was tagged.** This entry, `history.md` and
  `RELEASE_NOTES_v4.7.0.md` originally each stated that a new `preflight` job
  "fails in seconds instead of queueing for GitHub's 24-hour limit". That was
  untrue, and was inherited unverified from `docs/RELEASING.md` and the commit
  message of `fe556d3`. The preflight has **never executed**. `fe556d3` declared
  `permissions: administration: read` on that job, and `administration` is not a
  valid GitHub Actions permissions scope, so the entire workflow file became
  unparseable -- which un-registered every trigger in it, `release: published`
  included. From `fe556d3` (2026-09-08) until the repair, the workflow produced
  only jobless synthetic "failure" runs on push, fired nothing on a release, and
  reported its own path where the Actions API should show its `name:`. Creating
  the v4.7.0 GitHub Release therefore started no docs run at all. The invalid
  block is now removed and the file parses again. Listing self-hosted runners
  genuinely requires admin rights that `GITHUB_TOKEN` cannot hold, so the probe
  now reads the registry only when a `RUNNER_REGISTRY_TOKEN` secret is
  configured; without it the step fail-opens and the build queues as it did
  before the preflight existed. **The 24-hour queue is therefore back until a
  runner is registered** -- the fail-fast behaviour was never real.

- **A cascade-delete test no longer swallows its own assertion** (#291).
  `test_delete_analysis_with_morph_bundle_cascades` wrapped its `assert` in
  `try / except Exception: pass`; `AssertionError` is a subclass of `Exception`,
  so a `WfiMorphBundle` surviving deletion of its owning analysis -- the one
  claim the test exists to prove -- was caught and discarded, and the test
  reported green with cascade delete broken. A pattern audit of `tests/` found
  one genuine sibling (`test_pattern_writing_systems_enumeration.py:147`, whose
  handler turned a failing assert into a SKIP), fixed here too; the other eight
  hits re-raise via `pytest.fail` and are benign.

- **The internal metrics scans report real numbers again** (#240).
  `crystallization_metric.py` and `live_coverage_metric.py` both scanned
  `flexlibs2/code`, gone since the rename; `Path.rglob()` on a missing directory
  yields nothing without raising, so both silently reported zero Operations
  classes and every metric they produced had been empty for months. Both now
  scan `flexicon/code` and raise rather than degrade quietly.
  `TOTAL_CLASSES_EXPECTED`, a hardcoded denominator that skewed the
  crystallization score as classes were added, is derived from the scan instead.

---

## [4.6.0] - 2026-09-08

> **Contains six behavioural breaking changes -- read the **Changed**
> section before upgrading.** None is an API-signature break: every
> changed default or return value is a correctness repair to behaviour
> that was silently wrong. Versioned as a minor bump per the precedent
> set by 4.4.0, which shipped a behavioural default flip the same way;
> `v5.0.0` stays reserved for the `flexlibs2` alias removal.
>
> **This release also ships 4.5.0, 4.5.1 and 4.5.2.** Those three
> versions were written into this changelog but never tagged, so
> `publish.yml` never fired and they never reached PyPI -- 4.4.1 was
> the last version actually published. Upgrading from 4.4.1 therefore
> picks up all four releases at once; their entries are kept below as
> the historical record.

### Added
- **`MSAOperations.GetSyncableProperties`/`ApplySyncableProperties`.**
  Task T6 of `specs/_archive/closed/feature-structure-sync-gap`, closes #251.
  `MSAOperations` previously had ZERO sync methods, so every MSA synced
  across projects with a correct `ClassName`/POS but a permanently null
  feature structure: `MoStemMsa.MsFeaturesOA`, `MoInflAffMsa.InflFeatsOA`,
  and `MoDerivAffMsa`'s two independent slots,
  `FromMsFeaturesOA`/`ToMsFeaturesOA`.

  Dispatch is entirely `ClassName`-driven, reusing the shared
  `BaseOperations._ResolveFeatureStrucOwner`/`_GetFeatureStruc`/
  `_ApplyFeatureStruc` helpers (T1-T5) rather than a second resolver
  table: an MSA reached via `entry.MorphoSyntaxAnalysesOC` is
  base-`IMoMorphSynAnalysis`-typed under pythonnet, so a `hasattr` gate on
  any of these four properties is 0/2088 True in live data and would be
  dead code (spec D5). `MoUnclassifiedAffixMsa` is discriminated BEFORE
  any resolver call and never raises, since
  `MSAOperations.CreateUnclassifiedAffix` manufactures these routinely
  and the resolver excludes this `ClassName` by design.

  An unresolvable feature/value GUID raises `FP_ParameterError` naming it
  rather than silently dropping the spec (same policy as
  `NaturalClassOperations`/#222).

- **`POSOperations.GetSyncableProperties`/`ApplySyncableProperties` now
  capture and apply `DefaultFeaturesOA`/`InherFeatValOA`.** Task T7 of
  `specs/_archive/closed/feature-structure-sync-gap`, closes #252. `PartOfSpeech` has two
  independent feature-struct slots in the frozen C1 table
  (`DefaultFeaturesOA`, `InherFeatValOA`), neither of which was ever
  captured or applied, so a synced POS carried a correct
  `Name`/`Abbreviation`/`Description`/`CatalogSourceId` but a permanently
  null feature structure. Dispatch always passes an explicit `slot=`
  ("Default" / "InherFeatVal") through the shared
  `BaseOperations._ResolveFeatureStrucOwner`/`_GetFeatureStruc`/
  `_ApplyFeatureStruc` helpers (T1-T5), since `PartOfSpeech` -- unlike
  `MoStemMsa` -- is ambiguous and requires it.

  **Bug fix, not merely a coverage gap:** `POSOperations.__ResolveObject`
  also had an independent hole on the HVO entry path -- it returned a
  bare, uncast `ICmObject`, which silently dropped even the four
  PRE-EXISTING properties (`Name`/`Abbreviation`/`Description`/
  `CatalogSourceId`) whenever `GetSyncableProperties`/
  `ApplySyncableProperties` was called with an HVO instead of an
  already-typed object (as `GetAll()` yields). `__ResolveObject` now
  casts to `IPartOfSpeech` when `ClassName == "PartOfSpeech"` and returns
  any other input unchanged (never raises) -- live-measured before and
  after the fix in `specs/_archive/closed/feature-structure-sync-gap/evidence/live-T7.md`.
  GUID-string support remains out of scope (folded into T12).

  **Disclosed behaviour change:** `POSOperations.CompareTo` is not
  modified by T7, but its observable output changes as a side effect --
  two POS with identical feature specs but independently-created
  feature structs now report a difference on the `DefaultFeaturesGuid`/
  `InherFeatValGuid` keys, where previously neither key existed to
  compare. Pinned by `TestPOSSyncCompareToStructGuidPinning`
  (`tests/operations/test_issue252_pos_feature_sync.py`). A candidate
  follow-up -- comparing serialized spec content rather than struct
  identity -- is noted but not filed as an issue.

- **`AllomorphOperations.GetSyncableProperties`/`ApplySyncableProperties`
  now capture and apply `MsEnvFeaturesOA`.** Task T8 of
  `specs/_archive/closed/feature-structure-sync-gap` (`spec.md:655`) -- an UNFILED P0;
  filing a GitHub issue is an outstanding user decision, so this entry
  references the task, not an issue number. `MoAffixAllomorph` has the
  single C1 table row (`MsEnvFeaturesOA`, no slot ambiguity); a
  `MoStemAllomorph` has no such property at all and is never routed to
  the resolver. Dispatch is a positive `ClassName == "MoAffixAllomorph"`
  check with no `else` and no explicit `MoStemAllomorph` guard, mirroring
  `MSAOperations`' out-of-table fallback.

  **Bug fix, not merely a coverage gap (same shape as #251/#252):**
  `GetSyncableProperties` previously used `item` raw instead of routing
  through `__GetAllomorphObject`, so an HVO entry path returned every
  `hasattr` gate False and silently produced `{"Form": {}, "MorphTypeRA":
  None}` with no raise. Independently, `__GetAllomorphObject` (the shared
  resolver behind 11 call sites) returned a bare, uncast `ICmObject` on
  the HVO path. Both fixed together: `__GetAllomorphObject` now casts to
  `IMoStemAllomorph`/`IMoAffixAllomorph` by `ClassName` and never raises
  on a miss (unlike `Duplicate`, whose own raise on an unrecognized
  `ClassName` is local to that method and untouched) -- live-measured
  before and after the fix, plus a mutation-testing pass, in
  `specs/_archive/closed/feature-structure-sync-gap/evidence/live-T8.md`.

- **`cast_to_concrete` is now a public, top-level export** (#271):
  `from flexicon import cast_to_concrete`. It was already the correct remedy
  for the whole `'ICmObject' object has no attribute 'X'` failure class and
  already shipped in the wheel, but it was documented as internal-only, so
  consumers reached into the private `flexicon.code.lcm_casting` path,
  re-implemented it with hardcoded `ILexEntry(...)` casts, or guessed at
  public names that do not exist (`from flexicon import CastingOperations`
  fails; there has never been a `CastingOperations` module -- two stale
  audit documents that named one have been corrected). Also re-exported as
  `flexicon.code.cast_to_concrete`; the long-standing
  `flexicon.code.lcm_casting.cast_to_concrete` path is unchanged, and all
  three are the same function object. Available under the deprecated
  `flexlibs2` alias too, via the existing namespace shim.

  The export is behaviour-neutral -- no code changed, only its
  reachability and documentation. `import flexicon` still works with no
  FieldWorks installed: `lcm_casting` imports only `logging` at module
  scope and defers every `SIL.LCModel` import into a lazy
  `_ensure_interfaces()` call made on first cast.

  The documented contract is that the function is **total**: an
  unrecognised `ClassName`, a missing `ClassName`, and a cast that fails
  inside the CLR all return the *original object, unchanged*. That is what
  makes it preferable to the `ILexEntry(x)` workaround users otherwise
  land on, which throws when `x` is legitimately an `ILexSense` -- and
  `ComponentLexemesRS` / `TargetsRS` legally mix the two. Guard
  derived-member access with `hasattr` / `getattr(..., None)` accordingly.
  Because flexicon's Operations classes cast internally, this is the
  documented *escape hatch* for direct-LCM work and legitimately
  polymorphic collections, not the primary remedy.
  `validate_merge_compatibility` and `clone_properties` remain internal;
  exporting `LCMObjectWrapper` is deliberately left for a separate call.

### Changed
- **BREAKING (behavioural): `OpenProject(..., ui=None)` now defaults to a
  bare `HeadlessLcmUI()` instead of the WinForms `FwLcmUI`** (#285, the
  remainder of the recommendation recorded in #238). `HeadlessLcmUI` is
  exported at the package top level for the first time
  (`from flexicon import HeadlessLcmUI`), the same object as
  `flexicon.code.headless_ui.HeadlessLcmUI`, following the `cast_to_concrete`
  export precedent from #271.

  **The hazard this closes:** in a process with no WinForms message pump,
  `FwLcmUI.ConflictingSave()` resolves to LCM's `RevertToSavedState()`
  branch -- a conflicting save (routine once shared-mode access is in play)
  either blocks the commit thread on an ownerless modal dialog or silently
  discards the session's unsaved writes. #238 shipped `HeadlessLcmUI` as an
  opt-in remedy but kept `FwLcmUI` as the default for backward compatibility;
  every headless caller that had not read the `OpenProject` docstring still
  got the unsafe default. Live measurement
  (`specs/_archive/closed/285-headless-ui-default/evidence/live-prefix-conflict.md`) found
  this was not merely one of two possible bad outcomes but BOTH,
  unpredictably, depending on invocation context: a bare-script run produced
  a clean silent discard (confirmed by a fresh third-session re-read showing
  the caller's edit reverted, nothing raised), while the same conflict under
  `FLEXLIBS_REQUIRE_LIVE=1 pytest -m requires_live_project` reproducibly
  blocked the commit thread for over 105 seconds.

  **New default behaviour:** `ui=None` now raises `FP_ConflictingSaveError`
  on a conflicting save (`HeadlessLcmUI()`'s `raise_on_conflicting_save=True`
  constructor default), never blocks, and never silently discards. This is a
  disclosed behaviour change, not a bugfix footnote: **a caller who was
  relying on the interactive dialog -- including any of its other nine
  `ILcmUI` decision points, e.g. `OfferToRestore`'s restore prompt -- now
  gets logging plus a non-destructive default answer instead, and a
  conflicting save now raises where it previously blocked or reverted
  silently.**

  **Second disclosed behaviour change -- `OfferToRestore`:** reachable from
  flexicon's only call site, `XMLBackendProvider`'s private
  `OfferToRestore()` (`XMLBackendProvider.cs:272/279/285`), which fires when
  a `.fwdata` fails to parse (`ArgumentException`/`XmlException`/
  `IOException`) and a sibling `.bak` exists, inside the normal
  `LcmCache.CreateCacheFromExistingData` load path. Previously, `FwLcmUI`'s
  Yes answer silently auto-swapped the `.bak` over the corrupt file; now
  `HeadlessLcmUI` declines and LCM takes the `UnlockProject(); throw
  LcmInitializationException` branch instead. This is the safer default for
  the same reason as `ConflictingSave`: an unattended restore from a
  backup of unknown age is a data-loss risk of the same polarity, and
  `FwLcmUI`'s modal dialog would hang in a process with no message pump
  anyway.

  **Opt-out:** callers that genuinely want the historical WinForms dialogs
  (interactive, FLEx-hosted processes) pass the old default explicitly:
  ```python
  from SIL.FieldWorks.FdoUi import FwLcmUI
  from SIL.FieldWorks.Common.FwUtils import ThreadHelper
  project.OpenProject("MyProject", writeEnabled=True,
                       ui=FwLcmUI(None, ThreadHelper()))
  ```
  `SIL.LCModel.SilentLcmUI` remains explicitly rejected as an alternative
  default: its `ConflictingSave()` returns `true` unconditionally, i.e.
  silent total discard with no exception -- strictly worse than either the
  old or new behaviour.

- **BREAKING (behavioural): name-field writers across four Operations
  classes now persist the caller's original, unstripped name, and their
  three sibling comparison methods now strip whitespace on BOTH sides of
  the comparison, not just the search argument** (Q-242A,
  `specs/_archive/closed/name-field-whitespace-identity`). Persist sites:
  `TextOperations.Create`/`SetName`, `AnthropologyOperations.Create`/
  `CreateSubitem`, `DiscourseOperations.CreateChart`/`SetChartName`,
  `CheckOperations.CreateCheckType`/`SetName`. Comparison sites:
  `TextOperations.Exists`, `AnthropologyOperations.Find`,
  `CheckOperations.FindCheckType`.

  Previously these six writer sites validated a `.strip()`ed copy of the
  caller's name but persisted that same stripped copy, silently
  discarding leading/trailing whitespace; meanwhile the three sibling
  dedup comparisons stripped only the search argument, never the stored
  name, because the stored name was ALWAYS pre-stripped by the same
  writer bug -- the writer's own strip was load-bearing for dedup
  coherence, not incidental to it (spec.md C1). Fixing persist alone
  would have broken that coherence: a name persisted with trailing
  whitespace would become invisible to its own family's dedup check,
  letting `Create()` mint unbounded duplicate-looking records instead of
  raising (spec.md C2). Both halves land together for this reason.

  **A caller who relied on the old stripping now silently persists
  different data**, and **a caller who relied on whitespace defeating
  the uniqueness guard (e.g. deliberately padding a name to bypass a
  duplicate check) now gets `FP_ParameterError: ... already exists`
  instead of a second record.** Whitespace-insensitive dedup was a
  deliberate ruling, not an oversight: the uniqueness guard at all three
  families is a flexicon invention with no FLEx/LCM equivalent (FLEx's
  own Texts & Words organizer enforces zero title uniqueness), and a
  guard defeated by one invisible character is a false-confidence
  footgun -- worse than no guard at all (spec.md C3, independently
  re-derived and accepted by `/lex-domain` under owner override).

  `DiscourseOperations` has no dedup check at all and never did (spec.md
  C3's per-family carve-out); only its persist half changed.
  `AnthropologyOperations.CreateSubitem` also has no dedup check, unlike
  `Create` (spec.md C5 observation) -- this was not added.
  `AnthropologyOperations.Exists` was deliberately left untouched (it
  still strips and reassigns its own local copy; only `Find`, which it
  calls, gained symmetric comparison).

  **Known remaining gap, disclosed and not fixed here (Q-242D):** at
  three of the eight persist sites -- `AnthropologyOperations.Create`,
  `AnthropologyOperations.CreateSubitem`, and `TextOperations.SetName` --
  a whitespace-only name (e.g. `"   "`) is not rejected. It now persists
  as literal whitespace instead of silently becoming `""` as before;
  this removes a payload-loss bug but does not add the whitespace-only
  rejection the other five sites already have. Adding that rejection at
  these three sites is `Q-242C`'s decision (validator harmonisation
  across differing exception types), deliberately not fragmented into
  this fix.

  **Verification gap, disclosed rather than smoothed over:**
  `DiscourseOperations.CreateChart`'s persist fix is correct by code
  inspection but is `FAIL: unverified` through its own public API --
  live verification is blocked by two pre-existing, unrelated defects in
  the chart-creation path (`Q-DISC1`). `SetChartName` and all seven other
  sites are fully live-verified (20/20 tests passing,
  `run_mode: live`, `target_sandbox`/`target_sandbox_path` fixtures only;
  see `specs/_archive/closed/name-field-whitespace-identity/evidence/`). This entry does
  not claim 8/8 sites live-verified.

- **BREAKING (behavioural): `CheckOperations.CreateCheckType`,
  `.FindCheckType`, and `.SetName` now raise instead of silently
  persisting or matching an empty name** (Q-242B,
  `specs/_archive/closed/name-field-whitespace-identity`). All three previously ran
  `name = name.strip() if isinstance(name, str) else ""` ahead of a
  None-only `_ValidateParam` check, so a non-`str` payload OR an
  ordinary whitespace-only string (e.g. `"   "`) silently coerced to
  `""` and was persisted or matched with **no exception at all** --
  total loss of the caller's intended name, not merely lost padding.
  This is classified separately from, and more severe than, the Q-242A
  entry above: Q-242A restores whitespace that used to be silently
  trimmed; Q-242B closes a path that used to silently destroy the
  caller's entire payload.

  All three now call the already-shipped
  `BaseOperations._ValidateStringNotEmpty` (no reassignment of `name`,
  so the caller's original bytes still reach persist), which raises
  `TypeError` for a non-`str` payload and `FP_ParameterError` for a
  whitespace-only string. The pre-existing leading
  `_ValidateParam(name, "name")` call is unchanged at all three sites,
  so `None` still raises `FP_NullParameterError` exactly as before.

  **`FindCheckType`'s docstring previously contradicted itself** --
  its `Raises` section promised `FP_NullParameterError` for an empty
  name, a promise the pre-fix code never kept, while its `Notes` section
  simultaneously claimed the method never raises. Both are now true and
  mutually consistent: see the updated docstring.

  **Callers who were passing a non-`str` or whitespace-only name to any
  of these three methods, and relying on it silently succeeding with an
  empty/blank name, now get an exception instead.** No caller should
  have depended on this -- it is the Tier-1 silent-data-loss bug this
  campaign exists to close -- but it is recorded as breaking per this
  file's own convention for exception-behaviour changes (see the
  `SaveChanges()` entry above). Blast radius of `FindCheckType`'s break
  is external callers only: the sole internal call site
  (`CheckOperations.py`, inside `CreateCheckType`) already validates
  `name` immediately beforehand.

  Live-verified: 20/20 tests passing, `run_mode: live`, all nine
  predictions matched exactly (`specs/_archive/closed/name-field-whitespace-identity/
  evidence/live-t4b-check-q242b-fix.md`). Reaching `CreateCheckType`
  through the public API at all required a test-instance-only monkeypatch
  of the unrelated, pre-existing `_GetCheckList()` stub bug (recorded,
  not fixed, in `spec.md` section 3 of the same feature).

- **BREAKING (behavioural): `WfiMorphBundleOperations.GetMorphType` now
  returns `IMoMorphType` instead of `IMoForm`** (#254). The bundle's
  `MorphRA` field holds its linked allomorph (`IMoForm` -- concretely
  `MoStemAllomorph`/`MoAffixAllomorph`), not its morph type; the real type
  lives one hop further, at `MorphRA.MorphTypeRA`. `GetMorphType` returned
  `bundle.MorphRA` raw, so every caller was actually receiving an
  allomorph under a method name promising a type. It now returns
  `bundle.MorphRA.MorphTypeRA`: `None` (silently) if the linked allomorph
  has no morph type set, `None` with a logged warning naming the bundle's
  `Hvo` if the bundle has no linked allomorph at all (`MorphRA is None`).
  Live-verified against Sena 3 (`sena3_sandbox`): of 1932 sampled bundles,
  93 (~4.8%) had `MorphRA is None`; the naive
  `morph_type.Name.get_String(ws)` read used in the old docstring example
  returns empty for every sample, so the corrected getter's docstring now
  uses `Name.BestAnalysisAlternative.Text` instead. Callers who chained
  `.MorphTypeRA` off the old (mistyped) return value themselves must drop
  that extra hop; callers who want the allomorph itself should call the
  new `GetMorph` instead.

  **`SetMorphType` is retired** and now raises `FP_ParameterError`
  unconditionally, including for the `None` form, before checking
  write-enabled state (identical message on read-only and write-enabled
  projects). Live-verified: every non-`None` call already raised
  `TypeError: SIL.LCModel.DomainImpl.MoMorphType value cannot be converted
  to SIL.LCModel.IMoForm` at the .NET boundary before any write reached
  the LCM -- no caller has ever successfully changed a bundle's morph type
  through this method, so there is no corrupt data in the wild to
  migrate. The `None` form (which nulled `MorphRA`, i.e. cleared the
  *allomorph*, not the type) is retired too: keeping it would preserve a
  method that clears an allomorph under a name saying "type", the exact
  bug class this fix eliminates. The shipped docstring `Example` block
  itself instructed callers to pull a possibility-list `IMoMorphType` and
  assign it via this method -- following it corrupted or crashed on the
  bundle reference; that example is deleted, not merely corrected. To
  retype the lexicon allomorph, use
  `project.Allomorphs.SetMorphType(allomorph, morph_type)`. To change or
  clear which allomorph a bundle links, use the new
  `SetMorph(bundle, allomorph_or_None)`.

  **New: `GetMorph`/`SetMorph`** on `WfiMorphBundleOperations` expose
  `bundle.MorphRA` (`IMoForm | None`) honestly named -- `GetMorph` is
  today's old (buggy) `GetMorphType` behaviour, with `None` returned
  silently (no warning), and `SetMorph` accepts `None` to clear. `SetMorph`
  raises `FP_ParameterError` naming the received `ClassName` if a
  non-`None` argument resolves to something that is not an `IMoForm`
  (e.g. an `IMoMorphType`), so a caller who passes a morph type gets an
  actionable error instead of a raw pythonnet `TypeError`.

- **BREAKING (behavioural): `FLExProject.SaveChanges()` now raises
  `FP_TransactionError` instead of letting the call reach liblcm when
  `CurrentDepth > 0`** (#243, spec.md C20/C21). Previously, calling
  `SaveChanges()` while a unit of work was open -- in EITHER mode --
  reached `usm.Save()` unguarded, which raised liblcm's
  `InvalidOperationException: "Commit at wrong place."` and, under
  `undoable=False`, that failure's own path collapsed the session-long
  task envelope as a side effect, discarding the whole pending change set
  with nothing written to disk (measured 0/25 survivors -- spec.md
  P-5/P-7/P-10 case C). `SaveChanges()` now reads `CurrentDepth` first and
  refuses before `usm.Save()` is ever attempted, so the refusal itself
  discards nothing. **Callers catching the old liblcm exception type must
  now catch `FP_TransactionError` instead.** What to do per mode:
  - `undoable=False`: do not call `SaveChanges()` while
    `HasOpenSessionTask()` is true. The pending changes are intact in
    memory; `CloseProject()` ends the session envelope and writes them to
    disk.
  - `undoable=True`: call `SaveChanges()` AFTER the
    `UndoableOperation()`/`Transaction()` block has exited (`CurrentDepth`
    back to 0), never from inside one -- the block commits automatically
    on a normal exit.

  If the `CurrentDepth` read itself fails (closed/never-opened project),
  the guard fails OPEN -- it logs a `WARNING` and proceeds to `usm.Save()`
  unguarded, exactly as before the guard existed.

  See also the `[4.4.0]` entry below (`OpenProject(..., undoable=...)` now
  defaults to `True`) -- this guard and that default flip are the two
  halves of the #243 story: the flip is what let callers reach
  `undoable=False`'s single-envelope mode at all, and this guard is what
  now stops that mode's `SaveChanges()` from destroying it.

- **BREAKING (behavioural): `ParagraphOperations.Create`,
  `ParagraphOperations.SetText`, `ParagraphOperations.InsertAt`, and
  `SegmentOperations.AppendSentence` no longer strip leading/trailing
  whitespace from the persisted `content`/`text` value** (#242). All four
  previously validated emptiness against a `.strip()`ed copy but then
  persisted that same stripped copy via `TsStringUtils.MakeString`,
  silently discarding whitespace that was genuinely part of the caller's
  string. The `.strip()` is now a throwaway used only for the emptiness
  check; the caller's original, unstripped value is what reaches
  `MakeString` and is written to `IStTxtPara.Contents` /
  `ISegment.BaselineText`.

  This is a correctness fix, not a cleanup, because trailing whitespace is
  structural in FLEx paragraph/segment data: `AppendSentence` itself
  builds multi-sentence paragraphs by inserting `". "` -- period plus a
  trailing space -- as its own sentence terminator, then steps its next
  insertion point by `current_length + 2` to land past that space. The
  same file was, until this fix, stripping equivalent trailing whitespace
  out of the *next* call's input -- refusing from a caller the same shape
  of data it manufactures internally. Preserving the caller's whitespace
  brings the four writers into line with the structure FLEx itself uses.

  **A caller who relied on the old stripping now silently persists
  different data.** Code that built text by padding a separator into the
  string itself -- e.g. `f"{sentence} "` or `" ".join(parts) + " "` --
  expecting the library to absorb the trailing space, now gets that space
  written verbatim. Call `.strip()` at the call site to restore the old
  behaviour; the library no longer does it for you.

  Whitespace-only input (e.g. `"   "`) still raises `FP_ParameterError` at
  all four sites -- the emptiness contract is unchanged; only what gets
  persisted for non-empty, whitespace-bearing input changes.

  The non-`str` coercion branch is no longer stripped either:
  `SegmentOperations.AppendSentence`'s `str(text).strip()` is now
  `str(text)`, matching the three `ParagraphOperations` sites, which never
  stripped their non-`str` branch. `str` and non-`str` payloads now behave
  identically at all four methods.

  This same fix is also what makes a pre-existing join-boundary defect in
  `AppendSentence`'s terminator branch reachable through this API for the
  first time -- see **Fixed**, below.

### Fixed
- **`FLExInitialize()` no longer swallows a real `Sldr.Initialize()` failure
  as "already initialized?", and `FLExCleanup()` no longer raises when the
  SLDR is cold** (#249). `flexicon/code/FLExInit.py` wrapped
  `Sldr.Initialize(True)` in a bare `except Exception` that logged
  `logger.warning("Sldr.Initialize failed (already initialized?)")`. When
  initialization failed for a **real** reason the SLDR stayed down for the
  whole process: every subsequent LDML read inside liblcm's
  `CoreLdmlInFolderWritingSystemRepository` threw "The SLDR has not been
  initialized", and liblcm responded by treating each file as malformed --
  renaming the project's `.ldml` to `.ldml.bad`, logging a `badldml.log`
  entry, and re-synthesizing the writing systems from defaults. The cycle
  repeated on every open and never terminated, ending in a downstream
  liblcm modal "Unable to create writing system: en". Observed live: a
  `WritingSystemStore` left with NO valid `.ldml` at all, and 16 quarantine
  events over 8 consecutive opens, with a quarantine landing 9 seconds
  after FLEx itself had written the file. Actual data loss was negligible
  (only default content was ever overwritten), but the **only** signal the
  defect emitted was a WARNING on logger `flexicon.code.FLExInit` that
  misattributed the cause, which is why it went unnoticed.

  `FLExInitialize()` now probes the public static `Sldr.IsInitialized` and
  skips `Initialize` entirely when the SLDR is already up, so the benign
  already-initialized case no longer raises at all and a repeated
  `FLExInitialize()` stays a genuine no-op (the shipped examples and
  per-test `setUp` rely on that). The `except` is narrowed to
  `System.InvalidOperationException` and re-raises unless
  `"already been initialized"` is in `e.Message`; it is retained only as a
  backstop for the check-then-act race, since `Initialize`/`Cleanup`
  serialize on a private lock. **Every genuine initialization failure now
  propagates to the caller** rather than being downgraded to a warning.

  **Second, independent fix in the same module:** `FLExCleanup()` gained
  the matching `IsInitialized` guard. `Sldr.Cleanup()` throws
  `System.InvalidOperationException("The SLDR has not been initialized.")`
  when the SLDR is cold, so the previously unguarded call made
  `FLExCleanup()` raise whenever `FLExInitialize()` had never run or
  cleanup ran twice -- and several shipped scripts under `examples/` call
  it twice by design. Teardown is now idempotent.

  Verified by live reflection against SIL.WritingSystems 18.0.0.0 /
  FieldWorks 9.3.10: `Sldr.IsInitialized` is a get-only public static bool
  that is safe to read before any init and never throws; there is **no**
  `Sldr.OfflineMode` member (the parameter is named `offlineTestMode`,
  optional, default `False`); a second `Initialize(True)` throws
  `System.InvalidOperationException` with `Message` exactly "The SLDR has
  already been initialized." and never re-applies the offline-mode
  argument; and `Cleanup()` then `Initialize(True)` is a **supported
  cycle** -- it works and `Sldr.LanguageTags` repopulates (9596 entries),
  which resolves the open question #249 recorded about a long-running GUI
  consumer re-opening projects in one process.

  **Not a duplicate of #179** (*"WritingSystemOperations.Create leaves
  orphan tags; SLDR teardown in unit tests marks .ldml files as bad"*,
  resolved in commit e42da05). Same `.ldml.bad` symptom, opposite half of
  the lifecycle: #179 was "the SLDR got torn down mid-session" in test
  teardown and changed zero lines of `FLExInit.py`; #249 is "the SLDR never
  came up and we hid it", on the production path. Documented in
  `docs/API_ISSUES_CATEGORIZED.md` "Category 12: Library-initialization /
  SLDR lifecycle traps" and `docs/EXCEPTION_HANDLING.md` "Library
  Initialization and the SLDR Lifecycle", including the pythonnet trap that
  a CLR **property** getter loses its exception type (reading
  `Sldr.LanguageTags` before init surfaces as a bare
  `TypeError("Exception has been thrown by the target of an invocation.")`
  with the inner `InvalidOperationException` lost).
- **Seven more name-keyed lookups now strip whitespace on BOTH sides of
  the comparison, not just the search argument** (#274, Q-242A bucket-A
  sites, `specs/_archive/closed/name-field-whitespace-identity`). This extends the
  comparison-symmetry fix already landed for `TextOperations.Exists`,
  `AnthropologyOperations.Find`, and `CheckOperations.FindCheckType` (the
  Q-242A `### Changed` entry above) to the remaining seven asymmetric
  lookup sites the census (spec.md Appendix B NF1) found:
  `SemanticDomainOperations.FindByName`, `AgentOperations.Find`,
  `PossibilityListOperations.FindList`/`FindItem`,
  `possibility_item_base.Find`, `LocationOperations.Find`, and
  `FilterOperations.Find`.

  Each previously stripped only the search NEEDLE
  (`normalize_match_key(name.strip(), ...)`) while building the HAYSTACK
  key straight from the raw stored name with no stripping, so an object
  created through the library's own public `Create()` with a
  trailing-space name (Location/Agent/etc. persist the caller's bytes
  verbatim) could not be found by any needle -- the library could mint an
  object it could then never look up by name (the "unreachable object"
  half, spec.md Appendix B NF2). Both sides now apply
  `normalize_match_key(x, casefold=...).strip()`, so a padded stored name
  is found by a padded or unpadded needle. The per-site case-sensitivity
  is unchanged (NF3): `FilterOperations.Find` stays `casefold=False`, the
  rest `casefold=True`.

  **This is a bug fix, not a breaking change:** no lookup that already
  succeeded changes result; only previously-unreachable padded names
  become findable, and no name is ever mutated. Per the owner's
  2026-09-08 decision this was done as C4's proven INLINE both-sides strip
  at each site, **not** by adding `.strip()` inside `normalize_match_key`
  (the rejected NF5 central-strip plan) -- `Shared/string_utils.py` and
  `BaseOperations.py` are untouched. The containment-match
  `ScrDraftOperations.Find` is deliberately left asymmetric (NF5 condition
  3: edge whitespace is a word-boundary anchor for a substring search).

  Live-verified for `LocationOperations.Find` and `AgentOperations.Find`
  (create a trailing-space name, find it with the unpadded needle,
  re-read the stored value byte-identical from the LCM): `run_mode: live`,
  `target_sandbox` only, `specs/_archive/closed/name-field-whitespace-identity/evidence/
  live-inline-fix.md`. The other five sites carry the byte-identical edit
  and are pinned whitespace-insensitive by
  `tests/test_normalize_match_key.py`.
- **`BaseOperations._apply_props_loop` now resolves a case- or
  separator-divergent writing-system tag instead of silently dropping the
  alt** (issue #250, Defect 4). Every `ApplySyncableProperties`-style sync
  write builds a `{ws.Id: ws.Handle}` map keyed on the **exact-case**
  `ws.Id`; a caller (or a source project) that spells a tag `en-us`,
  `EN-US` or `en_US` where the target's real `ws.Id` is `en-US` used to
  miss that `dict.get` and lose the text via a silent `continue` with no
  diagnostic. The resolution step now tries an exact match first
  (byte-for-byte unchanged for every write that already succeeds), then
  falls back to a normalized (hyphen-lowercase, `_`/`-` folded) lookup
  built lazily from the same dict, at most once per apply call. This is a
  **bug fix, not a breaking change**: no currently-succeeding write
  changes behaviour. **New failure mode:** if two or more distinctly
  cased/separated spellings in the target's writing-system set normalize
  to the same form but resolve to *different* handles, the fallback now
  raises `FP_ParameterError` naming both ambiguous spellings and their
  handles, rather than guessing which one the caller meant (spellings
  that normalize together but share one handle do not raise).

  **Coverage boundary -- read before assuming this closes #250's Defect 4
  everywhere.** The fix reaches `BaseOperations._apply_props_loop` ONLY.
  It does **NOT** reach two other apply paths that build their own
  `{ws.Id: ws.Handle}` map and run their own exact-case resolution loop
  instead of delegating: `Grammar/PhonemeOperations.__ApplyBasicIPASymbol`
  and `Lexicon/ExampleOperations.ApplySyncableProperties`'s `TranslationsOC`
  loop. Concretely: a phoneme's `Name`/`Description` alts (which delegate
  to `_apply_props_loop` via `super()`) will now save under a divergent
  spelling, while that **same phoneme's** `BasicIPASymbol` alt will still
  be silently dropped under the identical divergent spelling. Closing
  those two sites is tracked as follow-up work, not done here (Defects 1-3
  of #250 also remain open and out of scope for this fix).
- **`FLExProject.CloseProject()` no longer skips `usm.Save()` if its own
  `EndNonUndoableTask()` mirror call raises** (#243). Under
  `writeEnabled=True, undoable=False`, `CloseProject()` called
  `EndNonUndoableTask()` unconditionally, immediately before `usm.Save()`;
  a raise there (e.g. because a prior mid-session `SaveChanges()` call had
  already collapsed the session's non-undoable task envelope) skipped
  `usm.Save()` entirely, discarding the whole in-memory session with
  nothing written to disk. `CloseProject()` now guards that call two ways:
  it checks the new `HasOpenSessionTask()` first and skips
  `EndNonUndoableTask()` outright when no envelope is open, and it
  additionally wraps the call in try/except (logging a warning on any
  other raise), so `usm.Save()` always still runs either way. End-then-
  `Save()` order is unchanged. Live-verified against a `target_sandbox_path`
  tempdir copy (`run_mode: live`; the real Target was never opened and no
  restore script was run): the forced-double-`End` scenario that
  previously lost all 25 created objects (0/25 survived reopen) now
  persists 25/25.

  **This fix, combined with the `SaveChanges()` guard above, now closes
  the incident #243 was filed about.** The incident is a two-step chain:

  1. A mid-session `SaveChanges()` call under `undoable=False` used to
     reach `usm.Save()` while the session-long envelope was still open
     (`CurrentDepth == 1`), raising `Commit at wrong place.` and
     collapsing the envelope as a side effect, discarding the whole
     pending change set before `CloseProject()` was ever entered. This
     step is now **refused outright** by `SaveChanges()`'s own depth
     guard (see `### Changed` above) -- `usm.Save()` is never attempted,
     so nothing is discarded at this step any more.
  2. With the envelope never collapsed, `CloseProject()`'s own
     `EndNonUndoableTask()` mirror call finds a genuinely open envelope to
     end, so this fix's guard (above) reaches `usm.Save()` at a legal
     depth with an intact, never-touched change set.

  The full sequence -- 25 objects created, mid-session `SaveChanges()`
  attempted and refused, `CloseProject()` called -- now re-measures
  **25/25 survivors in memory** (re-read from the still-open project
  before close) **and 25/25 survivors after a genuine close-and-reopen**
  (spec.md T8b, `evidence/live-t8b-savechanges-guard.md`).

  **Two things this fix does NOT claim, so a future reader cannot
  overclaim them:**
  - It says nothing about `Target.fwdata` being replaced by a
    crash-recovery copy, as originally reported. flexicon has no code
    path that renames, rotates or replaces `.fwdata`; that observation
    remains attributed to a FieldWorks-side mechanism, out of this
    project's scope (spec.md C10).
  - Every measurement above is **single-client**, against a local,
    file-backed `target_sandbox_path` copy. No shared-project /
    multi-client recovery behaviour was measured, and none is claimed.

  **Also (#243 T7, landing in parallel this cycle -- verify against the
  landed diff before the next release cut):** `CloseProject()`'s Phase-1
  envelope-missing branch (`HasOpenSessionTask()` reads `False` while
  `writeEnabled and not undoable` -- reachable only via a stray or forced
  early `End`, spec.md P-3) now logs at **ERROR** instead of `debug`,
  naming the anomaly explicitly and stating that `usm.Save()` is
  proceeding anyway. This restores **loudness**, not **data** (spec.md
  C14) -- it asserts **nothing** about whether data was lost, because the
  only live route into this branch post-T8b is the one where the save
  succeeds (spec.md C23).

  **New public surface: `FLExProject.CurrentDepth`** (raw `int`
  passthrough of the live LCM action handler's task depth) **and
  `FLExProject.HasOpenSessionTask()`** (whether the session-long
  `undoable=False` task envelope is currently open; unconditionally
  `False` under `undoable=True`). Both raise `FP_ProjectError` on a closed
  or never-opened project rather than silently returning `0`/`False`.

- **`SegmentOperations.AppendSentence`'s sentence-terminator branch no
  longer inserts a period before existing trailing whitespace** (#242).
  This is a **pre-existing defect that the #242 whitespace fix above made
  reachable through this API for the first time -- it was not introduced
  by that fix.** The terminator branch reads the raw last character of
  the paragraph's *existing* `Contents`, whatever wrote it: `Create`/
  `SetText`/`InsertAt`, an import, a sync, or a direct LCM write could
  always have left a trailing space there, independently of #242. Before:
  appending to `'foo '` produced `'foo . bar'` (a space inserted before
  the period); appending to the already-terminated `'foo.  '` (two
  trailing spaces) produced the double-terminator `'foo.  . bar'`. After:
  `'foo '` produces `'foo. bar'`, and `'foo.  '` produces `'foo.  bar'`.
  The branch now anchors "already terminated?" and its insertion point on
  the last *non-whitespace* character, and reuses any existing trailing
  whitespace as the sentence separator instead of inserting a new one
  next to it. Zero characters are ever removed by this change --
  `rstrip()` is used only to compute an index; its stripped output is
  never written. The change is inert whenever the paragraph has no
  trailing whitespace, i.e. for every paragraph shape reachable through
  the public API before #242 landed (`Create`/`SetText`/`InsertAt`
  previously stripped all trailing whitespace unconditionally). Live-
  verified against `target_sandbox`: 9/9 predicted rows matched measured
  output, including the four-row inertness proof on shapes reachable
  before #242
  (`specs/_archive/closed/242-paragraph-whitespace/evidence/live-t5-joinfix.md`).

## [4.5.2] - 2026-08-19

> Follow-up to 4.5.1: a residual falsy-gate gap for empty-but-present
> feature structures. No breaking changes.

### Fixed
- **`NaturalClassOperations.ApplySyncableProperties` silently dropped a
  present-but-empty `FeaturesOA` on 3 of 41 `PhNCFeatures`.** Found by
  code review (not a live run) after 4.5.1 shipped. `GetSyncableProperties`
  correctly omits the `"Features"` key when a feature-based class's
  `FeatureSpecsOC` is genuinely empty (auto-generated placeholder classes
  for phonological rules with no constraints), but always emits
  `"FeaturesGuid"` whenever `FeaturesOA` is non-null. `ApplySyncableProperties`
  gated the whole feature-rewiring branch on `if features:` alone -- and
  both `[]` and `None` are falsy in Python, so a present-but-empty source
  `FeaturesOA` was treated identically to "no `FeaturesOA` at all":
  `__ApplyFeatures` was never called, and the target's `FeaturesOA`
  stayed null even though `GetSyncableProperties` only ever emits
  `FeaturesGuid` when the source's `FeaturesOA` is definitively non-null.
  A rule referencing one of these 3 classes would silently match nothing,
  same as the original 4.5.0 bug, on a narrower slice of data (3/41
  instead of 41/41).

  The gate is now `if features or features_guid:`, so presence of
  *either* key -- not truthiness of `features` -- decides whether the
  branch runs; `__ApplyFeatures` receives `features or []` so `specs`
  is never `None`. `__ApplyFeatures` itself needed no change: it already
  creates/attaches the `IFsFeatStruc` (GUID-preserving via
  `_CreateWithGuid`) before touching `FeatureSpecsOC`, so an empty specs
  list correctly produces a non-null, zero-spec target struct. The
  type-mismatch guard (source carries feature data, target isn't
  feature-based) now sits inside the widened gate and fires correctly for
  the `FeaturesGuid`-only shape too; a legitimate `PhNCSegments` sync
  (neither key present) still never enters the branch at all.

  New behavioural tests (`TestNaturalClassSyncEmptyFeatureStructPreservation`
  in `tests/operations/test_natural_class_feature_sync.py`) exercise the
  real `ApplySyncableProperties`/`__ApplyFeatures` code -- not just the
  gate expression -- against fakes with `BaseOperations._TransactionCM`/
  `_CreateWithGuid` reduced to trivial stand-ins (no live LCM transaction
  machinery needed). Confirmed 3 of the 4 new tests fail red against the
  reverted 4.5.1 source and pass green against this fix; the 4th is a
  non-regression check that correctly passes under both.

## [4.5.1] - 2026-08-19

> Follow-up to 4.5.0: the fix in that release was dead code against live
> data. No breaking changes.

### Fixed
- **4.5.0's `NaturalClassOperations.GetSyncableProperties`/
  `ApplySyncableProperties` fix never actually fired against a real
  project.** Both gated on `hasattr(nc, "FeaturesOA")` /
  `hasattr(nc, "SegmentsRC")`, mirroring `PhonemeOperations`. That works
  for phonemes because `IPhPhoneme` declares `FeaturesOA` directly, but
  `NaturalClassOperations.GetAll()` (and `Find()`/`Object()`) yield
  objects wrapped by pythonnet under the BASE `IPhNaturalClass`
  interface -- `FeaturesOA` and `SegmentsRC` are declared on the
  concrete subtypes `IPhNCFeatures`/`IPhNCSegments`, and pythonnet's
  attribute visibility follows the static wrapper interface, not the
  runtime CLR type. Both `hasattr` checks were therefore always `False`,
  even for a genuine, populated `PhNCFeatures`/`PhNCSegments` object --
  the entire 4.5.0 capture block was dead code. Verified live against
  `Ngoreme FLEx` (read-only): 0/41 `PhNCFeatures` and 0/7 `PhNCSegments`
  passed either gate, so **neither** `Features`/`FeaturesGuid` **nor**
  `PhonemeGuids` was ever emitted for any class reached via `GetAll()` --
  a strictly worse regression than the original bug, since the
  previously-working `PhonemeGuids` path silently broke too.

  `GetSyncableProperties` and `ApplySyncableProperties` now discriminate
  on the reliable `.ClassName` string (declared on the base interface, so
  always visible) and explicitly cast to `IPhNCFeatures`/`IPhNCSegments`
  before touching a subtype-only member. Re-verified live against
  `Ngoreme FLEx`: 41/41 `PhNCFeatures` now emit `FeaturesGuid` (38/41
  emit `Features`; the other 3 legitimately have an empty
  `FeatureSpecsOC` -- auto-generated placeholder classes for rules with
  no constraints), and 7/7 `PhNCSegments` emit `PhonemeGuids`.

  New behavioural tests (`tests/operations/test_natural_class_feature_sync.py`,
  `TestNaturalClassSyncPythonnetBaseInterfaceView`) exercise the real code
  against a fake object that reproduces pythonnet's base-interface view
  (no `FeaturesOA`/`SegmentsRC` attribute, `.ClassName` set) so the same
  class of bug cannot regress silently again; confirmed these fail
  against the 4.5.0 code and pass against this fix.

## [4.5.0] - 2026-08-19

> Additive fix: closes a silent cross-project data-loss bug for
> feature-based natural classes. No breaking changes.

### Fixed
- **`NaturalClassOperations.GetSyncableProperties` dropped every
  feature-based natural class's `FeaturesOA` constraint bundle.** For an
  `IPhNCFeatures` item -- whose entire reason for existing is its owned
  `FeaturesOA` (an `IFsFeatStruc` of `IFsClosedValue` specs) -- only
  `Name`/`Abbreviation`/`Description`/`PhonemeGuids` were ever captured.
  `ApplySyncableProperties` had no `Features` handling at all (it purely
  delegated to `BaseOperations`). The result: every feature-based natural
  class synced across to a target project with the correct Name and GUID
  but a `null` `FeaturesOA`, so any phonological rule referencing the
  class silently matched nothing -- no error, no warning. Measured on two
  real project pairs: 0/34 and 0/11 `PhNCFeatures` retained their feature
  structure after sync (source had 41/41 and 15/15 respectively).

  Same bug class as `PhonemeOperations` issue #222 (which already closed
  the identical hole for phoneme `FeaturesOA`), never swept to
  `NaturalClassOperations` when #222 landed. `GetSyncableProperties` now
  additionally emits `FeaturesGuid` and `Features` (a list of
  `{"FeatureGuid", "ValueGuid"}` specs) for `IPhNCFeatures` items, and
  `ApplySyncableProperties` rewires those specs against the target
  project's feature system by GUID, creating the owned `IFsFeatStruc`
  (GUID-preserving via `_CreateWithGuid`) when needed. The segment-based
  `IPhNCSegments` / `PhonemeGuids` path is unchanged.

  Unlike the phoneme path (which skips an unresolved feature/value GUID),
  `ApplySyncableProperties` here **raises** `FP_ParameterError` naming the
  missing GUID and the natural class when the target's feature system has
  no matching feature or value. Silence is the exact defect being fixed;
  the fix must not reintroduce it by a different route.

## [4.4.1] - 2026-08-18

> Two production fixes to public methods that were broken outright, plus a
> type-stub correction. No breaking changes.

### Fixed
- **Seven `Duplicate()` methods rejected keyword arguments their own
  docstrings documented.** `AllomorphOperations`, `EtymologyOperations`,
  `NaturalClassOperations`, `WfiGlossOperations` and
  `WfiMorphBundleOperations` raised `TypeError: got an unexpected keyword
  argument 'deep'`; `LexEntryOperations` and `TextOperations` did the same for
  `insert_after`. Five of them already described a `deep` parameter in their
  `Args:` block that the signature never had -- the docstring was the
  published spec and the signature was the defect. Found on the first live run
  of `test_duplicate_operations.py`.

  Harmonised **additively** rather than by imposing one uniform signature.
  `CLAUDE.md`'s canonical shape is `Duplicate(item_or_hvo, deep=True)` with no
  `insert_after`, but most classes have `insert_after`, some genuinely need it
  (ordered owning sequences) and others cannot use it (unordered owning
  collections) -- so no single shape fits. Every `Duplicate()` now accepts
  **both** keywords, and a parameter that is meaningless for its type is
  accepted and documented as ignored. **No existing default and no existing
  behaviour changed**, so this is not a breaking change.

  Where a class already had `insert_after`, `deep=False` is appended -- `False`
  because it honestly describes the existing shallow behaviour. Where a class
  already had `deep`, `insert_after` is added **keyword-only**
  (`deep=True, *, insert_after=True`); the bare `*` is load-bearing, preserving
  positional compatibility for existing `Duplicate(obj, False)` callers.

  Closes #246.

- **The `.pyi` stubs lied about nearly every `Duplicate()`.** The stubs emitted
  one of two fabricated templates -- `(self, obj: Any, deep: bool = True)` or
  the fully untyped `(self, *args: Any, **kwargs: Any)` -- almost universally,
  while the real implementations vary along three independent axes. A caller
  who trusted a stub got a `TypeError`, which is worse than having no stub at
  all. 40 stub lines were rewritten from the real signatures and 4 fabricated
  ones deleted, for classes that define no `Duplicate()` and inherit none
  (`BaseOperations`, `InflectionFeatureOperations`, `LexReferenceOperations`,
  `SegmentOperations`).

  Note for whoever next regenerates stubs: `Duplicate` is wrapped by
  `OperationsMethod.__get__` in `BaseOperations`, so `inspect.signature()`
  reports `(project, *args, **kwargs)` for every one of them. That wrapper is
  where the bogus template came from. **Generate from the AST, not from
  `inspect`.**

- **`ILexEtymology.Source` does not exist in the installed LCM, so every
  etymology source method was broken.** Live reflection confirms the field is
  absent entirely -- `CLAUDE.md` and `docs/API_ISSUES_CATEGORIZED.md`
  "Category 8" were both **wrong** to list it as an `IMultiString`, and are
  corrected here. The real field is `LanguageNotes` (an `IMultiString`); the
  separate `LanguageRS` (a reference sequence onto the Languages list) is a
  distinct concept, not a rename.

  `EtymologyOperations.Create(source=...)`, `GetSource()`, `SetSource()`,
  `GetSyncableProperties()` and `ApplySyncableProperties()` now read and write
  `LanguageNotes`. The public surface is unchanged: `source=`, `GetSource()`,
  `SetSource()` and the `"Source"` dictionary key all keep their names, so no
  caller has to change. `Duplicate()`'s `hasattr(duplicate, "Source")` guard
  could never fire and was therefore **silently dropping the field on every
  duplicate**; it is now an unconditional `LanguageNotes` copy.

  `GetLanguage()` / `SetLanguage()` reference the equally absent `LanguageRA`
  and are deliberately **not** fixed here -- a separate bug, already recorded
  as `xfail`.

- **Two live tests were asserting against the wrong writing system.**
  `test_phonemes.py::TestPhonemeSync` matched a feature value by calling
  `GetAbbreviation(v)` with no explicit writing system, which resolves to the
  *project's* default analysis WS. The `PHON:fPAConsonantal` catalog only ever
  writes `Abbreviation` into `en`, and Sena 3's default analysis WS is `pt`,
  so the lookup was always empty and `next()` raised a bare `StopIteration`.
  The tests now match on the catalog's stable value GUID, following the
  existing pattern in `test_phon_features.py`. This is why the failure looked
  environment-dependent: the same tests pass against Target, whose default
  analysis WS is `en`.

- **`test_pronunciation_form_roundtrip` indexed a set.**
  `GetAllVernacularWSs()` / `GetAllAnalysisWSs()` are documented to return a
  `set`, and the test subscripted the result with `[0]`. It now uses
  `GetDefaultVernacularWS()` / `GetDefaultAnalysisWS()`, which additionally
  match the writing system the preceding `Create()` actually wrote to.

---

## [4.4.0] - 2026-08-18

> **The write path is now transactional.** This release contains a public-API
> default change; read the first entry under **Changed** before upgrading.
> Completes `specs/_archive/closed/write-path-transactions`.

### Added
- **`FLExProject.AbortSession()`.** Task A3. Wraps `IActionHandler.Rollback(0)`
  to discard every uncommitted change made since the session's write envelope
  was opened, then reopens that envelope so the abort is non-terminal,
  repeatable, and safe to call from inside an `except:` block. Reopening is
  required (decision D8): `Rollback` leaves the handler's state machine in
  `ReadyForBeginTask`, which ends the `undoable=False` session envelope, and
  `CloseProject()` unconditionally calls `EndNonUndoableTask()` -- so a
  terminal abort would leave every abort followed by a broken close.

  Guards: a read-only project raises `FP_ReadOnlyError`; nothing open
  (`CurrentDepth == 0`) returns `False` rather than surfacing a raw
  `InvalidOperationException`; and `undoable=True` with a block open raises
  `FP_TransactionError` rather than rolling back underneath the owning
  `UndoableUnitOfWorkHelper`.

  Note that under the new 4.4.0 default this method is a near-no-op by design
  -- see the `OpenProject` entry under **Changed**. It is useful chiefly to
  callers who opt into `undoable=False`.

- **`flexicon.CAPABILITIES`.** Task B4. A module-level `frozenset` of
  capability tokens declaring what this build implements, so consumers such as
  FlexToolsMCP can feature-detect rather than version-sniff. This release ships
  all four tokens of section 3 of the write contract: `ui-injection`,
  `refresh-from-disk`, `per-operation-uow`, and `transaction-rollback`.

  Per decision D7 a token means "this build implements the capability", not
  "it is active in your session" -- two of the four are mode-dependent and
  deliver nothing to a caller who opts out with `undoable=False`. See
  `docs/FLEXTOOLSMCP_WRITE_CONTRACT.md` section 3.

- **`guid=` on three more `Create()` methods.** `Agents.Create()`,
  `ReversalIndexes.Create()`, and `ReversalEntries.Create()` now accept an
  optional trailing `guid=` argument and route through the existing
  `BaseOperations._CreateWithGuid()` helper already used by eight other
  `Create()` methods. This lets a sync/migration tool preserve a source
  project's identity for agents, reversal indexes, and reversal entries
  instead of minting new GUIDs on every run.

  The parameter is trailing and defaults to `None`, so existing positional
  call sites are unaffected, and `guid=None` behaves exactly as before.
  Semantics match the established helper: a malformed GUID string raises
  `FP_ParameterError` before anything is written, and a GUID already in use
  logs a warning and falls back to a newly minted identity rather than
  raising -- the requested GUID is **not** preserved in that case, so callers
  that care must read `.Guid` back. Supplying a `guid` does not weaken any
  existing business rule: `ReversalIndexes.Create()` still raises
  `FP_ParameterError` when the writing system already has an index, and
  `ReversalEntries.Create()` performs no GUID-based deduplication.
  `Agents.Duplicate()` is unchanged and still always mints a new GUID.

### Changed
- **BREAKING (behavioural): `OpenProject(..., undoable=...)` now defaults to
  `True`.** Task DEF of `specs/_archive/closed/write-path-transactions`, gated on decision D3.
  Previously every write-enabled session ran inside a single session-long
  `BeginNonUndoableTask()` envelope in which nothing rolled back: an exception
  raised mid-operation left every mutation applied before the failure sitting
  in the cache, to be written to disk by the next
  `SaveChanges()`/`CloseProject()` (#236). Under the new default each write
  runs inside its own named, nesting-aware LCM unit of work, so an exception
  escaping an operation reverts that operation, and the operation appears in
  FLEx's Ctrl+Z menu under its own label.

  No signature or call-site change is required. What changes underneath a
  caller who passes only `writeEnabled=True`:

  - Failed operations no longer leave partial writes behind.
  - Writes appear individually on the FLEx undo stack rather than not at all.
  - `AbortSession()` becomes a near-no-op: it returns `False` between
    operations and raises `FP_TransactionError` inside one (decision D8),
    because per-operation rollback covers the same ground. Callers relying on
    it to discard a whole partial batch must now pass `undoable=False`
    explicitly, or restructure around per-operation rollback.
  - `CustomFieldOperations.CreateField()` still always raises
    `FP_TransactionError`, but now for the other of its two reasons. Its
    `CurrentDepth > 0` guard no longer fires (the old session envelope held
    that depth at 1 all session; between operations it is now 0), so calls
    fall through to the unimplemented-no-UoW-path raise instead. Callers
    matching on the message text will see a different one; the behaviour
    (no custom field is created) is unchanged.
  - Nested blocks **join** the enclosing unit of work rather than opening an
    independent one. Catching an exception from an inner block while still
    inside the outer block therefore commits the inner block's partial
    writes -- see `docs/EXCEPTION_HANDLING.md`.

  To keep the previous behaviour, pass `undoable=False` explicitly. That path
  is retained, still warns once per `OpenProject()` call, and must not be used
  when the project may be open in FLEx or another process (D3).

  If your own code writes through the LCM **directly** rather than through a
  wrapper method (`agent.SetEvaluation(...)`, `sense.Source = ...`), it now
  needs its own `with project.UndoableOperation("..."):` block. Those writes
  used to be covered for free by the session envelope; under the new default
  nothing is open between operations and an unbracketed raw write raises
  `InvalidOperationException: Not in the right state to register a change.`

### Fixed
- **CRITICAL: every write under `undoable=True` was silently discarded.**
  Decision D9. `UndoableUnitOfWorkHelper.RollBack` is declared
  `{private get; set;}`, so pythonnet synthesizes no property for it and
  surfaces only `set_RollBack`. The assignment form `helper.RollBack = False`
  therefore does **not** raise -- pythonnet accepts it as a plain Python
  attribute on the wrapper object while the real .NET field keeps its
  constructor default of `True`. `Dispose()` consequently rolled back *every*
  unit of work, successful ones included, so under `undoable=True` no write
  ever reached the project. Both call sites now use `set_RollBack(...)`.

  This was invisible offline, because the test doubles had encoded the same
  bug: 30 tests passed against code that destroyed all data live. Both doubles
  now raise on the assignment form, and a source-level guard keeps the
  assignment form from reappearing.

- **`_NestingAwareTransaction` rewritten on `UndoableUnitOfWorkHelper`**
  (#233, #234). The hand-rolled `_transaction_depth` counter is deleted
  outright; every `__enter__` now asks liblcm's own
  `ActionHandlerAccessor.CurrentDepth`, following
  `UndoableUnitOfWorkHelper.DoUsingNewOrCurrentUOW`'s join-or-open idiom
  verbatim. The `undoable=True` phase constructs `UndoableUnitOfWorkHelper`
  directly and is genuinely rollback-capable; the `undoable=False` phase is
  unchanged. All 174 `with self._TransactionCM(...)` call sites keep working
  unedited.

  `_FLExUndoableOperation` is rewritten on the same idiom, since it shared the
  one-argument `BeginUndoTask` call that was #233 -- that method needs both
  undo *and* redo text, not a single label. `FLExProject._GetUndoRedoAPI`, the
  discovery layer that produced the bad call, is deleted.

- **`FLExProject.Undo()` / `Redo()` no longer reference a non-existent
  attribute** (#235). Both now read `LcmCache.ActionHandlerAccessor` -- the old
  `self.project.UndoStack` did not exist at all -- and both gate on
  `CanUndo()` / `CanRedo()`, since calling into an empty stack throws rather
  than returning a status. The dead `if undo_stack is None` / `else` branches
  are removed.

  **Scope caveat, now stated in both docstrings:** liblcm's undo stack lives in
  RAM and is never serialized into `.fwdata`, so undo/redo is in-process only.
  A reopened project always starts with `CanUndo()` returning `False`.

- **Writes now persist across `CloseProject()` under `undoable=True`** (#237),
  covered by a live-project test on the Target (task B2t).

- **47 mutation sites that were running outside any unit of work are now
  bracketed.** Found by the DEF default flip, which turned a latent gap into a
  visible failure. They were missed by the original 295-site sweep because its
  scanner recognised a mutation only as a call from a hardcoded name list or an
  assignment to a property ending `RA`/`OA`/`OS`/`RS`. Three classes fell
  outside both:

  - **43 unsuffixed scalar property writes** across 22 files — `Senses.SetSource`,
    `SetScientificName`, `SetImportResidue`, `LexEntry.SetHomographNumber`,
    `SetDoNotUseForParsing`, `SetExcludeAsHeadword`, `WritingSystems.SetFontName`
    / `SetFontSize` / `SetRightToLeft`, `Wordforms.SetSpellingStatus`,
    `Segments.SetBaselineText` / `ReparseParagraph` / `SetIsLabel`,
    `Texts.SetIsTranslated`, and others. ITsString, Unicode, bool, int and
    GenDate properties carry no ownership suffix, so none of them ever counted.
  - **3 `ISilDataAccess` scalar setters** — `FLExProject.LexiconSetFieldInteger`,
    `LexiconSetListFieldSingle`, `LexiconClearListFieldSingle`
    (`SetInt` / `SetObjProp`).
  - **1 LCM domain mutator** — `WfiAnalyses.SetApprovalStatus`, which reaches
    `ICmAgent.SetEvaluation`.

  Under `undoable=False` these were invisible (the session envelope covered
  them); under the new default each raised
  `InvalidOperationException: Not in the right state to register a change.`
  The mutation scanner now recognises all three shapes, so the guard measures
  the codebase rather than its own name list.

- **`BaseOperations.ApplySyncableProperties` now runs inside a unit of work.**
  Its writes live in a module-level helper, so no per-method sweep reached
  them. The whole property loop is bracketed as one unit, so a sync that fails
  partway cannot leave the target item half-updated.

- **`project.Senses.GetPartOfSpeechObject()` no longer returns `None` for every
  sense.** The method read `getattr(msa, "PartOfSpeechRA", None)` off the base
  `IMoMorphSynAnalysis` interface, where that property is not declared, so it
  silently returned `None` even for ordinary stem and inflectional senses with
  a perfectly valid part of speech. It now delegates to `get_pos_from_msa()`,
  which casts to the concrete MSA subtype first: `MoStemMsa`, `MoInflAffMsa`,
  `MoDerivAffMsa`, and `MoUnclassifiedAffixMsa` all now return their POS
  correctly. For `MoDerivAffMsa`, the value returned is the output category
  (`ToPartOfSpeechRA`), matching what `SetPartOfSpeech()` already writes for
  that subtype (#87 precedent), so get/set round-trips as expected. A sense
  with no MSA still returns `None` silently (unchanged contract); a sense
  whose MSA has an unrecognized `ClassName` now returns `None` and logs a
  warning naming the sense `Hvo` and the `ClassName`, so that gap is
  discoverable rather than indistinguishable from "no POS set" (#232).
  `GetPartOfSpeech()` (the string getter, which uses `InterlinearAbbr`) was
  not affected and is unchanged -- `InterlinearAbbr` is declared on the base
  interface.

- **The offline test suite is green again: 117 failures and 17 errors down to
  zero.** All of it was fallout from the `flexlibs2` -> `flexicon` rename plus
  two mismarked test modules; no production behaviour was at fault except where
  noted below.

  - **Source-inspection tests were silently vacuous.** Roughly thirty tests
    across nine files `read_text()` a source file and assert on its contents,
    but still named `flexlibs2/code/...`. Where the path was a single file they
    died with `FileNotFoundError`; where it was an `rglob` root they passed by
    iterating zero files, which is worse. All are repointed at `flexicon/code`.
    Two of them then reported genuine false positives on first real execution
    and were repaired, not deleted: the factory/`GetService` guard now exempts
    a shared helper handed an already-resolved `factory`, and the LCM
    collection-method regex no longer matches the all-caps `POS` facade
    attribute merely because it ends in the letters "OS".
  - **Two modules opened live FLEx projects without the
    `requires_live_project` marker**, so they ran under the offline selector
    and crashed `FLExInitialize` with a Windows access violation --
    `flexicon/sync/tests/test_duplicate_operations.py` (86 of the failures, on
    Sena 3) and `flexicon/tests/test_CustomFields.py`. Both are now marked.
    `test_duplicate_operations.py`'s `tearDownModule()` also called
    `FLExCleanup()` without importing it, which would have raised `NameError`
    on its first successful live run.
  - **Mock-fidelity bugs in the sync test doubles.** A bare `Mock()`
    auto-vivifies any attribute, which defeats the `hasattr()` checks in
    `sync/validation.py` and `sync/diff.py` that exist precisely to detect
    "this LCM object does not have this attribute" -- so the code went on to
    `len()` and iterate Mocks it had never been given values for. The doubles
    now stub the attributes each code path touches and use `spec=` where the
    real operations class has a narrower surface.

- **Ten `Duplicate()` and related crashes fixed, all of the same shape.** Marking
  `flexicon/sync/tests/test_duplicate_operations.py` as a live test made it
  execute for the first time in a long while, and it went from 69 failed / 27
  passed / 16 errors to **112 passed, 0 failed, 0 errors** against a restored
  Sena 3. Almost every failure was `CLAUDE.md`'s "Category 8" trap -- a property
  declared on a *concrete* LCM type being read off a *base* interface -- or a
  field that has since moved or vanished:

  - `AllomorphOperations.Duplicate()` read `PhoneEnvRC` off base `IMoForm`; now
    casts to the concrete `IMoStemAllomorph` / `IMoAffixAllomorph` first.
  - `ParagraphOperations.__GetParagraphObject()` cast to `IStTxtPara` on its HVO
    branch but returned the raw `IStPara` unchanged on its already-an-object
    branch. The two branches now agree, which alone fixed most of the
    paragraph and text failures.
  - `NaturalClassOperations.Duplicate()` read `SegmentsRC` off base
    `IPhNaturalClass`; now casts to `IPhNCSegments`.
  - `WfiGlossOperations.Duplicate()` did not cast its owner to `IWfiAnalysis`,
    though `Delete()` in the same class already did.
  - `PhonemeOperations.Duplicate()` (`BasicIPASymbol`) and
    `LexSenseOperations.__copy_sense_content()` (`ILexExampleSentence.Reference`)
    called `.CopyAlternatives()` on fields that are single-writing-system
    `ITsString`, not `IMultiString`. Both now reference-share the immutable
    `ITsString`, matching the pattern this codebase already uses for
    `Source` / `ScientificName` / `ImportResidue` (#31, #93). **`Senses.Duplicate(deep=True)`
    was raising `AttributeError` for any sense carrying an example sentence.**
  - `WfiAnalysisOperations.Duplicate()` and `WordformOperations`' deep-copy loops
    referenced `IWfiMorphBundle.Gloss`, which does not exist.
    `WfiMorphBundleOperations.Duplicate()` already carried this fix; these were
    the missed sibling sites.
  - `NoteOperations`: `Source` is now `SourceRA` (a reference, not text);
    `Create()` raised `NullReferenceException` for any owner without
    `AnnotationsOC` and now falls back to the language project's collection;
    and `Delete()` double-deleted, because removing an object from an owning
    collection already deletes it.
  - `LexEntryOperations.Duplicate()` passed `create_blank_sense=(not deep)`,
    so a *shallow* duplicate acquired a spurious blank sense -- contradicting
    the method's own documented example.
  - `lcm_casting.py` gains `LangProject` in its ClassName-to-interface registry.

- **`ILexEtymology.Source` does not exist in the installed LCM.** Confirmed by
  live reflection. `EtymologyOperations.Duplicate()` now guards the copy with
  `hasattr` rather than guessing at a replacement field. Note that `GetSource()`,
  `SetSource()` and `Create()` on the same class are broken by the same missing
  field and are **not** fixed here -- and that `CLAUDE.md` and
  `docs/API_ISSUES_CATEGORIZED.md` Category 8 are stale on this point, both
  still listing `Source` as an `IMultiString` on `ILexEtymology`.

- **`SelectiveImport._exists_in_target()` no longer propagates unexpected
  lookup failures.** It caught only `(AttributeError, KeyError)` while every
  other `except` in the same file catches broad `Exception` and logs. A
  `project.Object(guid)` lookup goes through pythonnet into the live LCM and
  can raise other types (malformed GUID, backend errors); this is a boolean
  existence check, so any failure now means "not found" and is logged, rather
  than aborting the caller's candidate scan.

### Known limitations

Stated rather than papered over:

- **A single whole-suite live run has never completed, in either mode.** It
  hangs at the same point on the unmodified pre-4.4.0 tree, so it is
  pre-existing and not caused by this work -- but "the entire live suite is
  green in one process" is not a claim this release makes. Running the suite
  one file at a time completes cleanly and is the supported way to execute it.
- **The broad live suite still runs `undoable=False` by design** (decision
  D12), so continuous coverage of the new default rests on the DEF-COV suite
  plus the module-scoped fixtures that pin no mode.
- **`SaveChanges()` cannot succeed under `undoable=False`,** and the failed
  save also rolls back the session's uncommitted work. Pinned by
  `TestSaveChangesIsUnusableInThisMode`, which asserts the current broken
  behaviour and must be inverted when it is fixed.
- **`ReversalIndexOperations.Create()` stores an int writing-system handle as a
  stringified int,** breaking the entry path's own writing-system resolution.
  Pre-existing, surfaced incidentally by the `guid=` work, and sidestepped in
  the tests with an explicit `wsHandle=`.
- **`Duplicate()` signatures are inconsistent across the codebase,** and the
  `.pyi` stubs are wrong about nearly all of them. The stub generator emits
  `(obj, deep: bool = True)` or a fully untyped `(*args, **kwargs)`, while the
  real implementations vary in whether they take `insert_after`, whether they
  take `deep`, and what those default to. A caller trusting a stub can get a
  `TypeError`. Catalogued in `reports/audit/duplicate-signature-audit.md`; no
  signature was changed, because harmonising them is a breaking API change that
  deserves its own deliberate release.
- **Only `LexSenseOperations` was live-verified against every branch of its
  duplicate path.** The other operations classes in the sweep above were
  verified by the `test_duplicate_operations.py` suite, which does not exercise
  every field of every type.
- **`TextOperations` calls `IText.Source.CopyAlternatives()`,** but the field
  table says the real `Source` lives on `IStText`, not `IText`. Possibly a
  silent no-op rather than a crash. Flagged, not touched.
- **`flexicon/tests/test_CustomFields.py` needs a `__flexlibs_testing`
  project** that is not part of either checked-in fixture project. It is now
  correctly gated behind `requires_live_project`, and skips rather than
  crashing where that project is absent.

---

## [4.3.1] - 2026-08-13

### Fixed
- **`project.Agents.GetVersion()` / `SetVersion()` no longer treat
  `ICmAgent.Version` as multilingual.** `Version` is a monolingual `Unicode`
  property in the LCM model (unlike `ICmAgent.Name`, which is `MultiUnicode`),
  so pythonnet surfaces it as a plain Python `str`. Both accessors routed it
  through `get_String()` / `set_String()` / `TsStringUtils.MakeString()`,
  raising `AttributeError: 'str' object has no attribute 'get_String'` on
  every call and leaving parser-agent versions unreadable and unwritable.
  `GetVersion` now returns `agent.Version or ""` and `SetVersion` assigns
  `agent.Version` directly.

### Changed
- The `wsHandle` parameter on `Agents.GetVersion()` / `Agents.SetVersion()` is
  now accepted but **ignored**, and documented as such. It is retained for
  signature compatibility only -- a monolingual property has no
  per-writing-system alternative to select. No caller changes are required.

---

## [4.3.0] - 2026-07-22

### Added
- **`SegmentOperations` `AnalysesRS` write API**: new `SetAnalysis`,
  `ReplaceAnalysis`, `InsertAnalysis`, `AppendAnalysis`, and `RemoveAnalysis`
  methods on `ISegment.AnalysesRS`, bringing segment-level analysis-list
  mutation in line with the existing `SetFreeTranslation` support (#215).
- **`project.MSA.RemoveOrphaned(entry=None, progress=None)`**: project-wide
  `WfiMorphBundle`-aware MSA orphan cleanup. Returns a structured
  `RemoveOrphanedResult` describing what was removed, scoped to a single
  entry when `entry` is supplied (#206).

### Fixed
- **`LCMObjectWrapper` exposes `lcm_object` / `AsICmObject()`** so wrapper
  objects returned by the API can be cast back to LCM interfaces from user
  scripts; fixes a runtime crash that occurred when user code attempted to
  cast a wrapper directly (#199).
- **`.pyi` stub `GetAll`/`GetAll*` return annotations** across ~40 Operations
  stub files no longer collapse to a blanket `Iterator[Any]`. Each method is
  now annotated with the concrete behavioral-collection shape it actually
  returns per `docs/getall-contract.md`: `EnumerableWrapper[T]`, `list[T]`
  (spelled `List[Any]` for stub compatibility), or a `SmartCollection[T]`
  subtype (`RuleCollection`, `CompoundRuleCollection`,
  `AffixTemplateCollection`, `AllomorphCollection`). `BaseOperations.pyi` now
  declares `EnumerableWrapper` as a proper `Generic[T]` stub class with typed
  `__iter__`/`__len__`/`__getitem__`/`Count`, instead of leaving it
  unshadowed-but-untyped. `BaseOperations.GetAll`'s own declared return type
  changed from `Iterator[Any]` to `Any` -- none of the three real shapes is
  an `Iterator` (no `__next__`), so `Iterator[Any]` at the base would make
  every subclass override an LSP violation under a strict checker.
- **Stale/orphaned `.pyi` paths.** `AllomorphOperations.pyi`,
  `FilterOperations.pyi`, and `MediaOperations.pyi` were shadow-stubbed at
  their pre-refactor locations (`Grammar/`, `TextsWords/`) which no longer
  match the real modules (`Lexicon/`, `Shared/`); a type checker resolving
  those modules got no stub coverage at all. Relocated to match the real
  module paths.
- **Fabricated `GetAll`/`GetAll*` overrides removed or corrected** for
  classes whose stub asserted a per-class `GetAll` override that does not
  exist in the runtime implementation (`InflectionFeatureOperations`,
  `ProjectSettingsOperations`, `PossibilityListOperations`,
  `CheckOperations`, `CustomFieldOperations`, `DiscourseOperations`) --
  these either inherit `GetAll` from a base class or only define a
  `GetAll*`-named sibling method. Also dropped `LexEntryOperations.pyi`'s
  fabricated `GetAllomorphs` stub method, which does not exist in
  `LexEntryOperations.py`.
- **Missing `GetAll*` sibling methods added to stubs** (previously absent
  entirely, so any call site fell through the class's blanket
  `__getattr__ -> Any`): `GetAllCompoundRules`, `GetAllAffixTemplates`,
  `GetAllAffixTemplatesForPOS`, `GetAllAdhocCoProhibitions`,
  `GetAllByMorphType`, `GetAllSenses` (both `LexEntryOperations` and
  `LexSenseOperations`), `GetAllTypes` (`LexReferenceOperations` and
  `VariantOperations`), `GetAllLists`, `GetAllRecordTypes`,
  `GetAllStatuses`, `GetAllCheckTypes`, `GetAllFields`, `GetAllCharts`,
  `GetAllForms`, `GetAllWithStatus`, `GetAllUnapproved`, `GetAllByType`.
  Each now has the real method's parameter signature (positional args and
  defaults) instead of a blanket `*args: Any, **kwargs: Any`, resolving the
  pre-existing signature drift noted as a prerequisite in the original T10
  assessment.
- **`MediaOperations.GetAll`** now enumerates `ICmFileRepository` directly
  instead of the incorrect `ICmObjectRepository` cast, and its docstring now
  states the caveat that repository enumeration returns every `ICmFile` in
  the database (pronunciation media, external-link files, orphans included),
  which is broader than walking `LangProject.MediaOC`/`PicturesOC` folders.
- **`AgentOperations.GetAll`** now carries the `@OperationsMethod` decorator
  it was missing, matching every other `GetAll` in the codebase.
- **`TranslationTypeOperations.GetSegmentsWithType`** now raises
  `NotImplementedError` instead of silently returning `None`. `ISegment`
  translations have no typed link to a translation-type possibility the way
  text-level translations do, so the method could never do what its name
  promised; it now fails loudly and points callers at `GetTextsWithType()`.

### Deferred (documented, not fixed in this pass)
- Three whole Operations packages (`Discourse/`, `Reversal/`, `Scripture/`)
  have **no `.pyi` stubs at all** -- a pre-existing gap outside this issue's
  scope (adding a new stub tree, not reconciling an existing one).
- The non-`GetAll` methods on every stub (`Find`, `Create`, `Delete`, etc.)
  still use the blanket `*args: Any, **kwargs: Any -> Any`/`__getattr__`
  pattern; only `GetAll`/`GetAll*` methods were reconciled in this pass, per
  the issue's stated scope.

### Changed
- **Build:** the package version is now a single source of truth. `pyproject.toml`
  declares `dynamic = ["version"]` and reads it from the `flexicon.version`
  attribute via `[tool.setuptools.dynamic]`, so the distribution version and the
  runtime `flexicon.version` can no longer diverge (the root cause of the 4.2.0
  stale-version issue). Requires `setuptools>=77` (already pinned in
  `[build-system]`).

### Docs
- **`GetAll`/`GetAll*` collection-return contract**: standardized ~51
  docstrings across ~50 `flexicon/code/**/*Operations.py` files to a
  consistent `Returns:\n    <ContainerType>[<Element>]: ...` form, dropping
  `Yields:` generator-style wording (the `@wrap_enumerable` decorator always
  converts generator bodies to a re-iterable `EnumerableWrapper` before the
  caller sees them, so `Yields:` misdescribed the actual contract).
  `BaseOperations.wrap_enumerable`'s docstring gains a "Behavioral
  collection contract" paragraph explaining the three concrete return
  shapes (`EnumerableWrapper[T]`, `list[T]`, `SmartCollection[T]`
  subtypes) and the loop/`len()`/index/re-iterate guarantee they all
  satisfy. New `docs/getall-contract.md` documents the full guarantee;
  `README.rst` links to it.

---

## [4.2.1]

### Fixed
- **Runtime version string:** bumped the `flexicon.version` attribute in
  `flexicon/__init__.py`, which was left at `4.1.2` during the 4.2.0 cut so
  the published 4.2.0 wheel reported a stale runtime version. Now matches the
  distribution version.

---

## [4.2.0]

### Added
- **`MsaFactoryOperations.CreateStem` / `CreateUnclassifiedAffix`** now
  accept `pos=None` for a category-less stem or unclassified-affix MSA
  (a valid, blank-category-cell FLEx state), mirroring the existing
  `CreateDerivAff` `to_pos=None` precedent. Unblocks cross-project
  transfer of category-less MSAs (9c04ab8).

### Fixed
- **`MsaFactoryOperations.CreateInflAff`** accepts `pos=None` for a
  category-less inflectional affix, matching `CreateStem` /
  `CreateUnclassifiedAffix` (6f316b3).
- **Morph-type classification** unified into a single shared module
  (`Shared/morph_type_utils.py`); `LexEntryOperations`,
  `AllomorphOperations`, and `LexSenseOperations` no longer each carry
  independently drifting stem/affix GUID sets. Fixes a silent logical
  inversion in `LexSenseOperations.__EntryHasAffixMorphType`'s GUID set.
  `MorphRuleOperations.Duplicate` now defaults `deep=True`, matching the
  LexEntry/Text family (#203, #213, #214).
- **`wrap_enumerable`** now catches bare Python iterators/generators (not
  just raw C# `IEnumerable`), so `GetAll()`/`GetAnalyses()`-style methods
  across ~20 Operations classes reliably return a subscriptable,
  `len()`-able collection instead of raising `TypeError` on `entries[0]`
  or `len(entries)` (#201).
- **`MediaOperations.Create`** now owns a new `CmFile` in the appropriate
  `CmFolder` before setting `InternalPath`, fixing a
  `NullReferenceException` that made the add-a-picture/media surface
  (`AddPicture`, `CopyToProject`, `Create`, `AddMediaFile`) unusable.
  `CopyToProject`'s `LinkedFilesRootDir` guard now reads from `ILangProject`
  instead of the `LcmCache` (#226).
- **`GetCustomFieldValue`** on a bare `ITsMultiString` (no
  `BestAnalysisVernacularAlternative` accessor) now resolves the best
  alternative by writing-system priority instead of failing (#224).
  Transaction entry no longer logs a misleading "NoneType is not
  callable" warning when the LCM `Mark` API is unavailable; it logs at
  debug level and proceeds without rollback capability (#221).
- **`BaseOperations._ValidateParam`** guards against stale/deleted LCM
  objects (`IsValidObject is False`), raising `FP_ParameterError` naming
  the parameter instead of an opaque `NullReferenceException` deep
  inside LCM (#205).
- **`SegmentOperations.GetAnalyses`** / `WfiGlossOperations` — polymorphic
  `IAnalysis` tokens (`IWfiWordform` / `IWfiAnalysis` / `IWfiGloss` /
  `IPunctuationForm`) are now resolved by `ClassName` rather than
  `isinstance`, which is unreliable against base-typed LCM refs. Adds
  `SegmentOperations.GetGloss`, `WfiAnalysisOperations.GetCategoryAbbrev`,
  and `GetMorphemeBundles` polymorphic helpers (#212).

### Changed
- **`FLExProject`** singular/plural accessor aliases (e.g.
  `InflectionFeature`/`InflectionFeatures`) are now generated from a
  single table (`_op_aliases.py`, 58 aliases) instead of ~10 hand-written
  properties, closing the gap where a guessed accessor name raised
  `AttributeError`. All previously hand-written aliases are preserved;
  each now emits a `DeprecationWarning` naming the canonical accessor
  (#200).

---

## [4.1.2]

### Fixed
- **Grammar sync:** hardened `Phoneme` synchronization and corrected
  `GetSyncableProperties` in `Phoneme`/`Environment` to distinguish mono
  `ITsString` fields from multi-string fields, preventing type-mismatch errors
  during sync (#222).

### Added
- Syncable-properties support for `PhonFeatures`.

### Changed
- Documentation build pipeline updates: Sphinx configuration, `make.bat`, a
  gh-pages publish workflow on the self-hosted FieldWorks runner, and
  Context7-scoped docs.

---

## [4.1.0]

### Changed
- **Renamed the library from `flexlibs2` to `flexicon`** (distribution name on
  PyPI: `pyflexicon`). flexicon is now maintained as an independent successor
  to cdfarrow/flexlibs rather than a fork; it no longer tracks the upstream
  codebase. Original LGPL-2.1 attribution (Craig Farrow) is retained in
  `LICENSE.txt` / `NOTICE`.
- Packaging consolidated to a single `pyproject.toml` (removed `setup.cfg`);
  corrected the license metadata from `GPL-2.0-or-later` to the actual
  `LGPL-2.1-or-later`.

### Added
- `flexlibs2` compatibility alias: `import flexlibs2` (and deep submodule
  imports such as `flexlibs2.code.lcm_casting`) transparently resolve to the
  identical `flexicon` objects via a meta-path finder, so existing FlexTools /
  FlexTrans scripts keep working. Emits a `DeprecationWarning`.

### Deprecated
- The `flexlibs2` import alias is deprecated and will be **removed in v5.0.0**.
  Update imports to `flexicon`.

---

## [4.0.1] - 2026-06-30

### Fixed

- **`LexEntryOperations.GetComplexFormsNotSubentries`** — none-guard the
  `sense.OwnerOfClass(LexEntryTags.kClassId)` cast. When `OwnerOfClass`
  returns `None` (orphaned sense or test-double context), the unconditional
  `ILexEntry()` cast raised `TypeError`; now returns an empty result,
  mirroring the safer cast pattern already used elsewhere in that file.
  (66b8eb3)

- **`sync/tests/test_base_operations.py`** — corrected a stale import from
  the nonexistent `flexlibs2.flexlibs` module (v1 leftover). The bad import
  raised `ModuleNotFoundError` at collection time and aborted the entire
  pytest session. Corrected to import from the package root `flexlibs2`.
  (742b9b4)

- **`SemanticDomainOperations.GetSubdomains`** — yield `ICmSemanticDomain`
  (typed cast) instead of the base `ICmPossibility` object, for both the
  fast path and the recursive walk.

- **`LocationOperations.GetSublocations`** — yield `ICmLocation` (typed
  cast) for both fast path and recursive walk.

- **`InflectionFeatureOperations.InflectionClassGetAll`** — yield
  `IMoInflClass` (typed cast) instead of the raw base-interface object.
  These three close the Category 5 cast-on-yield gaps. (92762fa)

- **`ProjectSettingsOperations`** — added LCM-backed accessors:
  `GetProjectGuid`, `GetProjectDescription`, `GetExternalLink`,
  `GetAnalysisWritingSystem`, `GetVernacularWritingSystem`. Both WS getters
  return `None` safely when `project.lp` is unavailable. (92762fa, fd156ee)

- **`ReversalIndexEntryOperations.__GetEntryWS`** — raises
  `FP_ParameterError` (naming `entry.Hvo`) when `entry.ReversalIndex` is
  `None`, replacing the `NullReferenceException` that previously surfaced
  during reversal cleanup of orphaned or cascade-deleted entries
  (Category 7). (fd156ee)

### Tests

- **Grammar live tests** (phon-feature, natural-class, phon-rule) refactored
  as self-restoring round-trips. Removed top-of-test pre-clean calls that
  masked incremental failures; each test now follows create -> assert ->
  delete -> assert-gone so a failed test leaves evidence rather than being
  silently swept. 18 tests verified to pass twice back-to-back without a
  DB restore in between. (ddbfe3c)

### Docs

- **`docs/API_ISSUES_CATEGORIZED.md`**: Category 5 marked RESOLVED;
  Category 4 / ProjectSettings table updated to reflect new accessors;
  Category 7 reversal NullReferenceException entry updated with the
  `__GetEntryWS` null-guard fix; additional latent-gap notes added to
  Category 3. (a1d4bb3, 57ed7a0)

---

## [4.0.0] - 2026-06-23

### Changed (Breaking)

- **`flat=` parameter renamed to `recursive=` (inverted semantics) on every hierarchical-list `GetAll()` accessor.** Collection queries default to `recursive=True` (returns every descendant). Passing `flat=` raises `TypeError`. Affected modules:
  - `POSOperations.GetAll`, `LexSenseOperations.GetAll`, `SemanticDomainOperations.GetAll`,
    `AnthropologyOperations.GetAll`, `LocationOperations.GetAll`,
    `PublicationOperations.GetAll`, `PossibilityListOperations.GetAll`,
    plus the inline `GetSubcategories` / `GetSubdomains` / `GetSubitems` helpers.
  - `FLExProject.GetAllSemanticDomains` now also raises `TypeError` on `flat=` (the one-release deprecation shim has been removed).
- **`include_subcategories=` parameter renamed to `recursive=`** on `LexEntryOperations.GetAvailableMorphTypes`. Same semantics, more consistent naming.
- **Counting queries default to `recursive=False`** (FLEx UI parity). `POSOperations.GetEntryCount` was briefly flipped to `recursive=True` in d423e83 and reverted by #101 to match every count column in FLEx's UI (Categories tool, Lexicon Browse, Tools > Statistics — all direct-tag only). `SemanticDomainOperations.GetSenseCount` now accepts the same `recursive=` parameter (default `False`), so caller code looks identical across all `Get*Count` methods. Pass `recursive=True` when you actually want the descendant roll-up.

### Fixed

#### LCM Owner Typing — Pattern A Sweep (2026-05-30)

- **14 raw `Owner` return sites converted to typed casts** across 10 files in
  the Lexicon and TextsWords modules. Untyped `Owner` references silently
  produced wrong parent relationships in `Duplicate` operations and returned
  objects that callers could not navigate without manual casting. All 14 sites
  now cast to the correct interface (e.g. `ILexEntry(obj.Owner)`,
  `ILexSense(obj.Owner)`). (closes #166, closes #168, closes #159)
  - Affected: ExampleOperations, VariantOperations, PronunciationOperations,
    LexReferenceOperations, LexSenseOperations, WfiAnalysisOperations,
    WfiGlossOperations, WfiMorphBundleOperations, SegmentOperations,
    ParagraphOperations

#### API Documentation — Category 8 Correction (2026-05-30)

- **`docs/API_ISSUES_CATEGORIZED.md` Category 8 corrected.** The `Source` field
  row previously listed `ICmBaseAnnotation` as the owner; the field actually
  lives on `IStText`. The stale `ICmBaseAnnotation.Source` is unused dead
  interface; any code relying on it would silently return nothing. Row updated
  to reflect the correct `IStText.Source` owner. (closes #173)
- **`ISegment.BaselineText` entry added** to Category 8. Documents that this is
  an `ITsString` single-WS read-only computed property (backed by
  `IStTxtPara.Contents`) and that writing must go through the
  `Contents`/`ContentsSideEffects`/`AnalysisAdjuster` chain, not direct segment
  assignment.

#### SegmentOperations BaselineText — Partial Fix (2026-05-30, refs #172)

- **`SetBaselineText` write idiom corrected.** Was attempting direct segment
  mutation; now uses `para.Contents.GetBldr().ReplaceTsString(begin, end,
  new_run)` + `para.Contents = bldr.GetString()`, which fires
  `ContentsSideEffects` and lets `AnalysisAdjuster.AdjustAnalysis` maintain
  segment consistency.
- **`GetSyncableProperties` BaselineText read corrected.** Was calling
  `GetMultiStringDict` on an `ITsString` (type mismatch). Now reads the WS
  handle via `bt.get_Properties(0).GetIntPropValues(1, 0)[0]`, verified against
  a live Sena 3 project.
- **Defensive `None` guard** added in `SetBaselineText`; raises
  `FP_ParameterError` on null paragraph.
- **`DeprecationWarning` silenced** in three `SplitSegment`/`MergeSegments`
  internal callers that were passing a deprecated `ws` argument to
  `GetBaselineText`.
- 7 new regression tests (`TestGetSyncablePropertiesBaselineText`) added to
  `tests/test_segment_baseline_text.py`.
- Note: 5 entangled methods (Create, Duplicate, SplitSegment, MergeSegments,
  RebuildSegments) still manually mutate `SegmentsOS`; these require
  architectural rework tracked at #174. **#172 remains open.**

---

## [3.0.0] - 2026-04-07

### Breaking Changes

#### Reversal API Removed (GROUP 6)
- **`project.Reversal` API entirely removed** — 1,343 LOC deleted.
  Migrate to `project.ReversalIndexes` and `project.ReversalEntries`.
  See [docs/REVERSAL_API_MIGRATION.md](docs/REVERSAL_API_MIGRATION.md) for the full per-method table and code examples.
  - `project.Reversal.GetAllIndexes()` → `project.ReversalIndexes.GetAll()`
  - `project.Reversal.GetAll(index)` → `project.ReversalEntries.GetAll(index)`
  - `project.Reversal.GetForm(entry)` → `project.ReversalEntries.GetForm(entry)`
  - `project.Reversal.SetForm(entry, text)` → `project.ReversalEntries.SetForm(entry, text)`
  - `project.Reversal.Create(index, form, ws)` → `project.ReversalEntries.Create(index, form, ws)`

#### Lists Consolidation (GROUP 8)
- **`AgentOperations`, `PublicationOperations`, `TranslationTypeOperations`, and `OverlayOperations`
  now inherit from `PossibilityItemOperations`** instead of duplicating CRUD methods.
  Most caller code is unchanged; see [docs/RELEASE_v3_0_0.md](docs/RELEASE_v3_0_0.md) for full details.
  Known follow-up issues: `AgentOperations` (#54) and `OverlayOperations` (#149) have partial
  parent-class fit problems; some inherited methods may not function correctly.

### Changed
- Net -3,686 LOC since v2.4.0 (6,583 deletions, 2,897 additions) from deprecated-code removal.

---

## [2.4.0] - 2026-03-22

### Added

#### Transaction & Undo/Redo Framework (MAJOR)
- **Safe Transaction Rollback** - Phase 1 implementation for safe undo/redo operations
  - Automatic transaction state tracking
  - Rollback recovery for failed operations
  - Integration with FieldWorks LCM transactions
  - Comprehensive testing guide in docs/TESTING_UNDO_REDO.md

#### Security Enhancements
- **Write-Enable Guards** - 7 untagged mutating methods now protected
  - Prevents accidental modifications in read-only mode
  - `_EnsureWriteEnabled()` guards on all mutation points
  - Protects data integrity across all Operations classes

#### Pre-commit Hooks & Quality Control
- Custom decorator validator prevents duplicate decorators
- Black code formatting enforcement
- Flake8 linting (unused imports, complexity)
- Detect-secrets for credential detection
- Setup documentation in docs/PRE_COMMIT_SETUP.md
- Decorator checking script in scripts/check_decorators.py

### Fixed

#### Decorator Bugs
- **Duplicate `@OperationsMethod` decorators** - Fixed `'OperationsMethod' object is not callable'` errors
  - BaseOperations.py: Removed duplicates from 9 reordering/sync methods
  - POSOperations.py: Removed duplicates from 17 methods (including GetAll)
  - LexEntryOperations.py: Removed duplicates from 5 methods
  - All 64 operation files verified clean

### Documentation

#### New Guides
- **TESTING_UNDO_REDO.md** - Comprehensive undo/redo testing strategy and examples
- **TRANSACTION_GUIDE.md** - Transaction management and error recovery patterns
- **CONTRACT_TESTING.md** - LibLCM contract testing for API compatibility

### Tested Against

- LibLCM Contract Test Suite - Validates API compatibility across versions
- Unit tests for undo/redo implementation
- Pre-commit hooks prevent regression

### Breaking Changes

None. Fully backward compatible with v2.3.x APIs.

---

## [2.3.0] - 2026-02-28

### Added

#### Extended Wrapper Classes
- **Allomorph**: Wrapper for allomorph variants and forms
  - Form and gloss access with normalization
  - Environment context tracking
  - Variant relationship management

- **CompoundRule**: Wrapper for compound rule definitions
  - Rule component access
  - Directional compound rules
  - Integration with morpheme inventories

- **AdhocProhibition**: Wrapper for morphosyntactic prohibitions
  - Prohibited morpheme combinations
  - Context-aware blocking rules
  - Exception handling

- **Annotation**: Wrapper for project annotations and notes
  - Annotation type identification
  - Content and metadata access
  - Author and timestamp tracking

- **AffixTemplate**: Wrapper for morpheme slot templates
  - Slot configuration and ordering
  - Prefix and suffix slot management
  - Obligatory/optional slot constraints

#### Smart Collections (Extended)
- **AllomorphCollection**: Type-aware collection for allomorphs
- **CompoundRuleCollection**: Unified collection for compound rules
- **ProhibitionCollection**: Collection for morphosyntactic prohibitions
- **AnnotationCollection**: Collection for project annotations
- **AffixTemplateCollection**: Collection for affix templates

#### Type Hints and IDE Support
- Python type hints on all wrapper class properties (18+ properties)
- Improved IDE autocomplete and type checking
- Better static analysis support

#### Documentation
- **USAGE_ALLOMORPHS.md**: Allomorph operations guide
- **USAGE_COMPOUND_RULES.md**: Compound rule operations guide
- **USAGE_PROHIBITIONS.md**: Morphosyntactic prohibition guide
- **USAGE_ANNOTATIONS.md**: Annotation operations guide
- **USAGE_AFFIX_TEMPLATES.md**: Affix template operations guide

### Improved

- **Code Quality**: Type hints across all wrapper classes
- **Documentation**: Usage guides for all new domains
- **Test Coverage**: Extended test suite for new wrappers
- **API Consistency**: All collections follow unified interface

### Backward Compatibility

- **100% Maintained**: All v2.0 and v2.1 APIs unchanged
- **Additive Only**: New wrappers don't modify existing functionality
- **Mixed Usage**: Old and new approaches coexist seamlessly

### Deprecation Notices

None. All previous APIs remain fully functional.

---

## [2.2.0] - 2025-02-28

### Added

#### Wrapper Classes
- **PhonologicalRule**: Unified wrapper for PhRegularRule, PhMetathesisRule, and PhReduplicationRule
  - Transparent casting to concrete types
  - Capability-based API (`has_output_specs`, `has_metathesis_parts`, `has_reduplication_parts`)
  - Convenience properties for common operations
  - Full backward compatibility with base interface

- **MorphosyntaxAnalysis**: Unified wrapper for MoStemMsa, MoDerivAffMsa, MoInflAffMsa, and MoUnclassifiedAffMsa
  - Type identification properties (`is_stem_msa`, `is_deriv_aff`, `is_infl_aff`)
  - Automatic casting based on actual type
  - Convenience properties for POS access
  - Proper string representation showing actual type

- **PhonologicalContext**: Unified wrapper for PhSimpleContextSeg, PhSimpleContextNC, PhComplexContext, and PhBoundaryContext
  - Context type detection (`is_simple_context`, `is_complex_context`, `is_boundary_context`)
  - Segment-based vs natural class detection
  - Convenience properties for accessing context-specific data
  - Clear display of context type

#### Smart Collections
- **RuleCollection**: Collection class for phonological rules
  - Type-aware display showing breakdown of rule types
  - Convenience filter methods (`regular_rules`, `metathesis_rules`, `reduplication_rules`)
  - Custom filtering with `filter_where()` across all rule types
  - Support for method chaining

- **MSACollection**: Collection class for morphosyntactic analyses
  - Type-aware display showing MSA type breakdown
  - Convenience filters (`stem_msas`, `deriv_aff_msas`, `infl_aff_msas`, `unclassified_aff_msas`)
  - POS-based filtering (`filter_by_pos()`)
  - Advanced filtering with `filter_by_has_pos()`, `filter_where()`

- **ContextCollection**: Collection class for phonological contexts
  - Type-aware display with context type breakdown
  - Convenience filters for all context types
  - Custom filtering capabilities
  - Full iteration and indexing support

#### Base Infrastructure
- **LCMObjectWrapper**: Base class for all wrapper implementations
  - Automatic delegation to concrete interfaces
  - Consistent property access across types
  - Exception handling for missing properties
  - `__getattr__` delegation pattern for seamless access

- **SmartCollection**: Base class for all collection types
  - Type-aware string representation
  - By-type filtering with `by_type()`
  - Generic filtering framework
  - Standard collection operations (append, extend, clear)

### Improved

- **Type Transparency**: Users no longer need to manually check `ClassName` and cast to concrete types
- **IDE Support**: Wrapper classes provide better autocomplete and type hints
- **Error Messages**: Type mismatches produce clear, actionable error messages
- **Filtering**: Unified filtering across type hierarchies without manual type checking
- **Documentation**: Comprehensive examples in docstrings and test suite
- **Code Maintainability**: Internal casting hidden from public API, reducing complexity

### Fixed

- **AttributeError Prevention**: Capability checks prevent accessing unavailable properties
- **Type Safety**: Automatic casting ensures correct interface access
- **Method Chaining**: Collections support fluent filtering patterns

### Documentation

- **MIGRATION.md**: Complete migration guide showing old vs new API
  - Side-by-side examples for all three domains
  - Backward compatibility notes
  - Gradual vs immediate migration strategies
  - Feature comparison table

- **Wrapper Classes Documentation**: Comprehensive docstrings
  - Usage examples in all wrapper classes
  - Capability-based API documented
  - Type detection methods explained

- **Smart Collections Guide**: Collection usage patterns
  - Filtering examples
  - Type-aware display explanation
  - Convenience method documentation

### Backward Compatibility

- **Zero Breaking Changes**: All existing v2.1 code runs unchanged
- **Additive Design**: New wrappers are purely additive, don't modify existing API
- **Mixed Usage**: Old and new approaches can coexist in same codebase
- **Gradual Migration**: Users can migrate at their own pace
- **Base Interface Access**: Direct access to base ILcmObjects still available

### Tests

**Core Wrapper Tests** (41 tests)
- LCM Object wrapper initialization and delegation
- Concrete property access across types
- Exception handling and edge cases
- Attribute error prevention

**Collection Tests** (70 tests)
- SmartCollection initialization and operations
- Indexing, slicing, iteration
- Type-aware string representation
- By-type filtering and custom filtering

**Domain-Specific Tests** (68 tests)
- **Phonological Rules**: RuleCollection and PhonologicalRule wrapper
  - Regular rule properties
  - Metathesis rule properties
  - Reduplication rule properties
  - Convenience filters and chaining

- **MSAs**: MSACollection and MorphosyntaxAnalysis wrapper
  - Stem MSA properties and filters
  - Derivational affixal MSA properties
  - Inflectional affixal MSA properties
  - POS-based filtering and detection

- **Contexts**: ContextCollection and PhonologicalContext wrapper
  - Simple context (segment-based) properties
  - Simple context (natural class) properties
  - Complex context properties
  - Boundary context properties
  - Type convenience filters

**Total: 179 tests passing, 0 failures, 0 regressions**

### Performance

- No performance degradation compared to v2.1
- Wrapper overhead minimal (delegation pattern)
- Collection operations O(n) as expected
- Lazy evaluation in filter chains

### Known Limitations

- Wrappers currently available for three domains:
  - Grammar: Phonological Rules
  - Lexicon: Morphosyntactic Analyses
  - Grammar: Phonological Contexts
- Other domains will receive wrapper support in v2.3+
- Direct operations still available for all domains

### Deprecation Notices

None. All v2.1 API remains fully functional.

---

## [2.1.0] - Previous Release

See git history for previous changelog entries.

---

## How to Upgrade

### From Earlier Versions to v2.3.0

No action required. Simply upgrade the package:

```bash
pip install flexicon==2.3.0
```

Existing code will continue to work unchanged. All v2.0, v2.1, and v2.2 APIs remain fully functional.

### Using Wrapper Classes

To use the latest wrappers for additional domains:

```python
from flexicon.wrappers import Allomorph, CompoundRule, AffixTemplate
from flexicon.collections import AllomorphCollection, CompoundRuleCollection

# Work with allomorphs transparently
allomorphs = project.Allomorph.GetAll()
for allomorph in allomorphs:
    print(f"{allomorph.form}: {allomorph.gloss}")
```

Existing code continues to work without modification.

---

## Future Roadmap

### v2.4.0 (Planned)

- Performance optimizations for large collections
- Advanced query builder pattern
- Integration with FLEx import/export
- Extended wrapper support for remaining domains

### v3.0.0 (Future)

- Complete wrapper coverage for all domains
- Potential breaking changes for major improvements
- Enhanced type safety with static typing

---

## Contributing

See CONTRIBUTING.md for guidelines on contributing to Flexicon.

---

## Version Support

- **v2.3.x**: Current stable release, actively maintained
- **v2.2.x**: Previous stable, maintenance only
- **v2.1.x**: Legacy, security fixes only
- **v2.0.x**: End of life
- **v1.x**: End of life
