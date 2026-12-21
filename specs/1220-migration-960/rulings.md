# Issue #1220 -- lex-lead ruling

**Date:** 2026-12-20  
**Branch:** fix/1220-migration-960 from origin/main  
**Tracks:** #960 (shipped 4.14.0 behaviour; migration doc gap only)

## RULING (binding)

`docs/MIGRATION_GUIDE.md` on `main` documents only **#954** among 4.14.0
sync/grammar fixes. **#960** is user-visible only to maintainers extending
Grammar operations and to callers who depended on treating `FsOpenFeature`
as a first-class feature-definition class name inside flexicon's Grammar
resolvers.

**Correct behaviour (issue #1220 scope):**

1. Append a 4.14.0 section documenting #960: offline ClassName contract
   (`tests/test_grammar_lcm_class_names_contract.py`), known abstract bases
   exempt from baseline, and removal of `FsOpenFeature` from
   `_FEAT_DEFN_CLASSES` in inflection and phonological feature operations.
2. Add an offline ratchet test that required fragments appear in
   `MIGRATION_GUIDE.md`.
3. Record offline evidence under `specs/1220-migration-960/evidence/`.

**Out of scope:** Changing Grammar resolver behaviour, baseline contents,
or registering new LCM types.

## Verification plan

- Offline: `python -m pytest tests/test_issue1220_migration_960_grammar_classname_offline.py -m "not requires_live_project" -q`
- Live LCM: not required (docs-only).