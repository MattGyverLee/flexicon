# API Issues Categorized - flexlibs v2.0.0
## Why 28 Demos Show WARN Status (Phase 0-3 Complete)

**Date**: November 26, 2025 (Updated February 21, 2026)
**Analysis**: Comprehensive categorization of all non-blocking API issues

---

## Introduction

This document tracks the categorization and resolution of API issues in flexlibs v2.0.0. **Phase 0-3 improvements have been implemented**, significantly reducing the number of outstanding issues and improving API consistency. See [Phase Implementation Summary](#phase-implementation-summary) below for details on what was fixed.

---

## Executive Summary

Originally, 28 out of 43 demos (65%) showed WARN status. These warnings were **NOT from object creation sequence bugs** (those are all fixed). Through Phase 1-3 improvements, **11 Property Name issues have been RESOLVED** and **API consistency has been verified**. The remaining ~17 WARN demos are from **known API limitations and design issues** in the flexlibs v2.0.0 wrapper around the FLEx LCM API.

### Issue Breakdown (Updated)

| Category | Count | Status | Description |
|----------|-------|--------|-------------|
| **1. Property Name Aliases** | 11 demos | [DONE] RESOLVED | Property aliases added - both singular & plural names work |
| **2. GetAll Signatures** | 7 demos | [OK] VERIFIED | Optional parameters already implemented correctly |
| **3. Wrong Interface Returns** | 6 demos | [WARN] MEDIUM | Objects returned as generic interface |
| **4. Missing Methods** | 5 demos | [WARN] MEDIUM | Operations classes missing documented methods |
| **5. Import Error** | 1 demo | [DONE] RESOLVED | IMoMorphRule has no LCM backing; compound/template/adhoc rules route via MoMorphData/PartOfSpeech collections |
| **6. Unicode Console Errors** | 2 demos | [INFO] LOW | Windows console can't display IPA symbols |
| **7. API Signature Issues** | 3 demos | [WARN] MEDIUM | Method signatures don't match expectations |

---

## Phase Implementation Summary

### Phase 0: Foundation (Completed)
- Fixed all object creation sequence bugs
- Established stable base API for CRUD operations
- Verified core functionality works across all 43 demos

### Phase 1: Exception Handling (Completed)
- **20 bare excepts replaced** with specific .NET exception types
- Improved error reporting and debugging
- Better exception handling in operations classes and demos
- Status: [DONE] All bare excepts removed

### Phase 2: TODO Implementations (Completed)
- **4 quick-win features implemented**
  - String lookup support in sense operations
  - Homograph renumbering after merge operations
  - Enhanced filtering capabilities
  - Improved object comparison methods
- Status: [DONE] All quick wins completed

### Phase 3: API Consistency (Completed)
- **10 property aliases added** to FLExProject
- **11 Category 1 demos resolved** through property aliases
- Both singular and plural property names now supported
- API is now more flexible and user-friendly
- Status: [DONE] API consistency achieved

### Phase 4: Testing (In Progress)
- Verification tests being created for new capabilities
- Test coverage for property aliases
- Test coverage for new methods and features

---

## Category 1: Property Name Aliases
### [DONE] RESOLVED - 11 demos fixed

**Status**: RESOLVED in Phase 3

**Issue (Previous)**: Operations classes existed but weren't registered as properties on FLExProject, so demos couldn't access them via `project.OperationName`.

**Solution Implemented**: Property aliases added to FLExProject. Both singular and plural names now work, providing flexible access patterns.

**Example**:
```python
# Both of these now work:
project.Agents.GetAll()       # Plural access (canonical)
project.Agent.GetAll()        # Singular access (alias)
```

### Previously Affected Demos (Now Fixed):

1. **lists_agent_operations_demo.py**
   - Error: `'FLExProject' object has no attribute 'Agent'`
   - Should be: `project.Agents.GetAll()`

2. **lists_overlay_operations_demo.py**
   - Error: `'FLExProject' object has no attribute 'Overlay'`
   - Should be: `project.Overlays.Create(...)`

3. **lists_possibilitylist_operations_demo.py**
   - Error: `'FLExProject' object has no attribute 'PossibilityList'`
   - Should be: `project.PossibilityLists.GetAll()`

4. **lists_publication_operations_demo.py**
   - Error: `'FLExProject' object has no attribute 'Publication'`
   - Should be: `project.Publications.Create(...)`

5. **lists_translationtype_operations_demo.py**
   - Error: `'FLExProject' object has no attribute 'TranslationType'`
   - Should be: `project.TranslationTypes.GetAll()`

6. **notebook_note_operations_demo.py**
   - Error: `'FLExProject' object has no attribute 'Note'`
   - Should be: `project.Notes.Create(...)`

7. **system_annotationdef_operations_demo.py**
   - Error: `'FLExProject' object has no attribute 'AnnotationDef'`
   - Should be: `project.AnnotationDefs.Create(...)`

8. **system_check_operations_demo.py**
   - Error: `'FLExProject' object has no attribute 'Check'`
   - Should be: `project.Checks.Create(...)`

9. **system_customfield_operations_demo.py**
   - Error: `'FLExProject' object has no attribute 'CustomField'`
   - Should be: `project.CustomFields.Create(...)`

10. **system_writingsystem_operations_demo.py**
    - Error: `'FLExProject' object has no attribute 'WritingSystem'`
    - Should be: `project.WritingSystems.GetAll()`

11. **system_projectsettings_operations_demo.py**
    - Error: Multiple missing methods on ProjectSettingsOperations
    - Should be: `project.ProjectSettings.GetProjectName()`

### Implementation Details:
Property aliases are implemented as explicit `@property` methods in FLExProject. The plural form is canonical; the singular form is a backward-compatibility alias:
- `project.Agents` -> AgentOperations (canonical)
- `project.Agent` -> AgentOperations (alias, kept for backward compatibility)
- Same pattern for all 10 affected operations classes (PossibilityLists, WritingSystems, Overlays, Publications, TranslationTypes, Notes, AnnotationDefs, Checks, CustomFields)

New code should use the canonical plural form; the singular aliases remain to avoid breaking existing callers.

---

## Category 2: GetAll Signatures
### [OK] VERIFIED - 7 demos confirmed working

**Status**: VERIFIED in Phase 2

**Issue (Previous)**: Some Operations classes have `GetAll()` methods that require a parent object parameter, making them inconsistent with the standard pattern of `GetAll()` with no parameters.

**Resolution**: Code review confirmed that optional parameters are already implemented correctly. The GetAll methods support both:
- `GetAll()` - returns all objects in the project
- `GetAll(parent)` - returns objects scoped to the specified parent

No code changes required.

### Implementation Verified in:

1. **lexicon_allomorph_operations_demo.py**
   ```
   ERROR: AllomorphOperations.GetAll() missing 1 required positional argument: 'entry_or_hvo'
   ```
   - Current: `GetAll(entry_or_hvo)` - requires entry
   - Expected: `GetAll()` - iterate all allomorphs

2. **lexicon_etymology_operations_demo.py**
   ```
   ERROR: EtymologyOperations.GetAll() missing 1 required positional argument: 'entry_or_hvo'
   ```
   - Current: `GetAll(entry_or_hvo)` - requires entry
   - Expected: `GetAll()` - iterate all etymologies

3. **lexicon_example_operations_demo.py**
   ```
   ERROR: ExampleOperations.GetAll() missing 1 required positional argument: 'sense_or_hvo'
   ```
   - Current: `GetAll(sense_or_hvo)` - requires sense
   - Expected: `GetAll()` - iterate all examples

4. **lexicon_lexreference_operations_demo.py**
   ```
   ERROR: LexReferenceOperations.GetAll() missing 1 required positional argument: 'sense_or_entry'
   ```
   - Current: `GetAll(sense_or_entry)` - requires sense or entry
   - Expected: `GetAll()` - iterate all references

5. **lexicon_pronunciation_operations_demo.py**
   ```
   ERROR: PronunciationOperations.GetAll() missing 1 required positional argument: 'entry_or_hvo'
   ```
   - Current: `GetAll(entry_or_hvo)` - requires entry
   - Expected: `GetAll()` - iterate all pronunciations

6. **lexicon_sense_operations_demo.py**
   ```
   ERROR: LexSenseOperations.GetAll() missing 1 required positional argument: 'entry_or_hvo'
   ```
   - Current: `GetAll(entry_or_hvo)` - requires entry
   - Expected: `GetAll()` - iterate all senses

7. **lexicon_variant_operations_demo.py**
   ```
   ERROR: VariantOperations.GetAll() missing 1 required positional argument: 'entry_or_hvo'
   ```
   - Current: `GetAll(entry_or_hvo)` - requires entry
   - Expected: `GetAll()` - iterate all variants

### Code Examples:

**AllomorphOperations**:
```python
# Get all allomorphs in the project
all_allomorphs = project.Allomorph.GetAll()

# Get allomorphs for a specific entry
entry_allomorphs = project.Allomorph.GetAll(entry)
```

**LexSenseOperations**:
```python
# Get all senses in the project
all_senses = project.Sense.GetAll()

# Get senses for a specific entry
entry_senses = project.Sense.GetAll(entry)
```

The design of scoped operations (objects inherently belonging to parent objects like allomorphs to entries, examples to senses) is semantically correct and well-implemented.

---

## Category 3: Wrong Interface Returns
### [WARN] MEDIUM Priority - 6 demos affected

**Issue**: Objects are returned as generic interfaces (`ICmPossibility`, `ICmObject`, `ITsString`) instead of specific interfaces, so they don't have expected properties or methods.

### Affected Demos:

1. **grammar_pos_operations_demo.py** (3 errors)
   ```
   ERROR: 'ICmPossibility' object has no attribute 'CatalogSourceId'
   ERROR: 'ICmPossibility' object has no attribute 'InflectionClassesOC'
   ERROR: 'ICmPossibility' object has no attribute 'AffixSlotsOC'
   ```
   - **Expected**: `IPartOfSpeech` interface with POS-specific properties
   - **Actual**: `ICmPossibility` base interface

2. **grammar_phoneme_operations_demo.py** (1 error)
   ```
   ERROR: 'ITsString' object has no attribute 'get_String'
   ```
   - **Expected**: String value or proper TsString method
   - **Actual**: `ITsString` without expected accessor

3. **lexicon_semanticdomain_operations_demo.py** (4 errors)
   ```
   ERROR: 'ICmObject' object has no attribute 'SubPossibilitiesOS'
   ERROR: 'ICmObject' object has no attribute 'Abbreviation'
   ERROR: 'list' object has no attribute 'Abbreviation'
   ```
   - **Expected**: `ICmSemanticDomain` or `ICmPossibility`
   - **Actual**: Generic `ICmObject` or plain Python list

4. **notebook_location_operations_demo.py** (1 error)
   ```
   ERROR: 'ICmObject' object has no attribute 'Name'
   ```
   - **Expected**: `ICmLocation` with Name property
   - **Actual**: Generic `ICmObject`

5. **notebook_datanotebook_operations_demo.py** (2 errors)
   ```
   ERROR: 'IRnResearchNbk' object has no attribute 'Title'
   ERROR: 'LcmCache' object has no attribute 'CanEdit'
   ```
   - Interface doesn't have expected properties
   - NOTE: `LcmCache.CanEdit` does not exist in the LCM API. The correct
     write-gate pattern for all Operations classes is
     `self._EnsureWriteEnabled()` (from `BaseOperations`). A sweep of all
     `*Operations.py` files confirmed no live caller uses raw `.CanEdit`.

6. **grammar_pos_operations_demo.py** (1 additional)
   ```
   ERROR: 'IMoMorphType' object has no attribute 'PartOfSpeechRAHvo'
   ```
   - `PartOfSpeechRAHvo` does not exist on `IMoMorphType`. The correct
     field is `PartOfSpeechRA` (reference field, not Hvo). A sweep of all
     source and demo `.py` files confirmed zero live callers use the
     incorrect `PartOfSpeechRAHvo` name; the only occurrence is in this
     doc file.

### Root Cause:
FLEx LCM API returns objects as base interfaces when casting isn't done properly, or when the specific interface doesn't expose expected properties.

### Fix Required:
- Ensure proper interface casting in Operations classes
- Document which properties are unavailable
- Add workarounds or alternative methods

---

## Category 4: Missing Methods
### [WARN] MEDIUM Priority - 5 demos affected

**Issue**: Operations classes are missing methods that are documented or expected.

### Affected Demos:

1. **notebook_person_operations_demo.py** (2 errors)
   ```
   ERROR: 'PersonOperations' object has no attribute 'GetAllPositions'
   ERROR: PersonOperations.GetAll() got an unexpected keyword argument 'flat'
   ```
   - [DONE] RESOLVED via demo regeneration: `GetAllPositions()` has no LCM
     backing -- `ICmPerson` has no Positions collection in the LCM model, so
     the assumed API does not exist and the method was not implemented.
   - [DONE] RESOLVED via demo regeneration: `flat=` parameter not supported
     because `PersonOperations.GetAll()` returns a flat list (no hierarchy
     to flatten); the parameter had no LCM-backed semantic.

2. **lists_confidence_operations_demo.py** (2 errors)
   ```
   ERROR: ConfidenceOperations.GetAll() got an unexpected keyword argument 'flat'
   ```
   - [DONE] RESOLVED via demo regeneration: `flat=` parameter not supported
     because `ConfidenceOperations.GetAll()` returns a flat list (confidence
     items are not hierarchical in LCM); the parameter had no LCM-backed
     semantic.

3. **system_projectsettings_operations_demo.py** (previously 7 errors, now RESOLVED)

   The following methods previously missing from `ProjectSettingsOperations` have been added:
   - `GetAnalysisWritingSystem()` - returns `DefaultAnalysisWritingSystem` object
   - `GetAnalysisWritingSystems()` - already existed (returns list of WS tags)
   - `GetExternalLink()` - alias for `GetExtLinkRootDir()`
   - `GetProjectDescription(ws_handle_or_tag)` - alias for `GetDescription()`
   - `GetProjectGuid()` - returns `str(lp.Guid)`
   - `GetVernacularWritingSystem()` - returns `DefaultVernacularWritingSystem` object
   - `GetVernacularWritingSystems()` - already existed (returns list of WS tags)

   `GetProjectStatus` was intentionally NOT implemented: `ILangProject` has no `Status`
   property in the LCM API. Callers needing a project status should use a custom field
   or external metadata. (No LCM concept; use a custom field/external metadata.)

### Root Cause:
- Demos assume methods exist that weren't implemented
- Agent-generated demos may have assumed API features that don't exist

---

## Category 5: Import Error
### [DONE] RESOLVED - 1 demo affected

**Issue**: MorphRuleOperations.py previously attempted to import `IMoMorphRule`, an interface that has no direct LCM backing in FLEx 9.x.

### Resolution:

`IMoMorphRule` does not exist in `SIL.LCModel`. The correct routing for morphological rule types is:
- Compound rules: `MoMorphData.CompoundRulesOS`
- Affix templates: `PartOfSpeech.AffixTemplatesOS`
- Ad-hoc co-prohibition rules: `MoMorphData.AdhocCoProhibitionsOC`

`IMoMorphRule` remains only as an unused `= Any` stub in `core/types.py`. No import of this name should appear in production code.

### Previous Demo Error:
```
ImportError: cannot import name 'IMoMorphRule' from 'SIL.LCModel'
```

### Current Status:
- RESOLVED: MorphRuleOperations.py routes via the correct LCM collections above
- The `= Any` stub in `core/types.py` is an inert annotation placeholder only

---

## Category 6: Unicode Console Errors
### [INFO] LOW Priority - 2 demos affected

**Issue**: Windows console (cp1252) cannot display Unicode characters beyond ASCII. FLEx linguistic data contains IPA symbols, tone markers, etc.

### Affected Demos:

1. **grammar_phoneme_operations_demo.py** (2 errors)
   ```
   ERROR: 'charmap' codec can't encode character '\u0298' in position 5
   ERROR: 'charmap' codec can't encode character '\u02b0' in position 10
   ```
   - IPA symbols: ʘ (bilabial click), ʰ (aspiration marker)

2. **notebook_note_operations_demo.py** (1 error)
   ```
   ERROR: 'charmap' codec can't encode characters in position 26-27
   ```
   - Unicode characters in note content

### Status:
- **Expected behavior** - not a bug
- Demos handle errors gracefully with try/except
- No crashes or data loss
- Only affects display, not functionality

---

## Category 7: API Signature Issues
### [WARN] MEDIUM Priority - 3 demos affected

**Issue**: Method signatures don't match what the demos expect.

### Affected Demos:

1. **textswords_media_operations_demo.py**
   ```
   ERROR: FLExProject.ObjectsIn() takes 2 positional arguments but 3 were given
   ```
   - Demo passes wrong number of arguments

2. **notebook_datanotebook_operations_demo.py**
   ```
   ERROR: Invalid notebook record object or HVO: Data Notebook
   ```
   - Demo passes invalid parameter type

3. **lexicon_reversal_operations_demo.py**
   ```
   ERROR in Cleanup: Object reference not set to an instance of an object.
   ```
   - [DONE] FIXED: `ReversalIndexEntryOperations.__GetEntryWS` (~line 621)
     accessed `entry.ReversalIndex.WritingSystem` without a null guard.
     On cascade-deleted or orphaned entries, `ReversalIndex` is `None`,
     producing a NullReferenceException. Fixed by inserting a null check:
     if `index is None`, raise `FP_ParameterError` with a message naming
     the orphaned entry (callers require a WS, so silent return is wrong).
     File: `flexicon/code/Reversal/ReversalIndexEntryOperations.py`

   Iterate-and-delete snapshot sweep (Cat 7 companion):
   - `ConstChartOperations.py` (~line 111): `for chart in discourse.ChartsOC`
     -- loop only yields (read-only generator). No change needed.
   - `DataNotebookOperations.py` SubRecordsOS loops -- all add to a new
     parent or read-only iterate. Single-item `.Remove()` calls are not
     inside loops over the same collection. No change needed.
   - `NoteOperations.py` RepliesOS/AnnotationsOC loops -- same: add-to-new-
     parent or read-only yield. Single `.Remove()` at delete site is not
     inside a collection loop. No change needed.
   Reference good pattern: `ReversalIndexEntryOperations.py:566`
   `list(entry.SubentriesOS)`.

---

## Category 8: Same-name fields with different LCM types
### [WARN] Recurring trap - prevention via documentation

**Issue**: Several LCM object types expose fields with identical names but different underlying types. Authors copying a working pattern from one type to another silently ship a type-confusion bug; the LCM model gives no warning at the Python boundary until assignment or read at runtime.

### The `Source` field

| Object type | `Source` field type | Correct access pattern |
|---|---|---|
| `ILexSense` | `ITsString` (single string with embedded ws handle) | Read `.Text` directly; write via `TsStringUtils.MakeString(text, ws_handle)` |
| `ILexEtymology` | **Does not exist.** See "The vanished `ILexEtymology.Source` field" below. | N/A -- use `LanguageNotes` (`IMultiString`) instead |
| `IStText` | `IMultiAccessorBase` (per-WS; virtualised; "Used to get Text.Source") | Same multi-WS access pattern as the old `ILexEtymology.Source` did; field lives on the `IStText` body of a `IText`, not on `ICmBaseAnnotation` |

Note: `ICmBaseAnnotation` does NOT expose a `Source` field. The source-of-confusion was that the `OverridesCellar.cs` helper `TextSourceForWs(int ws)` (line ~683) navigates from an annotation to its owning `IStText` to call `text.Source.get_String(ws)` -- it is a helper that *reads* `IStText.Source`, not a field on the annotation itself. The LCM declaration is in `InterfaceAdditions.cs` line 3018 inside `public partial interface IStText`.

Reference: see `LexSenseOperations._ReadTsString` / `_MakeTsString` (ITsString helpers, single source of truth on `BaseOperations`) versus `NoteOperations` which iterates ws handles for the `IMultiString` form. `EtymologyOperations` used to be listed here too, but see the correction immediately below -- it no longer touches a field named `Source` at all.

### The exception-feature field (`ProdRestrictRC`, issue #630)

| Object type | Exception-feature field(s) | Notes |
|---|---|---|
| `IMoStemMsa` | `ProdRestrictRC` | The only MSA type with a field literally named `ProdRestrictRC` |
| `IMoInflAffMsa` | `FromProdRestrictRC` | No `ProdRestrictRC`, no `ToProdRestrictRC` |
| `IMoDerivAffMsa` | `FromProdRestrictRC`, `ToProdRestrictRC` | Two independent collections |
| `IMoUnclassifiedAffixMsa` | *(none)* | |

All are reference collections of `ICmPossibility` drawn from
`MorphologicalDataOA.ProdRestrictOA` (not inflection classes).

### CORRECTED 2026-08-18: the vanished `ILexEtymology.Source` field

This table previously listed `ILexEtymology.Source` as `IMultiString`. That entry was **wrong** and has caused real breakage (flexicon issue tracker; live-LCM regression closed alongside the 4.4.1 release). Live reflection against the installed LCM (`dir()` on a freshly-`factory.Create()`'d, owned `ILexEtymology`) shows **no `Source` member at all** -- not renamed, not retyped, simply absent. `getattr(etymology, "Source")` raises `AttributeError` unconditionally.

The free-text "source language" concept this field used to carry now lives on a **different field name**, `LanguageNotes` (`IMultiString`, UI label "Source Language Notes" -- see `Language Explorer/Configuration/Parts/LexEntryParts.xml`, part `LexEtymology-Detail-LanguageNotes`). A separate, new, *controlled-vocabulary* field, `LanguageRS` (an `ILcmReferenceSequence<ICmPossibility>` onto the project's Languages list, UI label "Source Language"), also exists but is a distinct concept from the old free-text `Source` and is not a drop-in replacement.

| Object | Old (never existed) | Correct field | LCM type |
|---|---|---|---|
| `ILexEtymology` | ~~`Source`~~ | `LanguageNotes` | `IMultiString` (per-WS; same access pattern the stale entry described: `.get_String(ws)` / `.set_String(ws, ts_string)`) |
| `ILexEtymology` | *(n/a -- new field, not a rename)* | `LanguageRS` | `ILcmReferenceSequence<ICmPossibility>` (reference **sequence** onto the Languages list; see below) |

`EtymologyOperations.Create(source=...)`, `GetSource()`, `SetSource()`, `GetSyncableProperties()`, and `ApplySyncableProperties()` have all been repaired to read/write `LanguageNotes` under the hood; the public `source=` parameter and `GetSource`/`SetSource` method names, and the `"Source"` key in the syncable-properties dict, are kept as-is for API stability -- only the LCM-facing field they resolve to has changed.

### CORRECTED 2026-09-22: `LanguageRS` is a sequence, not `LanguageRA` (issue #325)

Live reflection (T0, issue #325) confirms there is **no** `LanguageRA` on `ILexEtymology` or its concrete impl -- the name was a mistaken atomic alias copied from other types. The real field is `LanguageRS` (RS suffix = ordered reference **sequence** onto the project's Languages list).

| Trap | Fact | Correct access |
|---|---|---|
| `item.LanguageRA = lang` | Field does not exist; permanent no-op under `hasattr` guards | Use `LanguageRS` on the **concrete** `LexEtymology` impl (`ILexEtymology` static dir omits it; live instances have it) |
| Single-language mental model | Sequence can hold multiple `ICmPossibility` entries in order | `GetLanguages()` / `SetLanguages()` (replace entire sequence); sync key `"language_rs"` is `list[str]` of GUIDs |
| `GetLanguage()` / `SetLanguage()` | Were silently broken (read/wrote nonexistent `LanguageRA`) | Deprecated with `[WARN]`; delegate to index-0 of `LanguageRS` via `GetLanguages()` / `SetLanguages()` |

Sync: `"language_rs"` replaces the removed `"LanguageRA"` key (atomic GUID or `None`). `"LanguageNotesRA"` never existed on the LCM and must not appear in payloads; free-text source language notes remain under the stable `"Source"` key backed by `LanguageNotes` (`IMultiString`).

Evidence: `specs/_archive/closed/325-syncable-properties/evidence/live-T0-etymology-raw.json`, `live-T3-syncable-properties.md` (section a).

### CORRECTED 2026-09-22: `ILexReference` type identity via `Owner`, not `ReferenceTypeRA` (issue #325)

| Trap | Fact | Correct access |
|---|---|---|
| `ReferenceTypeRA` | Does not exist on `ILexReference` (static or live dir) | Relation type = owning `ILexRefType`; sync key `"owner_guid"` = `str(item.Owner.Guid)` |
| Confusing with settable `Name` | `Name` is an optional multi-string label on the reference instance | Do **not** use `"name"` as the type discriminator in sync dicts |
| Target list omitted | `TargetsRS` is the ordered sequence of related objects | Sync key `"targets_rs"` = ordered `list[str]` GUIDs; apply replaces the sequence (warn-and-skip unresolved GUIDs) |
| Re-parenting | FLEx does not support changing structural owner by assignment | Different incoming `owner_guid` => delete old `ILexReference`, create new under target `ILexRefType` |

Evidence: `specs/_archive/closed/325-syncable-properties/evidence/live-T0-lexref-raw.json`, `live-T3-syncable-properties.md` (section b).

### Wrong element type / missing backreference (issues #828, #829, #830, #831, #832)

| Trap | Fact | Correct access |
|---|---|---|
| `MediaFilesOS` holds `ICmFile` | It holds `ICmMedia` (a wrapper whose `MediaFileRA` points at the `ICmFile`). Creating `ICmFile` and appending it to `MediaFilesOS` is the wrong type | Create via `ICmMediaFactory`; set `MediaFileRA` to the `ICmFile`. `PronunciationOperations.AddMediaFile` returns the `ICmMedia`. Same on `IRnGenericRec` via `DataNotebookOperations.GetMediaFiles` / `AddMediaFile` / `RemoveMediaFile` (#1259) |
| `ReferringLexReferences` | Does not exist on `ILexSense` or `ILexEntry`; reading it raises | Per sense: `LexSenseReferences`. Per entry: `LexEntryReferences`. Project-wide: `LexDb.ReferencesOA` -> each `ILexRefType` (recurse `SubPossibilitiesOS`) -> `MembersOC` |
| `InflectionClassesRC` on any allomorph (#830) | Exists only on `IMoAffixForm` (`MoAffixAllomorph`, `MoAffixProcess`). `MoStemAllomorph` has no such field; a stem's inflection class is the MSA's `InflectionClassRA` | Affix: `Allomorphs.Get/Add/RemoveInflectionClass`. Stem: `project.MSA.SetInflectionClass(msa, infl_class)` (the class is atomic and per sense) |
| `ILexExampleSentence.MediaFilesOS` (#831) | Does not exist. Example audio appears to be a file name stored in the audio writing-system alternative of `Example` (observed in surveyed projects; not yet exercised by flexicon tests) | Possibly write the file name with `Examples.SetExample` on the audio writing system (untested). The `Examples` media methods are deprecated (writers raise, readers return `[]` / `0`; removal in 5.0) |
| `DependentClausesRS` holds markers (#832) | It holds `IConstChartRow`. FLEx also sets the row's `ClauseType` (Dependent/Speech/Song) and the `StartDependentClauseGroup` / `EndDependentClauseGroup` flags; the Operations methods write only the collection, leaving a row `Normal`/`False`/`False` (a state FLEx essentially never produces) | Pass an `IConstChartRow` or its HVO to `Add/InsertDependentClause`; no Operations helper sets those row fields in 4.14.0 -- set `ClauseType` and the group flags on the row through raw LCM (warn-only on `Normal`; see `MIGRATION_GUIDE.md` #832) |

### CORRECTED 2026-09-22: `IText` media path (`MediaFilesRC` vs owning atomic) (issue #325)

| Trap | Fact | Correct access |
|---|---|---|
| `MediaFilesRC` | Not on `IText`; sync code that guarded on it never emitted media | Removed; sync key `"media_uris"` |
| `MediaFilesOA` on interface | Not on `IText` static interface; on concrete `DomainImpl.Text` | `cast_to_concrete(text)` then `MediaFilesOA` (may be `None`) |
| Container collection | `ICmMediaContainer` holds `MediaURIsOC` of `ICmMediaURI` | Each URI: `MediaURI` (string), optional `MediaFileRA` (file GUID) |
| `GetMediaFiles()` / `AddMediaFile()` | Historically used `MediaFilesOC` on the container | Fixed in issue #356: both use `MediaURIsOC` / `ICmMediaURI` (R4 path) |

Sync shape: `"media_uris": [{"uri": str, "file_guid": str|null}, ...]`. Live read-back of populated media was **not** verified in T3 (no media-bearing project available).

Evidence: `specs/_archive/closed/325-syncable-properties/evidence/live-T0-media-raw.json`, `live-T3-syncable-properties.md` (section c, R4 FAIL: unverified).

### CORRECTED 2026-09-22: `IConstChartMovedTextMarker` ownership (issue #325 / #290)

| Trap | Fact | Correct access |
|---|---|---|
| `IConstChartWordGroup.MovedTextMarkerOA` | Does not exist; always `None` | Navigate **from** marker: `WordGroupRA` points at the word group |
| Raw factory + setters | `Preposed` setter raises `NullReferenceException` without ownership context | Factory create -> insert into `row.CellsOS` (`IConstChartRow` owning sequence) **before** property sets |
| Setter order | Same pattern as `IConstChartWordGroup` (#290) | Set `WordGroupRA` and `ColumnRA`, then `Preposed` |

Evidence: `specs/_archive/closed/325-syncable-properties/evidence/live-T0-discourse-raw.json`, `live-T3-syncable-properties.md` (section d).

### CORRECTED 2026-09-22: `DoNotShowMainEntryInRC` on `ILexSense` (issue #325)

| Object | Field | Status |
|---|---|---|
| `ILexSense` | `DoNotShowMainEntryInRC` | **Absent** from interface and concrete impl (FieldWorks 9+); removed from `LexSenseOperations` sync payload |
| `ILexSense` | `DoNotPublishInRC` | Present; distinct concept -- keep in sync as frozenset of publication GUIDs |
| `ILexEntry` | `DoNotShowMainEntryInRC` | **Not verified** by issue #325 T0; entry-level sync/duplicate paths may still reference it until a separate reflection pass rules otherwise |

Do not copy the sense-level removal to `LexEntryOperations` based on R7 alone.

Evidence: `specs/_archive/closed/325-syncable-properties/evidence/live-T0-lexsense-raw.json`, `live-T3-syncable-properties.md` (section e).

### The `BaselineText` field

| Object type | `BaselineText` field type | Correct access pattern |
|---|---|---|
| `ISegment` | `ITsString` (single-WS, read-only computed) | Read via `.Text` on the returned `ITsString`; do NOT call `.get_String(ws)` (that is the `IMultiString` API and will raise `AttributeError` at runtime) |

How `ISegment.BaselineText` is computed: the getter at `OverridesCellar.cs:4397-4400` calls `((IStTxtPara)Owner).Contents.GetSubstring(BeginOffset, EndOffset)`. The backing store is the parent paragraph's `Contents` (`ITsString`). Because `BaselineText` is derived, it cannot be set directly.

To modify the text covered by a segment, you must rewrite `IStTxtPara.Contents` (or a region of it via `ITsStrBldr`) and then set `Contents` back. The LCM framework auto-re-derives segments and their offsets via `ContentsSideEffects` -> `AnalysisAdjuster.AdjustAnalysis` (see `StTxtPara.cs:533-577`).

Correct read:
```python
baseline = segment.BaselineText    # ITsString
text_value = baseline.Text         # plain Python string (single WS)
```

Common mistake -- treating BaselineText as multi-string:
```python
# WRONG: BaselineText is ITsString, not IMultiString
text_value = segment.BaselineText.get_String(ws_handle)   # AttributeError at runtime
```

Common mistake -- treating BaselineText as writable:
```python
# WRONG: BaselineText is a computed read-only property
segment.BaselineText = new_ts_string   # has no effect / raises AttributeError
```

LCM source references:
- Interface declaration: `InterfaceAdditions.cs:542` (`ITsString BaselineText { get; }` inside `ISegment`)
- Computed getter implementation: `OverridesCellar.cs:4396-4400` (inside `internal partial class Segment`)
- Side-effect chain that re-derives segments on Contents change: `StTxtPara.cs:533-577` (`ContentsSideEffects` / `OnContentsChanged` / `AnalysisAdjuster.AdjustAnalysis`)

### Why this matters

- Same field name + different LCM type = silent bug. The `hasattr` / duck-typing patterns common in this codebase mask the mismatch.
- `Source` has caused issues #36, #39, #40 -- the same shape recurs whenever an author looks at one Operations class to learn how to handle "Source" and applies the pattern to the wrong type.
- `MorphRA` caused issue #254 -- a variant of the same shape: not a same-name field changing type, but a wrong field entirely (`MorphRA`, the allomorph) mistaken for a differently-named one (`MorphTypeRA`, the type) because `MorphTypeRA` behaves correctly as a direct `IMoMorphType` on neighbouring `IMoForm`/`ILexSense` interfaces.
- `BaselineText` is the poster-child of the single-vs-multi confusion: it looks like any other text field on a text-bearing object, but it is single-WS `ITsString` while other fields on neighbouring types (like `ILexEtymology.LanguageNotes`) are per-WS `IMultiString`.

### The `MorphRA` field (issue #254, RESOLVED)

`IWfiMorphBundle.MorphRA` holds the bundle's linked **allomorph**
(`IMoForm`, concretely `MoStemAllomorph` or `MoAffixAllomorph`) -- **not**
its morph type. The morph type lives one hop further, at
`MorphRA.MorphTypeRA` (`IMoMorphType`).

| Object type | `MorphRA`-adjacent field | Type | Correct access pattern |
|---|---|---|---|
| `IWfiMorphBundle` | `MorphRA` | `IMoForm` (allomorph) | `bundle.MorphRA`; guard `is None` (~5% of bundles have no linked allomorph) |
| `IWfiMorphBundle` | (via `MorphRA`) `MorphTypeRA` | `IMoMorphType` (the type) | `bundle.MorphRA.MorphTypeRA`; guard both hops for `None` |
| `IMoForm` | `MorphTypeRA` | `IMoMorphType` | `MorphTypeRA` is directly the type here -- no extra hop |
| `ILexSense` | `MorphTypeRA` | `IMoMorphType` | Same direct pattern as `IMoForm` |

`WfiMorphBundleOperations.GetMorphType` returned `bundle.MorphRA` raw for
its whole life -- every caller received an allomorph from a method
promising a type. `SetMorphType` crashed at the .NET boundary
(`TypeError: SIL.LCModel.DomainImpl.MoMorphType value cannot be converted
to SIL.LCModel.IMoForm`) on every non-`None` call, since it wrote its
morph-type argument straight into the allomorph-typed `MorphRA` slot. The
bug looked plausible on a copy-paste review because `MorphTypeRA` genuinely
**is** a direct `IMoMorphType` on the neighbouring `IMoForm` and `ILexSense`
interfaces -- the trap is one field name (`MorphRA`) being mistaken for
another (`MorphTypeRA`) that behaves correctly elsewhere, not a same-name
field changing type across interfaces.

**Fix**: `GetMorphType` now returns `bundle.MorphRA.MorphTypeRA`
(`IMoMorphType`), guarding `MorphRA is None`. `SetMorphType` is retired --
always raises `FP_ParameterError`. A correctly-named `GetMorph`/`SetMorph`
pair now exposes `MorphRA` (the allomorph) under an accurate name.

### Test-authoring trap: `MoStemAllomorph.MorphTypeRA` is not `None` after `Add`

A freshly-created `MoStemAllomorph` (via `IMoStemAllomorphFactory`) added
to `entry.AlternateFormsOS` does **not** stay typeless: LCM auto-infers a
default `MorphTypeRA` of `"root"` as a side effect of the `Add` committing.
Anyone who assumes a newly-created `IMoForm` starts with
`MorphTypeRA is None` will be silently wrong -- there is no LCM warning,
just a populated field where a test expected an empty one.

To obtain a genuinely typeless `IMoForm` for testing, clear
`MorphTypeRA = None` explicitly in a **follow-up transaction** after the
`Add` has committed, then re-read to confirm.

Evidence: `specs/_archive/closed/254-getmorphtype-allomorph/evidence/live-cycle2-fix.md`
(item 4, Sena 3, 2026-09-06).

### The `SegmentRA` and `NaturalClassRA` fields (issue #326, RESOLVED)

`IPhSimpleContextSeg` and `IPhSimpleContextNC` previously had wrapper properties named `segment` and `natural_class` that read nonexistent `SegmentRA` and `NaturalClassRA` fields. Live reflection confirmed these fields do not exist on the real LCM types.

The actual fields are:

| Object type | Invented name | Real field | Real type | Notes |
|---|---|---|---|---|
| `IPhSimpleContextSeg` | `SegmentRA` | `FeatureStructureRA` | `IPhPhoneme` (cast from `IPhFeatureStructure`) | Live instances observed; the simple segment context points to a phoneme via the feature-structure link |
| `IPhSimpleContextNC` | `NaturalClassRA` | `FeatureStructureRA` | `IPhNaturalClass` (cast from `IPhFeatureStructure`) | Live instances observed; the simple natural-class context points to a natural class via the feature-structure link |

**Fix**: `PhonologicalContext.segment` and `.natural_class` properties now read `FeatureStructureRA` and cast/return the concrete type (`IPhPhoneme` / `IPhNaturalClass`). The property names are kept (for API stability) even though the field name changed.

Evidence: `specs/_archive/closed/326-phonological-wrapper-members/evidence/live-programmer-context-links.json` (2026-09-22, live reflection and read-back).

### The metathesis part model (issue #326, RESOLVED)

`IPhMetathesisRule` previously had wrapper properties `has_metathesis_parts` and `metathesis_parts` that read nonexistent `LeftPartOfMetathesisOS` and `RightPartOfMetathesisOS` fields. Live reflection confirmed these fields do not exist on the real LCM type.

The actual structure is:

| Field | Type | Notes |
|---|---|---|
| `StrucDescOS` | `ILcmOwningSequence<IPhContextOrVar>` | Ordered list of structural-description contexts; one continuous sequence containing the two swapped parts |
| `LeftSwitchIndex` | `int` | Start offset of the left swapped part in `StrucDescOS` |
| `LeftSwitchLimit` | `int` | End offset of the left swapped part (exclusive; `LeftSwitchLimit - LeftSwitchIndex` = length) |
| `RightSwitchIndex` | `int` | Start offset of the right swapped part in `StrucDescOS` |
| `RightSwitchLimit` | `int` | End offset of the right swapped part (exclusive) |

**Fix**: `PhonologicalRule.has_metathesis_parts` and `.metathesis_parts` now read `StrucDescOS` and extract the two parts using the switch indices/limits. Returns `(left_parts, right_parts)` tuple of `ContextCollection` items. This is a **BREAKING behavioral fix** (no signature change; corrected return value per house convention for minor-version repairs). Evidence: `specs/_archive/closed/326-phonological-wrapper-members/evidence/live-programmer-metathesis.json` (2026-09-22, live reflection and switch-index verification).

### The `ICmAnnotationDefn` scalar flags (issue #361 follow-up, RESOLVED)

#361 moved `AnnotationDefOperations.GetSyncableProperties` onto the real fields but left `hasattr`-guarded probes of the invented names in the getters, setters and `Duplicate`. `hasattr` on a nonexistent member is always False, so each getter returned its hard-coded default and each setter / copy was a silent no-op.

| Invented name | Real field | Old symptom |
|---|---|---|
| `AllowsMultiple` | `Multi` (`bool`) | `GetMultiple` always `True`; `SetMultiple` never wrote; `Duplicate` never copied |
| `CopyCutPasteAllowed` | `CopyCutPastable` (`bool`) | `GetCopyCutPasteAllowed` always `True` |
| `InstanceOf` | `InstanceOfSignature` (`int` class ID) | `GetInstanceOf` always `0`; `Duplicate` never copied |
| `AnnotationType` | **Does not exist**; no replacement field | `GetAnnotationType` always `0`, so `FindByType(n != 0)` finds nothing. Not changed here; this API needs a redesign rather than a rename |

**Fix**: the methods cast to `ICmAnnotationDefn` and use the real fields; `Duplicate` copies `InstanceOfSignature`, `AllowsInstanceOf`, `UserCanCreate`, `Multi` and `CopyCutPastable`. Evidence: `specs/live-verification-followups/evidence/live-annodef-multi.md` (2026-09-23, live reflection and read-back).

### CORRECTED 2026-09-28: `IPhPhonRuleFeat` has no `FeatureStructureRA` (issue #572)

Rule features are possibility-list items, not feature structures. An author
reaching for the `FeatureStructureRA` pattern that works on phonological
*contexts* (`IPhSimpleContextSeg` / `IPhSimpleContextNC`, Category 8 above)
will find nothing to read on a rule feature.

| Object type | Invented name | Real field | Real type | Notes |
|---|---|---|---|---|
| `IPhPhonRuleFeat` | `FeatureStructureRA` | *(does not exist)* | — | The feature's name is its own possibility `Name`; what it constrains hides behind the polymorphic `ItemRA` link |
| `IPhPhonRuleFeat` | — | `ItemRA` | `ICmObject` (concretely `IMoInflClass` or another `ICmPossibility`) | Read uncast; resolve the target's display name through `best_analysis_text` with no assumption about its type |

**Fix**: `RuleFeature.name` reads the feature's own `Name` via
`best_analysis_text`; `RuleFeature.item` reads `ItemRA` uncast (or `None`);
`RuleFeature.item_name` reads the target's `Name` via `best_analysis_text`
whatever the target turns out to be. Nothing in
`flexicon/code/System/rule_feature.py` reads `FeatureStructureRA`.

Evidence: `specs/572-phonological-rule-readers/evidence/live-US2-rules.md`
(SC-008 rule-feature half, constructed `TEST_` rule features re-queried by
GUID, 2026-09-28).

### CORRECTED 2026-09-28: `PhBoundaryContext` is `PhSimpleContextBdry` (issue #572)

The boundary-context wrapper and its `boundary_type` member were named after
a class that does not exist in the LCM. The real class is
`PhSimpleContextBdry`, and it carries no discriminator: a boundary's
identity is the `IPhBdryMarker` behind `FeatureStructureRA`.

| Invented name | Real name | Old symptom |
|---|---|---|
| `PhBoundaryContext` / `IPhBoundaryContext` | `PhSimpleContextBdry` | `ContextCollection.boundary_contexts()` filtered `by_type` on a class that never matches; `is_boundary_context` was always `False`, `as_boundary_context()` always `None` |
| `PhonologicalContext.boundary_type` | `boundary_marker` / `boundary_name` | Promised a `0=word, 1=morpheme` discriminator the LCM type does not have; retired silently (internal-only class), not repaired, because the name was the defect |

**Fix**: `is_boundary_context` tests the real class name,
`boundary_marker` returns `FeatureStructureRA` as `IPhBdryMarker` or
`None`, `boundary_name` returns the marker's name text or `""`, and every
read goes through the cast wrapper (`self._concrete`). Enforced by
`tests/test_issue572_boundary_context_ratchet.py`, which scans
`flexicon/`, `docs/` and `tests/` for the retired name with a three-entry
allowlist (the 4.x `CHANGELOG.md` history entry, the live surface probe
that records the retired class as absent, and this entry).

Evidence: `specs/572-phonological-rule-readers/evidence/live-US1-contexts.md`
(2026-09-28).

### CORRECTED 2026-09-28: `IPhPhonContext.Name` is an `IMultiString` (issue #572)

`PhonologicalContext.context_name` read `str(self._concrete.Name)`. `Name`
is an `IMultiString`, so `str()` returned the literal
`"SIL.LCModel.DomainImpl.MultiUnicodeAccessor"` for every context -- the
same single-vs-multi confusion as `ISegment.BaselineText` above, in the
opposite direction (multi read as single). The damage spread silently:
`ContextCollection.filter(name_contains=)` could never match anything, and
the copied docstring examples (`seg.Name`, `nc.Name`,
`wrapped.stratum.Name`, `slot.owner_pos.Name`, the `inspect_rule_final.py`
scratch script) all printed type names.

**Fix**: `context_name` reads through `best_analysis_text(Name)` (or `""`);
`description` reads the text of `DescriptionOA`'s name the same way. The
pattern audit repaired the six in-tree sites and deleted the seventh, the
dead WIP scratch script `inspect_rule_final.py` (recorded in
`specs/572-phonological-rule-readers/evidence/decisions.md`).

Evidence: `specs/572-phonological-rule-readers/evidence/live-US1-contexts.md`
(SC-004, every pooled and rule-referenced context in `morphboundary`,
2026-09-28).

### `IReversalIndex.WritingSystem` holds a language TAG, not a handle (issue #619)

`IReversalIndex.WritingSystem` is a `string` language tag (e.g. `"en"`).
Elsewhere in LCM a "writing system" is an `int` handle. `ReversalIndexOperations.Create`
documented `writing_system` as a handle and stored `str(writing_system)`,
writing a stringified integer (e.g. `"999000001"`) into the tag field.
The index then matched no real writing system, `FindByWritingSystem(handle)`
never found it (it compared a tag against `str(handle)`), and
`ReversalIndexEntryOperations.Create`'s `WSHandle(index.WritingSystem)`
fallback could not resolve it.

**Fix**: `Create` accepts a handle or a tag, validates it as an analysis
writing system, and always stores the writing system's canonical tag.
`FindByWritingSystem` resolves a handle or a (case/underscore-variant) tag
to the canonical tag before comparing; a value matching no known writing
system falls back to a plain string compare so a stale index can still be
located and deleted.

**Behaviour change**: because the lookup now really matches, a project that
already has an index for an analysis WS reports that WS as taken (a
duplicate `Create` raises `FP_ParameterError`, as documented). Previously the
mismatch let duplicate junk-tagged indexes be created. Existing projects may
contain indexes with a numeric `WritingSystem`; locate one with
`FindByWritingSystem(<that handle>)` and `Delete` it.

**Sibling sweep**: the only other `*.WritingSystem` / `WsSelector` / tag-field
assignment under `flexicon/code` was this one (`grep -rnE
"\.(WritingSystem|WritingSystemRA|WsSelector|Ws|Id)\s*="`). Readers
(`ReversalIndexEntryOperations` lines ~202/306/672, `LexSenseOperations`
~2361) pass the tag through `WSHandle()`/string ops and are correct.

### Recommended pattern

Before touching a field whose type you have not verified for *this specific LCM type*, check this table. If the type is not listed here, verify via the LCM source in `liblcm/src/SIL.LCModel/InterfaceAdditions.cs` or by reading another Operations class that already handles the same type correctly.

Future contributors are welcome to extend this table when they discover additional same-name / different-type collisions.

---

## Category 9: OC/OS confusion (unordered vs ordered collections)
### [WARN] Recurring trap - prevention via documentation and deprecation warnings

**Issue**: LCM collections come in two flavours:

- **OC (ILcmOwningCollection)** - *unordered*. Members have no defined position. Supports `Add()` and `Remove()`. Does NOT support `IndexOf()`, `Insert()`, or positional access. `Clear()` **cascade-deletes all owned objects** (P0 data corruption if misused).
- **OS (ILcmOwningSequence)** - *ordered*. Members have defined positions. Supports `Add()`, `Insert(index, obj)`, `IndexOf(obj)`, and index access.

The naming suffix (`OC` vs `OS`) encodes the type, but authors copying a Duplicate() pattern from an OS-bearing class to an OC-bearing class silently ship a bug. The Python boundary gives no warning until runtime.

### Detection signature

Any of these three sub-patterns applied to a `*OC`-suffixed property is a Category 9 bug:

| Sub-pattern | Example | Bug |
|---|---|---|
| Sub-pattern 1: IndexOf+Insert | `coll.Insert(coll.IndexOf(x)+1, y)` | `AttributeError`: OC has no `Insert()` |
| Sub-pattern 2: Clear+re-add loop | `coll.Clear(); for o in lst: coll.Add(o)` | `Clear()` cascade-deletes all owned objects (P0) |
| Sub-pattern 3: list().index() | `list(coll).index(x)` then `coll.Insert(...)` | Nondeterministic position; then `AttributeError` on `Insert()` |

### Resolution template

1. Replace the `insert_after` branch body with a `warnings.warn(..., DeprecationWarning)` call naming the specific OC collection.
2. Always call `coll.Add(duplicate)` regardless of the deprecated kwarg.
3. Flip the `insert_after` default from `True` to `False`.
4. If the method is `Reorder()` operating on an OC: convert the entire body to a no-op that emits `DeprecationWarning`. Never call `Clear()`.
5. For OS collections (`*OS`-suffixed), `IndexOf()` and `Insert()` remain correct and should not be changed.

```python
# WRONG (sub-pattern 1 on OC):
if insert_after:
    idx = parent.FooOC.IndexOf(source)
    parent.FooOC.Insert(idx + 1, duplicate)   # AttributeError
else:
    parent.FooOC.Add(duplicate)

# FIXED:
if insert_after:
    warnings.warn(
        "XxxOperations.Duplicate: insert_after is deprecated and ignored. "
        "FooOC is an unordered ILcmOwningCollection; positional insertion "
        "is not supported. The duplicate is always appended via Add().",
        DeprecationWarning,
        stacklevel=2,
    )
parent.FooOC.Add(duplicate)
```

### Relationship to Category 8

Category 8 and Category 9 are the same trap at different levels:

- **Category 8**: Same *field name*, different *LCM type* (e.g., `Source` is `ITsString` on `ILexSense` but does not exist at all on `ILexEtymology` -- see the correction above).
- **Category 9**: Same *variable name convention*, different *collection contract* (e.g., `FooOC` is unordered while `FooOS` is ordered).

---

## Category 10: SegmentOperations API changes (issues #172 / #174)
### [DONE] RESOLVED - SegmentOperations rework, June 2026

**Status**: Implemented in Cycle 3 of the issue #172 / #174 rework.

**Summary of changes** that downstream callers must know about:

| Change | Old API | New API |
|---|---|---|
| Segment enumeration | `GetAll()` (no args, project-wide) | `GetAll(paragraph)` — paragraph argument is **required** |
| Segment creation | `Create(paragraph, text)` | **Removed.** Use `AppendSentence(paragraph, text)` instead. |
| Paragraph reparse | `RebuildSegments(paragraph)` | Renamed to `ReparseParagraph(paragraph)` |
| Merge translation control | Not available | `MergeSegments(seg1, seg2, translation_policy='migrate'|'discard'|'reject')` |
| Duplicate | `Duplicate(segment)` | **Removed.** No safe LCM idiom for cloning a segment in isolation. |
| Segment notes read | Raw `ISegment.NotesOS` enumeration | `GetNotes(segment)` |
| Segment notes write | Raw `ICmBaseAnnotationFactory` + `NotesOS.Add` (pre-4.14.0) | `AddNote` / `CreateNote` on `NotesOS` (#1278) |

**Segment notes (`NotesOS`, issue #1278)**:

- Segment notes are owned `ICmBaseAnnotation` objects on `ISegment.NotesOS`, not
  LangProject notebook notes. Use `project.Segments.GetNotes` /
  `project.Segments.AddNote` (alias `CreateNote`); do **not** create them via
  `project.Notes` or assume `INoteFactory` is the supported segment-note path.
- Text lives on `ICmBaseAnnotation.Comment` (analysis WS by default; pass
  `wsHandle=` when needed). Optional `guid=` preserves identity across projects
  when reproducing notes during transfer.
- `ICmBaseAnnotation` has no `Source` field; that access pattern belongs to
  `IStText.Source` on text bodies (see Category 8).

**Why `Create` was removed**: Segments in LCM are not created independently. The correct idiom is to call `AppendSentence` (which edits `IStTxtPara.Contents` first, then calls `SegmentsOS.Add`). Calling `factory.Create()` and adding to `SegmentsOS` without first editing `Contents` produces a segment with no text backing, which AnalysisAdjuster cannot reconcile.

**Why `GetAll` now requires a paragraph**: Segments are strictly owned by paragraphs (`IStTxtPara.SegmentsOS`). There is no project-wide segment repository in LCM; a no-arg `GetAll()` would require iterating every text -> every paragraph, which is a hidden O(n) scan with no signalling to the caller. Explicit paragraph scope is correct.

**Write path ordering invariant** (applies to all mutators in this class):
1. Edit `IStTxtPara.Contents` via `TsStringBuilder` first.
2. Assign `builder.GetString()` back to `para.Contents` — this fires `ContentsSideEffects` -> `AnalysisAdjuster.AdjustAnalysis`, which reconciles all existing segment `BeginOffset` / `EndOffset` values automatically.
3. Then update `SegmentsOS` (`Add` / `Insert` / `Remove`).

**MergeSegments translation_policy constants** (use instead of bare strings):

```python
from flexicon.code.TextsWords.SegmentOperations import (
    TRANSLATION_POLICY_MIGRATE,   # 'migrate' — concatenate translations/notes into seg1
    TRANSLATION_POLICY_DISCARD,   # 'discard' — silently drop seg2 content
    TRANSLATION_POLICY_REJECT,    # 'reject'  — raise FP_ParameterError if seg2 has content
)
```

Bare string `'Migrate'` (wrong capitalisation) previously routed silently to the discard branch. The validation guard now raises `FP_ParameterError` for any unrecognised policy string.

**Migration guide for callers**:

```python
# OLD (broken):
segs = project.Segments.GetAll()
new_seg = project.Segments.Create(para, "New sentence.")

# NEW (correct):
# 1. Get a paragraph first (e.g. from ParagraphOperations or directly):
para = list(text.ContentsOA.ParagraphsOS)[0]
segs = list(project.Segments.GetAll(para))
new_seg = project.Segments.AppendSentence(para, "New sentence.")

# Merge with explicit policy:
from flexicon.code.TextsWords.SegmentOperations import TRANSLATION_POLICY_MIGRATE
merged = project.Segments.MergeSegments(seg1, seg2, translation_policy=TRANSLATION_POLICY_MIGRATE)

# Full reparse (destructive — wipes analyses and translations):
project.Segments.ReparseParagraph(para)
```

Both bugs share the root cause: a pattern that works correctly for one LCM type is copied to a different type without verifying the type contract.

### Affected sites table

| # | File | Collection | Sub-pattern(s) | Status |
|---|------|-----------|----------------|--------|
| 1 | `TextsWords/WfiGlossOperations.py` | `MeaningsOC` (Duplicate) | 1 | [DONE] Fixed #158 Cycle 2 |
| 2 | `TextsWords/WfiGlossOperations.py` | `MeaningsOC` (Reorder) | 2 | [DONE] Fixed #158 Cycle 2 |
| 3 | `TextsWords/WfiGlossOperations.py` | `MeaningsOC` (test) | -- | [DONE] test locked Cycle 2 |
| 4 | `Grammar/GramCatOperations.py` | `TypesOC` (Duplicate) | 1 | [DONE] Fixed #158 Cycle 3 -- site since deleted by #276 (see note) |
| 5 | `Notebook/NoteOperations.py` | `AnnotationsOC` (Duplicate) | 1 | [DONE] Fixed #158 Cycle 3 |
| 6 | `Notebook/NoteOperations.py` | `AnnotationsOC` (Reorder) | 2 | [DONE] Fixed #158 Cycle 3 |
| 7 | `Notebook/DataNotebookOperations.py` | `RecordsOC` (Duplicate) | 1 | [DONE] Fixed #158 Cycle 3 |
| 8 | `TextsWords/DiscourseOperations.py` | `ChartsOC` (Duplicate) | 1 | [DONE] Fixed #158 Cycle 3 |
| 9 | `TextsWords/WfiAnalysisOperations.py` | `AnalysesOC` (Duplicate) | 1+3 | [DONE] Fixed #158 Cycle 3 |

**Notes**:
- Sites 1-3 were fixed in #158 Cycle 2 (WfiGloss sweep).
- Sites 4-9 were fixed in #158 Cycle 3 (sibling sweep).
- Site 4 (GramCatOperations) **had** a mixed OC/OS `Duplicate()`: the subcategory branch used `SubPossibilitiesOS` (OS, correctly using IndexOf/Insert); only the top-level `TypesOC` branch required the #158 fix. **Superseded by #276 (2026-09-09):** `GramCatOperations` was walking the wrong collection entirely -- `MsFeatureSystemOA.TypesOC` holds `IFsFeatStrucType`, which is a structural template for feature structures and never a grammatical category. The class is now a thin deprecated subclass of `POSOperations`, and its whole `Duplicate()` (both branches) was deleted along with the `TypesOC` code path. Duplication of a category is now `POSOperations.Duplicate`, which uses `PartsOfSpeechOA.PossibilitiesOS` at top level and `SubPossibilitiesOS` below it -- both OS, so `IndexOf`/`Insert` are correct there and the OC sub-pattern no longer arises at this site. The #158 lesson (an OC takes `Add`, not `IndexOf`/`Insert`) remains live at sites 1-3 and 5-9. Row retained for history.
- Site 7 (DataNotebookOperations) similarly has a mixed OC/OS Duplicate(): the sub-record branch uses `SubRecordsOS` (OS, unchanged); only the top-level `RecordsOC` branch required the fix.
- Site 5 (NoteOperations.Duplicate) similarly dispatches between `RepliesOS` (OS, unchanged) and `AnnotationsOC` (OC, fixed).
- Site 9 (WfiAnalysisOperations) exhibited both sub-patterns 1 and 3 in the same if-block; one combined fix covers both.

---

## Category 11: Stale LCM object references (issue #205)
### [DONE] RESOLVED - `_ValidateParam` stale-reference guard

**Status**: Implemented. `BaseOperations._ValidateParam` now rejects deleted/invalid LCM objects framework-wide.

**Problem**: A cascade-deleted LCM object keeps a live .NET reference, but its internal Cache/Services pointers are torn down. Touching *any* property — read, edit, or delete — then raises `System.NullReferenceException` from deep inside LCM (e.g. `LcmSet.Remove` -> `CmObject.DeleteObject`), far from the call site that actually passed the stale reference. The concrete origin was `MSAOperations.ChangeAffixVariant`, where the new-MSA factory call cascade-deleted the old MSA (no senses left referencing it) and a subsequent `MorphoSyntaxAnalysesOC.Remove(old_msa)` NPE'd.

**Fix**: `_ValidateParam` (the entry-point null check nearly every operation already calls) additionally rejects LCM objects whose `IsValidObject` is `False`:

```python
if getattr(param, "IsValidObject", None) is False:
    raise FP_ParameterError(
        f"{param_name} refers to a deleted or invalid LCM object"
    )
```

This mirrors LCM's own guard pattern (`OverridesLing_Lex.cs:1500`). It converts an opaque downstream NPE into a clear `FP_ParameterError` naming the offending parameter.

**Why `getattr(..., None) is False`**: non-LCM parameters (`str`, `int`, `dict`, `list`, `bool`, plain objects) have no `IsValidObject` attribute, so `getattr` returns `None` and the guard is skipped. Only an explicit `False` triggers the error — a falsy-but-not-`False` value (e.g. `0`, `""`, empty dict, bare `False`) is never mistaken for an invalid object, and `IsValidObject == None` is likewise ignored.

**Coverage**: `tests/operations/test_validate_param_isvalidobject.py` (pure-Python, no LCM/FieldWorks required).

**Scope note**: the guard covers the dominant risk window — a stale reference passed in at method entry. It does *not* cover an object cascade-deleted *mid-method* by a prior mutation in the same call; those sites still need a local `if obj.IsValidObject:` check before the delete/remove (see #205 risk table).

---

## Category 12: Library-initialization / SLDR lifecycle traps (issue #249)

### [DONE] RESOLVED - `IsInitialized` probe replaces exception matching in `FLExInit`

**Status**: Implemented in `flexicon/code/FLExInit.py` (`FLExInitialize()` and
`FLExCleanup()`).

**Problem (symptom)**: A project open leaves the project's
`WritingSystemStore` with `.ldml` files renamed to `.ldml.bad`, a
`badldml.log` entry per file, writing systems silently re-synthesized from
defaults, and eventually a liblcm modal *"Unable to create writing system:
en"*. The cycle repeats on **every** open and never terminates. Observed
live: a `WritingSystemStore` left with no valid `.ldml` at all, and 16
quarantine events across 8 consecutive opens -- with the quarantine
happening 9 seconds *after* FLEx itself had written the file.

**Cause**: `Sldr.Initialize(True)` was wrapped in a bare `except Exception`
that logged `logger.warning("Sldr.Initialize failed (already
initialized?)")`. When initialization failed for a **real** reason, the SLDR
stayed down for the whole process. Every subsequent LDML read inside
liblcm's `CoreLdmlInFolderWritingSystemRepository` then threw *"The SLDR has
not been initialized"*; liblcm interprets that as a malformed file, so it
quarantines the `.ldml`, logs it, and rebuilds the writing system from
defaults. Data loss was negligible (only default content was ever
overwritten), but the failure was self-perpetuating and the **only** signal
it emitted was a WARNING on logger `flexicon.code.FLExInit` that
misattributed the cause -- which is why it went unnoticed.

The API-level defect is the shape: **matching an initializer's exception
message instead of probing the state the initializer guards on**. `Sldr`
publishes that state.

### Verified member table

Live reflection against **SIL.WritingSystems 18.0.0.0 / FieldWorks 9.3.10**:

| Member | Signature / type | Verified behaviour |
|---|---|---|
| `Sldr.IsInitialized` | `public static bool` (get-only) | Safe to read **before** any init; never throws. Mirrors the guard `Initialize()`/`Cleanup()` use internally. |
| `Sldr.Initialize(offlineTestMode)` | static; the parameter is optional, default `False` | A second call throws `System.InvalidOperationException`, and **never** re-applies the offline-mode argument. |
| `Sldr.Cleanup()` | static | Throws `System.InvalidOperationException` when the SLDR is cold (from the private `CheckInitialized()`). |
| `Sldr.OfflineMode` | **DOES NOT EXIST** | There is no such member. The parameter is named `offlineTestMode`. Do not write `Sldr.OfflineMode`. |
| `Sldr.LanguageTags` | static property | Reading it **before** init surfaces through pythonnet as a bare `TypeError` -- see the property-getter trap below. Populated (9596 entries) once initialized. |

### The two exact exception messages

Both are `System.InvalidOperationException`, and the message text is exact:

| Call | Condition | `e.Message` |
|---|---|---|
| `Sldr.Initialize(True)` | already initialized | `The SLDR has already been initialized.` |
| `Sldr.Cleanup()` | never initialized, or already cleaned up | `The SLDR has not been initialized.` |

The two are **not** symmetric ("has already been" vs "has not been"), so a
substring match written for one does not fire for the other.

### `Cleanup()` then `Initialize(True)` is a supported cycle

Verified: tearing the SLDR down and bringing it back up in the same process
works, and `Sldr.LanguageTags` repopulates (9596 entries). This resolves
the open question recorded in #249 -- a long-running GUI consumer that opens
and closes several projects in one process may legitimately cycle the SLDR.

### The pythonnet property-getter trap

Reading `Sldr.LanguageTags` before initialization does **not** raise the
`System.InvalidOperationException` you would expect. It surfaces as a bare:

```
TypeError: Exception has been thrown by the target of an invocation.
```

The inner `InvalidOperationException` -- and with it the message that names
the cause -- is **lost**. Only **method** calls are reliably exception-typed
across the pythonnet boundary; **CLR property getters** are not. So never
build state detection on a property read's exception type, and never assume
that a `TypeError` from a CLR property access is a Python-side type problem.

### Correct access pattern

Probe the state. Keep the `except` only as a race backstop, narrowed to the
one type and the one message, and re-raise everything else:

```python
import System
from SIL.WritingSystems import Sldr

# Startup
if Sldr.IsInitialized:
    logger.debug("Sldr already initialized; skipping Sldr.Initialize()")
else:
    try:
        Sldr.Initialize(True)          # offlineTestMode=True
    except System.InvalidOperationException as e:
        # Backstop for the check-then-act race only: Initialize()/Cleanup()
        # serialize on a private lock, so another thread can win between
        # the probe and the call. Anything else is a real failure.
        if "already been initialized" not in e.Message:
            raise
        logger.debug("Sldr was initialized concurrently; continuing")

# Teardown -- must tolerate already being done.
if Sldr.IsInitialized:
    Sldr.Cleanup()
```

Because the probe means the benign case never raises, repeated
`FLExInitialize()` calls stay a genuine no-op -- which the shipped examples
and per-test `setUp` rely on. The matching `IsInitialized` guard in
`FLExCleanup()` fixes a second, independent defect: the previously
unguarded `Sldr.Cleanup()` made `FLExCleanup()` raise whenever
`FLExInitialize()` had never run or cleanup ran twice, and several shipped
scripts under `examples/` call it twice by design.

### [WARN] Anti-patterns

```python
# WRONG -- converts a hard failure into silent, self-perpetuating
# downstream data damage, and misattributes the cause in the log.
try:
    Sldr.Initialize(True)
except Exception:
    logger.warning("Sldr.Initialize failed (already initialized?)")

# WRONG -- no such member.
Sldr.OfflineMode = True

# WRONG -- the InvalidOperationException is lost; you get a bare TypeError.
try:
    tags = Sldr.LanguageTags
except System.InvalidOperationException:
    Sldr.Initialize(True)

# WRONG -- teardown that cannot be run twice.
Sldr.Cleanup()
```

### Relationship to issue #179 (issue #179, RESOLVED -- commit e42da05)

Issue #179 (*"WritingSystemOperations.Create leaves orphan tags; SLDR
teardown in unit tests marks .ldml files as bad"*) shows the **same
`.ldml.bad` symptom** but is **not a duplicate** -- the cause is the
opposite half of the same lifecycle:

| | #179 | #249 |
|---|---|---|
| Cause | SLDR was **torn down mid-session** | SLDR **never came up**, and the failure was hidden |
| Where | Unit-test teardown | The production init path |
| Fix | Removed `FLExCleanup()` from test teardown, plus a `WritingSystemOperations.Create` registration fix | `IsInitialized` probes in `FLExInitialize()`/`FLExCleanup()`; narrowed `except`; genuine failures now propagate |
| Lines changed in `FLExInit.py` | **0** | The whole SLDR init/cleanup block |

Either half of the lifecycle going wrong produces `.ldml.bad`, so the
symptom alone does not identify which. Check whether `Sldr.IsInitialized`
is `False` at the time of the LDML read, and whether anything called
`Sldr.Cleanup()` earlier in the process.

### Corollary: there is exactly one `Sldr.Initialize()` call site (issue #264)

`FLExInitialize()` (above) is the **only** place in the repo allowed to call
`Sldr.Initialize(...)`. `tests/conftest.py` used to make a second, bare call
ten lines before invoking `FLExInitialize()`, which made the offline
suite's pass/fail count order-dependent: whichever module happened to
initialize SLDR first decided the outcome for hundreds of tests, and the
loser's raw call threw `System.InvalidOperationException` uncaught. The fix
was to delete the second call, not to add a second guarded helper --
`FLExInitialize()` already is that helper, and a duplicate would only be
another seam to keep in sync with it.
`tests/test_264_sldr_single_init_path.py` ratchets this statically (an AST
walk, in the spirit of `tests/test_flexlibs2_alias_ratchet.py`, that fails
if any executable `Sldr.Initialize(...)` call appears outside
`flexicon/code/FLExInit.py`).

### See also

- `docs/EXCEPTION_HANDLING.md` -- "Library Initialization and the SLDR
  Lifecycle" for the general rule and the bare-except reasoning.

---

## Category 13: Wrapper objects from GetAll() reaching a raw pythonnet resolver (issue #449)

Four `GetAll()`-family methods return `LCMObjectWrapper` items instead of
raw LCM objects: `AllomorphOperations.GetAll`, `MSAOperations.GetAll`,
`MorphRuleOperations.GetAll`/`GetAllCompoundRules`/
`GetAllAffixTemplates`/`GetAllAffixTemplatesForPOS`, and
`PhonologicalRuleOperations.GetAll`. Feeding one of those items straight
back into another Operations method used to crash or silently no-op,
because pythonnet cannot cast a plain Python wrapper object to an
interface (`TypeError: object does not implement IMoAffixAllomorph`), and
wrapper instances define no `__eq__` against a raw LCM object (so
`sequence[i] == item`, `IndexOf(item)`, and `Remove(item)` all silently
fail to find the item).

```python
# WRONG (raised TypeError before the fix):
for a in project.Allomorphs.GetAll(entry):
    form = project.Allomorphs.GetForm(a)   # a is an Allomorph wrapper

# FIXED: GetForm (and every other resolver-backed method on
# AllomorphOperations, MSAOperations, MorphRuleOperations,
# PhonologicalRuleOperations, WfiMorphBundleOperations.SetMorph/SetMSA,
# LexSenseOperations.SetGrammaticalInfo, and BaseOperations'
# MoveUp/MoveDown/MoveToIndex/MoveBefore/MoveAfter/Swap) now unwraps the
# wrapper internally via BaseOperations._UnwrapLcm, so the call above just
# works.

# A caller that wants to perform its OWN pythonnet interface cast still
# needs the raw object, via the public `lcm_object` property:
from SIL.LCModel import IMoStemAllomorph
IMoStemAllomorph(a.lcm_object)   # NOT IMoStemAllomorph(a)
```

Fix: a single `BaseOperations._UnwrapLcm(obj)` helper -- `LCMObjectWrapper`
-> `.lcm_object`, `PythonicWrapper` -> `PythonicWrapper.unwrap()`, anything
else (int, str, None, raw LCM object) passed through unchanged -- applied
at every private resolver reachable with a wrapper. Uses `isinstance`
checks, not `hasattr` duck-typing, since both wrapper types proxy unknown
attribute access to the wrapped LCM object.

## Category 14: `IMoInflAffixSlot` had no readers (issue #542)

`POSOperations.CreateAffixSlot` (#255) could create an affix slot, but
`AffixTemplate.prefix_slots`/`suffix_slots`/`proclitic_slots`/
`enclitic_slots` and `POSOperations.GetAffixSlots` all returned the raw
`IMoInflAffixSlot` objects, so the documented `print(f"...{slot.Name}")`
idiom printed an `IMultiUnicode` object, not text -- pushing callers to
raw LCM casts to read a slot's name, optionality, or filling affixes.

Live reflection (`clr.GetClrType(IMoInflAffixSlot)`, 2026-09-26) confirms
the field shapes:

| Field | LCM type | Correct access |
|---|---|---|
| `Name` | `IMultiUnicode` | `ITsString(slot.Name.get_String(wsHandle)).Text`, normalized with `normalize_text()` |
| `Optional` | `System.Boolean` | Plain bool, read/write directly |
| `Affixes` | `IEnumerable<IMoInflAffMsa>` | Direct back-reference to every MSA whose `SlotsRC` contains this slot -- the exact inverse of `IMoInflAffMsa.SlotsRC` (see `MSAOperations.GetInflAffMsaSlots`, issue #543). No repository scan or entry walk needed. |

Fix: `POSOperations.GetSlotName`/`SetSlotName`/`IsSlotOptional`/
`SetSlotOptional`/`GetAffixesInSlot`, plus a new `AffixSlot` wrapper
(`flexicon/code/Grammar/affix_slot.py`, modeled on `AffixTemplate`)
returned from `GetAffixSlots` and the four `AffixTemplate.*_slots`
properties. `AffixSlot` is an `LCMObjectWrapper` subclass, so it still
proxies `.Name`/`.Optional`/`.Hvo` through to the raw LCM object --
existing callers passing a returned slot into
`MSAOperations.SetInflAffMsaSlots` or `MorphRuleOperations.AddSlotToTemplate`
are unaffected, since both already unwrap `LCMObjectWrapper` instances
(`_UnwrapLcm`/`hasattr(obj, "_obj")`) before casting.

All five new `POSOperations` methods resolve their `slot_or_hvo` argument
through a private `__ResolveSlot` helper that performs a real pythonnet
cast to `IMoInflAffixSlot` and raises `FP_ParameterError` on a miss, rather
than the never-raising `hasattr`-probe shape used by `__ResolveObject` --
see the 4.10.0 live-gate note in Category 13 about resolvers "that never
cast".

Known follow-on, deliberately left open by this fix: `MorphRuleOperations`
has two bare-owner bugs unrelated to wrappers --
`Delete()`'s `MoInflAffixTemplate` branch and `__DuplicateAffixTemplate`
both call `self._GetObject(rule.Owner.Hvo)` / `source.Owner.Hvo`, which
returns a bare `ICmObject` lacking `AffixTemplatesOS`, so the template
branch of `Delete` silently deletes nothing and `__DuplicateAffixTemplate`
raises `AttributeError`. That defect occurs with or without a wrapper and
needs a typed-owner resolver (`_GetTypedOwner`), not `_UnwrapLcm`; tracked
separately.

---

## Category 14: Write-only feature-structure API (issue #544)

**Problem**: `InflectionFeatures.MakeFeatStruc(specs, owner=msa, ...)`
writes an MSA's feature structure (`IMoStemMsa.MsFeaturesOA`,
`IMoInflAffMsa.InflFeatsOA`, `IMoDerivAffMsa.From`/`ToMsFeaturesOA`), but
until this fix there was no public way to read one back -- callers had
to hand-roll a recursive `IFsFeatStruc`/`IFsClosedValue`/
`IFsComplexValue` walk. The private helper that already did this walk
(`MSAOperations.__CaptureFeatureStrucProp`, used only by
`GetSyncableProperties`) returns the C4 SYNC WIRE FORMAT
(`{"TypeGuid": ..., "specs": {...}}`, with an extra `"Guid"` key on
nested levels) -- a shape `MakeFeatStruc` does NOT accept back. Note
that `POSOperations.GetDefaultFeatures`/`GetInherFeatVal` (the
part-of-speech precedent for this same read gap) DO return raw C4 --
that is a pre-existing, narrower design choice for POS and is untouched
by this fix.

**Fix**: `MSAOperations` gained five public getters --
`GetStemFeatures`, `GetInflAffFeatures`, `GetDerivFromFeatures`,
`GetDerivToFeatures`, and a dispatching `GetFeatures(sense_or_msa,
slot=None)` -- each returning a plain recursive
`{featureGuid: valueGuid | {...}}` dict: the exact shape
`_MakeFeatStruc` resolves GUID-string operands against, so
`MakeFeatStruc(getter_output, owner=other_msa)` reproduces an
equivalent feature structure on another owner. A private
`__C4ToFeatStrucSpec` converter performs the one conversion (C4 ->
`MakeFeatStruc` input), recursively for nested `IFsComplexValue`
levels, dropping `TypeGuid` at every level (not part of the
`MakeFeatStruc` input shape, and `_MakeFeatStruc` never writes `TypeRA`
back regardless -- a pre-existing `MakeFeatStruc` limitation, not
something this fix introduces).

Semantics locked by the offline test suite
(`tests/operations/test_msa_feature_getters.py`): `None` when the owning
property is null OR the sense has no MSA OR an explicit getter is
called on the wrong MSA class (mirrors `GetInflAffMsaSlots`'s graceful
non-raise, applied to a `None`-shaped return); `{}` when a struct exists
but is empty; `FP_ParameterError` when `GetFeatures` resolves to
`MoDerivAffMsa` and `slot` is not `"From"`/`"To"` (never guessed, same
policy as `_ResolveFeatureStrucOwner` itself); `FP_NullParameterError`
for a null `sense_or_msa`.

```python
# Round-trip a stem MSA's feature structure onto a different owner:
spec = project.MSA.GetStemFeatures(sense)
if spec is not None:
    project.InflectionFeatures.MakeFeatStruc(spec, owner=other_stem_msa)
```

---

## Category 15: Unreadable GUID feature-structure specs (issue #557)

**Problem**: The #544 getters deliberately key their output by GUID
(`{featGuid: valGuid | {...}}`) because feature names and abbreviations
can be renamed or collide, which makes them unsafe round-trip keys. That
output is unreadable to a person, so scripts and reports that print each
sense's MSA features were hand-rolling the GUID -> abbreviation lookup,
which needs raw LCM access (`ServiceLocator.GetObject`, `IFsFeatDefn` /
`IFsSymFeatVal` casts).

**Fix**: `InflectionFeatures.DescribeFeatStruc(fs_or_spec, slot=None)`
returns a display string such as `"[nc: 1/2; num: sg]"`, with complex
values nested (`"[agr: [pers: 3; num: pl]]"`). It accepts the #544 spec
dict, the C4 sync dict, an `IFsFeatStruc`, or any feature-structure owner
(MSA, POS, natural class, ...; `slot=` for the two-slot owners). Labels
use the analysis abbreviation, then the name, then the raw key, so a
stale GUID is shown rather than dropped. It returns `""` for `None` or a
null owning property and `"[]"` for an empty structure.

The result is for display only. It is not valid `MakeFeatStruc` input,
so keep the GUID spec for round-trips.

```python
spec = project.MSA.GetFeatures(sense)
print(project.InflectionFeatures.DescribeFeatStruc(spec))  # [nc: 1/2; num: sg]
```

## Category 16: Writing-system store left behind / unattributed change log (issues #607, #608)

### [DONE] RESOLVED - `WritingSystems.Delete` reaches the store; change log attributed to flexicon

**#607 -- behaviour change.** `WritingSystemOperations.Delete` used to only
remove the writing system from the vernacular/analysis lists: the
`WritingSystemStore/<tag>.ldml` stayed (so `ExistsInStore(tag)` was still
True) and no `<Delete>` change-log entry was written, contradicting its
docstring. It now calls LCM's `WritingSystemServices.DeleteWritingSystem`
and saves the writing-system store, as FieldWorks does: the `.ldml` moves to
`WritingSystemStore/trash/`, `idchangelog.xml` gains a `<Delete>` entry (the
earlier `<Add>` stays; the log is append-only), and `ExistsInStore(tag)` is
False. **Callers must know:** LCM's routine also purges every string
alternative/run in that writing system from the project data, exactly as the
FLEx UI does; there is no in-use check.

**#608.** libpalaso stamps change-log entries from
`Assembly.GetEntryAssembly()`, which is null under Python, giving
`Producer="???" ProducerVersion="unknown"`. `FLExProject.OpenProject` (write
enabled only) now installs a pass-through change-log data mapper
(`flexicon/code/Shared/ws_change_log.py`) that stamps unattributed entries
`Producer="flexicon" ProducerVersion="<flexicon.version>"`. FieldWorks'
own entries are untouched. Best effort: failure is logged and never blocks
opening a project.

Live evidence: `specs/607-608-ws-store/evidence/live-607.md`.

**#625 -- `Create`/`Ensure` now save the store too.** They used to add the
writing system to the LCM and leave `<tag>.ldml` and the `idchangelog.xml`
`<Add>` entry to the next store save or `CloseProject`. They now save the
store right after the operation's unit of work closes (shared helper
`_SaveWritingSystemStore`, also used by `Delete`). `Ensure` on a tag already
active in the requested category is still a no-op and does not save. Verified
live inside a caller's `Transaction`, an `UndoableOperation`, and on a
`FromOpenProject` attached view: the save is safe there. The store write is
not undone if an outer unit of work later rolls back. If the save itself
fails, `FP_RuntimeError` is raised; the in-memory change stays and is
written by the next store save/close.

Live evidence: `specs/625-ws-create-save-store/evidence/live-625.md`.

**#997 -- store-wide lookup vs active union (resolved).** On live LCM,
``ServiceLocator.WritingSystems.AllWritingSystems`` is only the active
vernacular/analysis union, not the LDML store
(``WritingSystemManager.WritingSystems``). ``ExistsInStore``,
``_GetWSByTag``, and ``_GetWSByHandle`` now read the manager store;
``GetAll()`` and sync apply write targets are unchanged. New
``GetAllInStore()`` enumerates every stored tag. Sync export can opt in with
``GetSyncableProperties(..., include_stored_inactive=True)`` or
``FLExProject.GetMultiStringDict(..., include_stored_inactive=True)``;
capability ``sync-stored-writing-systems`` is on ``flexicon.CAPABILITIES``.

Live evidence: `specs/997-ws-store/evidence/live-997.md`.

---

## Category 16: Wrong-type resolver arguments (issue #618)
### [DONE] RESOLVED - typed `FP_ParameterError` instead of raw `AttributeError`

**Issue**: Operations resolvers (`BaseOperations._GetObject` and the per-class
private `__Resolve*` / `__Get*Object` helpers) handled an int HVO, then
returned any other argument unchanged. A `str`, `list`, `float` or `None`
passed where an object or HVO belongs therefore failed deep inside the
calling method with a raw `AttributeError` (for example
`'str' object has no attribute 'Name'`), which an MCP/agent caller sees as an
internal error with nothing to act on (issue #600 showed 14 consecutive
retries from this shape).

**Behaviour now**: every resolver raises
`FP_ParameterError("Expected <type> object or an int HVO, got <actual type>.")`
for `None` or a builtin scalar/container (`str`, `bytes`, `float`, `bool`,
`list`, `tuple`, `dict`, `set`). The check lives in
`flexicon/code/Shared/arg_checks.py` (`require_lcm_object`,
`is_non_lcm_value`). Resolvers that already ran `_ValidateParam` keep their
`FP_NullParameterError` for `None`.

Deliberately a blacklist, not a `hasattr(value, "Hvo")` test: wrappers
(unwrapped by `_UnwrapLcm` first), raw pythonnet objects and duck-typed test
doubles pass through unchanged, preserving object identity.

**Behaviour change to be aware of**: a GUID `str` passed to
`AllomorphOperations.__GetAllomorphObject` or `POSOperations.__ResolveObject`
used to be returned unresolved (and then fail later); it now raises
`FP_ParameterError`. GUID-string support remains out of scope there.

**Not changed (accept a GUID `str` by design)**:
`MSAOperations.__ResolveInflectionClass`, `__ResolveExceptionFeature` and
`__GetMsaObject` resolve a GUID string through `project.Object(str)`; they are
unchanged.

**Tests**: `tests/operations/test_issue618_resolver_type_check.py` (offline,
every resolver x wrong-type argument) and
`tests/operations/test_issue618_resolver_type_check_live.py` (sandbox).

---

## Summary Statistics

### By Status (Updated):

| Status | Count | Impact |
|--------|-------|--------|
| [DONE] RESOLVED | 11 | Property aliases - fully functional |
| [OK] VERIFIED | 7 | GetAll signatures - working as designed |
| [WARN] MEDIUM | 17 | Partial functionality, design decisions needed |
| [ERROR] CRITICAL | 1 | Cannot use Operations class at all |
| [INFO] LOW | 2 | Display only, no functional impact |

**Total WARN count reduced from 28 to approximately 17** (11 fixed by property aliases)

### By Severity (Previous):

| Severity | Count | Impact |
|----------|-------|--------|
| [ERROR] CRITICAL | 1 | Cannot use Operations class at all |
| [WARN] MEDIUM | 17 | Operations class partially functional |
| [INFO] LOW | 2 | Display only, no functional impact |

### By Domain:

| Domain | WARN Demos | Main Issues |
|--------|------------|-------------|
| Grammar | 3 | Wrong interfaces, import error |
| Lexicon | 9 | Missing required args, wrong interfaces |
| TextsWords | 1 | API signature |
| Notebook | 4 | Missing FLExProject props, missing methods |
| Lists | 6 | Missing FLExProject props |
| System | 5 | Missing FLExProject props, missing methods |

---

## Recommendations

### Completed (Phase 0-3)

1. [DONE] **Category 1 - Property Aliases**: All 11 Operations classes now accessible as properties
2. [OK] **Category 2 - GetAll Signatures**: Verified working correctly with optional parameters
3. [DONE] **Exception Handling (Phase 1)**: 20 bare excepts replaced with specific exception types
4. [DONE] **Quick-Win Features (Phase 2)**: 4 features implemented (string lookups, homograph renumbering, etc.)

### High Priority (Remaining)

5. [DONE] **Fix Category 5**: MorphRuleOperations import error RESOLVED
   - `IMoMorphRule` has no LCM backing; routing now uses correct collections
   - Status: RESOLVED

### Medium Priority (Design Decisions Needed)

6. **Address Category 3**: Document interface limitations
   - Add notes to API docs about which properties are unavailable
   - Provide workarounds where possible
   - Status: PENDING

7. **Address Category 4**: Implement missing methods or remove from docs
   - [DONE] ProjectSettingsOperations: 5 methods added (GetProjectGuid, GetProjectDescription,
     GetExternalLink, GetAnalysisWritingSystem, GetVernacularWritingSystem);
     GetProjectStatus intentionally dropped (no LCM backing)
   - Plural forms GetAnalysisWritingSystems / GetVernacularWritingSystems already existed
   - Status: PARTIALLY RESOLVED (remaining Category 4 items are separate)

### Low Priority (Documentation/Polish)

8. **Category 6**: Accept as expected behavior, document in FAQ
9. **Category 7**: Fix demo code and validate signatures
10. **Phase 4**: Complete testing for new capabilities

---

## Issues #926 / #932: HierarchicalImporter created owned objects without their owner

`HierarchicalImporter._import_objects` never passed `parent_obj` to
`MergeOperations.create_object`, and `create_object` guessed the `Create()`
call from whether the source ops had `GetForm`, `GetLexemeForm` or
`GetName`. Two further faults sat underneath: the importer looked up
Operations by LCM class name (`project.LexSense`; the accessor is
`project.Senses`), and the guessed calls were wrong for most types --
etymologies went down the allomorph path, `LexEntry.Create` was handed a
source-project `IMoMorphType` object instead of a name, and senses,
examples, POS and semantic domains fell through to a no-argument
`Create()`.

- `create_object` now uses `CREATE_STRATEGIES` (`flexicon/sync/merge_ops.py`),
  an explicit recipe per Operations class: LexEntry, Senses, Examples,
  Allomorphs, Pronunciations, Etymology, POS and SemanticDomains, plus a
  name-only `Create(name)` for the classes the old `GetName` probe served
  (Environments, NaturalClasses, PhonRules, Strata, Agents, Person,
  Location, Anthropology, Texts, ...). The recipe belongs to the class that
  *defines* `Create`, so `GramCatOperations` (a `POSOperations` subclass
  with its own `Create(name, parent)`) is not handed the POS recipe.
- Any other class raises `FP_ParameterError` instead of being called with
  guessed arguments, and an owned type without `parent_obj` raises too.
  Only plain values cross projects; morph types go by name.
- Every supported `Create` rejects an empty name / gloss / form. Since
  #939 the create-time text is read per writing system (see the #939
  section below); an object with no text the target can hold is skipped
  or created with `***`, not failed.
- The importer maps source GUIDs to the target objects it created and
  resolves each owned object's target owner from the graph's OWNERSHIP edge
  (falling back to the LCM `Owner`). A child whose owner is unavailable is
  reported as an error, never created unowned.
- When an entry's senses are imported with it, the importer passes
  `create_blank_sense=False`, so the copy has no extra blank sense.
- The source lexeme form maps onto the target entry's own `LexemeFormOA`
  (made by `LexEntry.Create`) instead of becoming a duplicate allomorph.
- `MoMorphType` and `LexEntryRef` have no creation path; they are refused
  per object.
- `FLExProject.Object()` returns a bare `ICmObject` (verified live), on
  which `DependencyResolver`'s `hasattr(obj, "SensesOS")` is False. The
  importer's GUID lookups and the LCM `Owner` fallback now
  `cast_to_concrete` the result; before, the owned tree was silently never
  discovered. (`DependencyResolver` casts every object it reads since #933.)

Behaviour change for `SyncEngine` / `SelectiveImport`: they still call
`create_object` without a parent, so owned types (Senses, Allomorphs, ...)
now fail with a clear `FP_ParameterError` instead of a confusing LCM error.

Known gaps (not fixed here): the writing-system gap first listed here
(source default-WS text under the target's default writing system; live, a
Sena `seh` example landed in Target's `etu`) is fixed by #939, below.
`DependencyResolver.reference_map` typed
`LexSense.MorphoSyntaxAnalysisRA` as `PartOfSpeech`, but it is an
entry-owned MSA; fixed by #933 (below). Morph types
are matched by analysis-language name; matching by their fixed GUIDs would
be sturdier.

---

## Issues #933 / #934 / #927: DependencyResolver maps and HierarchicalImporter error policy

**#933: resolver maps.** `DependencyResolver.ownership_map` /
`reference_map` were never read against a real project.

| Map entry (before) | Problem | Now |
|---|---|---|
| `LexSense.MorphoSyntaxAnalysisRA` -> `PartOfSpeech` | An entry-owned `IMoMorphSynAnalysis`, not a POS. With `resolve_references=True` the MSA was imported as a POS. | POS read through the cast MSA: `PartOfSpeechRA`, or `FromPartOfSpeechRA` / `ToPartOfSpeechRA` on a derivational MSA. The MSA is not in the graph. |
| `LexEntry.VariantEntryTypesRS` (ownership) | An `ILexEntryRef` property, and RS was never read in the ownership map. | Removed. `EntryRefsOS` is not followed (no import path for `LexEntryRef`). |
| `MoForm.PhonEnvironmentsRC` (ownership) | No such property (`PhoneEnvRC`, on stem/affix allomorphs only), RC never read. | Removed and not followed: environment import copies only a name, and references are not re-linked (#953). |
| `LexEntry.VariantFormEntryBackRefs` (reference) | Back-references: the `ILexEntryRef` objects pointing AT the entry, typed as `LexEntry`. | Removed. |

- `_read_path` casts each object to its concrete interface before reading
  it. Collection items (`AlternateFormsOS` -> `IMoForm`) and atomic
  references (`MorphoSyntaxAnalysisRA` -> `IMoMorphSynAnalysis`) are typed
  as a base interface, which hides derived members.
- The graph stores the cast object. A referenced object that is not in the
  target is resolved from the object already read, not looked up again by
  GUID.
- A map entry whose suffix the resolver cannot read (RS / RC in the
  ownership map, a back-reference) raises `ValueError` at construction.
- Deliberately not followed: `ILexEntry.EntryRefsOS`,
  `ILexEntry.MorphoSyntaxAnalysesOC`, `ILexSense.PicturesOS`,
  `ILexSense.ExtendedNoteOS` and allomorph
  `PhoneEnvRC`. The importer has no faithful creation path for them, and
  every one would be a per-object error.
- Linking imported senses to their POS / domains (#953) and the default
  validation (#962): see the next section.

**#934: error policy.**
- `HierarchicalImporter` records only data errors per object
  (`dependency_resolver.IMPORT_DATA_ERRORS`: `FP_RuntimeError` except
  `FP_ReadOnlyError`, `ValueError`, .NET `System.Exception`). Everything
  else propagates. (Until #954, `MergeOperations` wrapped every failure in
  `RuntimeError` and the importer classified `__cause__`; see below.)
- `_get_operations` raises `FP_ParameterError` for a type with no accessor,
  so an unsupported type stays a per-object error.
- Dry runs count `SyncResult.num_would_create` instead of `num_skipped`.

**#927.**
- `import_related(config=...)` honours `allow_cycles` / `validate_all`.
- Cycle breaking handles an open cycle list.
- Log and exception text is ASCII.

Verified live: `specs/933-resolver-maps/evidence/live-933.md`.

---

## Issues #955 / #956 / #957: ApplySyncableProperties references, lexeme form, single strings

`ApplySyncableProperties` was not the inverse of `GetSyncableProperties`
for three kinds of field. All three are now fixed in the Operations
classes, so direct callers (GramTrans-style transfers) get the same
result as `MergeOperations.copy_properties`.

- **#955: `*RA` references as GUID strings.** `GetSyncableProperties`
  emits atomic references as GUID strings. The base loop cannot assign a
  str to an object property and skipped them silently. The base
  `ApplySyncableProperties` now takes every `*RA` key holding a non-empty
  str that the item has out of the loop, resolves it with
  `project.Object(guid)` plus a concrete cast, and assigns it inside the
  same transaction. WARNING and skip when: the GUID is missing; a
  `MorphTypeRA` would turn a stem allomorph into an affix one or the
  reverse; the object is an MSA owned by another entry (checked only when
  the item itself belongs to an entry, so a morph bundle's `MsaRA` may
  point at any entry's MSA); the assignment fails. `None` never clears;
  under `fill_gaps` an existing reference is kept. Overrides that resolve
  a reference themselves (`SenseTypeRA`) pop it first and are unchanged.
- **#956: LexEntry `LexemeForm`.** ILexEntry has no `LexemeForm`
  attribute; the text is `LexemeFormOA.Form`. The LexEntry override now
  pops the key and applies it to `LexemeFormOA` as `{"Form": ...}`
  through the base method (so `ws_map`, `fill_gaps` and the missing-WS
  WARNING all apply). It does not create a missing `LexemeFormOA`: its
  class (stem or affix) depends on a morph type the props do not carry,
  and `SetLexemeForm` likewise refuses; a WARNING is logged.
- **#957: single `ITsString` fields.** These fields used to be read with
  `_ReadTsString`, which drops the writing system, and written with
  `MakeString(text, default analysis WS)`: LexSense `Source` /
  `ScientificName` / `ImportResidue`, LexEntry `ImportResidue`, and
  ExampleSentence `Reference`. They are now read with
  `_ReadTsStringByWs` as `{ws_id: text}` (writing system of the first
  run; an inactive one is looked up through the writing-system factory;
  if that fails, the default analysis WS with a WARNING, never dropped).
  The loop's dict branch writes a value whose target attribute has no
  `set_String` (a single string, possibly unset) with
  `MakeString(text, resolved handle)`. A plain str still works (legacy
  shape, default analysis WS).
  - Not converted (still plain str, default analysis WS on apply):
    `LexPronunciation.CVPattern` / `Tone`, `PhMetathesisRule.StrucChange`
    (writing-system-neutral index text), and `RnGenericRec.Title`.
- **#998 / #1026 / #1068: C4 feature-spec `SpecGuid`.** Recursive C4 feature
  structures (`_GetFeatureStruc` / `_ApplyFeatureStrucSpecMap`) carry each
  `IFsClosedValue` / `IFsComplexValue` row identity as optional `SpecGuid`
  alongside value GUIDs; apply recreates rows with `_CreateWithGuid` when
  `SpecGuid` is present, and still accepts legacy closed specs as bare value-GUID
  strings. `NaturalClassOperations` and `PhonemeOperations`
  `GetSyncableProperties` also emit `SpecGuid` on flat-list `Features` entries
  so sync payloads preserve closed-spec identity on export (**#1068**).

---

## Issues #972 / #973: importer sibling order and GUIDs

**#972: order.** `DependencyGraph.get_import_order` (Kahn's algorithm)
broke ties by sorting GUIDs, so sibling senses / subsenses / examples were
created, and appended to their owner, in GUID order. Ties are now broken
by the order objects were added to the graph. `DependencyResolver` adds
an owner's children in owning-sequence order, and adds everything a child
depends on before the next sibling, so siblings come out in source order
even when an earlier one waits on a part of speech being imported.

**#973 / #978: GUIDs.** The importer passes the source GUID to `Create(...,
guid=)` for the Operations classes whose `Create` takes one:
`LexEntry`, `Senses`, `Examples`, `POS`, `SemanticDomains`, `Allomorphs`,
`Pronunciations`, and `Etymology`. These go through
`BaseOperations._CreateOwnedWithGuid`, which calls the LCM
`Create(Guid, owner)` overload when pythonnet can bind it, which creates
AND attaches (listed on several factory interfaces in
liblcm_baseline.json). pythonnet cannot bind it on
`PartOfSpeechFactory` (an explicit interface implementation; live
2026-12-14), and often cannot on the allomorph / pronunciation / etymology
factories either; the helper then tries the concrete factory's public
`Create(Guid)` and attaches the object itself. If LCM refuses the GUID, a
new one is used and a WARNING is logged by both the helper and the
importer.
- Factory interfaces for allomorphs, pronunciations and etymologies list
  only `Create()` in `tests/contract/snapshots/liblcm_baseline.json`; live
  reflection shows concrete classes with `Create(Guid)` — #978 wired
  `AllomorphOperations.Create`, `PronunciationOperations.Create`, and
  `EtymologyOperations.Create` to pass `guid=` through the same helper.
- With the default `skip_existing=True` the resolver stops at an entry
  already in the target, so a re-run never revisits owned children. With
  `skip_existing=False` it still walks the graph: children already in the
  target under their source GUID are skipped (#978); referenced objects
  still missing after a partial first import (MSA, POS, morph type, …) may
  be created on a later pass — that increments `num_created` without
  duplicating alternate forms / pronunciations / etymologies under the
  entry.
- The resolver's "is it in the target?" cache is cleared at the start of
  each `import_with_dependencies` / `import_related` call; a stale "no"
  from an earlier run would re-create the tree.
- `POS.Create(..., catalogSourceId="GOLD:...")` ignores `guid`: the
  catalog GUID wins.

Verified live: `specs/972-973-importer-order-guids/evidence/live-972-973.md`;
#978: `specs/978-guidless-children/evidence/live-978.md`.

---

## Issues #962 / #953 / #954: importer validation, sense links, merge_ops errors

**#962: default validation.** `LinguisticValidator` was written for one
object at a time.
- It checked a sense's `MorphoSyntaxAnalysisRA` (an MSA owned by the entry,
  never in the target). It now checks the POS behind the cast MSA.
- `validate_before_create(..., importing_guids=...)`: references, owners and
  owned examples / subsenses imported in the same run are satisfied.
  `HierarchicalImporter` passes the graph nodes it can create (a
  `MoMorphType` has no import path). `SelectiveImport` passes nothing.
- `FLExProject.Object()` raises `FP_ParameterError` for an unknown GUID;
  the existence check did not catch it, so the first missing reference
  fell into the catch-all as a WARNING and the rest were skipped. The
  catch-all now records only data errors.
- The `PhonologicalEnvironments` check read a property that does not exist.
  Removed.

**#953: links.** After creating everything, `HierarchicalImporter` gives
each new sense an MSA of the source MSA's class on its new entry
(`MSAOperations.CreateStem` / `CreateInflAff` / `CreateUnclassifiedAffix` /
`CreateDerivAff`), naming the target POS mapped from the source's.
- Senses that shared a source MSA share the new one
  (`Senses.SetGrammaticalInfo`).
- Semantic domains go through `Senses.AddSemanticDomain`.
- Mapping: the object this run created from the source reference, else the
  target object with the same GUID.
- Not carried over: inflection class, slots, features.
- `DependencyResolver` adds the owner chain of a referenced sub-POS /
  sub-domain as OWNERSHIP edges, regardless of `max_reference_depth`.

**#954: error types.** `MergeOperations.create_object` / `update_object` /
`delete_object` re-raise the original exception instead of
`RuntimeError(...)`. The stuck-writing-system data condition is
`FP_RuntimeError`. `is_import_data_error` no longer unwraps `__cause__`.

Verified live: `specs/962-953-954-importer-links/evidence/live-962-953-954.md`.

---

## Issues #941 / #952: copy_properties copied six fields and no morph type

`MergeOperations.copy_properties` read the source with
`GetSyncableProperties` but copied only the keys in its own setter table
(Form, Name, Gloss, Definition, Comment, CitationForm, MorphTypeRA). Every
other syncable field was silently not synced. `MorphTypeRA`, the one
reference in the table, arrives as a GUID string and was passed to
`AllomorphOperations.SetMorphType`, which raised `TypeError`; the property
was skipped with a WARNING, so a morph type was never copied (#952).

Behaviour now:

- The source properties go to `target_ops.ApplySyncableProperties(...,
  ws_map=ws_map, fill_gaps=False)` inside one `_TransactionCM`, so each
  class's override handles its own shapes (publications, sense type,
  etymology languages, example translations, feature structures).
  Keys whose source value equals the target's are not passed.
  `changed` compares the target's `GetSyncableProperties` before and
  after.
- `*RA` keys holding a GUID string that the override leaves unresolved
  (the base loop cannot assign a str to an object property) are looked up
  with `target_project.Object(guid)` and assigned. A missing GUID or an
  object of the wrong type is skipped with a WARNING. An MSA is assigned
  only if its owning entry is the target object's entry. Morph types have
  the same GUIDs in every project, so they always resolve.
- Not copied: `HomographNumber` (via `NOT_COPIED` in
  `_apply_syncable`); `None` and `""` values (an empty source value never
  clears the target's); a morph type whose stem/affix kind does not match
  the allomorph's LCM class (WARNING). **HomographNumber semantics:**
  LexEntry homographs are numbered by the target project, so merge apply
  deliberately does not copy the source number. `VariantOperations`
  includes the **owning LexEntry** `HomographNumber` in sync payloads and
  applies it on direct `ApplySyncableProperties` (#1037 / #826), but the
  merge path still skips the key globally, so Variant homograph drift can
  compare as modified yet apply as a no-op (#1086). For LexEntry,
  `CompareTo` still surfaces `HomographNumber` drift while apply skips it,
  so homograph-only pairs can report perpetual **MODIFIED** on diff/sync
  (#1096; rollup #1098). A feature-structure
  key (`MsEnvFeatures` etc.) and its `...Guid` partner are always passed
  together: the overrides read a lone `...Guid` as "attach an empty
  structure".
- `update_object` casts both objects before `CompareTo`, so raw
  `project.Object(guid)` objects compare on their real fields.
- **Lexeme-form import (#1080).** `HierarchicalImporter` calls
  `MergeOperations.begin_per_object_translation_guid_capture` immediately before
  the lexeme-form `copy_properties` shortcut so per-object translation Guid
  remap metadata cannot inherit remaps from a prior object in the same import
  run (same prelude as `create_object` / `update_object`, **#1071**).
- **CompareTo gate on update (#1076 / #1084 / #1082).** When
  `update_object` runs without a `fields` list and the ops class implements
  `CompareTo`, differences are filtered before `copy_properties`:
  multistring (and `TranslationsOC` row text) pairs equal under `ws_map` are
  dropped (**#1076**, same rules as `DiffEngine` after `CompareTo` — **#1074**
  / **#949**); when only `TranslationsOC` remains and every row matches after
  applying cumulative `translation_guid_replacements`, the update is skipped
  (**#1084**, **#1012**); when `CompareTo` marks the diff as guid-only via
  `guid_only_keys`, `compareto_has_substantive_differences` suppresses
  `copy_properties` (**#1082**).
- Errors from `ApplySyncableProperties` propagate; `create_object` deletes
  the object it created before raising.
- `ws_map` ({source ws_id: target ws_id}) is accepted per call by
  `SyncEngine.sync`, `SelectiveImport.import_*` and the `MergeOperations`
  create / update / copy methods, and also steers the #939 create-time
  text. `HierarchicalImporter.import_with_dependencies` and
  `import_related` accept optional `ws_map` and forward it through
  `_import_objects` to merge paths (**#929** / **#1062**, PR #1063).
- `translation_guid_replacements`: when `ApplySyncableProperties`
  assigns fresh translation-row Guids (#1008), merge and import create
  paths attach the payload-to-assigned map on create `SyncChange.details`
  (#1071, #1078). `SyncEngine.compare` / `sync` accept a cumulative map
  so `DiffEngine` can treat guid-only `TranslationsOC` drift explained by
  prior remaps as unchanged (#1012, #1082).
- Importer `sync_engine`: `HierarchicalImporter` constructs a dedicated
  `SyncEngine` when the caller passes none, or merges each import run into a
  shared engine (#1046, #1051). `SelectiveImport` accepts optional
  `sync_engine` on `import_new_objects` and `import_by_filter` (#1060).

Gaps found here, since fixed in `ApplySyncableProperties` itself (see
the #955 / #956 / #957 section above): the base method skipped `*RA` GUID
strings for direct callers, wrote single `ITsString` fields to the
target's default analysis writing system, and LexEntry dropped
`LexemeForm`. `copy_properties` still runs its own reference step after
`ApplySyncableProperties`; it is now a no-op for references the base
method has already set.

---

## Issues #939 / #928: MergeOperations copied only the default writing system

Three `flexicon/sync/merge_ops.py` paths called the source getter and the
target setter with no writing system, so the source's default-WS text was
written into the target's default WS -- a different language whenever the
projects' defaults differ (Sena 3 default analysis `pt`, Target `en`):

- the Get*/Set* fallback in `copy_properties` (ops without
  `GetSyncableProperties`);
- `_update_field`, reached from `update_object(..., fields=[...])`;
- the text `create_object` passes to `Create()`.

Behaviour now:

- All three read the field once per source writing system and write each
  alternative to the target writing system with the same Id (#891 rules:
  exact, then case/separator-tolerant match; missing WS skipped with a
  WARNING; ambiguous Id raises `FP_ParameterError`). A getter with no
  writing-system parameter (ConstChart, ConstChartMarker, Filter `GetName`)
  is not copied, with a WARNING.
- `CreateStrategy.text_fields` names each type's create-time text.
  `Create()` gets an alternative whose writing system the target has, with
  that writing system's target handle when `Create()` takes one (`wsHandle`
  or `ws`); the remaining alternatives are copied afterwards. Where
  `Create()` takes no writing system (POS, Environment, ...) and the source
  has no text for the target's default slot, that slot gets FLEx's `***`.
  Etymology Form/Gloss are no longer passed to `Create()`.
- **No text in any target writing system** (user ruling): the object is not
  created -- WARNING, `create_object` returns None, importers count a skip,
  not an error -- unless something being imported relies on it
  (`needed_by_others=True`): an owned child that will get real text, or a
  reference from another imported object. Then it is created with `***` in
  its default slot. `HierarchicalImporter` computes this from the
  dependency graph; children of a skipped owner are skipped too.
  `SyncEngine` and `SelectiveImport` have no dependency information and
  always pass False.

Verified live (sena3_sandbox -> target_sandbox):
`specs/939-merge-ops-default-ws/evidence/live-939.md`.

**Read/compare path (#949).** `diff.py` and `match_strategies.py` used to
compare default-writing-system text across projects; that gap is fixed on
`main` (**#949**, PR #976). CompareTo and field-match paths honour ``ws_map``
(**#1064** / **#1066**, **#1074** / **#1076**); see `[Unreleased]` in
`CHANGELOG.md`.

---

## Issue #631: Inflection classes were read from / written to ProdRestrictOA

`InflectionFeatureOperations.InflectionClassGetAll/Create/Delete` treated
`MorphologicalDataOA.ProdRestrictOA` as the inflection-class store. That list
holds *exception features* (`ICmPossibility`), so `InflectionClassGetAll`
raised `TypeError` whenever any existed, and `Create` put an `IMoInflClass`
in the wrong owner. Real classes are owned by
`IPartOfSpeech.InflectionClassesOC` and nest via `IMoInflClass.SubclassesOC`.

- `InflectionClassGetAll()` now walks all POS (recursive) and subclasses.
- `InflectionClassCreate(name, pos=None, parent=None)` requires a POS or a
  parent class (`FP_ParameterError` otherwise; name-only calls now fail).
- `InflectionClassDelete` removes from the real owner.
- New exception-feature helpers over `ProdRestrictOA`:
  `ExceptionFeatureGetAll()`, `ExceptionFeatureFind(name)`,
  `ExceptionFeatureCreate(name, abbreviation=None)`.

Breaking: `InflectionClassCreate(name)` with no `pos`/`parent` raises.

- If both `pos` and `parent` are given, **parent wins** (rule 6: warn, don't
  block); a warning naming both is logged when the parent's owning POS is not
  that `pos`.

---

## Issue #630: MSA exception-feature wrappers did not work on affix MSAs

`MSAOperations.GetExceptionFeatures/AddExceptionFeature/RemoveExceptionFeature`
(added for #574) read `ProdRestrictRC` through `getattr` on the base
interface. Only `IMoStemMsa` has that field; affix MSAs use
`FromProdRestrictRC` (`IMoInflAffMsa`) and `FromProdRestrictRC` /
`ToProdRestrictRC` (`IMoDerivAffMsa`). Add/Remove therefore always raised
`FP_ParameterError` (with a self-contradicting message) on affix MSAs, and
Get silently returned `[]`.

- A per-type mapping (concrete casts) now picks the field.
- New keyword `side="from"|"to"` (default `"from"`) on all three methods.
  Ignored for stem MSAs; selects `ToProdRestrictRC` for derivational
  affixes; `side="to"` on an inflectional affix raises `FP_ParameterError`
  (that field does not exist); any other `side` value raises.
- Lenient read path: `GetExceptionFeatures` on `MoUnclassifiedAffixMsa`, or
  on `MoInflAffMsa` with `side="to"`, logs a warning and returns `[]` (no
  exception-feature field there). `AddExceptionFeature` /
  `RemoveExceptionFeature` still raise `FP_ParameterError` for those.
- The error message and docstrings name the real fields; the claim that
  exception features are "in practice inflection classes" is gone (see #631
  for `InflectionFeatures.ExceptionFeature*`).
- `ChangeAffixVariant` copies the "from" exception features between
  inflectional and derivational affixes; it warns only about what is really
  lost (`ToProdRestrictRC` on deriv -> infl; both sides on -> unclassified).

---

## PR #944: `Transaction()`, `Phonemes.Create` code, FieldWorks-not-found error

**BREAKING (behavioural), 4.14.0.**

- **`FLExProject.Transaction()` opened no unit of work under
  `undoable=True`.** It returned the Phase 1 no-rollback label in every
  mode, so a raw LCM write inside `with project.Transaction(...)` raised
  `InvalidOperationException: Not in the right state to register a
  change`, and nothing in the block was rolled back. On a write-enabled
  `undoable=True` project it now returns `_NestingAwareTransaction`, the
  same unit of work as `UndoableOperation()`: one Ctrl+Z step on a clean
  exit, rollback of the whole block on an exception, joins an open unit of
  work when nested. `SaveChanges()` inside the block now raises
  `FP_TransactionError`. `undoable=False`, read-only projects and
  `FromOpenProject()` views are unchanged. Migration:
  `docs/MIGRATION_GUIDE.md`.
- **`Phonemes.Create(rep)` left the phoneme with no code.** It removed the
  factory's `***` placeholder (#17) and added nothing, so HermitCrab saw a
  phoneme with no grapheme. `Create` now adds one `IPhCode` whose
  `Representation` is `rep`, as the FieldWorks UI does; `ImportCatalog`
  goes through `Create` and gets it too. `Create(x)` then `AddCode(x)`
  now leaves a duplicate code.
- **FieldWorks-not-found errors were bare `Exception`s.** A missing
  FieldWorks, or a `FLEXICON_FW_DIR` / registry `RootCodeDir` that is
  missing, unreadable or not a FieldWorks build, now raises
  `FP_FieldWorksNotFoundError` (subclass of `FP_ProjectError`, exported at
  top level) carrying `.path`, `.source` and a fix hint.

---

## Conclusion

**Progress Through Phase 0-3**:
- Phase 0 established stable core functionality
- Phase 1 improved error handling (20 specific exceptions)
- Phase 2 implemented 4 quick-win features
- Phase 3 resolved 11 property access issues through aliases

The remaining ~17 WARN demos represent known limitations in the flexlibs API wrapper that **do not prevent the core functionality (CRUD operations) from working**.

**Key Insights**:
1. All object creation sequence bugs are fixed
2. Property aliases provide flexible API access
3. GetAll() signatures are already optimally designed
4. Core API is stable and usable for most common tasks
5. Remaining issues are edge cases and advanced features

**Current Status**: flexlibs v2.0.0 is production-ready for standard FLEx database operations.

---

**Original Analysis Date**: November 26, 2025
**Updated**: February 21, 2026
**flexlibs Version**: 2.0.0 (Phase 0-3 Complete)
**Analysis Tool**: analyze_warn_demos.py
