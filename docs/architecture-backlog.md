# Architecture backlog

Survey date: 2026-12-07. Scope: `flexicon/code/` and `flexicon/sync/`, weighted
by churn on `main` since 2026-08-01 (682 non-merge commits; last commit
2026-11-03). Visual report: [`architecture-report.html`](architecture-report.html).

Vocabulary: architecture terms follow the `codebase-design` skill (module,
interface, depth, seam, adapter, leverage, locality). Domain terms come from the
code, `CLAUDE.md`, and `docs/`. There is no `GLOSSARY.md` and no `docs/adr/` yet.
The nearest thing to an ADR is the "Open disagreements" section of
`docs/FLEXTOOLSMCP_WRITE_CONTRACT.md`, which this backlog respects.

## Queue

Work these in order. Every Strong item touches `flexicon/code/BaseOperations.py`
and many `*Operations.py` files, so **migrations run one at a time**. The parallel
notes below say where it is safe to overlap.

| # | Candidate | Badge | Why here |
|---|-----------|-------|----------|
| 1 | [Collection membership by HVO](#1-collection-membership-by-hvo) | Strong | 137 HVO-fix commits since August. Candidates 3–5 call it. |
| 2 | [Typed object resolution](#2-typed-object-resolution) | Strong | 108 hand-written resolvers. Candidates 3 and 5 need one resolver they can rely on. |
| 3 | [Feature system](#3-feature-system) | Strong | Infl/Phon feature code is copied between two files, and the same bug was fixed 12 times on Nov 2–3. It moves the C4 feature-structure format out of BaseOperations before #4 depends on it. |
| 4 | [Syncable properties](#4-syncable-properties) | Strong | The same "emit forgotten field" fix keeps landing (#826 → #872–#888). It needs #3's feature-structure codec. |
| 5 | [Possibility item hierarchy](#5-possibility-item-hierarchy) | Worth-exploring | Active code. Seven classes reimplement item CRUD and reach into the base class through 49 name-mangled calls. |

**Parallel safety**

- 1 → 2: run them in sequence. Both rewrite call sites in the same ~34–50
  Operations files and both add to `BaseOperations.py`. Only the step that
  builds the new module and its tests (new files, no call-site edits) can
  overlap.
- 3 ∥ 5: safe to run in parallel only if #5 leaves `POSOperations.py` and
  `BaseOperations.py` alone. #3 moves the feature-structure engine out of
  BaseOperations, and POS owns feature structures. Otherwise run them in
  sequence.
- 4 runs strictly after 3 because they share the C4 wire format and the
  `GetSyncableProperties` methods in both feature files. It also runs after 5
  if 5 changes `possibility_item_base.GetSyncableProperties`.

## Strong

### 1. Collection membership by HVO

- **Strength:** Strong
- **Dependency category:** in-process. The module only needs objects that
  expose `.Hvo` and an LCM collection's `Count`/indexer/`Add`/`Remove`/`Insert`,
  so fakes can stand in for both offline.
- **Files involved:**
  - `flexicon/code/BaseOperations.py`: `_LcmObjectHvo`, `_SameLcmObjectByHvo`,
    `_IndexInOwningSequenceByHvo` (L3175–3205), `MoveUp`/`MoveDown`/
    `MoveToIndex`/`MoveBefore`/`MoveAfter`/`Swap`/`Sort`/`_ApplySequenceOrder`/
    `_FindCommonSequence`
  - Private duplicates: `LexEntryOperations.__OwningSequenceContainsHvo`
    (L3281), `LexSenseOperations.__OwningSequenceContainsHvo` (L4189),
    `MorphRuleOperations.__FindMemberByHvo` (L1149)
  - 62 inline `int(x.Hvo) == target` loops in 34 files. The largest groups
    are in Lexicon (Allomorph ×5, MSA ×3, Variant ×3, LexReference ×2,
    LexSense ×2), Grammar (InflectionFeature ×4, NaturalClass ×3, POS,
    Phoneme, PhonFeature, PhonologicalRule ×2 each), Notebook, Lists,
    TextsWords, and Discourse.
- **Friction:**
  - 137 commits since 2026-08-01 have "HVO" in the subject, and almost all are
    the same bug fixed one collection at a time. The Delete sweep alone was
    about 30 PRs in two days (#754–#820, Oct 25–26). RC attach/detach followed
    (#682, #708–#726, #740, #770), then Duplicate `insert_after` (#646, #650),
    Move/Sort (#774 and the Nov 1 Sort fix), and Split/Merge (#523, #525, #670).
  - The correct helpers already exist in BaseOperations, but only
    BaseOperations calls them (19 uses, all in that file). Every other class
    re-types the loop instead.
  - Behaviour drifts between sites when the item is not found. Delete methods
    raise `FP_ParameterError("X is not a member of YOS")`
    (`ExampleOperations.py:290`, `LexSenseOperations.py:305`). RC removals
    silently do nothing (`AllomorphOperations.py:1589`, `:1804`;
    `MSAOperations.py:1283`). `VariantOperations.Delete` silently does nothing
    too (`:527`). RC adds dedupe by hand (`MSAOperations.py:1219`,
    `VariantOperations.py:1232`).
  - Tests check the source text, not behaviour. Each issue ships an
    "offline ratchet" that greps the source for the loop. Live gates are the
    only behavioural check.
- **Proposed deepening:** one collection-membership module that wraps any
  OS/OC/RS/RC collection and treats HVO as identity. It also unwraps flexicon
  wrappers and handles pythonnet proxy views. Rough interface:
  `members = self._Members(owner, "SensesOS")` with `index_of(x)`,
  `contains(x)`, `get(x)` (returns the collection's own proxy),
  `remove(x, missing="raise"|"ignore")`, `add(x)` (idempotent for RC/RS),
  `insert_after(anchor, x)`, and `move_to(x, index)`. The current Move/Sort
  helpers become callers of it. A `RemoveOwned(item)` built on
  `_GetTypedOwner` + `OwningFlid` could cover the ~30 Delete bodies. That
  needs a live check against LCM before anyone relies on it.
- **Tests:** behavioural offline tests against a fake collection replace the
  per-issue source-grep ratchets. Keep one live gate per collection kind (OS,
  OC, RC, RS) to cover the pythonnet proxy behaviour itself.
- **Overlaps:** almost every `*Operations.py` file and `BaseOperations.py`.
  Candidate 5's Delete/Duplicate rewrite should call this module, not
  re-implement it.
- **Actively changing:** yes. BaseOperations has 22 commits since Sep 1 (last
  Nov 1), and HVO commits ran right up to the 4.13.1 cut (Nov 1–2).
- **Status:** `todo`

### 2. Typed object resolution

- **Strength:** Strong
- **Dependency category:** in-process for the decision logic. The
  `SIL.LCModel` interface lookup is local-substitutable, because the cast table
  can be injected.
- **Files involved:**
  - `flexicon/code/BaseOperations.py`: `_UnwrapLcm`, `_GetObject`,
    `_GetTypedOwner`, `_GetTypedElements`
  - `flexicon/code/lcm_casting.py`: `_ensure_interfaces` /
    `_interface_cache`, a hand-maintained ClassName → interface table
    (L86–613), and `cast_to_concrete`
  - 108 private `__ResolveX` / `__GetXObject(self, x_or_hvo)` methods in 50
    files. Examples are `MSAOperations.__ResolveInflectionClass` and
    `__ResolveExceptionFeature`, and `InflectionFeatureOperations.__Resolve*`
    ×5.
- **Friction:**
  - 70 commits since August mention a resolver or a cast. Recent sweeps
    include "resolver casts that never cast" (4.10.0 live gate), "unwrap
    GetAll() wrapper items before resolver casts" (#449), "cast
    SegmentOperations HVO resolvers" (#465), "Operations resolvers: raise
    FP_ParameterError for wrong-type arguments" (Oct 2, many files), and
    "contract-only uncast helper docstrings" (#494).
  - The cast table is updated by hand after each live failure: "register
    CmMedia" (#836, Nov 2), "register four #270 remainder ClassNames", and
    "register feature-structure owner classes".
  - Resolvers disagree. Some accept GUID strings and some don't. Some check
    `ClassName`, some try an interface cast and catch, and some return the
    object unchecked. The Nov 2–3 `IFsClosedFeature` guard sweep (#850–#870)
    is this bug: a complex feature reached code that expected a closed one.
- **Proposed deepening:** one resolution module that takes any argument a
  caller may pass (object, wrapper, HVO, GUID string) and returns a concrete
  typed LCM object or raises `FP_ParameterError`. Rough interface:
  `self._Resolve(x, "MoInflClass")`,
  `self._Resolve(x, ("FsClosedFeature",), allow_none=True)`. Build the cast
  table from `ClassName` by reflection (`"I" + ClassName` on `SIL.LCModel`),
  and keep a hand-written table only for real exceptions. The 108 private
  resolvers become one-line calls or disappear.
- **Tests:** offline table-driven tests through `_Resolve` with fake objects
  and an injected interface lookup. Add one live test that walks every
  `ClassName` in Sena 3 and asserts `cast_to_concrete` finds an interface.
- **Overlaps:** the same 50 Operations files as #1, plus `lcm_casting.py`
  (shared with #3, which registers feature-structure owners). Run it after #1.
- **Actively changing:** yes. `lcm_casting.py` has 16 commits since Sep 1
  (last Nov 2), and the resolver sweeps ran Sep 24 to Oct 2.
- **Status:** `todo`

### 3. Feature system

- **Strength:** Strong
- **Dependency category:** in-process for the spec parsing and description
  rendering. LCM writes are local-substitutable via fakes, and live gates
  stay.
- **Files involved:**
  - `flexicon/code/Grammar/InflectionFeatureOperations.py` (2,073 lines)
  - `flexicon/code/Grammar/PhonFeatureOperations.py` (1,332 lines)
  - `flexicon/code/BaseOperations.py` L1920–3125, the feature-structure
    engine: `_ResolveFeatureStrucOwner`, `_GetFeatureStruc` (C4 serializer),
    `_ApplyFeatureStruc`, `_MakeFeatStruc`, `_FindFeaturesByName`, …
  - `flexicon/code/Shared/feature_struc_utils.py`: converts between the two
    feature-structure dict shapes (the C4 wire format and the `MakeFeatStruc`
    spec)
  - `flexicon/code/Shared/catalog_backed.py` (`CatalogBackedMixin` hooks)
  - `flexicon/code/lcm_casting.py` (feature-structure owner registrations)
  - Consumers of the engine: `PhonemeOperations`, `NaturalClassOperations`,
    `MSAOperations`, `POSOperations`, `AllomorphOperations`, and
    `VariantOperations`
- **Friction:**
  - Byte-identical private helpers exist in both feature files:
    `__IsC4Envelope`, `__DescribeSpecLevel`, `__FeatStrucLabel`
    (Infl L1314–1388 = Phon L857–944). There are mirrored `CreateValue`,
    `DeleteValue`, `_CreateValueFromEntry`, `_handle_entry_children`,
    `__OverlayCanonicalLabels`, and catalog hooks (`_get_root_list`,
    `_factory_create_attached`, `_path_b_attach`, …).
  - The `IFsClosedFeature` guard was fixed 12 times on Nov 2–3, alternating
    between the two files: #850, #852, #854, #856, #858, #860, #862, #864,
    #866, #868, #870.
  - An earlier pass (#256, `feature-structure-sync-gap`) already merged
    `MakeFeatStruc`, which its own docstring calls "byte-identical except for
    the owner check". It went no further.
  - About 1,200 lines of feature-structure code sit in `BaseOperations`, so
    all 52 Operations classes inherit them even though 8 use them. Callers
    also have to know there are two dict shapes and convert between them
    with `feature_struc_utils` (that converter used to be a private
    `MSAOperations.__C4ToFeatStrucSpec`, and #581 copied the need into
    Allomorph).
  - `FLExProject.Features` is an alias for *inflection* features only (see
    the term conflicts in the glossary check).
- **Proposed deepening:** one feature-system module, parameterized by which
  LCM feature system it serves (`MsFeatureSystemOA` for inflection features,
  `PhFeatureSystemOA` for phonological features). It owns closed/complex
  feature and symbolic-value CRUD, catalog import, and feature-structure
  make/describe/serialize (C4)/apply, and it accepts either dict shape so
  callers stop converting between them. `InflectionFeatureOperations` and
  `PhonFeatureOperations` keep their public methods as thin calls into it.
  `BaseOperations` loses the feature-structure section, and
  Phoneme/NaturalClass/MSA/POS/Allomorph/Variant call the module directly.
- **Tests:** spec normalization, C4 envelope detection, and description
  rendering are pure and testable offline through the module's interface.
  The closed-vs-complex guard becomes one tested branch, not 12 sites. Live
  gates stay for create/apply.
- **Overlaps:** `BaseOperations.py` (all candidates), `lcm_casting.py` (#2),
  and `GetSyncableProperties`/`ApplySyncableProperties` in both feature files
  (#4). Run it after #2 so the closed-feature check can use `_Resolve`.
- **Actively changing:** very. InflectionFeature has 8 commits since Oct 15
  and PhonFeature has 10, both last touched Nov 3.
- **Status:** `todo`

### 4. Syncable properties

- **Strength:** Strong
- **Dependency category:** in-process for the field table and codec. Reading
  and writing the LCM goes through a multistring adapter (`get_String` /
  `set_String` plus the WS table), which can be faked offline.
- **Files involved:**
  - `flexicon/code/BaseOperations.py`: `GetSyncableProperties`,
    `ApplySyncableProperties`, `CompareTo`, and the module-level
    `_apply_props_loop` and `_resolve_ws_handle`
  - About 43 Operations classes override `GetSyncableProperties` /
    `ApplySyncableProperties`. The hot ones are `VariantOperations`
    (including `GetTypeSyncableProperties`), `LexSenseOperations`,
    `LexEntryOperations`, `EtymologyOperations`, `TextOperations`, the
    Grammar classes, and `possibility_item_base`.
  - `flexicon/sync/merge_ops.py` (`MergeOperations.copy_properties`) and
    `flexicon/sync/diff.py`
- **Friction:**
  - Fields keep getting forgotten. The #826 umbrella spawned one PR per
    missing field: #872, #874, #876, #878, #880, #882, #884, #886, #888, all
    on Nov 3.
  - The same "multistring → `{ws_id: text}`" loop is written out by hand 59
    times in 24 files (`WritingSystems.GetAll()`), 12 of them in
    `LexSenseOperations`. `PhonFeatureOperations` and `PhonemeOperations` each
    have a private `__ReadMultiString`.
  - The wire format is inconsistent. Key names mix LCM names (`RefType`,
    `LexemeForm`) with snake_case (`show_complex_forms_in_rs`). Empty
    multistrings are sometimes emitted as `{}`
    (`VariantOperations.GetSyncableProperties`) and sometimes omitted
    (`GetTypeSyncableProperties`). `normalize_text` is applied in some places
    and not others.
  - `flexicon.sync.MergeOperations.copy_properties` never calls
    `ApplySyncableProperties`. It maps a few keys to single-WS setters and
    calls the setter once per WS alternative while ignoring the WS tag
    (`merge_ops.py:343–347`), so every alternative is written into the same
    default WS. It also swallows exceptions at debug level.
  - The offline ratchets assert on source text, e.g. that `"issue #888"`
    appears in the method body (`test_issue888_..._offline.py`).
- **Proposed deepening:** each Operations class declares a table of syncable
  fields, listing each field's name and kind: MultiString, MultiUnicode,
  String, Bool, Int, RA/RC/RS by GUID, or FeatStruc (C4, from #3). A single
  syncable-properties codec reads, applies, and compares that table. Rough
  interface: `read(item) -> dict`, `apply(item, props, ws_map, fill_gaps)`,
  `diff(a, b)`. Overrides stay only for real outliers (for example
  `ILexEntryRef` delegating `LexemeForm`/`CitationForm` to the owning entry).
  A completeness test compares each table against LCM field metadata, so a
  forgotten field fails a test instead of becoming a new issue. `MergeOperations`
  becomes a second caller of the same codec.
- **Tests:** round-trip `read`→`apply`→`read` offline against fake objects,
  plus a field-metadata completeness check that runs live.
- **Overlaps:** every Operations class that overrides the sync methods, which
  is the same file set as #1 and #2. It also shares the C4 wire format with #3
  and `possibility_item_base.GetSyncableProperties` with #5. Run it after #3.
- **Actively changing:** yes. `VariantOperations` has 8 commits since Oct 15
  (last Nov 3), and the #826 sweep was Nov 1–3. `flexicon/sync/` itself is
  quiet (5 commits since Sep 1, last Oct 2).
- **Status:** `todo`

## Worth-exploring (actively changing)

### 5. Possibility item hierarchy

- **Strength:** Worth-exploring
- **Dependency category:** in-process plus LCM, the same as #1.
- **Files involved:**
  - `flexicon/code/Lists/possibility_item_base.py` (`PossibilityItemOperations`)
  - Its subclasses: `AgentOperations`, `ConfidenceOperations`,
    `OverlayOperations`, `PublicationOperations`, `TranslationTypeOperations`
  - Classes that reimplement it: `Notebook/PersonOperations`,
    `Notebook/LocationOperations`, `Notebook/AnthropologyOperations`,
    `Lexicon/SemanticDomainOperations`, `Grammar/POSOperations`,
    `System/AnnotationDefOperations`, `System/CheckOperations`, and
    `Lists/PossibilityListOperations`
  - `docs/internal/LISTS_CONSOLIDATION_TEMPLATE.md`
- **Friction:**
  - Seven classes over `CmPossibility` subtypes each implement their own
    `GetAll`/`Create`/`Delete`/`Find`/`Exists`/`GetName`/`SetName`/`Duplicate`.
    The base class only handles flat lists, so hierarchical lists
    (`SubPossibilitiesOS`) can't use it.
  - The same HVO Delete bug was fixed separately six times: #754, #756, #758,
    #760, #762, #764.
  - There are 49 name-mangled calls such as
    `self._PossibilityItemOperations__ResolveObject(...)` in 6 files. The
    consolidation template tells contributors to do this, which makes the
    base class's private helpers part of its real interface.
- **Proposed deepening:** one possibility-item module that handles both flat
  and hierarchical lists. A subclass supplies only the list object, the item
  `ClassName`, and its domain-specific extras (POS catalog, anthropology
  codes, person/location fields). The mangled helpers become protected hooks.
- **Why only Worth-exploring:** once #1 and #2 land, the HVO and resolver
  duplication disappears on its own. What remains is duplicated CRUD and the
  mangled calls, which is real but lower-risk. The POS/catalog and Anthropology
  catalog-import mixins may not fit one base class cleanly.
- **Overlaps:** `POSOperations.py` (#3), `possibility_item_base.GetSyncableProperties`
  (#4), and the Delete/Duplicate bodies (#1).
- **Actively changing:** yes. Since Aug 1: `PossibilityListOperations` 14,
  `possibility_item_base` 10 (last Nov 1), Anthropology 17, POS 16,
  SemanticDomain 14, Person 13, Location 13.
- **Status:** `todo`

## Dropped

- **Write-path bracket at the `@OperationsMethod` dispatch layer**
  (Speculative): this is an open decision in
  `docs/FLEXTOOLSMCP_WRITE_CONTRACT.md` ("Open disagreements" §2). Its probe
  found a central bracket inverts validate-then-mutate in 12 of 12 sampled
  domains and loses the 50 argument-derived undo labels. The
  `scan_unbracketed_mutations.py` ratchet already holds the line.
- **FLExProject `Lexicon*` compatibility surface** (Speculative): about 70
  methods, but they mostly delegate to Operations already ("delegates to
  LexSenseOperations for single source of truth"). FLExProject churn is
  session and write-path work, not this surface.
- **Offline LCM adapter to replace source-grep ratchets** (Speculative): LCM
  is a true-external .NET dependency, and a fake would be one adapter, so the
  seam would be hypothetical. Candidates 1–4 make the same code testable
  offline without it.
- **Hand-maintained `.pyi` stubs (49 files)** (Speculative): this is a sync
  chore, not a depth problem, and `test_297_init_stub_parity.py` already
  enforces it.

## Glossary check

- **Candidate names and concepts invented for lack of a domain term:** 3 of
  13 (9 candidate names plus 4 central concepts in the proposals):
  "syncable field table" (the per-class declaration in #4), "offline LCM
  adapter" (dropped), and "`Lexicon*` compatibility surface" (dropped). Every
  other name comes from code, commits, or docs: "membership by HVO" (37
  files), "resolver" and "concrete interface", "feature system"
  (`IFsFeatureSystem`, `MsFeatureSystemOA`/`PhFeatureSystemOA`), "possibility
  item" (`PossibilityItemOperations`), "syncable properties", "C4 envelope",
  and "bracket".
- **Verdict:** a glossary pass is **not** needed before grilling #1–#3,
  because their vocabulary is already in the code. A **short, targeted** pass
  **is** needed before grilling #4. "Sync" has three meanings, and the
  wire-format key convention is the decision that candidate has to make.
- **Key domain terms:** Operations class, LCM, HVO, GUID, owning
  sequence/collection (OS/OC/OA) vs reference collection (RS/RC/RA), typed
  owner, concrete interface (`cast_to_concrete`), writing system (WS Id vs WS
  handle), multistring vs `ITsString` single string, syncable properties, C4
  envelope, feature system, closed feature / symbolic feature value / feature
  structure, possibility list / possibility item, catalog-backed, bracket
  (`_TransactionCM`), write-enabled, live gate vs offline ratchet.
- **Term conflicts:**
  - **sync** means three things: GramTrans property transfer
    (`GetSyncableProperties`), the `flexicon.sync` diff/merge engine, and
    `FLExProject.SyncForeignChanges` (mid-session peer ingest).
  - **wrapper** means both `LCMObjectWrapper`/`PythonicWrapper` objects and
    "a missing wrapper", meaning an Operations method that exposes an LCM
    field (the P2 label definition; commits like "add MSA exception-feature
    wrappers").
  - **overlay** means both `OverlayOperations` (CmOverlay list items) and
    `__OverlayCanonicalLabels` (catalog label overlay in the feature classes).
  - **Features** vs **InflectionFeatures**: `FLExProject.Features` is an alias
    for inflection features only, but phonological features are features too.
  - **GramCat** vs **POS** vs **PartOfSpeech** name the same list. `GramCat`
    is a deprecated alias.
  - **transaction / bracket / UoW / undo task** are four words for
    overlapping write-path concepts (`Transaction()` with no rollback,
    `_TransactionCM`, `UndoableOperation`).
  - Sync key naming: LCM field names (`LexemeForm`) and snake_case
    (`show_complex_forms_in_rs`) appear in the same props dict.
