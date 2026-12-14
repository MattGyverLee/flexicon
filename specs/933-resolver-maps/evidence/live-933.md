# Live evidence: #933 / #934 / #927 (DependencyResolver maps, HierarchicalImporter)

- Date: 2026-12-14
- Branch: `fix-933-934-927`, rebased onto `739e3991` (origin/main after #959 and #961)
- Projects: `sena3_sandbox` (source, only read) and `target_sandbox` (destination). Both are tempdir copies of the `.fwbackup` fixtures; no real project was opened.

## Command

```
$env:FLEXLIBS_REQUIRE_LIVE = "1"
python -m pytest tests/test_dependency_resolver_live.py tests/test_hierarchical_importer_live.py tests/operations/test_hierarchical_importer_live.py -m requires_live_project -q -s
```

`tests/live_status.json`: `"run_mode": "live"`

Result: **5 passed in 9.76s**

| Test | Result |
|---|---|
| `test_dependency_resolver_live.py::TestDependencyResolverMapsLive::test_maps_read_real_objects_and_are_complete` | PASS |
| `test_dependency_resolver_live.py::TestImportWithReferencesLive::test_import_with_references_brings_pos_not_msa` | PASS |
| `test_hierarchical_importer_live.py::TestHierarchicalImporterOwnedObjects::test_import_entry_creates_owned_tree_under_new_owners` (#950) | PASS |
| `operations/test_hierarchical_importer_live.py::TestHierarchicalImporterLive::test_construct_and_dry_run_resolves_real_entry` (#892; now asserts `num_would_create == 1`, `num_skipped == 0`) | PASS |
| `operations/test_hierarchical_importer_live.py::TestHierarchicalImporterLive::test_missing_guid_reports_error` (#892) | PASS |

The #892 tests had not been re-run since #950 changed `hierarchical_importer.py`.

## #933: maps read against every Sena 3 entry (read-only)

All 1462 entries were walked through the real `DependencyResolver.get_owned_objects` / `get_referenced_objects`. Edges read:

| Edge | Count |
|---|---|
| LexEntry -> MoForm | 1630 |
| LexEntry -> LexSense | 1717 |
| LexEntry -> LexEtymology | 105 |
| LexSense -> LexSense (subsenses) | 8 |
| LexSense -> LexExampleSentence | 1297 |
| LexSense -> PartOfSpeech (through the MSA) | 1693 |
| LexSense -> CmSemanticDomain | 181 |
| MoForm -> MoMorphType | 1630 |

MSA classes seen on senses: MoStemMsa 1589, MoInflAffMsa 118, MoDerivAffMsa 12, MoUnclassifiedAffixMsa 5.

Checks, all passed:
- Every owned object is a direct child (`OwnedObjects`) of its owner, of the declared class.
- **Completeness.** These direct children are not followed:
  - entries: `LexEntryRef`, `MoStemMsa`, `MoInflAffMsa`, `MoDerivAffMsa`, `MoUnclassifiedAffixMsa`;
  - senses: none.

  All of them are in the documented exclusion list.
- For every sense, the POS set the resolver returns equals an independent read through the cast MSA, and its domain set equals `SemanticDomainsRC`.
- The MSA's own GUID is never among the returned references.

## #933 / #934: import with `resolve_references=True` (sena3_sandbox -> target_sandbox)

- Source entry `48c206c1-8d09-41ee-82a1-43a9bb3d19a4`. Its sense's MSA is `dd7e2b39-...`, which points to POS `61b871bd-...` `{en: Possessive, pt: Possessivo}`, a POS Target lacks.
- `result.errors`: `[]`; skipped 0.
- Changes: LexEntry, PartOfSpeech `61b871bd-...`, LexSense, MoForm. **The MSA is not among them.**
- Read back from the LCM:

| | Before | After |
|---|---|---|
| Target POS count | 5 | 6 |
| New target POS | -- | `{en: Possessive}` (Target has no `pt`) |
| New target entries | -- | 1 (`93ffbec0-...`, 1 sense) |

Before #933 the resolver typed the MSA as `PartOfSpeech`, so this import routed the MSA to `POS.Create`.

## #950 owned-tree import, re-run on the new code

- Source `gw` (`03830f0e-...`, lexeme form `{seh: gw}`). Target entries went from 0 to 1. The new entry's lexeme form is `{etu: ***}`: it is kept with the placeholder because its sense has an `en` gloss (#939 ruling).
- The `seh`-only example is skipped (skipped 1, 0 errors).
- Target tree equals the expected tree: 1 sense, 0 examples.
- The sense's owner is the new entry. Gloss source `{en: play, pt: jogar}`, target `{en: play}`.

## Not verified live

The default `validate_references=True` path. Every live importer test passes `False`; the validator rejects nearly every entry (#962).
