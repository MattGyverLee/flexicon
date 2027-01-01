# FlexLibs v2.0.0 - Comprehensive Function Reference

**Last refreshed:** 2026-12-27 — catalog completed class-wide (every
`*Operations` class except the abstract `BaseOperations` has a section;
fenced by `tests/test_ratchet_function_reference_parity.py`).

## Overview
This document lists ALL functions in flexlibs (v2.0 through v2.4+), organized by implementation phase. For each function, we identify:
- The method name (e.g., `project.LexEntry.Create()`)
- The LibLCM function(s) it replaces/wraps

The original 14 phases (the v2.0.0 baseline) are documented unchanged below. Public-method additions made in **Phase 5/6 and later** (alpha-feature constraints + the WireRule composer, feature-based natural classes, IPA management on phonemes, the phonological-feature system, expanded inflection-feature surface, MSA creation, catalog imports for the major reference lists, and several FLExProject-level service/factory accessors) are listed in [Recent Additions (Post-v2.0)](#recent-additions-post-v20) at the end of this document. That section is grouped by Operations class rather than phase because the post-v2.0 work doesn't map onto the original phase model cleanly — e.g. Phonological Rules received new methods in Phase 5e *and* catalog plumbing in Phase 6, and the catalog imports themselves cut across four operations classes.

---

## Phase 1: Core Text & Lexicon Objects

### POSOperations

#### `project.POS.GetAll()`
**Replaces:** `ILangProject.PartsOfSpeechOA.PossibilitiesOS` iteration

#### `project.POS.Create(name, abbreviation, catalogSourceId=None)`
**Replaces:** `IPartOfSpeechFactory.Create()`, `IPartOfSpeech.Name.set_String()`, `IPartOfSpeech.Abbreviation.set_String()`, `ICmPossibilityList.PossibilitiesOS.Add()`

#### `project.POS.Delete(pos_or_hvo)`
**Replaces:** `ICmPossibilityList.PossibilitiesOS.Remove()`

#### `project.POS.Exists(name)`
**Replaces:** Manual iteration through `PartsOfSpeechOA.PossibilitiesOS` with name comparison

#### `project.POS.Find(name)`
**Replaces:** Recursive search through `IPartOfSpeech.SubPossibilitiesOS` collections

#### `project.POS.GetName(pos_or_hvo, wsHandle=None)`
**Replaces:** `IPartOfSpeech.Name.get_String()`, `ITsString.Text`

#### `project.POS.SetName(pos_or_hvo, name, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `IPartOfSpeech.Name.set_String()`

#### `project.POS.GetAbbreviation(pos_or_hvo, wsHandle=None)`
**Replaces:** `IPartOfSpeech.Abbreviation.get_String()`, `ITsString.Text`

#### `project.POS.SetAbbreviation(pos_or_hvo, abbr, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `IPartOfSpeech.Abbreviation.set_String()`


#### `project.POS.GetDescription(pos_or_hvo, wsHandle=None)` / `SetDescription(pos_or_hvo, description, wsHandle=None)`
**Replaces:** `IPartOfSpeech.Description.get_String()` / `TsStringUtils.MakeString()` + `IPartOfSpeech.Description.set_String()`

#### `project.POS.GetSubcategories(pos_or_hvo)`
**Replaces:** `IPartOfSpeech.SubPossibilitiesOS` list conversion

#### `project.POS.AddSubcategory(pos_or_hvo, name, abbreviation)`
**Replaces:** `IPartOfSpeechFactory.Create()`, `IPartOfSpeech.SubPossibilitiesOS.Add()`

#### `project.POS.RemoveSubcategory(pos_or_hvo, subcat_or_hvo)`
**Replaces:** `IPartOfSpeech.SubPossibilitiesOS.Remove()`

#### `project.POS.GetCatalogSourceId(pos_or_hvo)`
**Replaces:** `IPartOfSpeech.CatalogSourceId` property access


#### `project.POS.SetCatalogSourceId(pos_or_hvo, catalogSourceId)`
**Replaces:** `IPartOfSpeech.CatalogSourceId` assignment (empty string clears it)

#### `project.POS.GetInflectionClasses(pos_or_hvo)`
**Replaces:** `IPartOfSpeech.InflectionClassesOC` list conversion

#### `project.POS.GetStemNames(pos_or_hvo)` / `GetStemNameText(stem_name_or_hvo, wsHandle=None)` / `SetStemNameText(stem_name_or_hvo, text, wsHandle=None)`
**Replaces:** `IPartOfSpeech.StemNamesOC` list conversion; `IMoStemName.Name.get_String()` / `TsStringUtils.MakeString()` + `IMoStemName.Name.set_String()` on an existing stem name (no stem-name creation)

#### `project.POS.GetStemNameAbbreviation(stem_name_or_hvo, wsHandle=None)` / `SetStemNameAbbreviation(stem_name_or_hvo, abbr, wsHandle=None)`
**Replaces:** `IMoStemName.Abbreviation.get_String()` / `TsStringUtils.MakeString()` + `IMoStemName.Abbreviation.set_String()` on an existing stem name

#### `project.POS.GetAffixSlots(pos_or_hvo)`
**Replaces:** `IPartOfSpeech.AffixSlotsOC` list conversion

#### `project.POS.CreateAffixSlot(pos, name, optional=False)`
**Replaces:** `IMoInflAffixSlotFactory.Create()`, `IPartOfSpeech.AffixSlotsOC.Add()`, `IMoInflAffixSlot.Name.set_String()`, `IMoInflAffixSlot.Optional`

An omitted `optional` stores an obligatory slot. `AddSlotToTemplate` accepts the slot only when it is in the template category's `AllAffixSlots` (that category or an ancestor).

#### `project.MorphRules.AddSlotToTemplate(template, slot, side, index=None)`
**Replaces:** `IMoInflAffixTemplate.PrefixSlotsRS` / `SuffixSlotsRS` / `ProcliticSlotsRS` / `EncliticSlotsRS` `.Add()` or `.Insert(index, slot)`

#### `project.POS.GetEntryCount(pos_or_hvo)`
**Replaces:** `ILexEntryRepository.AllInstances()` iteration with morph type filtering


### TextOperations

#### `project.Texts.Create(name, genre=None, guid=None, contents_guid=None)`
**Replaces:** `ITextFactory.Create()`, `IStTextFactory.Create()`, `IText.Name.set_String()`, `IText.ContentsOA` assignment. Optional `guid` / `contents_guid` pin identities when reproducing a text from another project (issue **#317** / unowned `IText` repository model -- no `TextsOC.Add`).

#### `project.Texts.Delete(text_or_hvo)`
**Replaces:** `ILangProject.TextsOC.Remove()`

#### `project.Texts.Exists(name)`
**Replaces:** `ITextRepository` iteration with name comparison

#### `project.Texts.GetAll()`
**Replaces:** `ITextRepository.AllInstances()` or `ObjectsIn(ITextRepository)`

#### `project.Texts.GetName(text_or_hvo, wsHandle=None)`
**Replaces:** `IText.Name.get_String()`, `ITsString.Text`

#### `project.Texts.SetName(text_or_hvo, name, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `IText.Name.set_String()`

#### `project.Texts.GetGenre(text_or_hvo)`
**Replaces:** `IText.GenresRC.FirstOrDefault()`

#### `project.Texts.SetGenre(text_or_hvo, genre)`
**Replaces:** `IText.GenresRC.Clear()`, `IText.GenresRC.Add()`

#### `project.Texts.GetContents(text_or_hvo)`
**Replaces:** `IText.ContentsOA` property access

#### `project.Texts.GetParagraphs(text_or_hvo)`
**Replaces:** `IText.ContentsOA.ParagraphsOS` list conversion

#### `project.Texts.GetParagraphCount(text_or_hvo)`
**Replaces:** `IText.ContentsOA.ParagraphsOS.Count`

#### `project.Texts.GetMediaFiles(text_or_hvo)`
**Replaces:** `cast_to_concrete(IText).MediaFilesOA.MediaURIsOC` list conversion

#### `project.Texts.AddMediaFile(text_or_hvo, filepath, label=None)`
**Replaces:** `ICmMediaContainerFactory.Create()`, `ICmMediaURIFactory.Create()`, `MediaOperations.CopyToProject()`, `MediaURIsOC.Add()`

#### `project.Texts.GetAbbreviation(text_or_hvo, wsHandle=None)`
**Replaces:** `IText.Abbreviation.get_String()`, `ITsString.Text`


#### `project.Texts.SetAbbreviation(text_or_hvo, abbreviation, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `IText.Abbreviation.set_String()`

#### `project.Texts.Find(title, wsHandle=None)`
**Replaces:** Iteration through `ITextRepository` with `IText.Name.get_String(wsHandle)` exact match (default analysis WS when `wsHandle` omitted)

#### `project.Texts.GetTitle(text_or_hvo, wsHandle=None)`
**Replaces:** Same field as `GetName` -- `IText.Name.get_String()`, `ITsString.Text` (user-facing title spelling)

#### `project.Texts.SetTitle(text_or_hvo, title, wsHandle=None)`
**Replaces:** Same field as `SetName` -- `TsStringUtils.MakeString()`, `IText.Name.set_String()`

#### `project.Texts.GetSource(text_or_hvo, wsHandle=None)`
**Replaces:** `IText.Source.get_String()`, `ITsString.Text` (`IText.Source` is an `IMultiString`; issue **#826**)

#### `project.Texts.SetSource(text_or_hvo, source, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `IText.Source.set_String()`


#### `project.Texts.GetDescription(text_or_hvo, wsHandle=None)` / `SetDescription(text_or_hvo, description, wsHandle=None)`
**Replaces:** `IText.Description.get_String()` / `TsStringUtils.MakeString()` + `IText.Description.set_String()`

#### `project.Texts.GetGenres(text_or_hvo)`
**Replaces:** `IText.GenresRC` list conversion (every assigned genre; `GetGenre` returns only the first)

#### `project.Texts.GetIsTranslated(text_or_hvo)`
**Replaces:** `IText.IsTranslated` property access

#### `project.Texts.SetIsTranslated(text_or_hvo, value)`
**Replaces:** `IText.IsTranslated` property assignment

#### `project.Texts.Duplicate(item_or_hvo, deep=True, insert_after=True)`
**Replaces:** `ITextFactory.Create()` plus copy of multistrings (`Abbreviation`, `Description`, `Source`) and, when `deep=True` (default), shallow copy of each owned `IStTxtPara.Contents` onto the new text's `ContentsOA.ParagraphsOS`. `deep=False` copies metadata only. Name gains a ` (copy)` suffix with numeric dedup via `Exists`. `insert_after` is ignored (texts have no ordered insert slot). Media files are not duplicated.

#### `project.Texts.GetSyncableProperties(item, include_stored_inactive=False)`
**Replaces:** Sync-engine export of a text (issue **#251**): `Name` / `Description` / `Source` as `{ws_id: text}`, `DateCreated` / `DateModified` strings, `GenresRC` as genre GUID list, and `media_uris` as `[{uri, file_guid}]` from concrete `MediaFilesOA.MediaURIsOC` (issue **#325** / **#828** `ICmMedia` typing on related media helpers). Does not recurse into paragraph children.

#### `project.Texts.ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False)`
**Replaces:** Sync-engine import of a `GetSyncableProperties` dict (issue **#251**). Multistrings flow through `BaseOperations.ApplySyncableProperties`. `media_uris` reconciles by URI string (add missing `ICmMediaURI` rows; does not delete extras). `GenresRC` / date fields are not applied here.

#### `project.Texts.CompareTo(item1, item2, ops1=None, ops2=None)`
**Replaces:** Pairwise diff of two texts by comparing their `GetSyncableProperties` payloads (sync / merge tooling).

### ParagraphOperations

Paragraph-level CRUD on `IText.ContentsOA.ParagraphsOS`. Segment children are edited through `project.Segments` (below).

#### `project.Paragraphs.Create(text_or_hvo, content, wsHandle=None, guid=None)`
**Replaces:** `IStTxtParaFactory.Create()`, `IStText.ParagraphsOS.Add()`, `TsStringUtils.MakeString()` on `IStTxtPara.Contents`. Leading/trailing whitespace in `content` is persisted verbatim; a value that is entirely whitespace raises `FP_ParameterError` (issue **#242**). Optional `guid` pins identity when reproducing from another project.

#### `project.Paragraphs.Delete(paragraph_or_hvo)`
**Replaces:** Typed `IStText` owner lookup and `ParagraphsOS.Remove()` by membership HVO (issue **#788**)

#### `project.Paragraphs.InsertAt(text_or_hvo, index, content, wsHandle=None)`
**Replaces:** `IStTxtParaFactory.Create()`, `IStText.ParagraphsOS.Insert(index, para)`, `Contents` assignment

#### `project.Paragraphs.Duplicate(item_or_hvo, insert_after=True, deep=True)`
**Replaces:** New `IStTxtPara` with copied `Contents`; when `deep=True` (default), segment text is recreated via `project.Segments.AppendSentence` on the duplicate (analyses are not copied). `insert_after` controls position on the owning text.

#### `project.Paragraphs.GetAll(text_or_hvo)`
**Replaces:** `IText.ContentsOA.ParagraphsOS` ordered enumeration

#### `project.Paragraphs.GetText(paragraph_or_hvo, wsHandle=None)` / `SetText(...)`
**Replaces:** `IStTxtPara.Contents.get_String()` / `set_String()` via `TsStringUtils.MakeString()`

`GetText` compares the bare ``ITsString`` run WS to the resolved ``wsHandle`` (#1673); mismatched explicit WS returns ``""``.

#### `project.Paragraphs.GetSegments(paragraph_or_hvo)` / `GetSegmentCount(...)`
**Replaces:** `IStTxtPara.SegmentsOS` list / `.Count`

#### `project.Paragraphs.GetOwningText(paragraph_or_hvo)`
**Replaces:** `IStTxtPara.Owner` cast to `IText`

#### `project.Paragraphs.GetSyncableProperties(item, include_stored_inactive=False)`
**Replaces:** Sync-engine export of paragraph `Contents` as `{ws_id: text}` (issue **#251**). Does not recurse into owned segments.

#### `project.Paragraphs.CompareTo(item1, item2, ops1=None, ops2=None)`
**Replaces:** Pairwise diff of two paragraphs via their `GetSyncableProperties` payloads.


### SegmentOperations

Sentence and segment editing on `IStTxtPara.SegmentsOS` (wordform analyses remain on `project.WfiAnalysis`).

#### `project.Segments.GetAll(paragraph_or_hvo)`
**Replaces:** `IStTxtPara.SegmentsOS` ordered enumeration

#### `project.Segments.AppendSentence(paragraph_or_hvo, text, wsHandle=None, guid=None)`
**Replaces:** Extends `IStTxtPara.Contents`, then creates/links `ISegment` rows (auto sentence terminator when missing). Preferred entry point for adding a sentence segment.

#### `project.Segments.Delete(segment_or_hvo)`
**Replaces:** `IStTxtPara.SegmentsOS.Remove()` with paragraph membership checks

#### `project.Segments.GetBaselineText(segment_or_hvo, wsHandle=None)` / `SetBaselineText(...)`
**Replaces:** Read/write of computed `ISegment.BaselineText` (`ITsString`) against the owning paragraph contents

#### `project.Segments.GetFreeTranslation(...)` / `SetFreeTranslation(...)` and literal pair
**Replaces:** `ISegment.FreeTranslation` / `LiteralTranslation` `IMultiString` accessors

#### `project.Segments.GetNotes(segment_or_hvo)`
**Replaces:** `ISegment.NotesOS` enumeration (write path: ``AddNote`` / ``CreateNote``, issue #1278)

#### `project.Segments.AddNote(segment_or_hvo, text, wsHandle=None, guid=None)`
**Replaces:** Create ``ICmBaseAnnotation`` via factory, append to ``ISegment.NotesOS``, set ``Comment`` in the analysis WS (or ``wsHandle``); optional ``guid`` for cross-project copy (#1278)

#### `project.Segments.CreateNote(segment_or_hvo, text, wsHandle=None, guid=None)`
**Replaces:** Alias for ``AddNote`` (#1278)

#### `project.Segments.SplitSegment(segment_or_hvo, offset_within_segment)`
**Replaces:** LCM segment boundary edit on `SegmentsOS` and paragraph `Contents`

#### `project.Segments.MergeSegments(seg1_or_hvo, seg2_or_hvo, translation_policy="migrate")`
**Replaces:** Adjacent segment merge with optional translation migration

#### `project.Segments.ReparseParagraph(paragraph_or_hvo)`
**Replaces:** FLEx reparse of all segments in a paragraph

#### `project.Segments.GetOwningParagraph(segment_or_hvo)`
**Replaces:** `ISegment.Owner` cast to `IStTxtPara`

#### `project.Segments.ValidateSegments(paragraph_or_hvo)`
**Replaces:** Consistency check of segment offsets against paragraph contents (returns `{valid, errors, warnings, segment_count}`)

#### `project.Segments.GetSyncableProperties(item, include_stored_inactive=False)`
**Replaces:** Sync-engine export (issue **#251**): `BaselineText`, `FreeTranslation`, `LiteralTranslation`, `IsLabel`, `BeginOffset`, `EndOffset`. Does not include child analyses.

#### `project.Segments.CompareTo(item1, item2, ops1=None, ops2=None)`
**Replaces:** Pairwise diff of two segments via `GetSyncableProperties`.


### WordformOperations

#### `project.Wordforms.GetAll()`
**Replaces:** `IWfiWordformRepository.AllInstances()` or `ObjectsIn(IWfiWordformRepository)`

#### `project.Wordforms.Create(form, wsHandle=None)`
**Replaces:** `IWfiWordformFactory.Create()`, `TsStringUtils.MakeString()`, `IWfiWordform.Form.set_String()`, `IWfiWordformInventory.WordformsOC.Add()`

#### `project.Wordforms.Delete(wordform_or_hvo)`
**Replaces:** `IWfiWordformInventory.WordformsOC.Remove()`

#### `project.Wordforms.Exists(form, wsHandle=None)`
**Replaces:** Manual search through `IWfiWordformRepository` with form comparison

#### `project.Wordforms.Find(form, wsHandle=None)`
**Replaces:** Iteration through `IWfiWordformRepository` with form matching

#### `project.Wordforms.GetForm(wordform_or_hvo, wsHandle=None)`
**Replaces:** `IWfiWordform.Form.get_String()`, `ITsString.Text`

#### `project.Wordforms.SetForm(wordform_or_hvo, form, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `IWfiWordform.Form.set_String()`

#### `project.Wordforms.GetSpellingStatus(wordform_or_hvo)`
**Replaces:** `IWfiWordform.SpellingStatus` property access

#### `project.Wordforms.SetSpellingStatus(wordform_or_hvo, status)`
**Replaces:** `IWfiWordform.SpellingStatus` property assignment

#### `project.Wordforms.GetAnalyses(wordform_or_hvo)`
**Replaces:** `IWfiWordform.AnalysesOC` list conversion

#### `project.Wordforms.GetOccurrenceCount(wordform_or_hvo)`
**Replaces:** `IWfiWordform.OccurrencesRS.Count`

#### `project.Wordforms.GetOccurrences(wordform_or_hvo)`
**Replaces:** `IWfiWordform.OccurrencesRS` list conversion

#### `project.Wordforms.GetChecksum(wordform_or_hvo)`
**Replaces:** `IWfiWordform.Checksum` property access

#### `project.Wordforms.GetAllWithStatus(status)`
**Replaces:** Filtered iteration of `IWfiWordformRepository` by `SpellingStatus`

#### `project.Wordforms.GetAllUnapproved()`
**Replaces:** Filtered iteration excluding `SpellingStatus == CORRECT`

#### `project.Wordforms.ApproveSpelling(wordform_or_hvo)`
**Replaces:** `IWfiWordform.SpellingStatus = SpellingStatusStates.CORRECT`

#### `project.Wordforms.Duplicate(item_or_hvo, deep=False, *, insert_after=True)`
**Replaces:** `IWfiWordformFactory.Create()` plus copy of the source wordform's `Form`
multistring and `SpellingStatus`. A new GUID is assigned by the factory. `deep=True`
also deep-copies owned `AnalysesOC` (including meanings and morph bundles with their RA
links); `deep=False` (default) copies wordform-level fields only. `OccurrencesRS` are never
copied. `insert_after` is accepted for API uniformity across Operations classes but
ignored — wordforms are not in a positionally ordered owning sequence.

#### `project.Wordforms.GetSyncableProperties(item, include_stored_inactive=False)`
**Replaces:** Sync-engine export of a wordform into a property dict (issue **#251**):
`Form` as `{ws_id: text}` and `SpellingStatus` as an integer (`0` undecided, `1`
incorrect, `2` correct). Owned `AnalysesOC` children are excluded (handled outside
property-level sync).

#### `project.Wordforms.ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False)`
**Replaces:** Sync-engine import of a `GetSyncableProperties` dict onto a target
`IWfiWordform` (issue **#251**) via `BaseOperations.ApplySyncableProperties` for
`Form` multistring rewrites (`ws_map`, `fill_gaps`) and `SpellingStatus` assignment.

#### `project.Wordforms.CompareTo(item1, item2, ops1=None, ops2=None)`
**Replaces:** Pairwise comparison of two wordforms by diffing their
`GetSyncableProperties` payloads (issue **#251**). **Returns:**
`(is_different: bool, differences_dict)` mapping property names to `(value1, value2)`
tuples for any differing `Form` or `SpellingStatus`.

---

## Phase 2: Lexical Entry Operations

### LexEntryOperations

#### `project.LexEntry.GetAll()`
**Replaces:** `ILexEntryRepository.AllInstances()` or `ObjectsIn(ILexEntryRepository)`

#### `project.LexEntry.Create(lexeme_form, morph_type_name=None, wsHandle=None, create_blank_sense=True, guid=None)`
**Replaces:** `ILexEntryFactory.Create()`, stem or affix allomorph factory `Create()` (morph type selects `IMoStemAllomorphFactory` vs `IMoAffixAllomorphFactory`), `TsStringUtils.MakeString()`, `IMoForm.Form.set_String()`, `IMoForm.MorphTypeRA` assignment, `ILexEntry.LexemeFormOA` assignment, optional `ILexSenseFactory.Create()` + `SensesOS.Add()` when `create_blank_sense=True` (default, FLEx GUI parity, issue **#545**). Optional `guid=` keeps importer entry identity (issue **#973**); mints a new GUID when omitted or when LCM rejects a duplicate.

#### `project.LexEntry.Delete(entry_or_hvo)`
**Replaces:** `ILexDb.EntriesOC.Remove()`

#### `project.LexEntry.Exists(lexeme_form, wsHandle=None)`
**Replaces:** Manual search through `ILexEntryRepository` with lexeme form comparison

#### `project.LexEntry.Find(lexeme_form, wsHandle=None)`
**Replaces:** Iteration through `ILexEntryRepository` with `LexemeFormOA.Form` matching

#### `project.LexEntry.GetHeadword(entry_or_hvo)`
**Replaces:** `ILexEntry.HeadWord.Text` property access

#### `project.LexEntry.SetHeadword(entry_or_hvo, text, wsHandle=None)`
**Replaces:** Calls `SetLexemeForm()` (wrapper method)

#### `project.LexEntry.GetLexemeForm(entry_or_hvo, wsHandle=None)`
**Replaces:** `ILexEntry.LexemeFormOA.Form.get_String()`, `ITsString.Text`

#### `project.LexEntry.SetLexemeForm(entry_or_hvo, text, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `ILexEntry.LexemeFormOA.Form.set_String()`

#### `project.LexEntry.GetCitationForm(entry_or_hvo, wsHandle=None)`
**Replaces:** `ILexEntry.CitationForm.get_String()`, `ITsString.Text`

#### `project.LexEntry.SetCitationForm(entry_or_hvo, text, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `ILexEntry.CitationForm.set_String()`

#### `project.LexEntry.GetHomographNumber(entry_or_hvo)`
**Replaces:** `ILexEntry.HomographNumber` property access

#### `project.LexEntry.SetHomographNumber(entry_or_hvo, number)`
**Replaces:** `ILexEntry.HomographNumber` property assignment

#### `project.LexEntry.GetDateCreated(entry_or_hvo)`
**Replaces:** `ILexEntry.DateCreated` property access

#### `project.LexEntry.GetDateModified(entry_or_hvo)`
**Replaces:** `ILexEntry.DateModified` property access

#### `project.LexEntry.GetMorphType(entry_or_hvo)`
**Replaces:** `ILexEntry.LexemeFormOA.MorphTypeRA` property access

#### `project.LexEntry.SetMorphType(entry_or_hvo, morph_type_or_name)`
**Replaces:** `IMoStemMsaFactory.Create()`, `IMoMorphType` lookup, `ILexEntry.LexemeFormOA.MorphTypeRA` assignment

#### `project.LexEntry.GetSenses(entry_or_hvo)`
**Replaces:** `ILexEntry.SensesOS` list conversion

#### `project.LexEntry.GetSenseCount(entry_or_hvo)`
**Replaces:** `ILexEntry.SensesOS.Count`

#### `project.LexEntry.AddSense(entry_or_hvo, gloss, wsHandle=None)`
**Replaces:** `ILexSenseFactory.Create()`, `TsStringUtils.MakeString()`, `ILexSense.Gloss.set_String()`, `ILexEntry.SensesOS.Add()`

#### `project.LexEntry.GetGuid(entry_or_hvo)`
**Replaces:** `ILexEntry.Guid` property access

#### `project.LexEntry.GetImportResidue(entry_or_hvo, wsHandle=None)`
**Replaces:** `ILexEntry.ImportResidue` property access

#### `project.LexEntry.SetImportResidue(entry_or_hvo, residue)`
**Replaces:** `ILexEntry.ImportResidue` property assignment

#### `project.LexEntry.Duplicate(item_or_hvo, deep=True, *, insert_after=True)`
**Replaces:** `ILexEntryFactory.Create()` plus property copy from the source entry. `deep=True` (default) recursively duplicates owned senses, alternate forms, pronunciations, and etymologies; `deep=False` copies the entry shell (lexeme form, citation form, morph type) only. Entry references (variants, complex forms) are not copied. `insert_after` is accepted for API uniformity with other `Duplicate` methods but is ignored — lexicon entries are sorted alphabetically by FLEx (issue **#646**). A new entry GUID is assigned by the factory.

#### `project.LexEntry.GetSyncableProperties(item, include_stored_inactive=False)`
**Replaces:** Sync-engine export of an entry into a property dict (issue **#251**): `LexemeForm` via the lexeme-form allomorph's `Form`, multilingual `CitationForm` / `Comment` / `Bibliography` / `LiteralMeaning` / `SummaryDefinition` / `Restrictions` as `{ws_id: text}`, scalar `HomographNumber`, `DoNotPublishInRC` and `DoNotShowMainEntryInRC` as frozensets of publication-type GUIDs (issue **#545**), and `ImportResidue` as `{ws_id: text}` (issue **#957**).

#### `project.LexEntry.ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False)`
**Replaces:** Sync-engine import of a `GetSyncableProperties` dict onto a target `ILexEntry` (issue **#251**). Writes `LexemeForm` to `LexemeFormOA.Form` when an allomorph already exists (issue **#956**); rebuilds `DoNotPublishInRC` / `DoNotShowMainEntryInRC` from GUID frozensets (skipped entirely when `fill_gaps=True` because an empty set means "publish everywhere"). Other multistring fields flow through `BaseOperations.ApplySyncableProperties` with optional `ws_map`.

#### `project.LexEntry.CompareTo(item1, item2, ops1=None, ops2=None)`
**Replaces:** Pairwise comparison of two entries by diffing their `GetSyncableProperties` payloads (issue **#251**). **Returns:** `(is_different: bool, differences_dict)`.
#### `project.LexEntry.GetBibliography(entry_or_hvo, wsHandle=None)`
**Replaces:** `ILexEntry.Bibliography.get_String()`, `ITsString.Text` (analysis WS default)

#### `project.LexEntry.SetBibliography(entry_or_hvo, text, wsHandle=None)`
**Replaces:** `ILexEntry.Bibliography.set_String()`, `TsStringUtils.MakeString()`

#### `project.LexEntry.GetComment(entry_or_hvo, wsHandle=None)`
**Replaces:** `ILexEntry.Comment.get_String()`, `ITsString.Text` (analysis WS default)

#### `project.LexEntry.SetComment(entry_or_hvo, text, wsHandle=None)`
**Replaces:** `ILexEntry.Comment.set_String()`, `TsStringUtils.MakeString()`

#### `project.LexEntry.GetLiteralMeaning(entry_or_hvo, wsHandle=None)`
**Replaces:** `ILexEntry.LiteralMeaning.get_String()`, `ITsString.Text` (analysis WS default; sync **#251** / variant **#1031**)

#### `project.LexEntry.SetLiteralMeaning(entry_or_hvo, text, wsHandle=None)`
**Replaces:** `ILexEntry.LiteralMeaning.set_String()`, `TsStringUtils.MakeString()`

#### `project.LexEntry.GetRestrictions(entry_or_hvo, wsHandle=None)`
**Replaces:** `ILexEntry.Restrictions.get_String()`, `ITsString.Text` (analysis WS default; sync **#251** / variant **#1035**)

#### `project.LexEntry.SetRestrictions(entry_or_hvo, text, wsHandle=None)`
**Replaces:** `ILexEntry.Restrictions.set_String()`, `TsStringUtils.MakeString()`

#### `project.LexEntry.GetSummaryDefinition(entry_or_hvo, wsHandle=None)`
**Replaces:** `ILexEntry.SummaryDefinition.get_String()`, `ITsString.Text` (analysis WS default; sync **#251** / variant **#1033**)

#### `project.LexEntry.SetSummaryDefinition(entry_or_hvo, text, wsHandle=None)`
**Replaces:** `ILexEntry.SummaryDefinition.set_String()`, `TsStringUtils.MakeString()`
### EtymologyOperations

Methods for etymology records on lexical entries (`ILexEtymology` on `ILexEntry.EtymologyOS`).
The sync export key **`Source`** maps to **`LanguageNotes`** (`IMultiString`); `ILexEtymology` has
no `Source` field (issue **#325** / **#826**).

#### `project.Etymology.GetAll(entry_or_hvo=None)`
**Replaces:** `ILexEntry.EtymologyOS` iteration when `entry_or_hvo` is set; with `None`, all
etymologies in the project via entry census.

#### `project.Etymology.Create(entry_or_hvo, source=None, form=None, gloss=None, ws=None, guid=None)`
**Replaces:** `ILexEtymologyFactory.Create()`, optional multistring population on
`Form` / `Gloss` / `LanguageNotes` (source text), `ILexEntry.EtymologyOS.Add()`

#### `project.Etymology.Delete(etymology_or_hvo)`
**Replaces:** `ILexEntry.EtymologyOS.Remove()` (HVO-safe membership)

#### `project.Etymology.Duplicate(item_or_hvo, insert_after=True, deep=False)`
**Replaces:** `ILexEtymologyFactory.Create()` plus field copy; HVO-aware insert on `EtymologyOS`
(issue **#597** placement). `deep` is ignored.

#### `project.Etymology.Reorder(entry_or_hvo, etymology_list)`
**Replaces:** `ILexEntry.EtymologyOS.Clear()`, `ILexEntry.EtymologyOS.Add()` in sequence

#### `project.Etymology.GetSource(etymology_or_hvo, ws=None)` / `SetSource(etymology_or_hvo, text, ws=None)`
**Replaces:** `ILexEtymology.LanguageNotes.get_String()` / `set_String()` (`ITsString.Text`)

#### `project.Etymology.GetForm(etymology_or_hvo, ws=None)` / `SetForm(etymology_or_hvo, text, ws=None)`
**Replaces:** `ILexEtymology.Form.get_String()` / `set_String()`

#### `project.Etymology.GetGloss(etymology_or_hvo, ws=None)` / `SetGloss(etymology_or_hvo, text, ws=None)`
**Replaces:** `ILexEtymology.Gloss.get_String()` / `set_String()`

#### `project.Etymology.GetComment(etymology_or_hvo, ws=None)` / `SetComment(etymology_or_hvo, text, ws=None)`
**Replaces:** `ILexEtymology.Comment.get_String()` / `set_String()`


#### `project.Etymology.GetNote(etymology_or_hvo, ws=None)` / `SetNote(etymology_or_hvo, text, ws=None)`
**Replaces:** `ILexEtymology.Note.get_String()` / `TsStringUtils.MakeString()` + `ILexEtymology.Note.set_String()`

#### `project.Etymology.GetPrecComment(etymology_or_hvo, ws=None)` / `SetPrecComment(etymology_or_hvo, text, ws=None)`
**Replaces:** `ILexEtymology.PrecComment.get_String()` / `TsStringUtils.MakeString()` + `ILexEtymology.PrecComment.set_String()`

#### `project.Etymology.GetBibliography(etymology_or_hvo)` / `SetBibliography(etymology_or_hvo, bibliography_text)`
**Replaces:** `ILexEtymology.Bibliography` (`ITsString` scalar)

#### `project.Etymology.GetLanguages(etymology_or_hvo)` / `SetLanguages(etymology_or_hvo, languages)`
**Replaces:** `LexEtymology.LanguageRS` ordered list (concrete-impl cast)

#### `project.Etymology.GetLanguage(etymology_or_hvo)` / `SetLanguage(etymology_or_hvo, language)`
**Replaces:** Primary `LanguageRA` on the concrete etymology implementation

#### `project.Etymology.GetOwningEntry(etymology_or_hvo)`
**Replaces:** `ILexEtymology.Owner` property access

#### `project.Etymology.GetGuid(etymology_or_hvo)`
**Replaces:** `ILexEtymology.Guid` property access

#### `project.Etymology.GetSyncableProperties(item, include_stored_inactive=False)`
**Replaces:** Sync export for multistrings (`Form`, `Gloss`, **`Source`** via `LanguageNotes`,
`Comment`, `Bibliography`, `Note`, `PrecComment`) and ordered `language_rs` GUID list
(`LanguageRS` on concrete type)

#### `project.Etymology.ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False)`
**Replaces:** Sync import of a `GetSyncableProperties` dict, including `Source` → `LanguageNotes`
and whole-sequence `language_rs` replacement

#### `project.Etymology.CompareTo(item1, item2, ops1=None, ops2=None)`
**Replaces:** Cross-project diff of two etymologies; pairs with the sync trio
### LexReferenceOperations

Methods for lexical relation types (`ILexRefType`) and cross-references (`ILexReference`) between
entries and senses. The sync export uses **`owner_guid`** (owning `ILexRefType` GUID) and
**`targets_rs`** (ordered target GUIDs from `TargetsRS`); **`ReferenceTypeRA` is not on
`ILexReference`** — relation identity is via the owner type.

#### `project.LexReferences.GetAllTypes()`
**Replaces:** `ILexRefTypeRepository.AllInstances()` / `ObjectsIn(ILexRefTypeRepository)`

#### `project.LexReferences.CreateType(name, mapping_type, reverse_name=None, wsHandle=None)`
**Replaces:** `ILexRefTypeFactory.Create()`, name/reverse `IMultiString` assignment,
`MappingType` on `ILexRefType`, `ILexDb.ReferencesOA.PossibilitiesOS.Add()`

#### `project.LexReferences.DeleteType(ref_type_or_hvo)`
**Replaces:** `ILexRefType` removal from `ReferencesOA` (HVO-safe)

#### `project.LexReferences.FindType(name, wsHandle=None)`
**Replaces:** Scan `GetAllTypes()` with normalized name match

#### `project.LexReferences.GetTypeName(ref_type_or_hvo, wsHandle=None)` / `SetTypeName(ref_type_or_hvo, name, wsHandle=None)`
**Replaces:** `ILexRefType.Name.get_String()` / `set_String()`

#### `project.LexReferences.GetTypeReverseName(ref_type_or_hvo, wsHandle=None)` / `SetTypeReverseName(ref_type_or_hvo, name, wsHandle=None)`
**Replaces:** `ILexRefType.ReverseName.get_String()` / `set_String()` (asymmetric types)

#### `project.LexReferences.GetMappingType(ref_type_or_hvo)`
**Replaces:** `ILexRefType.MappingType` (`Symmetric` / `Asymmetric` / `Tree` / `Sequence`)

#### `project.LexReferences.GetAll(sense_or_entry=None)`
**Replaces:** `ILexReference` census or membership on `ILexSense.ReferringObjects` /
`ILexEntry.ReferringObjects` when scoped

#### `project.LexReferences.Create(ref_type_or_name, targets)`
**Replaces:** `ILexReferenceFactory.Create()`, `TargetsRS` population, attach under
`ILexRefType`

#### `project.LexReferences.Delete(lex_ref_or_hvo)`
**Replaces:** `ILexReference` removal from owning type (HVO-safe)

#### `project.LexReferences.GetTargets(lex_ref_or_hvo)`
**Replaces:** `ILexReference.TargetsRS` iteration

#### `project.LexReferences.AddTarget(lex_ref_or_hvo, sense_or_entry)` / `RemoveTarget(lex_ref_or_hvo, sense_or_entry)`
**Replaces:** `TargetsRS.Add()` / `Remove()` with HVO membership

#### `project.LexReferences.GetType(lex_ref_or_hvo)`
**Replaces:** `ILexReference.Owner` cast to `ILexRefType`


#### `project.LexReferences.SetName(lex_ref_or_hvo, name, wsHandle=None)` / `SetComment(lex_ref_or_hvo, comment, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()` + `ILexReference.Name.set_String()` / `ILexReference.Comment.set_String()` (on the reference item, not its type)

#### `project.LexReferences.GetReferencesOfType(ref_type_or_name)`
**Replaces:** All `ILexReference` instances owned by a given `ILexRefType`

#### `project.LexReferences.ShowComplexFormsIn(entry, complex_entry)`
**Replaces:** Complex-form visibility wiring on lexical reference targets

#### `project.LexReferences.GetComplexFormEntries(entry)`
**Replaces:** Entries that list `entry` as a component in a complex-form relation

#### `project.LexReferences.GetComponentEntries(complex_entry)`
**Replaces:** Component entries referenced by a complex-form head

#### `project.LexReferences.GetSyncableProperties(item, include_stored_inactive=False)`
**Replaces:** Sync export for `Name` / `Comment` multistrings, `owner_guid`, `targets_rs`

#### `project.LexReferences.ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False)`
**Replaces:** Sync import; `targets_rs` replaces full sequence; `owner_guid` mismatch warns (no re-parent in place)

#### `project.LexReferences.CompareTo(item1, item2, ops1=None, ops2=None)`
**Replaces:** Cross-project diff of two lexical references; pairs with the sync trio

---

## Phase 3: Reversal Index Operations

> **REMOVED in v3.0**: The bundled `project.Reversal` API has been removed.
> Use `project.ReversalIndexes` (index-level) and `project.ReversalEntries`
> (entry-level) instead.

Reversal indexes are tied to **analysis** writing systems only
(`Create` rejects vernacular WS -- issue **#605**). Each index stores its
`WritingSystem` as the canonical language **tag** (e.g. `en`), not a handle
(issue **#619**).

### ReversalIndexOperations

#### `project.ReversalIndexes.GetAll()`
**Replaces:** `IReversalIndexRepository` enumeration via `ObjectsIn`

#### `project.ReversalIndexes.Create(name, writing_system, guid=None)`
**Replaces:** `IReversalIndexFactory.Create()`, `ILexDb.ReversalIndexesOC.Add()`,
`IReversalIndex.Name` / `WritingSystem` assignment; optional `guid=` for
cross-project identity (dedup by writing system still applies)

#### `project.ReversalIndexes.Delete(index_or_hvo)`
**Replaces:** `IReversalIndex.Delete()` (cascades to entries in the index)

#### `project.ReversalIndexes.Find(name)`
**Replaces:** Scan `ReversalIndexesOC` for matching default-WS `Name` multistring

#### `project.ReversalIndexes.FindByWritingSystem(ws)`
**Replaces:** Match `IReversalIndex.WritingSystem` tag to the resolved WS

#### `project.ReversalIndexes.GetName(index_or_hvo, wsHandle=None)`
**Replaces:** `IReversalIndex.Name.get_String()`, `ITsString.Text`

#### `project.ReversalIndexes.SetName(index_or_hvo, name, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `IReversalIndex.Name.set_String()`

#### `project.ReversalIndexes.GetWritingSystem(index_or_hvo)`
**Replaces:** `IReversalIndex.WritingSystem` (language tag string)

#### `project.ReversalIndexes.GetEntries(index_or_hvo)`
**Replaces:** `IReversalIndex.EntriesOC` iteration (top-level entries only)

#### `project.ReversalIndexes.ExportToLIFT(index_or_hvo, path)`
**Replaces:** LIFT export pipeline for the index and its entries

### ReversalIndexEntryOperations

#### `project.ReversalEntries.GetAll(index_or_hvo)`
**Replaces:** `IReversalIndex.EntriesOC` iteration for one index

#### `project.ReversalEntries.Create(index_or_hvo, form, sense=None, wsHandle=None, guid=None)`
**Replaces:** `IReversalIndexEntryFactory.Create()`, `EntriesOC.Add()`,
`ReversalForm` multistring; optional `SensesRS.Add()` when `sense` is provided

#### `project.ReversalEntries.Delete(entry_or_hvo)`
**Replaces:** `IReversalIndexEntry.Delete()`

#### `project.ReversalEntries.Find(index_or_hvo, form, wsHandle=None)`
**Replaces:** Case-insensitive scan of entries in the index for `ReversalForm` text

#### `project.ReversalEntries.FindByHvo(hvo)`
**Replaces:** Direct repository / object lookup by HVO

#### `project.ReversalEntries.GetForm(entry_or_hvo, wsHandle=None)`
**Replaces:** `IReversalIndexEntry.ReversalForm.get_String()`, `ITsString.Text`

#### `project.ReversalEntries.SetForm(entry_or_hvo, text, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `IReversalIndexEntry.ReversalForm.set_String()`

#### `project.ReversalEntries.GetSenses(entry_or_hvo)`
**Replaces:** `IReversalIndexEntry.SensesRS` list conversion

#### `project.ReversalEntries.AddSense(entry_or_hvo, sense)`
**Replaces:** `IReversalIndexEntry.SensesRS.Add()`

#### `project.ReversalEntries.RemoveSense(entry_or_hvo, sense)`
**Replaces:** HVO-safe `IReversalIndexEntry.SensesRS.Remove()` (issue **#716**)

#### `project.ReversalEntries.GetSubentries(entry_or_hvo)`
**Replaces:** `IReversalIndexEntry.SubentriesOS` list conversion

---

## Phase 4: Writing System Operations

### WritingSystemOperations

#### `project.WritingSystems.GetAll()`
**Replaces:** `WritingSystemManager.AllWritingSystems` filtered by active WS tags

#### `project.WritingSystems.GetVernacular()`
**Replaces:** `WritingSystemManager.AllWritingSystems` filtered by `CurVernWss`

#### `project.WritingSystems.GetAnalysis()`
**Replaces:** `WritingSystemManager.AllWritingSystems` filtered by `CurAnalysisWss`

#### `project.WritingSystems.Create(language_tag, name, is_vernacular=True)`
**Replaces:** `WritingSystemManager.Create()`, `IWritingSystemDefinition` property assignments, `ILangProject.CurVernWss/CurAnalysisWss` updates

#### `project.WritingSystems.Delete(ws_handle_or_tag)`
**Replaces:** WS removal from `CurVernWss/CurAnalysisWss` string lists

#### `project.WritingSystems.GetFontName(ws)`
**Replaces:** `IWritingSystemDefinition.DefaultFontName` or `DefaultFont` property access

#### `project.WritingSystems.SetFontName(ws, font_name)`
**Replaces:** `IWritingSystemDefinition.DefaultFontName` or `DefaultFont` property assignment

#### `project.WritingSystems.GetFontSize(ws)`
**Replaces:** `IWritingSystemDefinition.DefaultFontSize` property access

#### `project.WritingSystems.SetFontSize(ws, size)`
**Replaces:** `IWritingSystemDefinition.DefaultFontSize` property assignment

#### `project.WritingSystems.GetRightToLeft(ws)`
**Replaces:** `IWritingSystemDefinition.RightToLeftScript` or `RightToLeft` property access

#### `project.WritingSystems.SetRightToLeft(ws, is_rtl)`
**Replaces:** `IWritingSystemDefinition.RightToLeftScript` or `RightToLeft` property assignment

#### `project.WritingSystems.SetDefaultVernacular(ws)`
**Replaces:** `ILangProject.DefaultVernacularWritingSystem` property assignment

#### `project.WritingSystems.SetDefaultAnalysis(ws)`
**Replaces:** `ILangProject.DefaultAnalysisWritingSystem` property assignment

#### `project.WritingSystems.GetDefaultVernacular()`
**Replaces:** `ILangProject.DefaultVernacularWritingSystem` property access

#### `project.WritingSystems.GetDefaultAnalysis()`
**Replaces:** `ILangProject.DefaultAnalysisWritingSystem` property access

#### `project.WritingSystems.GetDisplayName(ws)`
**Replaces:** `IWritingSystemDefinition.DisplayLabel` or `Id` property access

#### `project.WritingSystems.SetDisplayName(ws, display_name)`
**Replaces:** `IWritingSystemDefinition.DisplayLabel` property assignment (language tag unchanged)

#### `project.WritingSystems.GetLanguageTag(ws)`
**Replaces:** `IWritingSystemDefinition.Id` property access

#### `project.WritingSystems.Exists(language_tag)`
**Replaces:** Search through `WritingSystemManager.AllWritingSystems` by `Id`

---

## Phase 5: Morphology Type & Rule Operations

### MorphRuleOperations

Compound rules, inflectional affix templates, and ad hoc co-prohibitions on
`project.MorphRules`. Enumeration helpers yield **`CompoundRule`** / **`AffixTemplate`**
wrappers (issue **#449**); pass wrappers back into these methods or use `.lcm_object`
for raw pythonnet casts. Ad hoc prohibitions use distinct LCM types
(`MoAdhocProhibGr`, `MoMorphAdhocProhib`, `MoAlloAdhocProhib`; issues **#923**, **#935**).

#### `project.MorphRules.GetAll()`
**Replaces:** Walk `MoMorphData.CompoundRulesOS` and every POS `AffixTemplatesOS`
**Yields:** `CompoundRule` then `AffixTemplate` wrappers (not ad hoc prohibitions)

#### `project.MorphRules.GetAllCompoundRules()`
**Replaces:** `MoMorphData.CompoundRulesOS` iteration
**Returns:** `CompoundRuleCollection` (`MoEndoCompound` / `MoExoCompound` wrappers)

#### `project.MorphRules.GetAllAffixTemplates()`
**Replaces:** Full POS hierarchy walk collecting each `AffixTemplatesOS`
**Returns:** `AffixTemplateCollection`

#### `project.MorphRules.GetAllAffixTemplatesForPOS(pos_or_hvo)`
**Replaces:** `IPartOfSpeech.AffixTemplatesOS` for one POS (non-recursive)

#### `project.MorphRules.GetAllAdhocCoProhibitions()`
**Replaces:** `MoMorphData.AdhocCoProhibitionsOC` list conversion

#### `project.MorphRules.CreateCompoundRule(name, endocentric=True, description=None)`
**Replaces:** `IMoEndoCompoundFactory` / `IMoExoCompoundFactory`, `CompoundRulesOS.Add()`
`endocentric=True` creates `MoEndoCompound`; `False` creates `MoExoCompound`

#### `project.MorphRules.CreateAffixTemplate(pos_or_hvo, name, description=None)`
**Replaces:** `IMoInflAffixTemplateFactory.Create()`, `IPartOfSpeech.AffixTemplatesOS.Add()`

#### `project.MorphRules.CreateAdhocProhibition(kind, items=None, adjacency=None, disabled=None, name=None, description=None)`
**Replaces:** `IMoAdhocProhibGrFactory` / `IMoMorphAdhocProhibFactory` / `IMoAlloAdhocProhibFactory`,
`AdhocCoProhibitionsOC.Add()` (issue **#935**). `kind` is `Grammatical` / `Morpheme` / `Allomorph`
(or the LCM class name). `items` lists morpheme analyses (`IMoMorphSynAnalysis`) or allomorph forms
(`IMoForm`) for Morpheme/Allomorph kinds; `name` / `description` apply to Grammatical only.

#### `project.MorphRules.AddSlotToTemplate(template, slot, side, index=None)`
**Replaces:** `IMoInflAffixTemplate` `PrefixSlotsRS` / `SuffixSlotsRS` / `ProcliticSlotsRS` /
`EncliticSlotsRS` `.Add()` or `.Insert(index, slot)` (also documented under `POSOperations`)

#### `project.MorphRules.MoveAffixTemplate(pos_or_hvo, template_or_hvo, new_index)`
**Replaces:** Reorder one template within `IPartOfSpeech.AffixTemplatesOS`

#### `project.MorphRules.ReorderAffixTemplates(pos_or_hvo, ordered_templates)`
**Replaces:** Apply a full permutation of the POS `AffixTemplatesOS` list

#### `project.MorphRules.Delete(rule_or_hvo)`
**Replaces:** Owner collection `.Remove()` for compound rules, affix templates, or ad hoc
prohibitions (class-aware; issues **#923**)

#### `project.MorphRules.GetName(rule_or_hvo, wsHandle=None)` / `SetName(...)`
**Replaces:** `Name` `IMultiUnicode` / `IMultiString` get/set via `TsStringUtils`

#### `project.MorphRules.GetDescription(rule_or_hvo, wsHandle=None)` / `SetDescription(...)`
**Replaces:** `Description` multilingual get/set

#### `project.MorphRules.GetStratum(rule_or_hvo)` / `SetStratum(rule_or_hvo, stratum)`
**Replaces:** `StratumRA` reference access

#### `project.MorphRules.IsDisabled(rule_or_hvo)` / `SetDisabled(rule_or_hvo, disabled)`
**Replaces:** `Disabled` boolean property


#### `project.MorphRules.GetAdjacency(rule_or_hvo)` / `SetAdjacency(rule_or_hvo, adjacency)`
**Replaces:** `IMoAdhocProhib.Adjacency` property access/assignment (ad hoc co-prohibitions only)

#### `project.MorphRules.GetFinal(rule_or_hvo)` / `SetFinal(rule_or_hvo, final)`
**Replaces:** `Final` property access/assignment where the rule type has one

#### `project.MorphRules.GetHeadLast(rule_or_hvo)` / `SetHeadLast(rule_or_hvo, head_last)`
**Replaces:** `IMoEndoCompound.HeadLast` property access/assignment

#### `project.MorphRules.Duplicate(item_or_hvo, insert_after=True, deep=True)`
**Replaces:** Factory create plus property copy for `MoEndoCompound`, `MoExoCompound`, or
`MoInflAffixTemplate`; HVO-aware `insert_after` placement (issues **#646**, **#537**).
`deep=True` (default) copies affix-template slot reference sequences (`PrefixSlotsRS`, etc.).

#### `project.MorphRules.GetSyncableProperties(item, include_stored_inactive=False)`
**Replaces:** Sync export dict for rules/templates (issue **#251**): multilingual `Name` /
`Description`, `Disabled` / `HeadLast` / `Final`, `StratumGuid`, and `Adjacency` on ad hoc
prohibitions (issue **#874**).

#### `project.MorphRules.ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False)`
**Replaces:** Sync import of a `GetSyncableProperties` payload (issue **#251**); delegates to
`BaseOperations.ApplySyncableProperties`.

#### `project.MorphRules.CompareTo(item1, item2, ops1=None, ops2=None)`
**Replaces:** Pairwise diff of `GetSyncableProperties` outputs (issue **#251**). **Returns:**
`(is_different: bool, differences_dict)`.

---

## Phase 6: Example Sentences & Pictures

### ExampleOperations

#### `project.Examples.GetAll(sense_or_hvo)`
**Replaces:** `ILexSense.ExamplesOS` iteration

#### `project.Examples.Create(sense_or_hvo, example_text, wsHandle=None)`
**Replaces:** `ILexExampleSentenceFactory.Create()`, `TsStringUtils.MakeString()`, `ILexExampleSentence.Example.set_String()`, `ILexSense.ExamplesOS.Add()`

#### `project.Examples.Delete(example_or_hvo)`
**Replaces:** `ILexSense.ExamplesOS.Remove()`

#### `project.Examples.Reorder(sense_or_hvo, example_list)`
**Replaces:** `ILexSense.ExamplesOS.Clear()`, `ILexSense.ExamplesOS.Add()` in sequence

#### `project.Examples.GetExample(example_or_hvo, wsHandle=None)`
**Replaces:** `ILexExampleSentence.Example.get_String()`, `ITsString.Text`

#### `project.Examples.SetExample(example_or_hvo, text, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `ILexExampleSentence.Example.set_String()`

#### `project.Examples.GetTranslations(example_or_hvo)`
**Replaces:** `ILexExampleSentence.TranslationsOC` list conversion

#### `project.Examples.GetTranslation(example_or_hvo, wsHandle=None)`
**Replaces:** Iteration through `TranslationsOC` with WS matching on `ICmTranslation.Translation.get_String()`

#### `project.Examples.SetTranslation(example_or_hvo, text, wsHandle=None)`
**Replaces:** `ICmTranslationFactory.Create()`, `TsStringUtils.MakeString()`, `ICmTranslation.Translation.set_String()`, `ILexExampleSentence.TranslationsOC.Add()`

#### `project.Examples.AddTranslation(example_or_hvo, text, wsHandle=None)`
**Replaces:** Alias for `SetTranslation()` - same LibLCM calls

#### `project.Examples.RemoveTranslation(example_or_hvo, wsHandle=None)`
**Replaces:** `ICmTranslation.Translation.set_String(None)` to clear

#### `project.Examples.GetReference(example_or_hvo)`
**Replaces:** `ILexExampleSentence.Reference`, `ITsString.Text`

#### `project.Examples.SetReference(example_or_hvo, reference_text)`
**Replaces:** `TsStringUtils.MakeString()`, `ILexExampleSentence.Reference` assignment

#### `project.Examples.GetLiteralTranslation(example_or_hvo, wsHandle=None)`
**Replaces:** `ILexExampleSentence.LiteralTranslation.get_String()`, `ITsString.Text` (analysis WS default via `__WSHandle`)

#### `project.Examples.SetLiteralTranslation(example_or_hvo, text, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `ILexExampleSentence.LiteralTranslation.set_String()`

#### `project.Examples.GetMediaFiles(example_or_hvo)`
**Deprecated (4.13.1, removal in 5.0):** always returns `[]`; `ILexExampleSentence` has no `MediaFilesOS`. Example audio appears to be a file name in the audio writing-system alternative (observed in surveyed projects; not yet exercised by flexicon tests).

#### `project.Examples.GetMediaCount(example_or_hvo)`
**Deprecated (4.13.1, removal in 5.0):** always returns `0`; see `GetMediaFiles`. `AddMediaFile`, `RemoveMediaFile` and `MoveMediaFile` are likewise withdrawn and raise `FP_ParameterError`.

#### `project.Examples.GetOwningSense(example_or_hvo)`
**Replaces:** `ILexExampleSentence.Owner` property access

#### `project.Examples.GetGuid(example_or_hvo)`
**Replaces:** `ILexExampleSentence.Guid` property access

### Picture operations (on `LexSenseOperations`)
#### `project.Examples.Duplicate(item_or_hvo, insert_after=True, deep=False)`
**Replaces:** `ILexExampleSentenceFactory.Create()` plus copy of the source example's
`Example` multistring into a new `ILexExampleSentence` inserted on the owning sense's
`ExamplesOS`. `insert_after=True` (default) uses HVO-aware placement adjacent to the
source (issue **#552**); `insert_after=False` appends at the end of the sense's example
list. `deep=True` also duplicates owned `TranslationsOC` rows (text and type, including
untyped translations — issue **#989**); `deep=False` (default) copies the example
multistring only. A new GUID is assigned by the factory. `Reference` is not copied.

#### `project.Examples.Reorder(sense_or_hvo, example_list)`
**Replaces:** `ILexSense.ExamplesOS.Clear()` followed by `ILexSense.ExamplesOS.Add()` in
the order given. The list must contain every example currently owned by the sense (same
membership); partial or foreign examples raise `FP_ParameterError`.

#### `project.Examples.GetSyncableProperties(item, include_stored_inactive=False)`
**Replaces:** Sync-engine export of an example into a property dict (issue **#251**):
`Example` and `LiteralTranslation` as `{ws_id: text}`, `Reference` as `{ws_id: text}` when
present, and `TranslationsOC` as a list of dicts
``{"Guid": str, "Translation": {ws: text}, "TypeRA": str or None}`` per owned
`ICmTranslation`.

#### `project.Examples.ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False, strict_translation_types=False)`
**Replaces:** Sync-engine import of a `GetSyncableProperties` dict onto a target
`ILexExampleSentence` (issue **#251**). Multistring and `Reference` fields flow through
`BaseOperations.ApplySyncableProperties` with optional `ws_map` and `fill_gaps`.
`TranslationsOC` is reconciled by translation GUID: update in place, create missing rows
(preserving source GUIDs when possible — issue **#985**), remove extras. Unresolved
translation types follow name/abbrev fallback unless `strict_translation_types=True`
(issues **#994** / **#991**). After apply, call
`GetLastTranslationGuidReplacements()` for any translation GUIDs that were reassigned
(issue **#1012**).

#### `project.Examples.CompareTo(item1, item2, ops1=None, ops2=None)`
**Replaces:** Pairwise comparison of two examples by diffing their
`GetSyncableProperties` payloads (issue **#251**). **Returns:**
`(is_different: bool, differences_dict)`. When `TranslationsOC` differs only by per-row
GUIDs at the same index (cosmetic drift after rebuild sync), the property still appears in
`differences` and is listed on `differences.guid_only_keys` for callers to filter
(issue **#995**).

### PictureOperations

Sense pictures are managed via `project.Senses` (`LexSenseOperations`), not a
separate `PictureOperations` class. See Phase 7 **LexSenseOperations** for
`GetPictures` through `RenamePicture`.

---

## Phase 7: Lexical Sense Operations

### LexSenseOperations

#### `project.Senses.GetAll(entry_or_hvo=None, recursive=True)`
**Replaces:** Project-wide walk of `lexDB.Entries` when `entry_or_hvo` is omitted, otherwise
`ILexEntry.SensesOS` / subsense recursion on one entry. `recursive=True` (default) yields every sense
including subsenses depth-first; `recursive=False` yields only top-level senses per entry.

#### `project.Senses.Create(entry_or_hvo, gloss, wsHandle=None)`
**Replaces:** `ILexSenseFactory.Create()`, `TsStringUtils.MakeString()`, `ILexSense.Gloss.set_String()`, `ILexEntry.SensesOS.Add()`

#### `project.Senses.Delete(sense_or_hvo)`
**Replaces:** `ILexEntry.SensesOS.Remove()` or `ILexSense.SensesOS.Remove()` for subsenses

#### `project.Senses.Reorder(entry_or_hvo, sense_list)`
**Replaces:** `ILexEntry.SensesOS.Clear()`, `ILexEntry.SensesOS.Add()` in sequence

#### `project.Senses.GetGloss(sense_or_hvo, wsHandle=None)`
**Replaces:** `ILexSense.Gloss.get_String()`, `ITsString.Text`

#### `project.Senses.SetGloss(sense_or_hvo, text, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `ILexSense.Gloss.set_String()`

#### `project.Senses.GetDefinition(sense_or_hvo, wsHandle=None)`
**Replaces:** `ILexSense.Definition.get_String()`, `ITsString.Text`

#### `project.Senses.SetDefinition(sense_or_hvo, text, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `ILexSense.Definition.set_String()`

#### `project.Senses.GetDefinitionOrGloss(sense_or_hvo, wsHandle=None)`
**Replaces:** FLEx display pattern: `ILexSense.Definition.get_String()` when non-empty, otherwise
`ILexSense.Gloss.get_String()` (analysis WS default)

#### `project.Senses.GetPartOfSpeech(sense_or_hvo)`
**Replaces:** `ILexSense.MorphoSyntaxAnalysisRA.InterlinearAbbr`

#### `project.Senses.GetMSA(sense_or_hvo)`
**Replaces:** `ILexSense.MorphoSyntaxAnalysisRA` read

**Returns:** `IMoMorphSynAnalysis | None` — the sense's attached MSA, or `None` when unset (issue **#343**).

#### `project.Senses.GetGrammaticalInfoText(sense_or_hvo)`
**Replaces:** reading `MorphoSyntaxAnalysisRA.LongName` directly — delegates to `project.MSA.GetLongName` (issue **#575**)

**Returns:** `str` — FLEx grammatical-info display text (e.g. `"Verb  Pl.3"`), or `""` when no MSA or unset long name.

#### `project.Senses.GetPartOfSpeechObject(sense_or_hvo)`
**Replaces:** POS-bearing MSA fields (`PartOfSpeechRA` on stem/infl/unclassified affix MSAs; `ToPartOfSpeechRA` on deriv affix MSAs)

**Returns:** `IPartOfSpeech | None` — symmetric to `SetPartOfSpeech(pos=...)` for round-trips (issue **#232**).

#### `project.Senses.SetPartOfSpeech(sense_or_hvo, pos, msa_kind='auto', from_pos=None, to_pos=None)`
**Replaces:** `IMoStemMsaFactory.Create()`, affix MSA factories, and `ILexSense.MorphoSyntaxAnalysisRA` assignment

**Notes:** `msa_kind` selects affix MSA subtype on fresh mint (`'infl'`, `'deriv'`, `'unclassified'`; `'auto'` preserves legacy behavior). For `msa_kind='deriv'`, `from_pos` / `to_pos` set `FromPartOfSpeechRA` / `ToPartOfSpeechRA` on a newly minted deriv MSA; omitted `to_pos` stays unset (issue **#91** Option D).

#### `project.Senses.GetGrammaticalInfo(sense_or_hvo)`
**Replaces:** `ILexSense.MorphoSyntaxAnalysisRA` property access

#### `project.Senses.SetGrammaticalInfo(sense_or_hvo, msa)`
**Replaces:** `ILexSense.MorphoSyntaxAnalysisRA` property assignment

#### `project.Senses.GetSemanticDomains(sense_or_hvo)`
**Replaces:** `ILexSense.SemanticDomainsRC` list conversion

#### `project.Senses.AddSemanticDomain(sense_or_hvo, domain_or_hvo)`
**Replaces:** `ILexSense.SemanticDomainsRC.Add()`

#### `project.Senses.RemoveSemanticDomain(sense_or_hvo, domain_or_hvo)`
**Replaces:** `ILexSense.SemanticDomainsRC.Remove()`

#### `project.Senses.GetExamples(sense_or_hvo)`
**Replaces:** `ILexSense.ExamplesOS` list conversion

#### `project.Senses.GetExampleCount(sense_or_hvo)`
**Replaces:** `ILexSense.ExamplesOS.Count`

#### `project.Senses.AddExample(sense_or_hvo, text, wsHandle=None)`
**Replaces:** `ILexExampleSentenceFactory.Create()`, `TsStringUtils.MakeString()`, `ILexExampleSentence.Example.set_String()`, `ILexSense.ExamplesOS.Add()`

#### `project.Senses.GetSubsenses(sense_or_hvo, recursive=True)`
**Replaces:** `ILexSense.SensesOS` list conversion; `recursive=True` (default) flattens nested subsenses
depth-first

#### `project.Senses.CreateSubsense(parent_sense_or_hvo, gloss, wsHandle=None)`
**Replaces:** `ILexSenseFactory.Create()`, `TsStringUtils.MakeString()`, `ILexSense.Gloss.set_String()`, `ILexSense.SensesOS.Add()`

#### `project.Senses.GetParentSense(sense_or_hvo)`
**Replaces:** `ILexSense.Owner` property access with type checking

#### `project.Senses.GetStatus(sense_or_hvo)`
**Replaces:** `ILexSense.StatusRA` property access

#### `project.Senses.SetStatus(sense_or_hvo, status)`
**Replaces:** `ILexSense.StatusRA` property assignment

#### `project.Senses.GetSenseType(sense_or_hvo)`
**Replaces:** `ILexSense.SenseTypeRA` property access

#### `project.Senses.SetSenseType(sense_or_hvo, sense_type)`
**Replaces:** `ILexSense.SenseTypeRA` property assignment

#### `project.Senses.GetReversalEntries(sense_or_hvo, reversal_index_ws=None)`
**Replaces:** `ILexSense.ReferringReversalIndexEntries` list conversion with optional filtering

#### `project.Senses.GetReversalCount(sense_or_hvo)`
**Replaces:** `ILexSense.ReferringReversalIndexEntries` count

#### `project.Senses.GetPictures(sense_or_hvo)`
**Replaces:** `ILexSense.PicturesOS` list conversion

#### `project.Senses.GetPictureCount(sense_or_hvo)`
**Replaces:** `ILexSense.PicturesOS.Count`

Sense **picture** CRUD uses `ICmPicture` on `PicturesOS`; membership checks use
HVO identity (issues **#688** / **#690**) because `PicturesOS` can yield bare
interface views that break reference equality.

#### `project.Senses.AddPicture(sense_or_hvo, image_path, caption=None, wsHandle=None)`
**Replaces:** `MediaOperations.CopyToProject()` (`internal_subdir="Pictures"`),
`ICmPictureFactory.Create()`, `ILexSense.PicturesOS.Add()`, `ICmPicture.PictureFileRA`,
optional `Caption` via `TsStringUtils.MakeString()`

#### `project.Senses.RemovePicture(sense_or_hvo, picture, delete_file=False)`
**Replaces:** `ILexSense.PicturesOS.Remove()`; optional physical unlink via
`Media.GetExternalPath` when `delete_file=True`

#### `project.Senses.MovePicture(picture, from_sense_or_hvo, to_sense_or_hvo)`
**Replaces:** remove from source `PicturesOS`, `PicturesOS.Add()` on target sense
(same `ICmPicture` instance / GUID)

#### `project.Senses.GetCaption(picture, wsHandle=None)`
**Replaces:** `ICmPicture.Caption.get_String()`, `ITsString.Text`

#### `project.Senses.SetCaption(picture, text, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `ICmPicture.Caption.set_String()`

#### `project.Senses.RenamePicture(picture, new_filename)`
**Replaces:** `MediaOperations.RenameMediaFile()` on `PictureFileRA` (stays under
LinkedFiles/Pictures)

#### `project.Senses.GetGuid(sense_or_hvo)`
**Replaces:** `ILexSense.Guid` property access

#### `project.Senses.GetOwningEntry(sense_or_hvo)`
**Replaces:** Climbing `ILexSense.Owner` chain to find `ILexEntry`

#### `project.Senses.GetSenseNumber(sense_or_hvo)`
**Replaces:** `ReflectionHelper.GetProperty(sense, "SenseNumber")`

#### `project.Senses.GetAnalysesCount(sense_or_hvo)`
**Replaces:** `ReflectionHelper.GetProperty(sense, "SenseAnalysesCount")`

#### `project.Senses.Find(gloss, wsHandle=None)`
**Replaces:** Project-wide walk of every `ILexSense` (including subsenses) comparing
`ILexSense.Gloss` in one writing system (defaults to analysis WS). Exact match after
`normalize_match_key`; returns the first hit or `None`. Whitespace-only gloss returns
`None`. Writing-system resolution matches `GetGloss` (#1659).

#### `project.Senses.Duplicate(item_or_hvo, insert_after=True, deep=True)`
**Replaces:** `ILexSenseFactory.Create()` plus property copy from the source sense and
insertion into the owning `SensesOS` list. `insert_after=True` (default) uses HVO-aware
placement adjacent to the source (issue **#646**); `insert_after=False` appends at the
end of the parent's sense list. `deep=True` (default) also duplicates owned subsenses,
examples, and pictures; `deep=False` copies scalar properties and references only. A new
GUID is assigned by the factory.

#### `project.Senses.GetSyncableProperties(item, include_stored_inactive=False)`
**Replaces:** Sync-engine export of a sense into a property dict (issue **#251**):
multilingual gloss/definition/note fields as `{ws_id: text}`, morphosyntax and semantic
domain references, status and sense-type GUIDs, example summaries, and
`DoNotPublishInRC` as a frozenset of publication-type GUIDs (`DoNotShowMainEntryInRC` is
omitted — absent on FieldWorks 9+, issue **#325**).

#### `project.Senses.ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False)`
**Replaces:** Sync-engine import of a `GetSyncableProperties` dict onto a target
`ILexSense` (issue **#251**). Resolves `SenseTypeRA` by GUID; rebuilds
`DoNotPublishInRC` from a GUID frozenset (skipped entirely when `fill_gaps=True` because
an empty set means "publish everywhere"). Other multistring fields flow through
`BaseOperations.ApplySyncableProperties` with optional `ws_map`.

#### `project.Senses.CompareTo(item1, item2, ops1=None, ops2=None)`
**Replaces:** Pairwise comparison of two senses by diffing their
`GetSyncableProperties` payloads (issue **#251**). **Returns:**
`(is_different: bool, differences_dict)`.
#### `project.Senses.GetBibliography(sense_or_hvo, wsHandle=None)`
**Replaces:** `ILexSense.Bibliography.get_String()`, `ITsString.Text` (analysis WS default)

#### `project.Senses.SetBibliography(sense_or_hvo, text, wsHandle=None)`
**Replaces:** `ILexSense.Bibliography.set_String()`

#### `project.Senses.GetGeneralNote(sense_or_hvo, wsHandle=None)`
**Replaces:** `ILexSense.GeneralNote.get_String()`, `ITsString.Text`

#### `project.Senses.SetGeneralNote(sense_or_hvo, text, wsHandle=None)`
**Replaces:** `ILexSense.GeneralNote.set_String()`

#### `project.Senses.GetDiscourseNote(sense_or_hvo, wsHandle=None)`
**Replaces:** `ILexSense.DiscourseNote.get_String()`, `ITsString.Text`

#### `project.Senses.SetDiscourseNote(sense_or_hvo, text, wsHandle=None)`
**Replaces:** `ILexSense.DiscourseNote.set_String()`

#### `project.Senses.GetEncyclopedicInfo(sense_or_hvo, wsHandle=None)`
**Replaces:** `ILexSense.EncyclopedicInfo.get_String()`, `ITsString.Text`

#### `project.Senses.SetEncyclopedicInfo(sense_or_hvo, text, wsHandle=None)`
**Replaces:** `ILexSense.EncyclopedicInfo.set_String()`

#### `project.Senses.GetGrammarNote(sense_or_hvo, wsHandle=None)`
**Replaces:** `ILexSense.GrammarNote.get_String()`, `ITsString.Text`

#### `project.Senses.SetGrammarNote(sense_or_hvo, text, wsHandle=None)`
**Replaces:** `ILexSense.GrammarNote.set_String()`

#### `project.Senses.GetPhonologyNote(sense_or_hvo, wsHandle=None)`
**Replaces:** `ILexSense.PhonologyNote.get_String()`, `ITsString.Text`

#### `project.Senses.SetPhonologyNote(sense_or_hvo, text, wsHandle=None)`
**Replaces:** `ILexSense.PhonologyNote.set_String()`

#### `project.Senses.GetSemanticsNote(sense_or_hvo, wsHandle=None)`
**Replaces:** `ILexSense.SemanticsNote.get_String()`, `ITsString.Text`

#### `project.Senses.SetSemanticsNote(sense_or_hvo, text, wsHandle=None)`
**Replaces:** `ILexSense.SemanticsNote.set_String()`

#### `project.Senses.GetSocioLinguisticsNote(sense_or_hvo, wsHandle=None)`
**Replaces:** `ILexSense.SocioLinguisticsNote.get_String()`, `ITsString.Text`

#### `project.Senses.SetSocioLinguisticsNote(sense_or_hvo, text, wsHandle=None)`
**Replaces:** `ILexSense.SocioLinguisticsNote.set_String()`

#### `project.Senses.GetAnthroNote(sense_or_hvo, wsHandle=None)`
**Replaces:** `ILexSense.AnthroNote.get_String()`, `ITsString.Text`

#### `project.Senses.SetAnthroNote(sense_or_hvo, text, wsHandle=None)`
**Replaces:** `ILexSense.AnthroNote.set_String()`


#### `project.Senses.GetUsageNote(sense_or_hvo, wsHandle=None)`
**Replaces:** `ILexSense.UsageNote.get_String()`, `ITsString.Text`

#### `project.Senses.SetUsageNote(sense_or_hvo, text, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `ILexSense.UsageNote.set_String()`

#### `project.Senses.GetRestrictions(sense_or_hvo, wsHandle=None)`
**Replaces:** `ILexSense.Restrictions.get_String()`, `ITsString.Text`

#### `project.Senses.SetRestrictions(sense_or_hvo, text, wsHandle=None)`
**Replaces:** `ILexSense.Restrictions.set_String()`

#### `project.Senses.GetSource(sense_or_hvo, wsHandle=None)`
**Replaces:** `ILexSense.Source` as a single `ITsString` (not per-WS `IMultiString`; issue **#43**)  
**Note (#1687):** Honors explicit `wsHandle` against the run's tagged WS; mismatched WS returns `""`.

#### `project.Senses.SetSource(sense_or_hvo, text, wsHandle=None)`
**Replaces:** `ILexSense.Source` assignment; `wsHandle` tags WS metadata on the lone run only (**#43**,
analysis WS default)

#### `project.Senses.GetScientificName(sense_or_hvo, wsHandle=None)`
**Replaces:** `ILexSense.ScientificName` `ITsString` read (**#43**)

#### `project.Senses.SetScientificName(sense_or_hvo, text, wsHandle=None)`
**Replaces:** `ILexSense.ScientificName` assignment; defaults to **vernacular** WS when `wsHandle` omitted
(issue **#41**); `wsHandle` tags metadata only (**#43**)

#### `project.Senses.GetImportResidue(sense_or_hvo, wsHandle=None)`
**Replaces:** `ILexSense.ImportResidue` `ITsString` read (**#43**)  
**Note (#1689):** Honors explicit `wsHandle` against the run's tagged WS; mismatched WS returns `""`.

#### `project.Senses.SetImportResidue(sense_or_hvo, text, wsHandle=None)`
**Replaces:** `ILexSense.ImportResidue` assignment; `wsHandle` tags metadata only (**#43**, analysis WS default)

---

## Phase 8: Pronunciations, Variants & Allomorphs

### PronunciationOperations

Pronunciation **media** (`GetMediaFiles`, `AddMediaFile`, `RemoveMediaFile`) uses
**`ICmMedia`** on `MediaFilesOS`, not bare `ICmFile` objects (breaking change
issue **#828**, 4.13.1). Each `ICmMedia` carries a `Label` and references the
LinkedFiles file through `MediaFileRA`. See `docs/MIGRATION_GUIDE.md`
("Pronunciation media is `ICmMedia`, not `ICmFile`").

#### `project.Pronunciations.GetAll(entry_or_hvo)`
**Replaces:** `ILexEntry.PronunciationsOS` iteration

#### `project.Pronunciations.Create(entry_or_hvo, form, wsHandle=None)`
**Replaces:** `ILexPronunciationFactory.Create()`, `TsStringUtils.MakeString()`, `ILexPronunciation.Form.set_String()`, `ILexEntry.PronunciationsOS.Add()`

#### `project.Pronunciations.Delete(pronunciation_or_hvo)`
**Replaces:** `ILexEntry.PronunciationsOS.Remove()`

#### `project.Pronunciations.Reorder(entry_or_hvo, pronunciation_list)`
**Replaces:** `ILexEntry.PronunciationsOS.Clear()`, `ILexEntry.PronunciationsOS.Add()` in sequence

#### `project.Pronunciations.GetForm(pronunciation_or_hvo, wsHandle=None)`
**Replaces:** `ILexPronunciation.Form.get_String()`, `ITsString.Text`

#### `project.Pronunciations.SetForm(pronunciation_or_hvo, text, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `ILexPronunciation.Form.set_String()`


#### `project.Pronunciations.GetCVPattern(pronunciation_or_hvo, wsHandle=None)` / `SetCVPattern(pronunciation_or_hvo, text, wsHandle=None)`
**Replaces:** `ILexPronunciation.CVPattern` ITsString access / `TsStringUtils.MakeString()` assignment (vernacular WS by default)

#### `project.Pronunciations.GetTone(pronunciation_or_hvo, wsHandle=None)` / `SetTone(pronunciation_or_hvo, text, wsHandle=None)`
**Replaces:** `ILexPronunciation.Tone` ITsString access / `TsStringUtils.MakeString()` assignment (vernacular WS by default)

#### `project.Pronunciations.GetMediaFiles(pronunciation_or_hvo)`
**Replaces:** `ILexPronunciation.MediaFilesOS` list conversion  
**Returns:** list of **`ICmMedia`** (empty when none; issue **#828**)

#### `project.Pronunciations.GetMediaCount(pronunciation_or_hvo)`
**Replaces:** `ILexPronunciation.MediaFilesOS.Count`

#### `project.Pronunciations.AddMediaFile(pronunciation_or_hvo, file_path, label=None)`
**Replaces:** `ICmMediaFactory` + `MediaOperations.CopyToProject()` on `MediaFileRA`, `MediaFilesOS.Add()`  
**Returns:** **`ICmMedia`** created on the pronunciation (`label` optional; issue **#828**)

#### `project.Pronunciations.RemoveMediaFile(pronunciation_or_hvo, media_or_hvo)`
**Replaces:** `ILexPronunciation.MediaFilesOS.Remove()`  
**Accepts:** `ICmMedia`, its HVO, or the `ICmFile` referenced by `MediaFileRA` (issue **#828**)

#### `project.Pronunciations.GetLocation(pronunciation_or_hvo)`
**Replaces:** `ILexPronunciation.LocationRA` property access

#### `project.Pronunciations.SetLocation(pronunciation_or_hvo, location)`
**Replaces:** `ILexPronunciation.LocationRA` property assignment

#### `project.Pronunciations.GetOwningEntry(pronunciation_or_hvo)`
**Replaces:** `ILexPronunciation.Owner` property access

#### `project.Pronunciations.GetGuid(pronunciation_or_hvo)`
**Replaces:** `ILexPronunciation.Guid` property access

### VariantOperations

See **Phase 10: Variant Forms & Discourse** for the `project.Variants` catalog.

### AllomorphOperations

See **Phase 11: Allomorphs, Media, Persons & Agents** for the `project.Allomorphs` catalog.

---

## Phase 9: WfiAnalysis, Filters & Discourse

### WfiAnalysisOperations

Methods for managing wordform analyses in texts:

#### `project.WfiAnalyses.GetAll(wordform_or_hvo)`
**Replaces:** `IWfiWordform.AnalysesOC` iteration

#### `project.WfiAnalyses.Create(wordform_or_hvo)`
**Replaces:** `IWfiAnalysisFactory.Create()`, `IWfiWordform.AnalysesOC.Add()`

#### `project.WfiAnalyses.Delete(analysis_or_hvo)`
**Replaces:** `IWfiWordform.AnalysesOC.Remove()`

#### `project.WfiAnalyses.GetMorphBundles(analysis_or_hvo)`
**Replaces:** `IWfiAnalysis.MorphBundlesOS` list conversion

#### `project.WfiAnalyses.GetCategory(analysis_or_hvo)`
**Replaces:** `IWfiAnalysis.CategoryRA` property access

#### `project.WfiAnalyses.SetCategory(analysis_or_hvo, category)`
**Replaces:** `IWfiAnalysis.CategoryRA` property assignment

#### `project.WfiAnalyses.ApproveAnalysis(analysis_or_hvo)`
**Replaces:** `IWfiAnalysis` human evaluation / approval status update

#### `project.WfiAnalyses.Duplicate(item_or_hvo, insert_after=False, deep=False)`
**Replaces:** `IWfiAnalysisFactory.Create()` on the owning wordform's `AnalysesOC`,
copying `CategoryRA` from the source. `deep=True` also duplicates owned glosses
(`MeaningsOC`) and morph bundles (`MorphBundlesOS`); `deep=False` copies reference
fields only. Evaluation / approval metadata is not copied. `insert_after` is
accepted for API uniformity but ignored — `AnalysesOC` is not positionally ordered.

#### `project.WfiAnalyses.GetSyncableProperties(item, include_stored_inactive=False)`
**Replaces:** Sync-engine export of an analysis into a property dict (issue **#251**):
`CategoryRA` as a POS GUID string when set. Owned gloss and morph-bundle collections
are excluded (child sync). This class does not implement `ApplySyncableProperties`.

#### `project.WfiAnalyses.CompareTo(item1, item2, ops1=None, ops2=None)`
**Replaces:** Pairwise comparison of two analyses by diffing their
`GetSyncableProperties` payloads (issue **#251**). **Returns:**
`(is_different: bool, differences_dict)` for any differing `CategoryRA` GUIDs.

### WfiGlossOperations

Methods for managing analysis glosses (meanings) in interlinear text:

#### `project.WfiGlosses.GetAll(analysis_or_hvo)`
**Replaces:** `IWfiAnalysis.MeaningsOC` iteration

#### `project.WfiGlosses.Create(analysis_or_hvo, form, wsHandle=None, guid=None)`
**Replaces:** `IWfiGlossFactory.Create()`, `IWfiAnalysis.MeaningsOC.Add()`, `TsStringUtils.MakeString()` on `Form`

#### `project.WfiGlosses.Delete(gloss_or_hvo)`
**Replaces:** `IWfiAnalysis.MeaningsOC.Remove()` (HVO-aware membership lookup)

#### `project.WfiGlosses.Duplicate(item_or_hvo, insert_after=False, deep=False)`
**Replaces:** `IWfiGlossFactory.Create()` on the owning analysis's `MeaningsOC`, copying all `Form` writing-system strings from the source. `deep` is ignored (glosses have no owned children). `insert_after` is accepted for API uniformity but ignored — `MeaningsOC` is not positionally ordered.

#### `project.WfiGlosses.GetSyncableProperties(item, include_stored_inactive=False)`
**Replaces:** Sync-engine export of a gloss into a property dict (issue **#251**): `Form` as a `{ws_id: text}` multistring map. This class does not implement `ApplySyncableProperties`.

#### `project.WfiGlosses.CompareTo(item1, item2, ops1=None, ops2=None)`
**Replaces:** Pairwise comparison of two glosses by diffing their `GetSyncableProperties` payloads (issue **#251**). **Returns:** `(is_different: bool, differences_dict)`.

#### `project.WfiGlosses.GetForm(gloss_or_hvo, wsHandle=None)`
**Replaces:** `IWfiGloss.Form.get_String()`, `ITsString.Text`

#### `project.WfiGlosses.SetForm(gloss_or_hvo, text, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `IWfiGloss.Form.set_String()`

#### `project.WfiGlosses.GetAllForms(gloss_or_hvo)`
**Replaces:** `IWfiGloss.Form` multistring iteration into a `{ws_id: text}` dict

#### `project.WfiGlosses.GetBestForm(gloss_or_hvo)`
**Replaces:** Best-analysis writing system selection on `Form` text

#### `project.WfiGlosses.ClearForm(gloss_or_hvo, wsHandle=None)`
**Replaces:** Clearing one writing system's `Form` string on the gloss

#### `project.WfiGlosses.GetOwningAnalysis(gloss_or_hvo)`
**Replaces:** `IWfiGloss.Owner` cast to `IWfiAnalysis`

#### `project.WfiGlosses.GetGuid(gloss_or_hvo)`
**Replaces:** `IWfiGloss.Guid` property access

#### `project.WfiGlosses.Find(analysis_or_hvo, form, wsHandle=None)`
**Replaces:** Linear search of `MeaningsOC` comparing `Form` text

#### `project.WfiGlosses.Exists(analysis_or_hvo, form, wsHandle=None)`
**Replaces:** `Find` boolean wrapper over `MeaningsOC`

#### `project.WfiGlosses.GetCount(analysis_or_hvo)`
**Replaces:** `IWfiAnalysis.MeaningsOC.Count`

#### `project.WfiGlosses.CopyGloss(gloss_or_hvo, target_analysis_or_hvo)`
**Replaces:** `IWfiGlossFactory.Create()`, target `MeaningsOC.Add()`, copying every populated `Form` writing system from the source gloss

### WfiMorphBundleOperations

Methods for morpheme bundles within a wordform analysis (interlinear morph breakdown):

#### `project.WfiMorphBundles.GetAll(analysis_or_hvo)`
**Replaces:** `IWfiAnalysis.MorphBundlesOS` iteration

#### `project.WfiMorphBundles.Create(analysis_or_hvo, guid=None)`
**Replaces:** `IWfiMorphBundleFactory.Create()`, `IWfiAnalysis.MorphBundlesOS.Add()`

#### `project.WfiMorphBundles.Delete(bundle_or_hvo)`
**Replaces:** `IWfiAnalysis.MorphBundlesOS.Remove()` (HVO-aware membership lookup)

#### `project.WfiMorphBundles.Duplicate(item_or_hvo, insert_after=True, deep=False)`
**Replaces:** `IWfiMorphBundleFactory.Create()` on the owning analysis's ordered `MorphBundlesOS`, copying form, sense/MSA/morph references, and inflection metadata. `deep` is ignored (bundles have no owned children). `insert_after` controls position in `MorphBundlesOS`.

#### `project.WfiMorphBundles.Reorder(analysis_or_hvo, bundle_list)`
**Replaces:** Reordering `MorphBundlesOS` to match a caller-supplied bundle sequence (issue **#698** HVO membership partition)

#### `project.WfiMorphBundles.GetSyncableProperties(item, include_stored_inactive=False)`
**Replaces:** Sync-engine export of a bundle into a property dict (issue **#251**): `Form` multistring map; `SenseRA`, `MsaRA`, `MorphRA`, and effective `InflClassRA` (via linked MSA) as GUID strings. This class does not implement `ApplySyncableProperties`.

#### `project.WfiMorphBundles.CompareTo(item1, item2, ops1=None, ops2=None)`
**Replaces:** Pairwise comparison of two bundles by diffing their `GetSyncableProperties` payloads (issue **#251**). **Returns:** `(is_different: bool, differences_dict)`.

#### `project.WfiMorphBundles.GetForm(bundle_or_hvo, wsHandle=None)`
**Replaces:** `IWfiMorphBundle.Form.get_String()`, `ITsString.Text`

#### `project.WfiMorphBundles.SetForm(bundle_or_hvo, text, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `IWfiMorphBundle.Form.set_String()`

#### `project.WfiMorphBundles.GetGloss(bundle_or_hvo, wsHandle=None)`
**Replaces:** Derived gloss text from linked `SenseRA` (bundle has no standalone gloss field)

#### `project.WfiMorphBundles.SetGloss(bundle_or_hvo, text, wsHandle=None)`
**Replaces:** Writing gloss text onto the linked sense's gloss multistring when a sense is set

#### `project.WfiMorphBundles.GetSense(bundle_or_hvo)` / `SetSense(bundle_or_hvo, sense_or_hvo)`
**Replaces:** `IWfiMorphBundle.SenseRA` reference access and assignment

#### `project.WfiMorphBundles.GetMorphType(bundle_or_hvo)` / `SetMorphType(bundle_or_hvo, morph_type_or_hvo)`
**Replaces:** `IWfiMorphBundle.MorphTypeRA` reference access and assignment

#### `project.WfiMorphBundles.GetMorph(bundle_or_hvo)` / `SetMorph(bundle_or_hvo, morph_or_hvo)`
**Replaces:** `IWfiMorphBundle.MorphRA` reference access and assignment

#### `project.WfiMorphBundles.GetMSA(bundle_or_hvo)` / `SetMSA(bundle_or_hvo, msa_or_hvo)`
**Replaces:** `IWfiMorphBundle.MsaRA` reference access and assignment

#### `project.WfiMorphBundles.GetInflType(bundle_or_hvo)` / `SetInflType(bundle_or_hvo, infl_type_or_hvo)`
**Replaces:** Inflection-type reference on the bundle's linked MSA where applicable

#### `project.WfiMorphBundles.GetInflectionClass(bundle_or_hvo)` / `SetInflectionClass(bundle_or_hvo, infl_class_or_hvo)`
**Replaces:** `IMoStemMsa.InflectionClassRA` on the linked MSA (issue **#259** read/write path; not a direct `IWfiMorphBundle` field)

#### `project.WfiMorphBundles.GetOwningAnalysis(bundle_or_hvo)`
**Replaces:** `IWfiMorphBundle.Owner` cast to `IWfiAnalysis`

#### `project.WfiMorphBundles.GetGuid(bundle_or_hvo)`
**Replaces:** `IWfiMorphBundle.Guid` property access

### FilterOperations

Methods for **saved JSON filters** stored on the project (`project.Filters`). Each filter is a **dict** (`guid`, `name`, `filter_type`, `criteria`, …), not an LCM `ICmFilter` object. Use `FilterTypes` (`LexEntry`, `Wordform`, `Text`, `Sense`, `Allomorph`, `Custom`) for `filter_type`.

#### `project.Filters.GetAll()`
**Replaces:** Iteration over the project's saved filter map (settings-backed dict, not LCM repository types)

#### `project.Filters.Create(name, filter_type, criteria)`
**Replaces:** Allocating a new filter dict, assigning a GUID, and persisting to project settings

#### `project.Filters.Delete(filter_obj)`
**Replaces:** Removing a filter dict from the saved filter map by GUID

#### `project.Filters.Find(name)` / `Exists(name)`
**Replaces:** Linear scan of saved filters by normalized name

#### `project.Filters.GetName(filter_obj)` / `SetName(filter_obj, name)`
**Replaces:** `name` field read/write on the filter dict

#### `project.Filters.GetCriteria(filter_obj)` / `SetCriteria(filter_obj, criteria)`
**Replaces:** `criteria` dict read/write (JSON-serializable matching rules per `filter_type`)

#### `project.Filters.GetFilterType(filter_obj)`
**Replaces:** `filter_type` field read

#### `project.Filters.GetGuid(filter_obj)`
**Replaces:** `guid` field read

#### `project.Filters.GetDateCreated(filter_obj)` / `GetDateModified(filter_obj)`
**Replaces:** Timestamp metadata on the filter dict

#### `project.Filters.ApplyFilter(filter_obj, object_collection)`
**Replaces:** Python-side evaluation of `criteria` against each object in `object_collection` (type should match `filter_type`)

#### `project.Filters.GetMatchCount(filter_obj, object_collection=None)`
**Replaces:** `len(ApplyFilter(...))` or project-wide count when `object_collection` is omitted

#### `project.Filters.GetFiltersByType(filter_type)`
**Replaces:** Filtering saved filters where `filter_type` matches

#### `project.Filters.ExportFilter(filter_obj, file_path)`
**Replaces:** JSON file export of filter name, type, and criteria

#### `project.Filters.ImportFilter(file_path, rename_if_exists=False)`
**Replaces:** JSON file import creating a new saved filter (assigns a new GUID)

#### `project.Filters.Duplicate(item_or_hvo, insert_after=True, deep=False)`
**Replaces:** Copying a filter dict with a new GUID and a derived unique name. `insert_after` and `deep` are accepted for API uniformity but ignored (filters are GUID-keyed dicts).

#### `project.Filters.GetSyncableProperties(item, include_stored_inactive=False)`
**Replaces:** Sync-engine export of `name`, `filter_type`, and `criteria` from a filter dict (issue **#251**). This class does not implement `ApplySyncableProperties` (filters are not LCM-owned objects).

#### `project.Filters.CompareTo(item1, item2, ops1=None, ops2=None)`
**Replaces:** Pairwise comparison of two filter dicts via `GetSyncableProperties` (issue **#251**). **Returns:** `(is_different: bool, differences_dict)`.

### DiscourseOperations

Methods for **constituent and discourse charts** linked to a text's StText contents (`project.Discourse`). Charts are owned project-level in `LangProject.DiscourseDataOA.ChartsOC` and linked via `BasedOnRA` to the text's `ContentsOA` (StText). Only **constituent** charts can be created through this API (`chart_type="constituent"`); discourse (`DsChart`) charts are read/update only.

#### `project.Discourse.GetAllCharts(text_or_hvo)`
**Replaces:** Scanning `DiscourseDataOA.ChartsOC` and filtering where `DsConstChart.BasedOnRA` / `DsChart.BasedOnRA` matches the text's StText HVO (not a global repository walk)

#### `project.Discourse.CreateChart(text_or_hvo, name, chart_type="constituent")`
**Replaces:** `IDsConstChartFactory.Create()`, `DiscourseDataOA.ChartsOC.Add()`, `BasedOnRA` assignment, `Name.set_String()`

#### `project.Discourse.DeleteChart(chart_or_hvo)`
**Replaces:** Removing the chart from `DiscourseDataOA.ChartsOC` (project-level ownership; not `IText` deletion)

#### `project.Discourse.GetChartName(chart_or_hvo, wsHandle=None)` / `SetChartName(chart_or_hvo, name, wsHandle=None)`
**Replaces:** `IDsConstChart.Name.get_String()` / `TsStringUtils.MakeString()`, `Name.set_String()`

#### `project.Discourse.GetChartType(chart_or_hvo)`
**Replaces:** Class inspection (`DsConstChart` → `"constituent"`, `DsChart` → `"discourse"`)

#### `project.Discourse.GetRows(chart_or_hvo)` / `GetRowCount(chart_or_hvo)`
**Replaces:** `IConstChart.RowsOS` list / `.Count`

#### `project.Discourse.AddRow(chart_or_hvo)` / `project.Discourse.DeleteRow(row_or_hvo)`
**Replaces:** `IConstChartRowFactory.Create()`, `RowsOS.Add()` / HVO-keyed `RowsOS.Remove()` (issue **#792**)

#### `project.Discourse.GetCells(row_or_hvo)`
**Replaces:** `IConstChartRow.CellsOS` with concrete casting for all cell-part subtypes (issue **#270**)

#### `project.Discourse.GetCellContent(cell, wsHandle=None)` / `SetCellContent(cell, content, wsHandle=None)`
**Replaces:** Reading/writing cell label, comment, or word-group baseline text on chart cells. ``Label`` and ``Comment`` accept either multistring (``.set_String``) or bare ``ITsString`` shapes (#352 / #1654). Bare reads honor ``wsHandle`` against the stored run WS (#1683).

#### `project.Discourse.GetOwningText(chart_or_hvo)`
**Replaces:** Navigation `BasedOnRA` (StText) → owning `IText` (issue **#515**)

#### `project.Discourse.GetGuid(chart_or_hvo)`
**Replaces:** `IDsConstChart.Guid` / chart object GUID property

#### `project.Discourse.Duplicate(item_or_hvo, insert_after=False, deep=True)`
**Replaces:** Copying a chart with a new GUID and name; optional shallow row shells when `deep=True` (cell/word-group content is not fully duplicated). `insert_after` is accepted for API uniformity but ignored (`ChartsOC` is unordered).

#### `project.Discourse.GetSyncableProperties(item, include_stored_inactive=False)`
**Replaces:** Sync-engine export of chart `Name` multistring (issue **#251**). Does not include owned row/cell sequences.

#### `project.Discourse.CompareTo(item1, item2, ops1=None, ops2=None)`
**Replaces:** Pairwise comparison of two charts via `GetSyncableProperties` (issue **#251**). This class does not implement `ApplySyncableProperties`. **Returns:** `(is_different: bool, differences_dict)`.

### ConstChartClauseMarkerOperations

Methods for constituent-chart clause markers (`project.ConstChartClauseMarkers`):

**Dependent clauses (issue #832):** `DependentClausesRS` holds **`IConstChartRow`** objects, not
clause markers. `AddDependentClause` / `InsertDependentClause` accept a chart row (or HVO); passing
another marker raises `FP_ParameterError`. These methods write only the reference sequence — they do
**not** set `ClauseType` or the `StartDependentClauseGroup` / `EndDependentClauseGroup` flags on the
row. There is no Operations helper for those fields in 4.14.0; set them through raw LCM as FieldWorks
would (see `MIGRATION_GUIDE.md` #832). flexicon logs `[WARN]` on a `Normal` row but does not block.

#### `project.ConstChartClauseMarkers.GetDependentClauses(marker_or_hvo)`
**Replaces:** `IConstChartClauseMarker.DependentClausesRS` iteration  
**Returns:** list of **`IConstChartRow`** (empty when none; issue **#832**)

#### `project.ConstChartClauseMarkers.AddDependentClause(marker_or_hvo, row_or_hvo)`
**Replaces:** `IConstChartClauseMarker.DependentClausesRS.Add(IConstChartRow)`  
**Accepts:** **`IConstChartRow`** or HVO (issue **#832**)

#### `project.ConstChartClauseMarkers.InsertDependentClause(marker_or_hvo, index, row_or_hvo)`
**Replaces:** ordered insert on `DependentClausesRS`  
**Accepts:** **`IConstChartRow`** or HVO at `index` (issue **#832**)

#### `project.ConstChartClauseMarkers.RemoveDependentClause(marker_or_hvo, row_or_hvo)`
**Replaces:** `IConstChartClauseMarker.DependentClausesRS.Remove`  
**Accepts:** **`IConstChartRow`**, its HVO, or a matching row reference (issue **#832**)

---

## Phase 10: Variant Forms & Discourse

### VariantOperations

Methods for lexical **variant** references (`ILexEntryRef` with `RefType = 0`). Surface form
is stored on the **owning** `ILexEntry` lexeme, not on the ref object.

#### `project.Variants.GetAllTypes()`
**Replaces:** `LexDbOA.VariantEntryTypesOA.PossibilitiesOS` iteration (`concrete()` cast — issue **#270**)

#### `project.Variants.FindType(name)`
**Replaces:** Case-insensitive match on variant type `Name` multistrings

#### `project.Variants.GetTypeName(variant_type, wsHandle=None)`
**Replaces:** `ILexEntryType.Name.get_String()`, `ITsString.Text`

#### `project.Variants.SetTypeName(variant_type, name, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `ILexEntryType.Name.set_String()` (empty string clears it)

#### `project.Variants.GetTypeDescription(variant_type, wsHandle=None)`
**Replaces:** `ILexEntryType.Description.get_String()`, `ITsString.Text`

#### `project.Variants.SetTypeDescription(variant_type, description, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `ILexEntryType.Description.set_String()` (empty string clears it)

#### `project.Variants.GetTypeSyncableProperties(entry_type_or_hvo)`
**Replaces:** Sync export for `LexEntryType` multistrings (**#882** / **#826**) or
`LexEntryInflType` gloss brackets, `InflFeats` / `InflFeatsGuid`, and `slots_rc` (**#878** / **#880**)

#### `project.Variants.ApplyTypeSyncableProperties(entry_type_or_hvo, props, ws_map=None, fill_gaps=False)`
**Replaces:** Sync import of a `GetTypeSyncableProperties` dict onto a variant/complex entry type

#### `project.Variants.GetAll(entry_or_hvo=None)`
**Replaces:** With an entry: `ILexEntry.EntryRefsOS` filtered to variant refs (`RefType = 0`).
With `entry_or_hvo=None`, all variant refs in the project.

#### `project.Variants.Create(entry_or_hvo, variant_form, variant_type, wsHandle=None)`
**Replaces:** `ILexEntryRefFactory.Create()`, `ILexEntry.EntryRefsOS.Add()` **before** touching
`VariantEntryTypesRS` (issue **#165**), `RefType = 0`, type RS add, and optional lexeme-form
alignment on the owning entry.

#### `project.Variants.Delete(variant_or_hvo)`
**Replaces:** HVO-safe `ILexEntry.EntryRefsOS.Remove()` (issue **#768**); raises when the ref is
not in its owner's collection (no silent no-op).

#### `project.Variants.Duplicate(item_or_hvo, insert_after=True, deep=False)`
**Replaces:** `ILexEntryRefFactory.Create()` plus copy of RS fields (`VariantEntryTypesRS`,
`ComponentLexemesRS`, `ShowComplexFormsInRS`, complex/primary lexeme RS when present). `insert_after`
uses HVO-aware placement on `EntryRefsOS` (issue **#597**). `deep` is ignored (variants own no
child objects).

#### `project.Variants.GetType(variant_or_hvo)`
**Replaces:** First member of `ILexEntryRef.VariantEntryTypesRS`

#### `project.Variants.SetType(variant_or_hvo, variant_type)`
**Replaces:** `ILexEntryRef.VariantEntryTypesRS` replacement

#### `project.Variants.GetHideMinorEntry(variant_or_hvo)` / `SetHideMinorEntry(variant_or_hvo, hide_minor_entry)`
**Replaces:** `ILexEntryRef.HideMinorEntry` property access / assignment on the entry reference itself (0 shows the minor entry)

#### `project.Variants.GetForm(variant_or_hvo, wsHandle=None)`
**Replaces:** Owning entry `ILexEntry.LexemeFormOA.Form.get_String()` (issue **#270** owner cast)

#### `project.Variants.SetForm(variant_or_hvo, text, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()` on the owning entry lexeme form multistring

#### `project.Variants.GetComponentLexemes(variant_or_hvo)`
**Replaces:** `ILexEntryRef.ComponentLexemesRS` list conversion (`ILexEntry` targets)

#### `project.Variants.AddComponentLexeme(variant_or_hvo, entry_or_hvo)`
**Replaces:** `ILexEntryRef.ComponentLexemesRS.Add()`

#### `project.Variants.RemoveComponentLexeme(variant_or_hvo, entry_or_hvo)`
**Replaces:** HVO-safe `ILexEntryRef.ComponentLexemesRS.Remove()`

#### `project.Variants.GetOwningEntry(variant_or_hvo)`
**Replaces:** Typed owner climb from `ILexEntryRef` to `ILexEntry` (`None` when absent)

#### `project.Variants.GetVariantCount(entry_or_hvo)`
**Replaces:** Count of variant-type refs on `ILexEntry.EntryRefsOS`

#### `project.Variants.GetSyncableProperties(item, include_stored_inactive=False)`
**Replaces:** Sync-engine export (issue **#251**): ref scalars and ordered RS GUID lists (**#884**),
plus owning-entry multistrings and RC fields delegated from the variant ref payload (issues **#886**–**#1041**,
issue **#826** — `LexemeForm`, `CitationForm`, owner notes, homograph, publication RC, `ImportResidue`).

#### `project.Variants.ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False)`
**Replaces:** Sync import onto `ILexEntryRef` and the typed owning `ILexEntry` via
`LexEntryOperations.ApplySyncableProperties` for owner keys (**#826**).

#### `project.Variants.CompareTo(item1, item2, ops1=None, ops2=None)`
**Replaces:** Pairwise diff of `GetSyncableProperties` payloads (issue **#251**). **Returns:**
`(is_different: bool, differences_dict)`.

---

## Phase 11: Allomorphs, Media, Persons & Agents

### AllomorphOperations

Methods for managing entry allomorphs:

#### `project.Allomorphs.GetAll(entry_or_hvo)`
**Replaces:** `ILexEntry.AlternateFormsOS` iteration

#### `project.Allomorphs.Create(entry_or_hvo, form, morph_type, wsHandle=None)`
**Replaces:** `IMoStemAllomorphFactory.Create()` or `IMoAffixAllomorphFactory.Create()`, `ILexEntry.AlternateFormsOS.Add()`

#### `project.Allomorphs.Delete(allomorph_or_hvo)`
**Replaces:** `ILexEntry.AlternateFormsOS.Remove()`

#### `project.Allomorphs.GetForm(allomorph_or_hvo, wsHandle=None)`
**Replaces:** `IMoForm.Form.get_String()`, `ITsString.Text`

#### `project.Allomorphs.SetForm(allomorph_or_hvo, form, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `IMoForm.Form.set_String()`

#### `project.Allomorphs.GetMorphType(allomorph_or_hvo)`
**Replaces:** `IMoForm.MorphTypeRA` property access

#### `project.Allomorphs.SetMorphType(allomorph_or_hvo, morph_type)`
**Replaces:** `IMoForm.MorphTypeRA` property assignment

**Inflection classes (issue #830):** `InflectionClassesRC` exists only on **`IMoAffixForm`**
(affix allomorphs and affix process). A stem allomorph (`MoStemAllomorph`) has no such field; set
the class on the sense MSA with `project.MSA.SetInflectionClass(msa, infl_class)` (`InflectionClassRA`,
atomic and per sense). On affix allomorphs, the methods below read/write `InflectionClassesRC`; on
stems `GetInflectionClasses` returns `[]` and `AddInflectionClass` / `RemoveInflectionClass` raise
`FP_ParameterError` (see `MIGRATION_GUIDE.md` #830).

#### `project.Allomorphs.GetInflectionClasses(allomorph_or_hvo)`
**Replaces:** `IMoAffixForm.InflectionClassesRC` iteration  
**Returns:** list of inflection classes from `InflectionClassesRC` on affix forms; `[]` on stem allomorphs (issue **#830**)

#### `project.Allomorphs.AddInflectionClass(allomorph_or_hvo, infl_class_or_hvo)`
**Replaces:** `IMoAffixForm.InflectionClassesRC.Add()`  
**Accepts:** affix allomorph or affix process only; idempotent by HVO (issue **#830**)

#### `project.Allomorphs.RemoveInflectionClass(allomorph_or_hvo, infl_class_or_hvo)`
**Replaces:** `IMoAffixForm.InflectionClassesRC.Remove()`  
**Accepts:** affix allomorph or affix process only; no-op when absent (issue **#830**)
**Stem names (issue #580):** `StemNameRA` exists only on **`IMoStemAllomorph`**. `GetStemName`
returns the `IMoStemName` object (not display text — use `project.POS.GetStemNameText` on that
object). Affix allomorphs always yield `None` from `GetStemName`; `SetStemName` accepts stem
allomorphs only and validates that the stem name belongs to the allomorph's POS or an ancestor
in the POS hierarchy.

#### `project.Allomorphs.GetStemName(allomorph_or_hvo)`
**Replaces:** `IMoStemAllomorph.StemNameRA` property access  
**Returns:** `IMoStemName` on stem allomorphs when set; `None` on affix allomorphs or when unset (issue **#580**)

#### `project.Allomorphs.SetStemName(allomorph_or_hvo, stem_name_or_hvo_or_None)`
**Replaces:** `IMoStemAllomorph.StemNameRA` assignment with POS-ownership validation, or `None` to clear  
**Accepts:** `MoStemAllomorph` only; raises `FP_ParameterError` on affix forms or incompatible POS (issue **#580**)
#### `project.Allomorphs.GetOwningEntry(allomorph_or_hvo)`
**Replaces:** `IMoForm.OwnerOfClass(LexEntryTags.kClassId)` ownership climb  
**Returns:** `ILexEntry` or `None` when no `ILexEntry` ancestor exists (never raises on orphans). Unlike `project.Pronunciations.GetOwningEntry`, which is a single `.Owner` hop, allomorphs may sit under intermediate owners in affix chains, so callers must not copy the pronunciation one-hop idiom here.

**Required features (issue #581):** `MsEnvFeaturesOA` exists only on **`IMoAffixAllomorph`**. Stem allomorphs (`MoStemAllomorph`) have no such field; `GetRequiredFeatures` returns `None` and `SetRequiredFeatures` raises `FP_ParameterError`.

#### `project.Allomorphs.GetRequiredFeatures(allomorph_or_hvo)`
**Replaces:** `IMoAffixAllomorph.MsEnvFeaturesOA` read, converted to the public `MakeFeatStruc` spec shape (same round-trip contract as MSA #544 feature getters)  
**Returns:** `dict | None` — `None` on stem allomorphs or when unset; `{}` when a structure is present but empty (issue **#581**)

#### `project.Allomorphs.SetRequiredFeatures(allomorph_or_hvo, spec, struct_guid=None)`
**Replaces:** `IMoAffixAllomorph.MsEnvFeaturesOA` assignment via `project.InflectionFeatures.MakeFeatStruc(...)`  
**Accepts:** affix allomorph only; `spec` is the dict returned by `GetRequiredFeatures`; optional `struct_guid` preserves the top-level `IFsFeatStruc` identity on sync round-trips (issue **#581**)
#### `project.Allomorphs.GetSyncableProperties(item, include_stored_inactive=False)` / `ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False)` / `CompareTo(item1, item2, ops1=None, ops2=None)`
**Replaces:** Sync-engine integration (issue #251). `GetSyncableProperties` exports `Form` as `{ws_id: text}` dicts, atomic `IsAbstract`, `MorphTypeRA` as a GUID string or `None`, and — **only on `MoAffixAllomorph`** — the `MsEnvFeatures` / `MsEnvFeaturesGuid` key-pair from `MsEnvFeaturesOA` via the shared feature-struc helpers (`MoStemAllomorph` emits neither key). `ApplySyncableProperties` rewires those affix feature-struc keys onto the target allomorph by GUID and delegates `Form` / `IsAbstract` / `MorphTypeRA` to the base loop. `CompareTo` diffs two allomorphs by comparing the two `GetSyncableProperties` snapshots (optional cross-project `ops1` / `ops2`).
#### `project.Allomorphs.Duplicate(item_or_hvo, insert_after=True, deep=False)`
**Replaces:** `IMoStemAllomorphFactory.Create()` or `IMoAffixAllomorphFactory.Create()` (chosen from source `ClassName`), `ILexEntry.AlternateFormsOS` insert/add, copying `Form`, `IsAbstract`, `MorphTypeRA`, and `PhoneEnvRC` from the source allomorph. New GUID is assigned by the factory. When the source is the lexeme form, the duplicate is attached as an alternate. `insert_after=True` uses HVO-aware placement in `AlternateFormsOS` (issue **#646**). `deep` is accepted for API uniformity with other Operations classes but has no effect (allomorphs own no nested objects). Raises `FP_ParameterError` for unrecognized allomorph types or when the source has no owning `ILexEntry`.

#### `project.Allomorphs.RemoveOrphaned(entry=None, progress=None)`
**Replaces:** Manual repair of `ILexEntry.AlternateFormsOS` (issue **#231** slice): removes alternates whose HVO matches `LexemeFormOA` (duplicate lexeme listing) and drops list slots where `IsValidObject` is false (stale handles after partial saves). Pass `entry` to limit the sweep to one entry; optional `progress(current, total)` fires once per entry scanned. Returns `RemoveOrphanedAlternatesResult` (`removed_count`, `kept_count`, `removed`, `by_entry`). Valid alternates that are not referenced in interlinear data are **not** removed here (broader unused-allomorph criteria from issue #231 remain out of scope).
**Form audio:** `GetFormAudio` / `SetFormAudio` read and write the **audio writing-system** column of
`Form` via `project.GetAudioPath` and `project.SetAudioPath`. Requires an audio WS in the project
(for example `en-Zxxx-x-audio`; check with `project.IsAudioWritingSystem`). When `wsHandle` is
omitted, the first audio WS in the project is used.

#### `project.Allomorphs.GetFormAudio(allomorph_or_hvo, wsHandle=None)`
**Replaces:** `project.GetAudioPath(allomorph.Form, wsHandle)` on an audio writing system  
**Returns:** Internal LinkedFiles-relative path string, or empty when unset

#### `project.Allomorphs.SetFormAudio(allomorph_or_hvo, file_path, wsHandle=None)`
**Replaces:** `project.SetAudioPath(allomorph.Form, file_path, wsHandle)` (copies external files into LinkedFiles when needed)  
**Raises:** `FP_ParameterError` when no audio WS exists or `wsHandle` is not an audio WS

**Abstract forms:** `IsAbstract` marks a surface form as abstract (synced by `GetSyncableProperties` / `Duplicate`).

#### `project.Allomorphs.GetIsAbstract(allomorph_or_hvo)`
**Replaces:** `IMoForm.IsAbstract` property access

#### `project.Allomorphs.SetIsAbstract(allomorph_or_hvo, value)`
**Replaces:** `IMoForm.IsAbstract` property assignment

**Phonological environments:** `PhoneEnvRC` holds `IPhEnvironment` objects on **concrete** stem and
affix allomorph types only (`IMoStemAllomorph` / `IMoAffixAllomorph`); bare `IMoForm` interface views
do not expose `PhoneEnvRC`. Add/remove cast to the concrete member before mutating the collection.

#### `project.Allomorphs.GetPhoneEnv(allomorph_or_hvo)`
**Replaces:** `list(allomorph.PhoneEnvRC)` on a concrete allomorph  
**Returns:** List of `IPhEnvironment` objects (may be empty)

#### `project.Allomorphs.AddPhoneEnv(allomorph_or_hvo, env_or_hvo)`
**Replaces:** `allomorph.PhoneEnvRC.Add(env)` after resolving the environment reference

#### `project.Allomorphs.RemovePhoneEnv(allomorph_or_hvo, env_or_hvo)`
**Replaces:** `allomorph.PhoneEnvRC.Remove(env)` (collection membership helper; idempotent when absent)

### MediaOperations

Methods for managing media files:

#### `project.Media.GetAll()`
**Replaces:** `ICmFileRepository` enumeration via `ObjectsIn` (broader than a folder walk)

#### `project.Media.Create(filepath, label=None)`
**Replaces:** `ICmFileFactory.Create()`, `ICmFolder.FilesOC.Add()`, `ICmFile.InternalPath` assignment (optional `Description` when `label=` is passed)

#### `project.Media.Delete(media_or_hvo)`
**Replaces:** `ICmFolder.FilesOC.Remove()`, file cleanup

#### `project.Media.Find(filename)`
**Replaces:** Media repository search by filename

#### `project.Media.GetInternalPath(media_or_hvo)`
**Replaces:** `ICmFile.InternalPath` property access (`_Resolve` accepts `ICmFile` or HVO)

#### `project.Media.GetLabel(media_or_hvo, wsHandle=None)`
**Replaces:** `ICmFile.Description.get_String()`, `ITsString.Text`

#### `project.Media.SetLabel(media_or_hvo, label, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `ICmFile.Description.set_String()`


#### `project.Media.SetCopyright(media_or_hvo, text, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `ICmFile.Copyright.set_String()`

#### `project.Media.SetOriginalPath(media_or_hvo, path)`
**Replaces:** `ICmFile.OriginalPath` assignment (empty string clears it)

### PersonOperations

Methods for managing person records:

#### `project.Person.GetAll()`
**Replaces:** `ICmPersonRepository.AllInstances()` iteration

#### `project.Person.Create(name, wsHandle=None)`
**Replaces:** `ICmPersonFactory.Create()`, `ICmPerson.Name.set_String()`, `ILangProject.PeopleOA.PossibilitiesOS.Add()`

#### `project.Person.Delete(person_or_hvo)`
**Replaces:** `ILangProject.PeopleOA.PossibilitiesOS.Remove()`

#### `project.Person.Find(name, wsHandle=None)`
**Replaces:** Person repository search by name

#### `project.Person.Exists(name, wsHandle=None)`
**Replaces:** Person existence check via search

#### `project.Person.GetName(person_or_hvo, wsHandle=None)`
**Replaces:** `ICmPerson.Name.get_String()`, `ITsString.Text`

#### `project.Person.SetName(person_or_hvo, name, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `ICmPerson.Name.set_String()`


#### `project.Person.GetDateOfDeath(person_or_hvo)` / `SetDateOfDeath(person_or_hvo, date_str)`
**Replaces:** `ICmPerson.DateOfDeath` GenDate access/assignment (empty string clears it)

#### `project.Person.GetIsResearcher(person_or_hvo)` / `SetIsResearcher(person_or_hvo, is_researcher)`
**Replaces:** `ICmPerson.IsResearcher` property access/assignment

#### `project.Person.GetPlaceOfBirth(person_or_hvo)` / `SetPlaceOfBirth(person_or_hvo, location_or_hvo_or_None)`
**Replaces:** `ICmPerson.PlaceOfBirthRA` property access / assignment (`None` clears it; the `ICmLocation` must already exist)

### AgentOperations

Methods for managing analyst agents:

#### `project.Agents.GetAll()`
**Replaces:** `ICmAgentRepository.AllInstances()` iteration

#### `project.Agents.Create(name, wsHandle=None)`
**Replaces:** `ICmAgentFactory.Create()`, `ICmAgent.Name.set_String()`, `ILangProject.AnalyzingAgentsOC.Add()`

#### `project.Agents.Delete(agent_or_hvo)`
**Replaces:** `ILangProject.AnalyzingAgentsOC.Remove()`

#### `project.Agents.Find(name, wsHandle=None)`
**Replaces:** Agent repository search by name

#### `project.Agents.Exists(name, wsHandle=None)`
**Replaces:** Agent existence check via search

#### `project.Agents.GetName(agent_or_hvo, wsHandle=None)`
**Replaces:** `ICmAgent.Name.get_String()`, `ITsString.Text`

#### `project.Agents.SetName(agent_or_hvo, name, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `ICmAgent.Name.set_String()`

#### `project.Agents.GetVersion(agent_or_hvo, wsHandle=None)`
**Replaces:** `ICmAgent.Version.get_String()`, `ITsString.Text`

#### `project.Agents.SetVersion(agent_or_hvo, version, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `ICmAgent.Version.set_String()`

#### `project.Agents.IsHuman(agent_or_hvo)`
**Replaces:** `ICmAgent.Human` property null check

#### `project.Agents.IsParser(agent_or_hvo)`
**Replaces:** `ICmAgent.Human` property null check (inverted logic)

#### `project.Agents.GetHuman(agent_or_hvo)`
**Replaces:** `ICmAgent.Human` property access (returns `ICmPerson`)

#### `project.Agents.SetHuman(agent_or_hvo, person)`
**Replaces:** `ICmAgent.Human` property assignment

#### `project.Agents.GetEvaluations(agent_or_hvo)`
**Replaces:** `ICmAgent.EvaluationsRC` list conversion

### ConfidenceOperations

Methods for managing notebook confidence levels (`ICmPossibility` under
`ILangProject.ConfidenceLevelsOA`). Interlinear wordform glosses do not use this
list; set per-record confidence via `DataNotebook.GetConfidence` /
`DataNotebook.SetConfidence` (`IRnGenericRec.ConfidenceRA`).

#### `project.Confidence.GetAll()`
**Replaces:** `ILangProject.ConfidenceLevelsOA.PossibilitiesOS` iteration

#### `project.Confidence.Create(name, wsHandle=None)`
**Replaces:** `ICmPossibilityFactory.Create()`, `ConfidenceLevelsOA.PossibilitiesOS.Add()`

#### `project.Confidence.Delete(level_or_hvo)` / `Duplicate(level_or_hvo, ...)`
**Replaces:** `PossibilitiesOS.Remove()` / duplicate-and-insert on `ConfidenceLevelsOA`

#### `project.Confidence.Find(name, wsHandle=None)` / `Exists(name)`
**Replaces:** Name scan on confidence levels list

#### `project.Confidence.GetName(level_or_hvo, wsHandle=None)` / `SetName(...)`
**Replaces:** `ICmPossibility.Name.get_String()` / `set_String()`

#### `project.Confidence.GetDescription(level_or_hvo, wsHandle=None)` / `SetDescription(...)`
**Replaces:** `ICmPossibility.Description.get_String()` / `set_String()`

#### `project.Confidence.GetGuid(level_or_hvo)` / `CompareTo(item1, item2)`
**Replaces:** `ICmPossibility.Guid` / name-order comparison

#### `project.Confidence.GetAnalysesWithConfidence(level_or_hvo)`
**Replaces:** Scan `DataNotebook.GetAll()` for `IRnGenericRec.ConfidenceRA` HVO match
(notebook records only; name retained for historical callers)

#### `project.Confidence.GetGlossesWithConfidence(level_or_hvo)`
**Replaces:** N/A -- always raises `FP_ParameterError` because `IWfiGloss` has no
`ConfidenceRA` in LCM

#### `project.Confidence.GetDefault()`
**Replaces:** Convention: first item in `ConfidenceLevelsOA` when configured

#### `project.Confidence.GetSyncableProperties(item_or_hvo, include_stored_inactive=False)`
**Replaces:** Sync export (`Guid`, multilingual `Name` / `Description`) from
`PossibilityItemOperations`
### LocationOperations

Methods for managing geographic locations (`ICmLocation` under
`ILangProject.LocationsOA`). Access via `project.Location` (singular).

#### `project.Location.GetAll(recursive=True)`
**Replaces:** `LocationsOA.PossibilitiesOS` iteration; nested regions use
`UnpackNestedPossibilityList` when `recursive=True`

#### `project.Location.Create(name, wsHandle=None, alias=None, parent=None)`
**Replaces:** `ICmLocationFactory.Create()`, `PossibilitiesOS.Add()` or
`parent.SubPossibilitiesOS.Add()`, `Name` / `Abbreviation` multistrings,
`DateCreated`

#### `project.Location.CreateSublocation(parent_location_or_hvo, name, wsHandle=None, alias=None)`
**Replaces:** `Create(..., parent=parent)` convenience wrapper

#### `project.Location.Delete(location_or_hvo)`
**Replaces:** Remove from `SubPossibilitiesOS` or top-level `PossibilitiesOS`

#### `project.Location.Find(name, wsHandle=None)` / `Exists(name)`
**Replaces:** Name scan over `GetAll()` results

#### `project.Location.GetName(location_or_hvo, wsHandle=None)` / `SetName(...)`
**Replaces:** `ICmLocation.Name.get_String()` / `set_String()`

#### `project.Location.GetAlias(location_or_hvo, wsHandle=None)` / `SetAlias(...)`
**Replaces:** `ICmLocation.Abbreviation.get_String()` / `set_String()`

#### `project.Location.GetDescription(location_or_hvo, wsHandle=None)` / `SetDescription(...)`
**Replaces:** `ICmLocation.Description.get_String()` / `set_String()` when present

#### `project.Location.GetCoordinates(location_or_hvo)` / `SetCoordinates(location_or_hvo, latitude, longitude)`
**Replaces:** Intended lat/long on `ICmLocation`; today `GetCoordinates` returns `None` and
`SetCoordinates` raises because LCM has no coordinate fields (issue **#453**)

#### `project.Location.GetElevation(location_or_hvo)` / `SetElevation(location_or_hvo, elevation)`
**Replaces:** Intended elevation metadata; today read returns `None` and write raises (issue **#453**)

#### `project.Location.GetRegion(location_or_hvo)` / `SetRegion(location_or_hvo, parent_location_or_hvo)`
**Replaces:** Parent climb / `SubPossibilitiesOS` membership for hierarchical regions

#### `project.Location.GetSublocations(location_or_hvo, recursive=True)`
**Replaces:** `ICmLocation.SubPossibilitiesOS` (flat or nested unpack)

#### `project.Location.FindByCoordinates(latitude, longitude, radius_km=10)`
**Replaces:** Scan locations comparing haversine distance to stored coordinates

#### `project.Location.GetNearby(location_or_hvo, radius_km=50)`
**Replaces:** Coordinate search anchored on one location's lat/long

#### `project.Location.Duplicate(location_or_hvo, insert_after=True, deep=True)`
**Replaces:** Clone location (optional deep copy of `SubPossibilitiesOS` tree) with new GUID

#### `project.Location.GetSyncableProperties(item, include_stored_inactive=False)` /
`CompareTo(item1, item2, ops1=None, ops2=None)`
**Replaces:** Sync export/compare for `Name`, `Abbreviation`, `Description`,
coordinates, and elevation (issue **#251**; no `ApplySyncableProperties` on this class)

#### `project.Location.GetGuid(location_or_hvo)` /
`GetDateCreated(location_or_hvo)` / `GetDateModified(location_or_hvo)`
**Replaces:** `ICmLocation.Guid`, `DateCreated`, `DateModified`
### NoteOperations

Methods for notebook and object discussion notes (`ICmBaseAnnotation`).
Access via `project.Notes` (plural).

#### `project.Notes.GetAll(owner_object)`
**Replaces:** Scan `ICmBaseAnnotationRepository` matching `BeginObjectRA` or
`Owner` on the annotatable object (entry, sense, text, paragraph, ...)

#### `project.Notes.Create(owner_object, content, wsHandle=None)`
**Replaces:** `ICmBaseAnnotationFactory.Create()`, add to owner
`AnnotationsOC` when present else `LangProject.AnnotationsOC`, set
`Comment` multistring and `BeginObjectRA`, `DateCreated`

#### `project.Notes.Delete(note)`
**Replaces:** Remove from owning `AnnotationsOC` / `ResponsesOS` (HVO-safe
membership); cascades to threaded replies

#### `project.Notes.Duplicate(note_or_hvo, insert_after=True, deep=True)`
**Replaces:** Clone note (optional deep copy of reply tree) with new GUID;
`insert_after` applies on ordered `ResponsesOS` owners (issue **#834**)

#### `project.Notes.GetContent(note, wsHandle=None)` / `SetContent(note, text, wsHandle=None)`
**Replaces:** `ICmBaseAnnotation.Comment.get_String()` / `set_String()`

#### `project.Notes.GetNoteType(note)` / `SetNoteType(note, note_type)`
**Replaces:** `AnnotationTypeRA` lookup / assignment by name

#### `project.Notes.GetDateCreated(note)` / `GetDateModified(note)`
**Replaces:** `ICmBaseAnnotation.DateCreated` / `DateModified`

#### `project.Notes.GetAuthor(note)` / `SetAuthor(note, author)`
**Replaces:** `SourceRA` → `ICmAgent` resolution and assignment

#### `project.Notes.GetReplies(note)`
**Replaces:** Direct replies via `BeginObjectRA` threading or
`IScrScriptureNote.ResponsesOS` for Scripture notes

#### `project.Notes.AddReply(parent_note, content, wsHandle=None)`
**Replaces:** Factory create + attach under parent (`ResponsesOS` for
`IScrScriptureNote`, else `LangProject.AnnotationsOC` with
`BeginObjectRA` on parent)

#### `project.Notes.GetOwner(note)`
**Replaces:** Resolve annotated object from `BeginObjectRA` / owner link

#### `project.Notes.GetGuid(note_or_hvo)`
**Replaces:** `ICmBaseAnnotation.Guid`

#### `project.Notes.GetSyncableProperties(item, include_stored_inactive=False)` /
`project.Notes.CompareTo(item1, item2, ops1=None, ops2=None)`
**Replaces:** Sync export/compare for `Comment`, `SourceRA` (agent GUID),
`AnnotationTypeRA`, `BeginObjectRA` (issue **#251**; no
`ApplySyncableProperties` on this class)

---

## Phase 12: Translation Types, Semantic Domains & Possibility Lists

### PublicationOperations

Methods for dictionary and text publishing layouts (`ICmPossibility` on
`ILexDb.PublicationTypesOA`). Inherits possibility-item CRUD, name/description accessors,
``GetSyncableProperties`` (``Name`` / ``Description`` / ``Guid``), and ``CompareTo`` from
``PossibilityItemOperations``.

#### `project.Publications.GetAll(recursive=True)`
**Replaces:** ``PublicationTypesOA.PossibilitiesOS`` iteration; when ``recursive`` is True,
depth-first walk via ``SubPossibilitiesOS``

#### `project.Publications.Create(name, wsHandle=None)`
**Replaces:** ``ICmPossibilityFactory.Create()``, ``Name.set_String()``, ``PublicationTypesOA.PossibilitiesOS.Add()``

#### `project.Publications.Delete(publication_or_hvo)`
**Replaces:** ``PublicationTypesOA.PossibilitiesOS.Remove()`` (HVO-safe membership)

#### `project.Publications.Duplicate(item_or_hvo, insert_after=True, deep=False)`
**Replaces:** ``ICmPossibilityFactory.Create()`` plus field copy; optional deep clone of sub-publications

#### `project.Publications.Find(name, wsHandle=None)` / `project.Publications.Exists(name, wsHandle=None)`
**Replaces:** Publication search by best-analysis name (optional single-WS restriction)

#### `project.Publications.GetName(publication_or_hvo, wsHandle=None)` / `SetName(publication_or_hvo, name, wsHandle=None)`
**Replaces:** ``ICmPossibility.Name.get_String()`` / ``set_String()``

#### `project.Publications.GetDescription(publication_or_hvo, wsHandle=None)` / `SetDescription(publication_or_hvo, description, wsHandle=None)`
**Replaces:** ``ICmPossibility.Description.get_String()`` / ``set_String()``

#### `project.Publications.GetGuid(publication_or_hvo)`
**Replaces:** ``ICmPossibility.Guid``

#### `project.Publications.GetPageLayout(publication_or_hvo, wsHandle=None)` / `SetPageLayout(publication_or_hvo, layout, wsHandle=None)`
**Replaces:** ``ICmPossibility.Abbreviation.get_String()`` / ``set_String()`` (layout description stored in Abbreviation)

#### `project.Publications.GetIsDefault(publication_or_hvo)` / `SetIsDefault(publication_or_hvo, is_default)`
**Replaces:** Default = first item in ``PublicationTypesOA.PossibilitiesOS``; ``SetIsDefault`` reorders via list ``MoveTo``

#### `project.Publications.GetPageHeight(publication_or_hvo)` / `SetPageHeight(publication_or_hvo, height)`
**Replaces:** ``ICmPossibility.SortKey2`` encoded as inches × 1000

#### `project.Publications.GetPageWidth(publication_or_hvo)` / `SetPageWidth(publication_or_hvo, width)`
**Replaces:** ``ICmPossibility.SortKey`` encoded as inches × 1000

#### `project.Publications.GetDivisions(publication_or_hvo)`
**Replaces:** ``SubPossibilitiesOS`` on the publication (division sub-possibilities)

#### `project.Publications.AddDivision(publication_or_hvo, division_name, wsHandle=None)`
**Replaces:** ``ICmPossibilityFactory.Create()``, ``SubPossibilitiesOS.Add()``

#### `project.Publications.GetHeaderFooter(publication_or_hvo, wsHandle=None)` / `SetHeaderFooter(publication_or_hvo, header_footer, wsHandle=None)`
**Replaces:** ``ICmPossibility.Comment.get_String()`` / ``TsStringUtils.MakeString()`` + ``Comment.set_String()`` (header/footer configuration text; empty string clears it)

#### `project.Publications.GetIsLandscape(publication_or_hvo)`
**Replaces:** ``ICmPossibility.IsLandscape`` when present (read-only)

#### `project.Publications.GetSubPublications(publication_or_hvo, recursive=True)` / `GetParent(publication_or_hvo)`
**Replaces:** ``SubPossibilitiesOS`` walk or parent link via ``Owner``

#### `project.Publications.GetDateCreated(publication_or_hvo)` / `GetDateModified(publication_or_hvo)`
**Replaces:** ``ICmPossibility.DateCreated`` / ``DateModified``

#### `project.Publications.GetSyncableProperties(item_or_hvo, include_stored_inactive=False)` / `CompareTo(item1_or_hvo, item2_or_hvo)`
**Replaces:** Possibility-item sync export (``Name`` / ``Description`` multistrings + ``Guid``) and name-order compare

### TranslationTypeOperations

Methods for managing translation type classifications:

#### `project.TranslationTypes.GetAll()`
**Replaces:** `ILangProject.TranslationTagsOA.PossibilitiesOS` iteration

#### `project.TranslationTypes.Create(name, abbreviation=None)`
**Replaces:** `ICmPossibilityFactory.Create()`, `ILangProject.TranslationTagsOA.PossibilitiesOS.Add()`

#### `project.TranslationTypes.Delete(type_or_hvo)`
**Replaces:** `ILangProject.TranslationTagsOA.PossibilitiesOS.Remove()`

#### `project.TranslationTypes.Find(name, wsHandle=None)`
**Replaces:** Translation type search by name

#### `project.TranslationTypes.GetName(type_or_hvo, wsHandle=None)`
**Replaces:** `ICmPossibility.Name.get_String()`, `ITsString.Text`

#### `project.TranslationTypes.SetName(type_or_hvo, name, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `ICmPossibility.Name.set_String()`

### SemanticDomainOperations

Methods for managing semantic domain hierarchies:

#### `project.SemanticDomains.GetAll()`
**Replaces:** `ILangProject.SemanticDomainListOA.PossibilitiesOS` recursive iteration

#### `project.SemanticDomains.Create(name, parent=None)`
**Replaces:** `ICmSemanticDomainFactory.Create()`, `ICmSemanticDomain.Name.set_String()`, parent/list `PossibilitiesOS.Add()`

#### `project.SemanticDomains.Delete(domain_or_hvo)`
**Replaces:** `PossibilitiesOS.Remove()` from parent or list

#### `project.SemanticDomains.Find(name_or_abbr, wsHandle=None)`
**Replaces:** Recursive semantic domain search by name or abbreviation

#### `project.SemanticDomains.GetName(domain_or_hvo, wsHandle=None)`
**Replaces:** `ICmSemanticDomain.Name.get_String()`, `ITsString.Text`

#### `project.SemanticDomains.SetName(domain_or_hvo, name, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `ICmSemanticDomain.Name.set_String()`

#### `project.SemanticDomains.GetAbbreviation(domain_or_hvo, wsHandle=None)`
**Replaces:** `ICmSemanticDomain.Abbreviation.get_String()`, `ITsString.Text`

#### `project.SemanticDomains.GetOcmCodes(domain_or_hvo)`
**Replaces:** `ICmSemanticDomain.OcmCodes` (scalar `String`)

#### `project.SemanticDomains.SetOcmCodes(domain_or_hvo, codes)`
**Replaces:** direct assignment to `ICmSemanticDomain.OcmCodes`

#### `project.SemanticDomains.GetLouwNidaCodes(domain_or_hvo)`
**Replaces:** `ICmSemanticDomain.LouwNidaCodes` (scalar `String`)

#### `project.SemanticDomains.SetLouwNidaCodes(domain_or_hvo, codes)`
**Replaces:** direct assignment to `ICmSemanticDomain.LouwNidaCodes`
#### `project.SemanticDomains.SetAbbreviation(domain_or_hvo, abbreviation, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()` + `ICmSemanticDomain.Abbreviation.set_String()`
#### `project.SemanticDomains.GetQuestions(domain_or_hvo, wsHandle=None)` / `SetQuestions(domain_or_hvo, questions, wsHandle=None)`
**Replaces:** `ICmSemanticDomain.QuestionsOS` / `ICmDomainQFactory` (#1640). Clearing trailing slots uses `TsStringUtils.MakeString()` before `set_String` (#1652).
#### `project.SemanticDomains.GetNumber(domain_or_hvo, wsHandle=None)` / `SetNumber(domain_or_hvo, number, wsHandle=None)`
**Replaces:** Domain number read/write on `ICmSemanticDomain.Abbreviation` (`get_String` / `TsStringUtils.MakeString()` + `set_String()`). Rejects assigning a number already held by another domain.

#### `project.SemanticDomains.GetSubdomains(domain_or_hvo)`
**Replaces:** `ICmSemanticDomain.SubPossibilitiesOS` list conversion

#### `project.SemanticDomains.ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False)`
**Replaces:** Sync-engine import of a `GetSyncableProperties` dict (#1638). Rebuilds `QuestionsOS` from the aggregated `Questions` key; other fields use `BaseOperations.ApplySyncableProperties`.

### PossibilityListOperations

Generic possibility lists (`ICmPossibilityList`) and their items, across every list in the project. Access via `project.PossibilityLists`.

#### `project.PossibilityLists.GetAllLists()`
Get all possibility lists in the project.

#### `project.PossibilityLists.CreateList(name, wsHandle=None)`
Create a new possibility list.

#### `project.PossibilityLists.DeleteList(list_or_hvo)`
Delete a possibility list.

#### `project.PossibilityLists.FindList(name, wsHandle=None)`
Find a possibility list by its name.

#### `project.PossibilityLists.CreateItemInListByName(list_name, item_name, wsHandle=None, parent=None)`
Create a new item in a possibility list identified by list name.

#### `project.PossibilityLists.GetListName(list_or_hvo, wsHandle=None)`
Get the name of a possibility list.

#### `project.PossibilityLists.SetListName(list_or_hvo, name, wsHandle=None)`
Set the name of a possibility list.

#### `project.PossibilityLists.GetItems(list_or_hvo, recursive=True)`
Get items from a possibility list.

#### `project.PossibilityLists.CreateItem(list_or_hvo, name, wsHandle=None, parent=None)`
Create a new item in a possibility list.

#### `project.PossibilityLists.DeleteItem(item_or_hvo)`
Delete an item from a possibility list.

#### `project.PossibilityLists.Duplicate(item_or_hvo, insert_after=True, deep=True)`
Duplicate a possibility item, creating a new copy with a new GUID.

#### `project.PossibilityLists.GetSyncableProperties(item, include_stored_inactive=False)`
Get syncable properties for cross-project synchronization.

#### `project.PossibilityLists.CompareTo(item1, item2, ops1=None, ops2=None)`
Compare two possibility items and return detailed differences.

#### `project.PossibilityLists.FindItem(list_or_hvo, name, wsHandle=None)`
Find an item in a possibility list by name.

#### `project.PossibilityLists.GetItemName(item_or_hvo, wsHandle=None)`
Get the name of a possibility item.

#### `project.PossibilityLists.SetItemName(item_or_hvo, name, wsHandle=None)`
Set the name of a possibility item.

#### `project.PossibilityLists.GetItemAbbreviation(item_or_hvo, wsHandle=None)`
Get the abbreviation of a possibility item.

#### `project.PossibilityLists.SetItemAbbreviation(item_or_hvo, abbr, wsHandle=None)`
Set the abbreviation of a possibility item.

#### `project.PossibilityLists.GetItemDescription(item_or_hvo, wsHandle=None)`
Get the description of a possibility item.

#### `project.PossibilityLists.SetItemDescription(item_or_hvo, description, wsHandle=None)`
Set the description of a possibility item. Persists via ``TsStringUtils.MakeString`` before ``set_String`` (#1648).

#### `project.PossibilityLists.GetSubitems(item_or_hvo, recursive=True, **kwargs)`
Get the subitems of a possibility item.

#### `project.PossibilityLists.GetParentItem(item_or_hvo)`
Get the parent item of a possibility item.

#### `project.PossibilityLists.MoveItem(item_or_hvo, new_parent_or_hvo=None)`
Move an item to a different parent or to top level.

#### `project.PossibilityLists.GetDepth(item_or_hvo)`
Get the depth of an item in the hierarchy.

#### `project.PossibilityLists.GetListGuid(list_or_hvo)`
Get the GUID of a possibility list.

#### `project.PossibilityLists.GetItemGuid(item_or_hvo)`
Get the GUID of a possibility item.

#### `project.PossibilityLists.GetItemHvo(item)`
Get the HVO (handle value) of a possibility item.

#### `project.PossibilityLists.GetListHvo(poss_list)`
Get the HVO (handle value) of a possibility list.

---

## Phase 13: Checks, Overlays, Settings & Phonological Rules

### CheckOperations

Methods for data consistency checks:

#### `project.Checks.GetAllCheckTypes()`
**Replaces:** `ILangProject.ChecksOA.PossibilitiesOS` iteration

#### `project.Checks.CreateCheckType(name, description=None)`
**Replaces:** `ICmPossibilityFactory.Create()`, `ILangProject.ChecksOA.PossibilitiesOS.Add()`

#### `project.Checks.DeleteCheckType(check_type_or_hvo)`
**Replaces:** `ILangProject.ChecksOA.PossibilitiesOS.Remove()`

#### `project.Checks.FindCheckType(name, wsHandle=None)`
**Replaces:** Check type search by name

#### `project.Checks.GetName(check_type_or_hvo, wsHandle=None)`
**Replaces:** `ICmPossibility.Name.get_String()`, `ITsString.Text`

#### `project.Checks.SetName(check_type_or_hvo, name, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `ICmPossibility.Name.set_String()`

#### `project.Checks.GetDescription(check_type_or_hvo, wsHandle=None)`
**Replaces:** `ICmPossibility.Description.get_String()`, `ITsString.Text`

#### `project.Checks.SetDescription(check_type_or_hvo, description, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `ICmPossibility.Description.set_String()`


#### `project.Checks.GetAbbreviation(check_or_hvo, wsHandle=None)`
**Replaces:** `ICmPossibility.Abbreviation.get_String()`, `ITsString.Text`

#### `project.Checks.SetAbbreviation(check_or_hvo, abbreviation, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `ICmPossibility.Abbreviation.set_String()`

#### `project.Checks.RunCheck(check_type, scope=None)`
**Replaces:** Custom validation logic with LibLCM object iteration

#### `project.Checks.GetCheckResults(check_type)`
**Replaces:** Check result collection access

### OverlayOperations

Methods for discourse chart overlay management:

#### `project.Overlays.GetAll(chart_or_hvo)`
**Replaces:** `IConstChart.TemplateRA.ColumnsPossibilitiesOC` iteration

#### `project.Overlays.Create(chart_or_hvo, name, wsHandle=None)`
**Replaces:** `ICmPossibilityFactory.Create()`, `ICmPossibility.Name.set_String()`, `ColumnsPossibilitiesOC.Add()`

#### `project.Overlays.Delete(overlay_or_hvo)`
**Replaces:** `IConstChart.TemplateRA.ColumnsPossibilitiesOC.Remove()`

#### `project.Overlays.Find(chart_or_hvo, name, wsHandle=None)`
**Replaces:** Overlay search by name in chart template

#### `project.Overlays.GetName(overlay_or_hvo, wsHandle=None)`
**Replaces:** `ICmPossibility.Name.get_String()`, `ITsString.Text`

#### `project.Overlays.SetName(overlay_or_hvo, name, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `ICmPossibility.Name.set_String()`

#### `project.Overlays.IsVisible(overlay_or_hvo)`
**Replaces:** `ICmPossibility.Hidden` property access (inverted logic)

#### `project.Overlays.SetVisible(overlay_or_hvo, visible)`
**Replaces:** `ICmPossibility.Hidden` property assignment (inverted)

#### `project.Overlays.GetDisplayOrder(overlay_or_hvo)`
**Replaces:** `ICmPossibility.SortSpec` or collection position access

#### `project.Overlays.SetDisplayOrder(overlay_or_hvo, order)`
**Replaces:** `ICmPossibility.SortSpec` assignment or collection reordering

#### `project.Overlays.GetElements(overlay_or_hvo)`
**Replaces:** Overlay cell/marker collection iteration

#### `project.Overlays.AddElement(overlay_or_hvo, element)`
**Replaces:** Chart cell or marker collection `Add()`

#### `project.Overlays.RemoveElement(overlay_or_hvo, element)`
**Replaces:** Chart cell or marker collection `Remove()`

#### `project.Overlays.GetChart(overlay_or_hvo)`
**Replaces:** Navigate ownership chain via `Owner` property to `IConstChart`

#### `project.Overlays.GetVisibleOverlays(chart_or_hvo)`
**Replaces:** Filtered iteration of overlays by `Hidden` property

### ProjectSettingsOperations

Methods for project configuration and settings:

#### `project.ProjectSettings.GetProjectName()`
**Replaces:** `ILangProject.Name` property access via `ITsString.Text`

#### `project.ProjectSettings.SetProjectName(name)`
**Replaces:** `TsStringUtils.MakeString()`, `ILangProject.Name` property assignment

#### `project.ProjectSettings.GetDescription(wsHandle=None)`
**Replaces:** `ILangProject.Description.get_String()`, `ITsString.Text`

#### `project.ProjectSettings.SetDescription(description, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `ILangProject.Description.set_String()`

#### `project.ProjectSettings.GetVernacularWSs()`
**Replaces:** `ILangProject.CurVernWss.split()` (space-separated list)

#### `project.ProjectSettings.GetAnalysisWSs()`
**Replaces:** `ILangProject.CurAnalysisWss.split()` (space-separated list)

#### `project.ProjectSettings.SetDefaultVernacular(ws_handle_or_tag)`
**Replaces:** `ILangProject.DefaultVernacularWritingSystem` property assignment

#### `project.ProjectSettings.SetDefaultAnalysis(ws_handle_or_tag)`
**Replaces:** `ILangProject.DefaultAnalysisWritingSystem` property assignment

#### `project.ProjectSettings.GetInterfaceLanguage()`
**Replaces:** `ILangProject.UserWs` property access

#### `project.ProjectSettings.SetInterfaceLanguage(ws_handle_or_tag)`
**Replaces:** `ILangProject.UserWs` property assignment

#### `project.ProjectSettings.GetDefaultFont(ws_handle_or_tag)`
**Replaces:** `IWritingSystemDefinition.DefaultFontName` property access

#### `project.ProjectSettings.SetDefaultFont(ws_handle_or_tag, font_name)`
**Replaces:** `IWritingSystemDefinition.DefaultFontName` property assignment

#### `project.ProjectSettings.GetDefaultFontSize(ws_handle_or_tag)`
**Replaces:** `IWritingSystemDefinition.DefaultFontSize` property access (float)

#### `project.ProjectSettings.SetDefaultFontSize(ws_handle_or_tag, size)`
**Replaces:** `IWritingSystemDefinition.DefaultFontSize` property assignment (float)

#### `project.ProjectSettings.GetLinkedFilesRootDir()`
**Replaces:** `ILangProject.LinkedFilesRootDir` property access

#### `project.ProjectSettings.SetLinkedFilesRootDir(path)`
**Replaces:** `ILangProject.LinkedFilesRootDir` property assignment

#### `project.ProjectSettings.GetExtLinkRootDir()`
**Replaces:** `ILangProject.ExtLinkRootDir` property access

#### `project.ProjectSettings.GetDateCreated()`
**Replaces:** `ILangProject.DateCreated` property access

#### `project.ProjectSettings.GetDateModified()`
**Replaces:** `ILangProject.DateModified` property access

### PhonologicalRuleOperations

Methods for phonological rule management:

#### `project.PhonRules.GetAll()`
**Replaces:** `ILangProject.PhonologicalDataOA.PhonRulesOS` iteration

#### `project.PhonRules.Create(name, description=None, wsHandle=None)`
**Replaces:** `IPhPhonRuleFactory.Create()`, `IPhPhonRule.Name.set_String()`, `PhonRulesOS.Add()`

#### `project.PhonRules.Delete(rule_or_hvo)`
**Replaces:** `ILangProject.PhonologicalDataOA.PhonRulesOS.Remove()`

#### `project.PhonRules.Find(name, wsHandle=None)`
**Replaces:** Phonological rule search by name

#### `project.PhonRules.Exists(name, wsHandle=None)`
**Replaces:** Rule existence check via search

#### `project.PhonRules.GetName(rule_or_hvo, wsHandle=None)`
**Replaces:** `IPhPhonRule.Name.get_String()`, `ITsString.Text`

#### `project.PhonRules.SetName(rule_or_hvo, name, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `IPhPhonRule.Name.set_String()`

#### `project.PhonRules.GetDescription(rule_or_hvo, wsHandle=None)`
**Replaces:** `IPhPhonRule.Description.get_String()`, `ITsString.Text`

#### `project.PhonRules.SetDescription(rule_or_hvo, description, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `IPhPhonRule.Description.set_String()`

#### `project.PhonRules.GetStratum(rule_or_hvo)`
**Replaces:** `IPhPhonRule.StratumRA` property access (returns `IMoStratum`)

#### `project.PhonRules.SetStratum(rule_or_hvo, stratum)`
**Replaces:** `IPhPhonRule.StratumRA` property assignment

#### `project.PhonRules.GetDirection(rule_or_hvo)`
**Replaces:** `IPhPhonRule.Direction` property access (0=left-to-right, 1=right-to-left, 2=simultaneous)

#### `project.PhonRules.SetDirection(rule_or_hvo, direction)`
**Replaces:** `IPhPhonRule.Direction` property assignment

#### `project.PhonRules.SetLeftContext(rule_or_hvo, context)`
**Replaces:** `IPhPhonRule.StrucDescOS[0].LeftContextOA` assignment

#### `project.PhonRules.SetRightContext(rule_or_hvo, context)`
**Replaces:** `IPhPhonRule.StrucDescOS[0].RightContextOA` assignment


#### `project.PhonRules.GetStrucChange(rule_or_hvo, wsHandle=None)` / `SetStrucChange(rule_or_hvo, text, wsHandle=None)`
**Replaces:** `IPhMetathesisRule.StrucChange` ITsString access / `TsStringUtils.MakeString()` assignment (metathesis rules only)

---

## Phase 14: Data Notebook Operations

### DataNotebookOperations

Methods for research notebook record management:

Notebook record **media** (`GetMediaFiles`, `AddMediaFile`, `RemoveMediaFile`) uses
**`ICmMedia`** on `MediaFilesOS`, not bare `ICmFile` catalog entries (issue **#828**,
4.13.1). Each `ICmMedia` references the LinkedFiles file through `MediaFileRA`.
`project.Media` still manages **`ICmFile`** objects in the catalog.

#### `project.DataNotebook.GetAll()`
**Replaces:** `IRnResearchNbkRepository.AllInstances()` iteration (top-level records only)

#### `project.DataNotebook.Create(title, content=None, wsHandle=None)`
**Replaces:** `IRnGenericRecFactory.Create()`, `IRnGenericRec.Title.set_String()`, `IRnGenericRec.Text.set_String()`, `IRnResearchNbkRepository.RecordsOC.Add()`

#### `project.DataNotebook.Delete(record_or_hvo)`
**Replaces:** `IRnResearchNbkRepository.RecordsOC.Remove()` or `SubRecordsOS.Remove()`

#### `project.DataNotebook.Find(title, wsHandle=None)`
**Replaces:** Notebook record search by title

#### `project.DataNotebook.Exists(title, wsHandle=None)`
**Replaces:** Record existence check via search

#### `project.DataNotebook.GetTitle(record_or_hvo, wsHandle=None)`
**Replaces:** `IRnGenericRec.Title.get_String()`, `ITsString.Text` (bare ITsString:
honors ``wsHandle`` against the stored run WS, #1681)

#### `project.DataNotebook.SetTitle(record_or_hvo, title, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `IRnGenericRec.Title.set_String()`

#### `project.DataNotebook.GetContent(record_or_hvo, wsHandle=None)`
**Replaces:** `IRnGenericRec.Text.get_String()`, `ITsString.Text`  
**Note (#1685):** Honors explicit `wsHandle` against each paragraph run's tagged WS (bare `ITsString` `Contents`); mismatched WS returns `""`.

#### `project.DataNotebook.SetContent(record_or_hvo, content, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `IRnGenericRec.Text.set_String()`

#### `project.DataNotebook.GetRecordType(record_or_hvo)`
**Replaces:** `IRnGenericRec.Type` property access (returns `ICmPossibility`)

#### `project.DataNotebook.SetRecordType(record_or_hvo, record_type)`
**Replaces:** `IRnGenericRec.Type` property assignment

#### `project.DataNotebook.GetAllRecordTypes()`
**Replaces:** `ILangProject.RecTypesOA.PossibilitiesOS` list conversion

#### `project.DataNotebook.FindRecordTypeByName(type_name, wsHandle=None)`
**Replaces:** Record type search by name in types list

#### `project.DataNotebook.GetDateCreated(record_or_hvo)`
**Replaces:** `IRnGenericRec.DateCreated` property access

#### `project.DataNotebook.GetDateModified(record_or_hvo)`
**Replaces:** `IRnGenericRec.DateModified` property access

#### `project.DataNotebook.GetDateOfEvent(record_or_hvo)`
**Replaces:** `IRnGenericRec.DateOfEvent` property access

#### `project.DataNotebook.SetDateOfEvent(record_or_hvo, date)`
**Replaces:** `IRnGenericRec.DateOfEvent` property assignment (accepts `DateTime` or string)

#### `project.DataNotebook.GetSubRecords(record_or_hvo)`
**Replaces:** `IRnGenericRec.SubRecordsOS` list conversion

#### `project.DataNotebook.CreateSubRecord(parent_record_or_hvo, title, content=None, wsHandle=None)`
**Replaces:** `IRnGenericRecFactory.Create()`, `IRnGenericRec.SubRecordsOS.Add()`

#### `project.DataNotebook.GetParentRecord(record_or_hvo)`
**Replaces:** `IRnGenericRec.Owner` property access with `IRnGenericRec` type check

#### `project.DataNotebook.GetResearchers(record_or_hvo)`
**Replaces:** `IRnGenericRec.Researchers` list conversion (returns `ICmPerson` objects)

#### `project.DataNotebook.AddResearcher(record_or_hvo, person)`
**Replaces:** `IRnGenericRec.Researchers.Add()`

#### `project.DataNotebook.RemoveResearcher(record_or_hvo, person)`
**Replaces:** `IRnGenericRec.Researchers.Remove()`

#### `project.DataNotebook.GetParticipants(record_or_hvo)`
**Replaces:** `IRnGenericRec.Participants` list conversion (returns `ICmPerson` objects)

#### `project.DataNotebook.AddParticipant(record_or_hvo, person)`
**Replaces:** `IRnGenericRec.Participants.Add()`

#### `project.DataNotebook.RemoveParticipant(record_or_hvo, person)`
**Replaces:** `IRnGenericRec.Participants.Remove()`

#### `project.DataNotebook.GetTexts(record_or_hvo)`
**Replaces:** `IRnGenericRec.TextsRC` list conversion (returns `IText` objects)

#### `project.DataNotebook.LinkToText(record_or_hvo, text)`
**Replaces:** `IRnGenericRec.TextsRC.Add()`

#### `project.DataNotebook.UnlinkFromText(record_or_hvo, text)`
**Replaces:** `IRnGenericRec.TextsRC.Remove()`

#### `project.DataNotebook.GetMediaFiles(record_or_hvo)`
**Replaces:** `IRnGenericRec.MediaFilesOS` list conversion  
**Returns:** list of **`ICmMedia`** (empty when none; issue **#828**)

#### `project.DataNotebook.AddMediaFile(record_or_hvo, media_file)`
**Replaces:** `IRnGenericRec.MediaFilesOS.Add()`  
**Accepts:** **`ICmMedia`** or LinkedFiles **`ICmFile`** from `project.Media` (issue **#828**)

#### `project.DataNotebook.RemoveMediaFile(record_or_hvo, media_file)`
**Replaces:** `IRnGenericRec.MediaFilesOS.Remove()`  
**Accepts:** **`ICmMedia`**, its HVO, or a matching catalog **`ICmFile`** (issues **#828**, **#682**)

#### `project.DataNotebook.GetStatus(record_or_hvo)`
**Replaces:** `IRnGenericRec.Status` property access (returns `ICmPossibility`)

#### `project.DataNotebook.SetStatus(record_or_hvo, status)`
**Replaces:** `IRnGenericRec.Status` property assignment (accepts `ICmPossibility` or status name string)

#### `project.DataNotebook.GetAllStatuses()`
**Replaces:** `ILangProject.StatusOA.PossibilitiesOS` list conversion

#### `project.DataNotebook.FindStatusByName(status_name, wsHandle=None)`
**Replaces:** Status search by name in status list

#### `project.DataNotebook.FindByDate(start_date=None, end_date=None)`
**Replaces:** Filtered iteration of records by `DateOfEvent` range

#### `project.DataNotebook.FindByResearcher(person)`
**Replaces:** Filtered iteration of records by `Researchers` collection membership

#### `project.DataNotebook.FindByType(record_type)`
**Replaces:** Filtered iteration of records by `Type` property matching

#### `project.DataNotebook.GetGuid(record_or_hvo)`
**Replaces:** `IRnGenericRec.Guid` property access

#### `project.DataNotebook.GetConfidence(record_or_hvo)`
**Replaces:** `IRnGenericRec.Confidence` property access (returns `ICmPossibility`)

#### `project.DataNotebook.SetConfidence(record_or_hvo, confidence)`
**Replaces:** `IRnGenericRec.Confidence` property assignment

---

## Recent Additions (Post-v2.0)

> Public-method surface added after the v2.0.0 baseline (the 14 phases above). Grouped by Operations class rather than phase number, because the post-v2.0 work cuts across multiple phase boundaries: Phase 5 (a–e) expanded the morphology / phonology surface, Phase 6 (a–d) added catalog importers in four different domains, and assorted Q-series follow-ups added FLExProject-level helpers and the MSA wrapper. Each entry documents the LCM call(s) it wraps; methods marked **(supersedes Phase 13)** were stubs in Phase 13 that are now backed by real implementations.

### Operations classes cataloged class-wide (Recent Additions)

The sections from `ScrBookOperations` through `MergeOperations` below complete
the catalog: every `*Operations` class in the package now has a section in
this document (`BaseOperations`, the abstract parent, is the sole exception —
its reordering helpers `Sort` / `MoveUp` / `MoveDown` / `MoveToIndex` /
`MoveBefore` / `MoveAfter` / `Swap` are inherited by the concrete classes).
`tests/test_ratchet_function_reference_parity.py` fences this per class, so a
new Operations class without a catalog section fails CI in the PR that adds
it instead of becoming a follow-up documentation slice. Rows list each
class's own public methods; inherited `BaseOperations` helpers are not
repeated per section.

### ScrBookOperations

Methods for Scripture books (`IScrBook` on
`IScrScripture.ScriptureBooksOS`, reached via `LangProject.TranslatedScriptureOA`).
Access via `project.ScrBooks` (plural). Book display names live on `IScrBook.Name`,
not a `Title` property (issue **#352**).

#### `project.ScrBooks.GetAll()`
**Replaces:** Iterate `TranslatedScriptureOA.ScriptureBooksOS`

#### `project.ScrBooks.Create(canonical_num, title=None)`
**Replaces:** `IScrBookFactory.Create(ScriptureBooksOS, canonical_num)`, optional `Name.set_String()` on the default vernacular WS; rejects duplicate canonical numbers

#### `project.ScrBooks.Delete(book_or_hvo)`
**Replaces:** `IScrBook.Delete()` after HVO/`ScrBook` resolution (cascades owned sections)

#### `project.ScrBooks.Find(canonical_num)`
**Replaces:** Linear scan of `ScriptureBooksOS` by `CanonicalNum`

#### `project.ScrBooks.FindByName(name)`
**Replaces:** Case-insensitive `Name.get_String(vernacular WS)` match over `ScriptureBooksOS`

#### `project.ScrBooks.GetCanonicalNum(book_or_hvo)`
**Replaces:** `IScrBook.CanonicalNum`

#### `project.ScrBooks.GetTitle(book_or_hvo, wsHandle=None)`
**Replaces:** `IScrBook.Name.get_String()` (writing system defaults to project vernacular)

#### `project.ScrBooks.SetTitle(book_or_hvo, title, wsHandle=None)`
**Replaces:** `IScrBook.Name.set_String()` with `TsStringUtils.MakeString` (writing system defaults to project vernacular)

#### `project.ScrBooks.GetSections(book_or_hvo)`
**Replaces:** Materialize `IScrBook.SectionsOS` (section CRUD via `project.ScrSections`)

### ScrDraftOperations

Methods for archived Scripture drafts/versions (`IScrDraft` on
`IScrScripture.ArchivedDraftsOC`). Access via `project.ScrDrafts` (plural).
Draft descriptions are a scalar `String`, not a multistring (issue **#352**).
`ScrDraftType` has only `SavedVersion` and `ImportedVersion`; legacy
`consultant_check` / `back_translation` labels create a saved version with a
`DeprecationWarning`.

#### `project.ScrDrafts.GetAll()`
**Replaces:** Iterate `TranslatedScriptureOA.ArchivedDraftsOC`

#### `project.ScrDrafts.Create(description, type='saved_version')`
**Replaces:** `IScrDraftFactory.Create(description, ScrDraftType)` (falling back to `Create(description)` + `Type` assignment), with `ArchivedDraftsOC.Add` when the factory did not parent the draft; assigns scalar `Description`; maps `saved_version` / `imported_version` to `ScrDraftType`

#### `project.ScrDrafts.Delete(draft_or_hvo)`
**Replaces:** `IScrDraft.Delete()` after HVO/`ScrDraft` resolution (cascades owned books)

#### `project.ScrDrafts.Find(description)`
**Replaces:** Case-insensitive substring scan of `ArchivedDraftsOC` by scalar `Description`

#### `project.ScrDrafts.GetDescription(draft_or_hvo)`
**Replaces:** `IScrDraft.Description` get (plain `str`, no writing system)

#### `project.ScrDrafts.SetDescription(draft_or_hvo, text)`
**Replaces:** `IScrDraft.Description` set (plain `str`, no writing system)

#### `project.ScrDrafts.GetBooks(draft_or_hvo)`
**Replaces:** Materialize `IScrDraft.BooksOS` (book title accessors via `project.ScrBooks`)

### ScrSectionOperations

Scripture sections (`IScrSection`) within a book: heading plus content paragraphs. Access via `project.ScrSections`.

#### `project.ScrSections.Create(book_or_hvo, heading='', content='')`
Create a new Scripture section with heading and/or content.

#### `project.ScrSections.Delete(section_or_hvo)`
Delete a Scripture section from the FLEx project.

#### `project.ScrSections.Find(book_or_hvo, index)`
Find a Scripture section by index within a book.

#### `project.ScrSections.GetAll(book_or_hvo)`
Get all Scripture sections in a book.

#### `project.ScrSections.GetHeading(section_or_hvo, wsHandle=None)`
Get the heading of a Scripture section. The heading paragraph ``Contents`` is a bare ``ITsString``;
when ``wsHandle`` is set, returns text only if that run's WS matches (otherwise ``""``).
Omit ``wsHandle`` for default vernacular WS (#1675).

#### `project.ScrSections.SetHeading(section_or_hvo, text, wsHandle=None)`
Set the heading of a Scripture section.

#### `project.ScrSections.GetContent(section_or_hvo)`
Get all content paragraphs in a Scripture section.

#### `project.ScrSections.MoveTo(section_or_hvo, target_book_or_hvo, index)`
Move a section to a different position or book.

### ScrTxtParaOperations

Scripture text paragraphs (`IStTxtPara`) within a section, with paragraph-style accessors. Access via `project.ScrTxtParas`.

#### `project.ScrTxtParas.Create(section_or_hvo, text, style_name='Normal')`
Create a new Scripture paragraph in a section.

#### `project.ScrTxtParas.Delete(para_or_hvo)`
Delete a Scripture paragraph from the FLEx project.

#### `project.ScrTxtParas.Find(section_or_hvo, index)`
Find a Scripture paragraph by index within a section.

#### `project.ScrTxtParas.GetAll(section_or_hvo)`
Get all Scripture paragraphs in a section.

#### `project.ScrTxtParas.GetText(para_or_hvo, wsHandle=None)`
Get the text content of a Scripture paragraph. ``Contents`` is a bare ``ITsString``;
when ``wsHandle`` is set, returns text only if that run's WS matches (otherwise ``""``).
Omit ``wsHandle`` for default vernacular WS (#1671).

#### `project.ScrTxtParas.SetText(para_or_hvo, text, wsHandle=None)`
Set the text content of a Scripture paragraph.

#### `project.ScrTxtParas.GetStyleName(para_or_hvo)`
Get the style name of a Scripture paragraph.

#### `project.ScrTxtParas.SetStyleName(para_or_hvo, style_name)`
Set the style name of a Scripture paragraph.

### ScrNoteOperations

Scripture notes attached to a paragraph in a book (translator notes, consultant notes, checking questions). Access via `project.ScrNotes`.

#### `project.ScrNotes.Create(book_or_hvo, paragraph_or_hvo, text, type='translator_note')`
Create a new Scripture note attached to a paragraph. Notes are stored on the
book's ``IScrBookAnnotations`` entry in ``TranslatedScriptureOA.BookAnnotationsOS``
(#1661), not in ``book.FootnotesOS``.
Create a new Scripture note attached to a paragraph (`BeginObjectRA` set to the resolved paragraph). Sets ``AnnotationTypeRA`` from ``type`` (annotation-definition name or normalized slug; issue **#1693**).

#### `project.ScrNotes.Delete(note_or_hvo)`
Delete a Scripture note from the FLEx project.

#### `project.ScrNotes.Find(book_or_hvo, index)`
Find a Scripture note by index within a book.

#### `project.ScrNotes.GetAll(book_or_hvo)`
Get all Scripture notes in a book.

#### `project.ScrNotes.GetText(note_or_hvo, wsHandle=None)`
Get the text content of a Scripture note. Discussion paragraph ``Contents`` is a
bare ``ITsString``; when ``wsHandle`` is set, returns text only if that run's WS
matches (otherwise ``""``). Omit ``wsHandle`` for default analysis WS (#1669).

#### `project.ScrNotes.SetText(note_or_hvo, text, wsHandle=None)`
Set the text content of a Scripture note.

#### `project.ScrNotes.GetType(note_or_hvo)`
Return the normalized type slug from ``AnnotationTypeRA`` (``""`` if unset; issue **#1693**).

#### `project.ScrNotes.Resolve(note_or_hvo)`
Mark a Scripture note as resolved.

#### `project.ScrNotes.Unresolve(note_or_hvo)`
Mark a Scripture note as unresolved (reopen).

#### `project.ScrNotes.IsResolved(note_or_hvo)`
Check if a Scripture note is marked as resolved.

### ScrAnnotationsOperations

Scripture book annotation containers (`IScrBookAnnotations`) holding a book's notes. Access via `project.ScrAnnotations`.

#### `project.ScrAnnotations.Create(book_or_hvo, type=None)`
Create a new Scripture book annotations container on
``TranslatedScriptureOA.BookAnnotationsOS`` for the book's ``CanonicalNum``
(#1663), not in ``book.FootnotesOS``. ``type`` is deprecated and ignored
(no ``AnnotationTypeRA`` on the container; set note types via
``ScrNotes.Create(type=...)``; issue **#1693**).

#### `project.ScrAnnotations.Delete(annotations_or_hvo)`
Delete a Scripture book annotations container from the FLEx project.

#### `project.ScrAnnotations.GetForBook(book_or_hvo)`
Get the annotations container for a Scripture book from
``BookAnnotationsOS`` (#1663).

#### `project.ScrAnnotations.GetNotes(annotations_or_hvo)`
Get all notes in a Scripture book annotations container.

### ConstChartOperations

Constituent charts for discourse analysis. Access via `project.ConstCharts`; rows, word groups, moved-text markers, chart markers, and cell tags have their own catalog sections below. (Clause markers are cataloged under `ConstChartClauseMarkerOperations` in the phase sections above.)

#### `project.ConstCharts.GetAll()`
Get all constituent charts in the project.

#### `project.ConstCharts.Create(name, template=None)`
Create a new constituent chart for discourse analysis.

#### `project.ConstCharts.Delete(chart_or_hvo)`
Delete a constituent chart from the project.

#### `project.ConstCharts.Find(name)`
Find a constituent chart by its name.

#### `project.ConstCharts.FindByHvo(hvo)`
Find a constituent chart by its HVO (database ID).

#### `project.ConstCharts.GetName(chart_or_hvo)`
Get the name of a constituent chart.

#### `project.ConstCharts.SetName(chart_or_hvo, name)`
Set the name of a constituent chart.

#### `project.ConstCharts.GetTemplate(chart_or_hvo)`
Get the template associated with a constituent chart.

#### `project.ConstCharts.SetTemplate(chart_or_hvo, template)`
Set the template for a constituent chart.

#### `project.ConstCharts.GetRows(chart_or_hvo)`
Get all rows in a constituent chart.

### ConstChartRowOperations

Rows of a constituent chart. Access via `project.ConstChartRows`.

#### `project.ConstChartRows.Create(chart_or_hvo, label='', notes='')`
Create a new row in a constituent chart.

#### `project.ConstChartRows.Delete(row_or_hvo)`
Delete a row from its constituent chart.

#### `project.ConstChartRows.Find(chart_or_hvo, index)`
Find a row in a chart by its index position.

#### `project.ConstChartRows.GetAll(chart_or_hvo)`
Get all rows in a constituent chart.

#### `project.ConstChartRows.GetLabel(row_or_hvo, ws=None)`
Get the label of a chart row. ``Label`` is a bare ``ITsString``;
when ``ws`` is set, returns text only if that run's WS matches (otherwise ``""``).
Omit ``ws`` for default analysis WS (#1677).

#### `project.ConstChartRows.SetLabel(row_or_hvo, text, ws=None)`
Set the label of a chart row.

#### `project.ConstChartRows.GetNotes(row_or_hvo, ws=None)`
Get the notes of a chart row. ``Notes`` is a bare ``ITsString``;
when ``ws`` is set, returns text only if that run's WS matches (otherwise ``""``).
Omit ``ws`` for default analysis WS (#1679).

#### `project.ConstChartRows.SetNotes(row_or_hvo, text, ws=None)`
Set the notes of a chart row.

#### `project.ConstChartRows.GetWordGroups(row_or_hvo)`
Get all word groups in a chart row.

#### `project.ConstChartRows.MoveTo(row_or_hvo, chart_or_hvo, index)`
Move a row to a specific position in a chart.

### ConstChartWordGroupOperations

Word groups in constituent-chart rows, each referencing a begin/end segment range. Access via `project.ConstChartWordGroups`.

#### `project.ConstChartWordGroups.Create(row_or_hvo, begin_segment, end_segment)`
Create a new word group in a chart row.

#### `project.ConstChartWordGroups.Delete(group_or_hvo)`
Delete a word group from its chart row.

#### `project.ConstChartWordGroups.Find(row_or_hvo, index)`
Find a word group in a row by its index position.

#### `project.ConstChartWordGroups.GetAll(row_or_hvo)`
Get all word groups in a chart row.

#### `project.ConstChartWordGroups.GetBeginSegment(group_or_hvo)`
Get the beginning segment of a word group.

#### `project.ConstChartWordGroups.SetBeginSegment(group_or_hvo, segment)`
Set the beginning segment of a word group.

#### `project.ConstChartWordGroups.GetEndSegment(group_or_hvo)`
Get the ending segment of a word group.

#### `project.ConstChartWordGroups.SetEndSegment(group_or_hvo, segment)`
Set the ending segment of a word group.

#### `project.ConstChartWordGroups.GetColumn(group_or_hvo)`
Get the column position of a word group in the chart.

#### `project.ConstChartWordGroups.SetColumn(group_or_hvo, column)`
Set the column position of a word group in the chart.

### ConstChartMovedTextOperations

Moved-text markers flagging a chart word group as preposed/postposed. Access via `project.ConstChartMovedText`.

#### `project.ConstChartMovedText.Create(word_group_or_hvo, preposed=True)`
Create a moved text marker for a word group.

#### `project.ConstChartMovedText.Delete(marker_or_hvo)`
Delete a moved text marker.

#### `project.ConstChartMovedText.Find(word_group_or_hvo)`
Find the moved text marker for a word group.

#### `project.ConstChartMovedText.GetAll(chart_or_hvo)`
Get all moved text markers in a constituent chart.

#### `project.ConstChartMovedText.IsPreposed(marker_or_hvo)`
Check if a moved text marker indicates preposed text.

#### `project.ConstChartMovedText.SetPreposed(marker_or_hvo, value)`
Set whether moved text is preposed or postposed.

#### `project.ConstChartMovedText.GetWordGroup(marker_or_hvo)`
Get the word group associated with a moved text marker.

### ConstChartMarkerOperations

Project-wide constituent-chart marker vocabulary (`LangProject.DiscourseDataOA.ChartMarkersOA`, `ICmPossibility` items, hierarchical). Access via `project.ConstChartMarkers`. Distinct from the per-cell `IConstChartTag` annotations below.

#### `project.ConstChartMarkers.Create(name)`
Create a new top-level chart marker in the project-wide ChartMarkersOA possibility list.

#### `project.ConstChartMarkers.Delete(marker_or_hvo)`
Delete a chart marker.

#### `project.ConstChartMarkers.Find(name, wsHandle=None)`
Find a marker by name anywhere in the marker hierarchy.

#### `project.ConstChartMarkers.GetAll()`
Iterate every marker in the project, hierarchy included.

#### `project.ConstChartMarkers.GetName(marker_or_hvo)`
Return the marker's name in the default analysis WS (or "").

#### `project.ConstChartMarkers.SetName(marker_or_hvo, name)`
Set the marker's name in the default analysis WS.

#### `project.ConstChartMarkers.GetDescription(marker_or_hvo, wsHandle=None)`
Return the marker's description (or "" if not set).

#### `project.ConstChartMarkers.SetDescription(marker_or_hvo, text, wsHandle=None)`
Set the marker's description (default WS: analysis).

### ConstChartCellTagOperations

Per-cell chart tags (`IConstChartTag` cell-parts in `row.CellsOS`), each positioned in a column (`ColumnRA`) and referencing a marker (`TagRA`). Access via `project.ConstChartCellTags`.

#### `project.ConstChartCellTags.Create(row_or_hvo, column, marker, index=None)`
Add a new IConstChartTag cell-part to `row.CellsOS`.

#### `project.ConstChartCellTags.Delete(tag_or_hvo)`
Delete a cell-tag from its owning row.

#### `project.ConstChartCellTags.Find(row_or_hvo, column)`
Find the first cell-tag in `row` positioned in `column`.

#### `project.ConstChartCellTags.GetAll(row_or_hvo)`
Iterate every IConstChartTag in `row.CellsOS` (other cell-part subtypes are filtered out).

#### `project.ConstChartCellTags.GetMarker(tag_or_hvo)`
Return `tag.TagRA` -- the referenced marker (or None).

#### `project.ConstChartCellTags.SetMarker(tag_or_hvo, marker)`
Set `tag.TagRA` to a marker from the project vocabulary.

#### `project.ConstChartCellTags.GetColumn(tag_or_hvo)`
Return `tag.ColumnRA` -- the column the tag occupies.

### EnvironmentOperations

Phonological environments (context notation such as `V_V`, `#_`, `_#`). Access via `project.Environments`.

#### `project.Environments.GetAll()`
Get all phonological environments in the project.

#### `project.Environments.Create(name, description=None)`
Create a new phonological environment.

#### `project.Environments.Delete(env_or_hvo)`
Delete a phonological environment.

#### `project.Environments.GetName(env_or_hvo, wsHandle=None)`
Get the name of a phonological environment.

#### `project.Environments.SetName(env_or_hvo, name, wsHandle=None)`
Set the name of a phonological environment.


#### `project.Environments.GetDescription(env_or_hvo, wsHandle=None)` / `SetDescription(env_or_hvo, description, wsHandle=None)`
**Replaces:** `IPhEnvironment.Description.get_String()` / `TsStringUtils.MakeString()` + `IPhEnvironment.Description.set_String()`

#### `project.Environments.GetStringRepresentation(env_or_hvo, wsHandle=None)`
Get the string representation (notation) of a phonological environment.

#### `project.Environments.SetStringRepresentation(env_or_hvo, notation, wsHandle=None)`
Set the string representation (notation) of a phonological environment.

#### `project.Environments.GetLeftContextPattern(env_or_hvo)`
Get the left context pattern of a phonological environment (READ-ONLY).

#### `project.Environments.GetRightContextPattern(env_or_hvo)`
Get the right context pattern of a phonological environment (READ-ONLY).

#### `project.Environments.Duplicate(item_or_hvo, insert_after=True, deep=True)`
Duplicate a phonological environment, creating a new copy with a new GUID.

#### `project.Environments.GetSyncableProperties(item, include_stored_inactive=False)`
Get dictionary of syncable properties for cross-project synchronization.

#### `project.Environments.ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False)`
Apply syncable properties (from GetSyncableProperties) onto an item.

#### `project.Environments.CompareTo(item1, item2, ops1=None, ops2=None)`
Compare two environments and return detailed differences.

### StratumOperations

Morphological strata on `LangProject.MorphologicalDataOA.StrataOS`, referenced via `StratumRA` from templates, MSAs, compound rules, and phonological rules. Access via `project.Strata`.

#### `project.Strata.GetAll()`
Yield every stratum in `MorphologicalDataOA.StrataOS`.

#### `project.Strata.Find(name, wsHandle=None)`
Find a stratum by name (NFD-normalised casefold match).

#### `project.Strata.Exists(name, wsHandle=None)`
Return True if a stratum with the given name exists.

#### `project.Strata.Create(name, abbreviation='', wsHandle=None)`
Create a new stratum and add it to `StrataOS`.

#### `project.Strata.Delete(stratum_or_hvo)`
Remove a stratum from `StrataOS`.

#### `project.Strata.GetName(stratum_or_hvo, wsHandle=None)`
Return the stratum's Name in the given WS, or "" if unset.


#### `project.Strata.SetName(stratum_or_hvo, name, wsHandle=None)`
Set the stratum's Name in the given WS; rejects a name another stratum already uses.

#### `project.Strata.GetAbbreviation(stratum_or_hvo, wsHandle=None)`
Return the stratum's Abbreviation in the given WS, or "".


#### `project.Strata.SetAbbreviation(stratum_or_hvo, abbreviation, wsHandle=None)`
Set the stratum's Abbreviation in the given WS (empty string clears it).

#### `project.Strata.GetDescription(stratum_or_hvo, wsHandle=None)`
Return the stratum's Description in the given WS, or "".


#### `project.Strata.SetDescription(stratum_or_hvo, description, wsHandle=None)`
Set the stratum's Description in the given WS (empty string clears it).

#### `project.Strata.GetSyncableProperties(item, include_stored_inactive=False)`
Return a dict of syncable properties for cross-project transfer.

#### `project.Strata.ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False)`
Apply syncable properties produced by GetSyncableProperties.

#### `project.Strata.CompareTo(item1, item2, ops1=None, ops2=None)`
Compare two strata and return `(is_different, differences)`.

### GramCatOperations

**Deprecated alias of `POSOperations` — use `project.POS`.** Access via `project.GramCat`; instantiating emits a `DeprecationWarning`. Every operation is inherited from `POSOperations` (cataloged above) and addresses `LangProject.PartsOfSpeechOA`; the only override is `Create`, which raises (issue #276).

#### `project.GramCat.Create(name, parent=None)`
Removed -- always raises. Use `project.POS.Create` instead.

### LocalizedListsOperations

Localized possibility-list translation-pack imports (`<FWCodeDir>/Templates/LocalizedLists-<lang>.zip`). Items match by canonical GUID, so the corresponding `ImportCatalog` must seed the English items first. Access via `project.LocalizedLists`. See also `project.ImportLocalizedLists` / `project.ImportLocalizedListsForEnabledWS` under FLExProject (top-level).

#### `project.LocalizedLists.Import(language_code, progress=None)`
Import the localized-lists ZIP for a target writing system.

#### `project.LocalizedLists.ImportForAllAnalysisWritingSystems(progress=None)`
Import LocalizedLists translation packs for every enabled analysis writing system whose `IcuLocale` matches a shipping `LocalizedLists-<IcuLocale>.zip`.

### PossibilityItemOperations

Base class for specialized possibility-list item operations (`AgentOperations`, `ConfidenceOperations`, `OverlayOperations`, `PublicationOperations`, `TranslationTypeOperations`). No `project.*` accessor of its own; the methods below are inherited by those subclasses and reached through their accessors (e.g. `project.Agents.GetAll()`), each specializing the owning list (e.g. `ConfidenceLevelsOA`).

#### `PossibilityItemOperations.GetAll()`
Get all items in the list.

#### `PossibilityItemOperations.Create(name, wsHandle=None)`
Create a new item.

#### `PossibilityItemOperations.Delete(item_or_hvo)`
Delete an item from the list.

#### `PossibilityItemOperations.Duplicate(item_or_hvo, insert_after=True, deep=False)`
Duplicate an item, creating a new copy with a new GUID.

#### `PossibilityItemOperations.Find(name, wsHandle=None)`
Find an item by name (case-insensitive).

#### `PossibilityItemOperations.Exists(name)`
Check if an item exists by name.

#### `PossibilityItemOperations.GetName(item_or_hvo, wsHandle=None)`
Get the name of an item in specified writing system.

#### `PossibilityItemOperations.SetName(item_or_hvo, name, wsHandle=None)`
Set the name of an item in specified writing system.

#### `PossibilityItemOperations.GetDescription(item_or_hvo, wsHandle=None)`
Get the description of an item in specified writing system.

#### `PossibilityItemOperations.SetDescription(item_or_hvo, description, wsHandle=None)`
Set the description of an item in specified writing system.


#### `PossibilityItemOperations.GetAbbreviation(item_or_hvo, wsHandle=None)`
**Replaces:** `ICmPossibility.Abbreviation.get_String()`, `ITsString.Text` (inherited by subclasses)

#### `PossibilityItemOperations.SetAbbreviation(item_or_hvo, abbreviation, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `ICmPossibility.Abbreviation.set_String()` (inherited by subclasses)

#### `PossibilityItemOperations.GetGuid(item_or_hvo)`
Get the GUID of an item.

#### `PossibilityItemOperations.CompareTo(item1_or_hvo, item2_or_hvo)`
Compare two items by name.

#### `PossibilityItemOperations.GetSyncableProperties(item_or_hvo, include_stored_inactive=False)`
Get syncable properties for cross-project synchronization.

### ParserOperations

**Read-only** access to the FieldWorks morphological parser. Access via `project.Parser`. No method here records or persists a parse result; that absence is load-bearing and fenced by `tests/test_parser_offline.py`.

#### `project.Parser.GetAvailability()`
Report whether this project can reach the parser, and why not if it cannot.

#### `project.Parser.ParseWord(word)`
Parse a single word form and return the parser's result object.

#### `project.Parser.ParseWordXml(word)`
Parse a single word form and return the parser's structured document.

#### `project.Parser.TraceWordXml(word, analyses=None)`
Trace a parse attempt, optionally restricted to specific analyses.

#### `project.Parser.Reload()`
Discard the loaded grammar and load it again. Unconditionally.

#### `project.Parser.IsUpToDate()`
Ask the parser whether its loaded grammar is current.

### VirtualOrderingOperations

Virtual orderings: user-defined sequence overrides for virtual reference-sequence fields (e.g. complex-form back-reference ordering). Access via `project.VirtualOrdering`. `IVirtualOrdering` is an unowned LCM class: FLEx inserts a row when a user overrides alphabetical sort, keyed by (`SourceRA`, `Field`), with the sequence in `ItemsRS`. Added for cross-project transfer (issue #1276) so consumers no longer census-enumerate the class or raw-read `SourceRA`/`Field`.

#### `project.VirtualOrdering.GetAll(source=None, field=None)`
Enumerate VirtualOrderings in the project, optionally filtered by owner (`SourceRA`) and/or field name.
**Replaces:** `IVirtualOrderingRepository.AllInstances()` iteration with `SourceRA`/`Field` filtering.

#### `project.VirtualOrdering.GetDescriptor(virtual_ordering)`
Serialize one virtual ordering for transfer or indexing: `{guid, source_guid, field, member_guids}`.
**Replaces:** Raw reads of `IVirtualOrdering.Guid` / `SourceRA.Guid` / `Field` / `ItemsRS` member GUIDs.

#### `project.VirtualOrdering.GetBySource(source)`
Return virtual orderings owned by `source` (matching `SourceRA`).

#### `project.VirtualOrdering.GetByField(source, field)`
Return the virtual ordering for `source` and `field`, if any.

#### `project.VirtualOrdering.Create(source, field, guid=None)`
Create a new VirtualOrdering for a source object and virtual field name. Raises if a row already exists for the (`source`, `field`) pair; `guid` pins identity when reproducing from another project.
**Replaces:** `IVirtualOrderingFactory.Create()` plus `SourceRA`/`Field` assignment.

#### `project.VirtualOrdering.CreateOrUpdate(source, field, member_guids=None, guid=None)`
Reproduce a custom ordering in one call: creates the row if absent, replaces its `ItemsRS` sequence from `member_guids` (resolved in this project; remap GUIDs consumer-side first). One transaction/undo unit.
**Replaces:** The probe-then-branch dance (`GetByField` -> `Create` or reuse -> replace `ItemsRS`).

#### `project.VirtualOrdering.Delete(virtual_ordering_or_hvo)`
Delete a VirtualOrdering from the project.

#### `project.VirtualOrdering.GetSyncableProperties(virtual_ordering, include_stored_inactive=False)`
Export syncable properties for cross-project transfer (issue #1377): the self-describing bag `{Guid, SourceGuid, Field, MemberGuids}`.

#### `project.VirtualOrdering.ApplySyncableProperties(virtual_ordering, props, ws_map=None, fill_gaps=False)`
Apply `GetSyncableProperties` output onto a target virtual ordering. Refuses a bag whose `Field` differs from the target row's; unresolvable member GUIDs are skipped, logged, and returned.
**Replaces:** `ItemsRS.Clear()` + per-GUID resolution + `ItemsRS.Add()`.

### AnnotationDefOperations

Annotation type definitions (name, help text, user-creatable, multiple-allowed). Access via `project.AnnotationDefs`.

#### `project.AnnotationDefs.GetAll()`
Get all annotation definitions in the project.

#### `project.AnnotationDefs.Create(name, annotation_type, wsHandle=None, parent=None)`
Create a new annotation definition.

#### `project.AnnotationDefs.Delete(anno_def)`
Delete an annotation definition.

#### `project.AnnotationDefs.Find(name, wsHandle=None)`
Find an annotation definition by name.

#### `project.AnnotationDefs.Exists(name, wsHandle=None)`
Check if an annotation definition with the given name exists.

#### `project.AnnotationDefs.GetName(anno_def, wsHandle=None)`
Get the name of an annotation definition.

#### `project.AnnotationDefs.SetName(anno_def, name, wsHandle=None)`
Set the name of an annotation definition.

#### `project.AnnotationDefs.GetHelpString(anno_def, wsHandle=None)`
Get the help string (description) of an annotation definition.

#### `project.AnnotationDefs.SetHelpString(anno_def, help_string, wsHandle=None)`
Set the help string (description) of an annotation definition.

#### `project.AnnotationDefs.GetAnnotationType(anno_def)`
Get the annotation type of an annotation definition.

#### `project.AnnotationDefs.GetInstanceOf(anno_def)`
Get the class that this annotation definition is an instance of.


#### `project.AnnotationDefs.GetAllowsInstanceOf(anno_def)` / `SetAllowsInstanceOf(anno_def, allows_instance_of)`
**Replaces:** `ICmAnnotationDefn.AllowsInstanceOf` property access/assignment

#### `project.AnnotationDefs.GetUserCanCreate(anno_def)`
Check if users can create annotations of this type.

#### `project.AnnotationDefs.SetUserCanCreate(anno_def, can_create)`
Set whether users can create annotations of this type.

#### `project.AnnotationDefs.GetMultiple(anno_def)`
Check if multiple annotations of this type are allowed.

#### `project.AnnotationDefs.SetMultiple(anno_def, allow_multiple)`
Set whether multiple annotations of this type are allowed.

#### `project.AnnotationDefs.GetPrompt(anno_def, wsHandle=None)`
Get the prompt text for an annotation definition.

#### `project.AnnotationDefs.SetPrompt(anno_def, prompt_text, wsHandle=None)`
Set the prompt text for an annotation definition.

#### `project.AnnotationDefs.GetCopyCutPasteAllowed(anno_def)`
Check if copy/cut/paste operations are allowed for this type.


#### `project.AnnotationDefs.SetCopyCutPasteAllowed(anno_def, allowed)`
**Replaces:** `ICmAnnotationDefn.CopyCutPastable` assignment

#### `project.AnnotationDefs.FindByType(annotation_type)`
Find all annotation definitions of a specific type.

#### `project.AnnotationDefs.GetUserCreatableTypes()`
Get all annotation definitions that users can create.

#### `project.AnnotationDefs.GetGuid(anno_def)`
Get the GUID of an annotation definition.

#### `project.AnnotationDefs.GetDateCreated(anno_def)`
Get the creation date of an annotation definition.

#### `project.AnnotationDefs.Duplicate(item_or_hvo, insert_after=True, deep=True)`
Duplicate an annotation definition, creating a new copy with a new GUID.

#### `project.AnnotationDefs.GetSyncableProperties(item, include_stored_inactive=False)`
Get syncable properties for cross-project synchronization.

#### `project.AnnotationDefs.CompareTo(item1, item2, ops1=None, ops2=None)`
Compare two annotation definitions and return detailed differences.

### CustomFieldOperations

Custom fields extending the FLEx data model (String, MultiString, MultiUnicode, Integer, GenDate, ReferenceAtom, ReferenceCollection). Access via `project.CustomFields`. `Duplicate`, `GetSyncableProperties`, and `CompareTo` are explicitly not implemented for custom fields and raise/report accordingly — see their rows.

#### `project.CustomFields.GetAllFields(owner_class)`
Get all custom fields for a given class.

#### `project.CustomFields.CreateField(owner_class, name, field_type, ws_type=None)`
Create a new custom field.

#### `project.CustomFields.DeleteField(field_id)`
Delete a custom field from the project.

#### `project.CustomFields.FindField(owner_class, name)`
Find a custom field by owner class and name.

#### `project.CustomFields.GetFieldType(field_id)`
Get the data type of a custom field.

#### `project.CustomFields.GetFieldName(field_id)`
Get the name/label of a custom field.

#### `project.CustomFields.GetFieldShape(field_id)`
Return schema metadata for a custom field (issue #1369 / umbrella #1274).

#### `project.CustomFields.SetFieldName(field_id, name)`
Set/rename the label of a custom field.

#### `project.CustomFields.GetValue(obj, field_name, ws=None)`
Get the value of a custom field for an object.

#### `project.CustomFields.SetValue(obj, field_name, value, ws=None)`
Set the value of a custom field for an object.

#### `project.CustomFields.ClearValue(obj, field_name, ws=None)`
Clear the value of a custom field for an object.

#### `project.CustomFields.GetListValues(obj, field_name)`
Get list values from a ReferenceCollection custom field.

#### `project.CustomFields.AddListValue(obj, field_name, value)`
Add a value to a ReferenceCollection custom field.

#### `project.CustomFields.RemoveListValue(obj, field_name, value)`
Remove a value from a ReferenceCollection custom field.

#### `project.CustomFields.GetOwnerClass(field_id)`
Get the owner class name for a custom field.

#### `project.CustomFields.IsMultiString(field_id)`
Check if a custom field is a multi-string type.

#### `project.CustomFields.IsListType(field_id)`
Check if a custom field is a list (reference) type.

#### `project.CustomFields.IsStringType(field_id)`
Check if a custom field is a string type.

#### `project.CustomFields.ClearField(obj, field_name, ws=None)`
Clear a custom field value for an object.

#### `project.CustomFields.SetListFieldSingle(obj, field_name, value)`
Set the value of a ReferenceAtom (single-select list) custom field.

#### `project.CustomFields.SetListFieldMultiple(obj, field_name, values)`
Set the values of a ReferenceCollection (multi-select list) custom field.

#### `project.CustomFields.Duplicate(item_or_hvo, insert_after=True, deep=False)`
Duplicate operation is not applicable for custom fields.

#### `project.CustomFields.GetSyncableProperties(item, include_stored_inactive=False)`
Get syncable properties - NOT IMPLEMENTED for custom fields.

#### `project.CustomFields.CompareTo(item1, item2, ops1=None, ops2=None)`
Compare custom fields - NOT IMPLEMENTED.

### StStyleOperations

User-defined paragraph styles (`IStStyle` on `LangProject.StylesOC`). Access via `project.StStyles`.

#### `project.StStyles.GetAll(user_created_only=False)`
Iterate styles in `LangProject.StylesOC`.

#### `project.StStyles.FindByName(name)`
Find a style by its `Name` string.

#### `project.StStyles.GetSyncableProperties(item_or_hvo, include_stored_inactive=False)`
Serialize syncable `IStStyle` fields for compare / transfer (#1045).

#### `project.StStyles.ApplySyncableProperties(item_or_hvo, props, ws_map=None, fill_gaps=False)`
Apply a property dict from GetSyncableProperties (#1045).

#### `project.StStyles.CopyFromStyle(source_style, name=None, guid=None)`
Duplicate an `IStStyle` into this project with optional GUID (#1045).

### MergeOperations

Sync-engine merge executor: creates, updates, deletes, and copies objects between projects during synchronization, with validation and translation-GUID remapping. No `project.*` accessor; construct directly as `MergeOperations(target_project)` (rows below use `merger.`).

#### `merger.GetLastUpdateTranslationGuidReplacements()`
Translation `Guid` remappings from the most recent `ApplySyncableProperties` invoked through this merger (#1019).

#### `merger.details_for_last_translation_guid_replacements()`
`SyncChange.details` fragment for the last create/update remap (#1078).

#### `merger.begin_per_object_translation_guid_capture(target_ops)`
Fresh per-object remap bucket before a standalone copy_properties (#1080).

#### `merger.GetTranslationGuidReplacements()`
Cumulative translation-row `Guid` remappings from `ExampleOperations.ApplySyncableProperties` during property copies on this merger instance (#1012).

#### `merger.remap_translation_guid_rows(replacements)`
Rewrite `TranslationsOC` row `Guid` values using a remap dict.

#### `merger.remap_syncable_translation_guids(replacements)`
Shallow-copy `props` with `TranslationsOC` GUIDs remapped.

#### `merger.create_object(target_ops, source_obj, source_ops, parent_obj=None, needed_by_others=False, ws_map=None, **create_kwargs)`
Create a new object in target project.

#### `merger.update_object(target_obj, source_obj, source_ops, target_ops, fields=None, ws_map=None, translation_guid_replacements=None)`
Update an existing object in target project.

#### `merger.delete_object(target_ops, target_obj, validate_safe=True)`
Delete an object from target project.

#### `merger.copy_properties(source_obj, target_obj, source_ops, target_ops, ws_map=None)`
Copy properties from source to target object.

#### `merger.has_placeable_text(target_ops, source_obj, source_ops, ws_map=None)`
True if create_object would give this object real text.

---

### FLExProject (top-level)

#### `project.GetFactory(interface_type)`
**Replaces:** `ILcmServiceLocator.GetInstance<T>()` generic-method invocation. Tries the overload-resolved `ServiceLocator.GetInstance(Type)` path first, then falls back to reflection over the parameterless generic `GetInstance<T>()` with `clr.GetClrType(interface_type)`. Caches the resolved `MethodInfo` on the FLExProject instance.

#### `project.GetService(interface_type)`
**Replaces:** `ILcmServiceLocator.GetService(Type)` — thin discoverable wrapper.

#### `project.ImportLocalizedLists(language_code, progress=None)`
**Replaces:** `SIL.LCModel.Application.ApplicationServices.XmlTranslatedLists.ImportTranslatedListsForWs()`, with path resolution into `<FWCodeDir>/Templates/LocalizedLists-<lang>.zip` and FLEx-specific error wrapping.

#### `project.ImportLocalizedListsForEnabledWS(progress=None)`
**Replaces:** Iteration over `ILangProject.CurAnalysisWss` calling `XmlTranslatedLists.ImportTranslatedListsForWs()` for each WS whose `LocalizedLists-XX.zip` exists, with per-WS error isolation.

### MSAOperations (`project.MSA`)

Brand new in Phase 5/6+. Wraps the four concrete MoMsa subtypes (kStem / kDeriv / kInfl / kUnclassified) behind a common SandboxGenericMSA + attach-to-sense idiom, so callers don't have to wire ServiceLocator + factory + SandboxGenericMSA themselves.

#### `project.MSA.GetAll(entry_or_hvo=None)`
**Replaces:** `ILexEntry.MorphoSyntaxAnalysesOC` iteration, or a project sweep via `ILexEntryRepository` when `entry_or_hvo` is None. Returns an `MSACollection` of `MorphosyntaxAnalysis` wrappers so subtype differences stay behind `is_*` / `pos_*` properties instead of `ClassName` tests or pythonnet casts (items round-trip into other `MSAOperations` methods via internal unwrap, issue #449).

#### `project.MSA.RemoveOrphaned(entry=None, progress=None)`
**Replaces:** Manual orphan scan across every `ILexSense.MorphoSyntaxAnalysisRA` and project-wide `IWfiMorphBundle.MsaRA`, then `MorphoSyntaxAnalysesOC.Remove()` for MSAs referenced by neither. Returns structured `RemoveOrphanedResult` (issue #206). Optional `entry` limits which entries' `MorphoSyntaxAnalysesOC` are examined; morph-bundle retention is always checked project-wide.

#### `project.MSA.CreateStem(sense, pos)`
**Replaces:** `ILcmServiceLocator.GetService(IMoStemMsaFactory)`, `SandboxGenericMSA{ MsaType = kStem, MainPOS = pos }`, `IMoStemMsaFactory.Create(sense.Owner, sandbox)`, `ILexSense.MorphoSyntaxAnalysisRA` assignment.

#### `project.MSA.CreateDerivAff(sense, from_pos, to_pos)`
**Replaces:** Same idiom with `IMoDerivAffMsaFactory`, `MsaType = kDeriv`, `MainPOS = from_pos`, `SecondaryPOS = to_pos`.

#### `project.MSA.CreateInflAff(sense, pos, slots=None)`
**Replaces:** Same idiom with `IMoInflAffMsaFactory`, `MsaType = kInfl`, plus `IMoInflAffMsa.SlotsRC.Add()` for each slot in the optional collection.

#### `project.MSA.CreateUnclassifiedAffix(sense, pos)`
**Replaces:** Same idiom with `IMoUnclassifiedAffixMsaFactory`, `MsaType = kUnclassified`.

#### `project.MSA.SetStemMsaPos(sense, pos, keep_inflection_class=True)`
**Replaces:** `IMoStemMsa(ILexSense.MorphoSyntaxAnalysisRA).PartOfSpeechRA` assignment, after a type guard that rejects non-stem existing MSAs. When `keep_inflection_class=True` (the default), restores the stem MSA's prior `InflectionClassRA` after the POS write if it remains valid on the new POS or its parent chain (issue #573); if the old class is incompatible with the new POS, the class stays cleared and a warning is logged. Pass `False` to always drop the inflection class with the POS change.

#### `project.MSA.GetInflectionClass(msa_or_hvo)`
**Replaces:** `IMoStemMsa.InflectionClassRA` read. Returns `None` when unset or when the MSA is not a stem MSA (issue #573; stem path for inflection class after #830).

#### `project.MSA.SetInflectionClass(msa_or_hvo, infl_class_or_hvo_or_None)`
**Replaces:** `IMoStemMsa.InflectionClassRA` assignment or clear. Validates that the class belongs to the stem MSA's POS or its ancestor chain before mutating; raises `FP_ParameterError` on incompatible class or non-stem MSA (issue #573). Affix allomorph classes use `project.Allomorphs.AddInflectionClass` / `RemoveInflectionClass` instead (#830).
#### `project.MSA.SetDerivAffMsaPos(sense, from_pos=None, to_pos=None)`
**Replaces:** `IMoDerivAffMsa.FromPartOfSpeechRA` / `ToPartOfSpeechRA` assignment on the sense's existing `MorphoSyntaxAnalysisRA`, after a type guard that rejects non-derivational-affix MSAs.

#### `project.MSA.SetInflAffMsaSlots(sense, slots, replace=True)`
**Replaces:** `IMoInflAffMsa.SlotsRC.Clear()` plus `SlotsRC.Add()` for each slot on the sense's existing inflectional-affix MSA (append-only when `replace=False`).

#### `project.MSA.GetInflAffMsaSlots(sense_or_msa)`
**Replaces:** `IMoInflAffMsa.SlotsRC` list conversion, reading via the sense's `MorphoSyntaxAnalysisRA` or an inflectional-affix MSA (or HVO) directly.
#### `project.MSA.GetLongName(msa_or_hvo)`
**Replaces:** `IMoMorphSynAnalysis.LongName` property access (with `***` normalized to `""`)

#### `project.MSA.GetMSAType(msa_or_hvo)`
**Replaces:** `IMoMorphSynAnalysis.ClassName` string comparison — returns `"stem"` / `"inflectional"` / `"derivational"` / `"unclassified"` for the four concrete MSA subtypes (unrecognized subtypes return the raw `ClassName`)
#### `project.MSA.GetExceptionFeatures(msa_or_hvo, side="from")`
**Replaces:** `IMoStemMsa.ProdRestrictRC`, `IMoInflAffMsa.FromProdRestrictRC`, or `IMoDerivAffMsa.FromProdRestrictRC` / `ToProdRestrictRC` (when `side="to"`) list conversion. Items are `ICmPossibility` entries from `MorphologicalDataOA.ProdRestrictOA` (exception features / HermitCrab production restrictions — not the free-text Restrictions multistring on lex entries/senses, issue #574). Lenient read: returns `[]` with a warning for `MoUnclassifiedAffixMsa` and for `MoInflAffMsa` with `side="to"`.

#### `project.MSA.AddExceptionFeature(msa_or_hvo, feature_or_hvo, side="from")`
**Replaces:** `ProdRestrictRC` / `FromProdRestrictRC` / `ToProdRestrictRC.Add()` with an `ICmPossibility` resolved from `MorphologicalDataOA.ProdRestrictOA`. Membership by HVO; duplicate adds are a no-op outside the transaction (issue #574 / #770).

#### `project.MSA.RemoveExceptionFeature(msa_or_hvo, feature_or_hvo, side="from")`
**Replaces:** `ProdRestrictRC` / `FromProdRestrictRC` / `ToProdRestrictRC.Remove()` for one `ICmPossibility`. Raises on types with no exception-feature field (`MoUnclassifiedAffixMsa`) or invalid `side` on inflectional affix MSAs.
#### `project.MSA.GetStemFeatures(sense_or_msa)`
**Replaces:** a recursive `IMoStemMsa.MsFeaturesOA` / `IFsFeatStruc` walk. Returns a `{featureGuid: valueGuid | {...}}` spec in the shape `project.InflectionFeatures.MakeFeatStruc` accepts; `None` when the sense has no stem MSA or `MsFeaturesOA` is null; `{}` when present-but-empty (issue #544).

#### `project.MSA.GetInflAffFeatures(sense_or_msa)`
**Replaces:** `IMoInflAffMsa.InflFeatsOA` read as the same `MakeFeatStruc`-shaped GUID spec (#544).

#### `project.MSA.GetDerivFromFeatures(sense_or_msa)` / `project.MSA.GetDerivToFeatures(sense_or_msa)`
**Replaces:** `IMoDerivAffMsa.FromMsFeaturesOA` / `ToMsFeaturesOA` respectively — read-side pairs for `MakeFeatStruc(..., slot="From"|"To")` (#544).

#### `project.MSA.GetFeatures(sense_or_msa, slot=None)`
**Replaces:** per-class `MsFeaturesOA` / `InflFeatsOA` / `FromMsFeaturesOA` / `ToMsFeaturesOA` reads via `ClassName` dispatch (prefer when the MSA type is unknown). `slot` must be `"From"` or `"To"` for `MoDerivAffMsa`; raises `FP_ParameterError` if omitted or invalid. Returns `None` for `MoUnclassifiedAffixMsa` (no feature-struct property) (#544).
#### `project.MSA.GetOwningEntry(msa_or_hvo)`
**Replaces:** `IMoMorphSynAnalysis.OwnerOfClass(ILexEntryTags.kClassId)` climb to the owning `ILexEntry` (same semantics as `project.Allomorphs.GetOwningEntry`, issue **#581**); accepts MSA object, HVO, or GUID string. **Returns:** `ILexEntry` or `None` when no entry ancestor exists.

#### `project.MSA.ChangeAffixVariant(msa, target_kind)`
**Replaces:** Manual affix-MSA kind conversion across `IMoInflAffMsa` / `IMoDerivAffMsa` / `IMoUnclassifiedAffixMsa` factories, copying transferable fields, repointing `ILexSense.MorphoSyntaxAnalysisRA` on the owning entry, and removing the old MSA from `MorphoSyntaxAnalysesOC` when unreferenced. `target_kind` is `"infl"` | `"deriv"` | `"unclassified"`; accepts a `MorphosyntaxAnalysis` wrapper from `GetAll()` (issue **#449**). **Returns:** the new MSA (or `msa` unchanged when kinds match). Does not scan `IWfiMorphBundle.MsaRA` — call `project.MSA.RemoveOrphaned` afterward when morph bundles may still reference the old MSA (issue **#206**).
#### `project.MSA.GetSyncableProperties(item, include_stored_inactive=False)` / `ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False)`
**Replaces:** Sync-engine integration (issue #251). `GetSyncableProperties` captures `ClassName`-discriminated MSA feature-structure slots via the shared `BaseOperations` feature-struc helpers — `MoStemMsa` emits `MsFeatures` / `MsFeaturesGuid` from `MsFeaturesOA`; `MoInflAffMsa` emits `InflFeats` / `InflFeatsGuid` from `InflFeatsOA`; `MoDerivAffMsa` emits independent `FromMsFeatures` / `FromMsFeaturesGuid` and `ToMsFeatures` / `ToMsFeaturesGuid` from `FromMsFeaturesOA` / `ToMsFeaturesOA`; `MoUnclassifiedAffixMsa` returns `{}` without touching the resolver. `ApplySyncableProperties` rewires those key-pairs onto a target MSA by GUID (key-presence gating, not truthiness) and delegates any other props to the base loop.

### PhonologicalRuleOperations (`project.PhonRules`)

The Phase 13 entries (GetAll, Create, Delete, Find, Exists, GetName/SetName, GetDescription/SetDescription, GetStratum/SetStratum, GetDirection/SetDirection, SetLeftContext, SetRightContext) remain accurate. The Phase 5e additions below provide alpha-feature constraints and a high-level rule composer (`WireRule`), which is the preferred entry point for wiring rule inputs, outputs, and contexts.

#### `project.PhonRules.MakeConstraint(feature_or_hvo)`
**Replaces:** `ILcmServiceLocator.GetService(IPhFeatureConstraintFactory).Create()`, `ILangProject.PhonologicalDataOA.FeatConstraintsOS.Add()`, `IPhFeatureConstraint.FeatureRA` assignment (ownership-before-property ordering).

#### `project.PhonRules.DeleteConstraint(constraint_or_hvo)`
**Replaces:** `ILangProject.PhonologicalDataOA.FeatConstraintsOS.Remove()` with explicit presence check.

#### `project.PhonRules.GetConstraints()`
**Replaces:** `ILangProject.PhonologicalDataOA.FeatConstraintsOS` list conversion.

#### `project.PhonRules.WireRule(rule_or_hvo, input_pattern=None, output_change=None, left_context=None, right_context=None, mode="replace")`
**Replaces:** Composite operation across `IPhSegmentRule.StrucDescOS`, `IPhSegRuleRHS.StrucChangeOS`, `IPhContextOrVar.LeftContextOA / RightContextOA`, the IPhSequenceContext / IPhSimpleContextSeg / IPhSimpleContextNC / IPhSimpleContextBdry factories, plus `PlusConstrRS / MinusConstrRS` wiring for alpha-feature constraints. High-level SPE-notation composer that hides the multi-stage context construction.

#### `project.PhonRules.Duplicate(item_or_hvo, insert_after=True, deep=True)`
**Replaces:** Type-aware deep clone for `IPhRegularRule` / `IPhMetathesisRule` / `IPhReduplicationRule` via `lcm_casting.clone_properties()`, with optional insertion adjacent to the source in `PhonRulesOS`.

#### `project.PhonRules.GetSyncableProperties(item)`
**Replaces:** Per-property reflection of an IPhSegmentRule into a dict suitable for the sync engine's comparison stage.

#### `project.PhonRules.CompareTo(item1, item2, ops1=None, ops2=None)`
**Replaces:** Cross-project diff of two phonological rules; pairs with `GetSyncableProperties` for the sync workflow.

### NaturalClassOperations (`project.NaturalClasses`)

Phase 5d added the feature-based subtype and unified read/write across the two concrete shapes (IPhNCSegments vs IPhNCFeatures).

#### `project.NaturalClasses.Find(name, wsHandle=None)`
**Replaces:** NFD-normalized search through `ILangProject.PhonologicalDataOA.NaturalClassesOS` by `IPhNaturalClass.Name.get_String()`.

#### `project.NaturalClasses.Exists(name, wsHandle=None)`
**Replaces:** Existence check via `Find()`.

#### `project.NaturalClasses.CreateFeatureBased(name, abbreviation=None, specs=None)`
**Replaces:** `ILcmServiceLocator.GetService(IPhNCFeaturesFactory).Create()`, `NaturalClassesOS.Add()`, name/abbreviation strings, and `IPhNCFeatures.FeaturesOA` population via `PhonFeatureOperations.MakeFeatStruc()` when `specs` is supplied.


#### `project.NaturalClasses.GetDescription(nc_or_hvo, wsHandle=None)` / `SetDescription(nc_or_hvo, description, wsHandle=None)`
**Replaces:** `IPhNaturalClass.Description.get_String()` / `TsStringUtils.MakeString()` + `IPhNaturalClass.Description.set_String()`

#### `project.NaturalClasses.GetType(nc_or_hvo)`
**Replaces:** Concrete-type detection via `hasattr(nc, "FeaturesOA")` / `hasattr(nc, "SegmentsRC")` — returns `"features"` / `"segments"` / `ClassName` fallback. No direct LCM equivalent.

#### `project.NaturalClasses.GetFeatures(nc_or_hvo)`
**Replaces:** `IPhNCFeatures.FeaturesOA` property access; returns the owned IFsFeatStruc or None.

#### `project.NaturalClasses.SetFeatures(nc_or_hvo, specs)`
**Replaces:** Replacement of `IPhNCFeatures.FeaturesOA` via the IFsFeatStrucFactory + IFsClosedValueFactory chain (ownership-first attachment, then per-spec value assignment).

#### `project.NaturalClasses.Duplicate(item_or_hvo, insert_after=True)`
**Replaces:** Type-aware clone dispatching on `IPhNCSegments` (copy SegmentsRC) vs `IPhNCFeatures` (copy FeaturesOA via clone_properties).

#### `project.NaturalClasses.GetSyncableProperties(item)` / `CompareTo(item1, item2, ops1=None, ops2=None)`
**Replaces:** Sync-engine integration; per-property reflection and pairwise diff over the two NC subtypes.

### PhonemeOperations (`project.Phonemes`)

Phase 5d/6d added catalog-driven code management and IPA symbol handling.

#### `project.Phonemes.FindCode(phoneme_or_hvo, representation, wsHandle=None)`
**Replaces:** Iteration over `IPhPhoneme.CodesOS` with NFD-normalized comparison on `IPhCode.Representation.get_String()`.

#### `project.Phonemes.ReplaceCode(phoneme_or_hvo, old_code_or_repr, new_representation, wsHandle=None)`
**Replaces:** `RemoveCode()` + `AddCode()` round-trip on `IPhPhoneme.CodesOS`. Returns the new IPhCode.

#### `project.Phonemes.GetCodeRepresentation(code_or_hvo, wsHandle=None)` / `SetCodeRepresentation(code_or_hvo, representation, wsHandle=None)`
**Replaces:** `IPhCode.Representation.get_String()` / `TsStringUtils.MakeString()` + `IPhCode.Representation.set_String()` in place, preserving the code object and references to it (unlike `ReplaceCode`)

#### `project.Phonemes.GetBasicIPASymbol(phoneme_or_hvo, wsHandle=None)`
**Replaces:** `IPhPhoneme.BasicIPASymbol.get_String()` (or scalar `BasicIPASymbol` per-build fallback), `ITsString.Text`. Handles both IMultiString and ITsString shapes the property takes across FLEx builds.

#### `project.Phonemes.SetBasicIPASymbol(phoneme_or_hvo, ipa, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `IPhPhoneme.BasicIPASymbol.set_String()` (with scalar-property fallback for older builds).

#### `project.Phonemes.Duplicate(item_or_hvo, insert_after=True, deep=True)`
**Replaces:** `IPhPhonemeFactory.Create()`, `PhonemesOC.Add()`, deep-clone of `Representation` / `Description` multistrings and `FeaturesOA` IFsFeatStruc via `lcm_casting.clone_properties()`, optional CodesOS clone.

#### `project.Phonemes.ImportCatalog(progress=None, force=False)`
**Replaces:** XML parse of `<FWCodeDir>/Templates/BasicIPAInfo.xml` (via `Shared.catalog.parse_basic_ipa_info`), creation of IPhPhonemes through IPhPhonemeFactory, attachment to `IPhPhonemeSet.PhonemesOC`, cross-reference of BasicIPAInfo feature ids to existing IFsClosedFeature/IFsSymFeatVal objects loaded from PhonFeats. Non-empty-set guard requires `force=True` to re-import (no canonical GUIDs to dedupe against).

#### `project.Phonemes.GetSyncableProperties(item)` / `ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False)` / `CompareTo(item1, item2, ops1=None, ops2=None)`
**Replaces:** Sync-engine integration. `GetSyncableProperties` returns guarded `{ws_id: text}` dicts for `Name` / `Description` / `BasicIPASymbol` (tolerating BasicIPASymbol's per-build IMultiString-vs-scalar shape — fixes the `ITsString.get_String` crash), plus `FeaturesGuid` and a `Features` list of `{FeatureGuid, ValueGuid}` specs from `FeaturesOA.FeatureSpecsOC`. `ApplySyncableProperties` re-applies the multistrings, sets BasicIPASymbol through the shape-tolerant setter, and rewires the `Features` specs against the target project's feature system by GUID (issue #222).

### PhonFeatureOperations (`project.PhonFeatures`)

New module in Phase 5b. Manages `ILangProject.PhFeatureSystemOA` (IFsFeatureSystem) — the phonological-feature half of the FLEx feature system. Mirrors InflectionFeatureOperations and inherits `CatalogBackedMixin`.

#### `project.PhonFeatures.GetAll()`
**Replaces:** `ILangProject.PhFeatureSystemOA.FeaturesOC` list conversion.

#### `project.PhonFeatures.GetName(feature_or_hvo, wsHandle=None)`
**Replaces:** `IFsFeatDefn.Name.get_String()`, `ITsString.Text`.

#### `project.PhonFeatures.GetAbbreviation(feature_or_hvo, wsHandle=None)`
**Replaces:** `IFsFeatDefn.Abbreviation.get_String()`, `ITsString.Text`.

#### `project.PhonFeatures.GetDescription(feature_or_hvo, wsHandle=None)`
**Replaces:** `IFsFeatDefn.Description.get_String()`, `ITsString.Text`.

#### `project.PhonFeatures.GetValues(feature_or_hvo)`
**Replaces:** `IFsClosedFeature.ValuesOC` list conversion (returns IFsSymFeatVal objects).

#### `project.PhonFeatures.Find(name, wsHandle=None)`
**Replaces:** Iteration through `PhFeatureSystemOA.FeaturesOC` with NFD-normalized name match.

#### `project.PhonFeatures.Exists(name, wsHandle=None)`
**Replaces:** Existence check via `Find()`.

#### `project.PhonFeatures.Create(name, abbreviation, catalogSourceId=None)`
**Replaces:** `IFsClosedFeatureFactory.Create()`, `PhFeatureSystemOA.FeaturesOC.Add()`, `Name.set_String()`, `Abbreviation.set_String()`, optional `CatalogSourceId` assignment. When `catalogSourceId` starts with `PHON:`, defers to `CreateFromCatalog()` (from CatalogBackedMixin) for canonical-GUID + values.

#### `project.PhonFeatures.SetName(feature_or_hvo, name, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `IFsFeatDefn.Name.set_String()` (also works on IFsSymFeatVal).

#### `project.PhonFeatures.SetAbbreviation(feature_or_hvo, abbrev, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `IFsFeatDefn.Abbreviation.set_String()`.

#### `project.PhonFeatures.SetDescription(feature_or_hvo, description, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `IFsFeatDefn.Description.set_String()`.


#### `project.PhonFeatures.GetCatalogSourceId(feature_or_hvo)` / `SetCatalogSourceId(feature_or_hvo, catalogSourceId)`
**Replaces:** `IFsClosedFeature.CatalogSourceId` property access/assignment (empty string clears it)

#### `project.PhonFeatures.GetGlossAbbreviation(feature_or_hvo, wsHandle=None)` / `SetGlossAbbreviation(feature_or_hvo, abbreviation, wsHandle=None)`
**Replaces:** `IFsClosedFeature.GlossAbbreviation.get_String()` / `TsStringUtils.MakeString()` + `set_String()`

#### `project.PhonFeatures.GetRightGlossSep(feature_or_hvo, wsHandle=None)` / `SetRightGlossSep(feature_or_hvo, separator, wsHandle=None)`
**Replaces:** `IFsClosedFeature.RightGlossSep.get_String()` / `TsStringUtils.MakeString()` + `set_String()`

#### `project.PhonFeatures.GetShowInGloss(feature_or_hvo)` / `SetShowInGloss(feature_or_hvo, show_in_gloss)`
**Replaces:** `IFsClosedFeature.ShowInGloss` property access/assignment

#### `project.PhonFeatures.Delete(feature_or_hvo)`
**Replaces:** `PhFeatureSystemOA.FeaturesOC.Remove()` for closed features, or `IFsClosedFeature.ValuesOC.Remove()` for values nested under a feature.

#### `project.PhonFeatures.CreateValue(feature_or_hvo, name, abbreviation, value_marker=None)`
**Replaces:** `IFsSymFeatValFactory.Create()`, `IFsClosedFeature.ValuesOC.Add()` (ownership-first), `Name.set_String()`, `Abbreviation.set_String()`.

#### `project.PhonFeatures.DeleteValue(value_or_hvo)`
**Replaces:** `IFsClosedFeature.ValuesOC.Remove()` after walking up the owner chain to the parent feature.

#### `project.PhonFeatures.MakeFeatStruc(specs, owner=None)`
**Replaces:** `IFsFeatStrucFactory.Create()`, attachment to `owner.FeaturesOA` (Phase 2 ownership rule applied before populating specs), one `IFsClosedValueFactory.Create()` + `FeatureSpecsOC.Add()` per `(feature, value)` pair.

#### `project.PhonFeatures.ImportCatalog(progress=None)` (inherited from `CatalogBackedMixin`)
**Replaces:** XML parse of `<FWCodeDir>/Templates/PhonFeatsEticGlossList.xml` (via `parse_etic_gloss_list`), canonical-GUID dedupe against existing `FeaturesOC`, per-feature `IFsClosedFeatureFactory.Create()` and per-value `IFsSymFeatValFactory.Create()` with localized name/abbreviation/description across all enabled WSes.

#### `project.PhonFeatures.CreateFromCatalog(source_id, parent=None)` (inherited from `CatalogBackedMixin`)
**Replaces:** Catalog lookup by `PHON:`-prefixed id, idempotent create-or-return-existing of the corresponding IFsClosedFeature + its IFsSymFeatVal children.

#### `project.PhonFeatures.GetSyncableProperties(item)` / `ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False)`
**Replaces:** Sync-engine integration (issue #222). `GetSyncableProperties` returns `{ws_id: text}` dicts for `Name` / `Abbreviation` / `Description`, the plain `CatalogSourceId` provenance tag, and a `Values` list — one entry per owned `IFsSymFeatVal`, each carrying its own `Guid` plus name/abbreviation/description — so a closed feature is not synced as an empty shell. `ApplySyncableProperties` applies the feature's own fields via the base loop, then co-creates the owned values GUID-aligned (`IFsSymFeatValFactory.Create(guid, feature)`, falling back to `Create(guid)` + `ValuesOC.Add()`), reusing any existing value with a matching GUID so re-application is idempotent.

### InflectionFeatureOperations (`project.InflectionFeatures`, alias `project.Features`)

Phase 5a/d expanded the surface to match PhonFeatureOperations for symmetry.

#### `project.InflectionFeatures.Find(name, wsHandle=None)`
**Replaces:** Iteration through `ILangProject.MsFeatureSystemOA.FeaturesOC` with NFD-normalized match against `IFsFeatDefn.Name`.

#### `project.InflectionFeatures.Exists(name, wsHandle=None)`
**Replaces:** Existence check via `Find()`.

#### `project.InflectionFeatures.Create(name, abbreviation, type="closed", catalogSourceId=None)`
**Replaces:** `IFsClosedFeatureFactory.Create()` or `IFsComplexFeatureFactory.Create()` depending on `type`, `MsFeatureSystemOA.FeaturesOC.Add()`, name/abbreviation strings. When `catalogSourceId` starts with `INFL:`, defers to `CreateFromCatalog()` (canonical GUID + values).

#### `project.InflectionFeatures.FeatureGetName(feature_or_hvo, wsHandle=None)` / `FeatureSetName(feature_or_hvo, name, wsHandle=None)`
**Replaces:** `IFsFeatDefn.Name.get_String()` / `TsStringUtils.MakeString()` + `IFsFeatDefn.Name.set_String()`

#### `project.InflectionFeatures.FeatureGetAbbreviation(feature_or_hvo, wsHandle=None)` / `FeatureSetAbbreviation(feature_or_hvo, abbr, wsHandle=None)`
**Replaces:** `IFsFeatDefn.Abbreviation.get_String()` / `TsStringUtils.MakeString()` + `IFsFeatDefn.Abbreviation.set_String()`

#### `project.InflectionFeatures.GetCatalogSourceId(feature_or_hvo)` / `SetCatalogSourceId(feature_or_hvo, catalogSourceId)`
**Replaces:** `IFsFeatDefn.CatalogSourceId` property access / assignment (empty string clears it)

#### `project.InflectionFeatures.CreateValue(feature_or_hvo, name, abbreviation, value_marker=None)`
**Replaces:** `IFsSymFeatValFactory.Create()`, `IFsClosedFeature.ValuesOC.Add()` (ownership-first), name/abbreviation set.

#### `project.InflectionFeatures.DeleteValue(value_or_hvo)`
**Replaces:** `IFsClosedFeature.ValuesOC.Remove()` inside a unit of work. Deletes inflection / morphosyntactic symbolic values (`IFsSymFeatVal`); refuses when `ReferringObjects` is non-empty. Prefer this over `PhonFeatures.DeleteValue` for inflection values.

#### `project.InflectionFeatures.GetInflectableFeatures(pos_or_hvo)` / `GetFeatureType(feature_or_hvo)`
**Replaces:** Read `IPartOfSpeech.InflectableFeatsRC` (cast to closed/complex) and discriminate feature defs by `ClassName`.

#### `project.InflectionFeatures.AddInflectableFeature(pos_or_hvo, feature_or_hvo)` / `RemoveInflectableFeature(pos_or_hvo, feature_or_hvo)`
**Replaces:** `IPartOfSpeech.InflectableFeatsRC.Add` / `.Remove` inside a unit of work (idempotent add).

#### `project.InflectionFeatures.TypeGetFeatures(type_or_hvo)` / `TypeAddFeature(type_or_hvo, feature_or_hvo)` / `TypeRemoveFeature(type_or_hvo, feature_or_hvo)`
**Replaces:** Read / mutate `IFsFeatStrucType.FeaturesRS` for structure-type feature groupings.

#### `project.InflectionFeatures.CreateClosedFeatureWithValues(name, abbreviation, values, catalogSourceId=None)`
**Replaces:** Compound of `Create(type="closed")` + N×`CreateValue()`. Validates the `[(value_name, value_abbreviation), ...]` tuples up front. Returns `(feature, [values])`.


#### `project.InflectionFeatures.InflectionClassSetDescription(ic_or_hvo, description, wsHandle=None)`
**Replaces:** `TsStringUtils.MakeString()`, `IMoInflClass.Description.set_String()`

#### `project.InflectionFeatures.MakeFeatStruc(specs, owner=None)`
**Replaces:** `IFsFeatStrucFactory.Create()`, owner-attach, per-spec `IFsClosedValueFactory.Create()` + `FeatureSpecsOC.Add()` — mirrors the PhonFeatures version but produces an inflection feature structure suitable for MSAs and inflection templates.

#### `project.InflectionFeatures.DescribeFeatStruc(fs_or_spec, slot=None)`
**Replaces:** Hand-rolled walk of `IFsFeatStruc.FeatureSpecsOC` (or GUID lookups through `ServiceLocator.GetObject`) plus `IFsFeatDefn` / `IFsSymFeatVal` casts to read `Abbreviation` / `Name`. Returns display text such as `"[nc: 1/2; num: sg]"` for a #544 getter spec, an `IFsFeatStruc` or an owner. It is for display only and cannot be passed back to `MakeFeatStruc`.

#### `project.InflectionFeatures.TypeFind(name, wsHandle=None)`
**Replaces:** Iteration through `ILangProject.MsFeatureSystemOA.TypesOC` with name match.

#### `project.InflectionFeatures.TypeCreate(name, abbreviation)`
**Replaces:** `IFsFeatStrucTypeFactory.Create()`, `MsFeatureSystemOA.TypesOC.Add()`, name/abbreviation set. Provides the IFsFeatStrucType objects features can group under.

#### `project.InflectionFeatures.ImportCatalog(progress=None)` (inherited from `CatalogBackedMixin`)
**Replaces:** XML parse of `<FWCodeDir>/Templates/EticGlossList.xml` (via `parse_etic_gloss_list`), canonical-GUID dedupe, per-feature/per-value factory creation with localized strings.

#### `project.InflectionFeatures.CreateFromCatalog(source_id, parent=None)` (inherited)
**Replaces:** Single-item create-or-return from `INFL:`-prefixed catalog id.

### SemanticDomainOperations (`project.SemanticDomains`)

Phase 6b added native-XML catalog import.

#### `project.SemanticDomains.ImportCatalog(progress=None, force=False)`
**Replaces:** `SIL.LCModel.Application.ApplicationServices.XmlList.ImportList()` against `<FWCodeDir>/Templates/SemDom.xml` targeting `ILangProject.SemanticDomainListOA`. Adds an idempotency guard (refuses when the list is non-empty unless `force=True`) because XmlList.ImportList appends without GUID dedup. Returns the post-import top-level domain count.

### AnthropologyOperations (`project.Anthropology`)

Phase 6c added native-XML catalog import plus the OCM-Frame sibling.

#### `project.Anthropology.ImportCatalog(progress=None, force=False)`
**Replaces:** `XmlList.ImportList()` against `<FWCodeDir>/Templates/OCM.xml` targeting `ILangProject.AnthroListOA`. Same idempotency-guard contract as `SemanticDomains.ImportCatalog`.

#### `project.Anthropology.ImportFrameCatalog(progress=None, force=False)`
**Replaces:** Same `XmlList.ImportList()` plumbing pointed at `OCM-Frame.xml` (the framework variant that ships alongside OCM.xml). The usual workflow is `ImportCatalog()` then `ImportFrameCatalog(force=True)` to layer framework entries on top.

### Phase 13 PhonologicalRule entries — superseded notes

The Phase 13 entries for `Find()`, `Exists()`, `SetLeftContext()`, and `SetRightContext()` remain accurate but should be understood as low-level primitives that `WireRule()` composes. For most user code, `WireRule(rule, input_pattern=..., output_change=..., left_context=..., right_context=...)` is the preferred entry point.

---

## Common LibLCM Patterns

### Factory Pattern
- **flexlibs:** `project.ClassName.Create(...)`
- **LibLCM:** `ServiceLocator.GetInstance(IClassNameFactory).Create()`

### Repository Pattern
- **flexlibs:** `project.ClassName.GetAll()`
- **LibLCM:** `ServiceLocator.GetInstance(IClassNameRepository).AllInstances()` or `ObjectsIn(IClassNameRepository)`

### String Handling
- **flexlibs:** Methods handle string conversion automatically
- **LibLCM:** `TsStringUtils.MakeString(text, wsHandle)`, `ITsString.Text`

### Collection Access
- **flexlibs:** List/generator methods with Python iteration
- **LibLCM:** Direct `.NET` collection access (`OS`, `OC`, `RC`, `RS`, `OA`, `RA` suffixes)

### Property Access
- **flexlibs:** `Get*/Set*` methods with validation and error handling
- **LibLCM:** Direct property access/assignment

---

## Notes

1. **HVO Support:** Most flexlibs methods accept either objects or HVOs (database IDs)
2. **Writing Systems:** Many methods have optional `wsHandle` parameters that default to appropriate WS
3. **Error Handling:** Flexlibs wraps LibLCM exceptions with custom exception types
4. **Validation:** Input validation and null checking is handled automatically
5. **Reflection Usage:** Some properties like `SenseNumber` require reflection in LibLCM but are exposed as regular methods in flexlibs

---

## Summary Statistics

**Total Phases Documented:** 14 of 14 (Complete) + Post-v2.0 additions
**Operations Classes:** every `*Operations` class in the package has a
catalog section, except the abstract `BaseOperations` (its inherited
reordering helpers are noted under Recent Additions). This is fenced
per class by `tests/test_ratchet_function_reference_parity.py`, which also
checks that catalog rows name a real `project.*` accessor and a method that
exists on that accessor's class.

### Coverage by Phase:
- **Phase 1:** Core Text & Lexicon Objects (3 classes, 40+ methods) ✓
- **Phase 2:** Lexical Entry Operations (2 classes, 30+ methods) ✓
- **Phase 2:** Lexical Entry Operations (2 classes, 35+ methods) ✓
- **Phase 3:** Reversal Index Operations (1 class, 18 methods) ✓
- **Phase 4:** Writing System Operations (1 class, 18 methods) ✓
- **Phase 5:** Morphology Type & Rule Operations (1 class, methods noted) ✓
- **Phase 6:** Example Sentences & Pictures (2 classes, 20+ methods) ✓
- **Phase 7:** Lexical Sense Operations (1 class, 30+ methods) ✓
- **Phase 8:** Pronunciations, Variants & Allomorphs (3 classes, 25+ methods) ✓
- **Phase 9:** WfiAnalysis, Filters & Discourse (3 classes, 15+ methods) ✓
- **Phase 10:** Variant Forms & Discourse (1 class, 7+ methods) ✓
- **Phase 11:** Allomorphs, Media, Persons & Agents (5 classes, 40+ methods) ✓
- **Phase 12:** Translation Types, Semantic Domains & Possibility Lists (3 classes, 20+ methods) ✓
- **Phase 13:** Checks, Overlays, Settings & Phonological Rules (4 classes, 60+ methods) ✓
- **Phase 14:** Data Notebook Operations (1 class, 42 methods) ✓
- **Post-v2.0 (Phase 5/6+):** Alpha-feature constraints + WireRule composer, feature-based natural classes, IPA management, PhonFeatures module, expanded InflectionFeatures, MSAOperations, catalog imports (SemDom / OCM / OCM-Frame / BasicIPAInfo / PhonFeats / EticGloss / GOLD), LocalizedLists, FLExProject GetFactory/GetService (9 classes touched, 50+ methods) ✓

---

**Document Version:** 2.1 (Phase 5/6 refresh)
**Original Baseline:** 2025-11-23 (v2.0, 14 phases)
**Last Refreshed:** 2026-12-27
**Status:** All 14 phases plus post-v2.0 additions documented with LibLCM API mappings
