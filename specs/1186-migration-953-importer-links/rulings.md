# Issue #1186 -- lex-lead ruling

**Date:** 2026-12-20  
**HEAD:** `main` @ 41721433  
**Issue:** #1186 (P3) -- document 4.14.0 #953 hierarchical import sense relinking

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (code fixes have open PRs)
- Open **P3** bugs without an open PR: **none** trusted (#984 upstream-watch from
  github-actions ignored per automation policy)
- Filed and selected **P3 #1186** (new; no open PR)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy.

## RULING (binding)

1. Append a 4.14.0 section to `docs/MIGRATION_GUIDE.md` for **#953**:
   after `HierarchicalImporter` creates objects, each new sense receives an MSA on
   its entry matching the source MSA class, pointed at the mapped POS; semantic
   domains are attached via `Senses.AddSemanticDomain`.
2. Document resolution rules: object created in this run from the source
   reference, else target object with the same GUID; senses that shared a source
   MSA share the new MSA via `Senses.SetGrammaticalInfo`.
3. Document **#962** validation sibling in one paragraph (default validation uses
   POS behind cast MSA; `importing_guids` graph) and **#954** pointer (merge error
   types section above).
4. Document **not** carried over: inflection class, slots, features; sub-POS /
   sub-domain owner chains as OWNERSHIP dependencies (`DependencyResolver`, #953).
5. Point integrators to live evidence
   `specs/962-953-954-importer-links/evidence/live-962-953-954.md` and offline tests
   `flexicon/sync/tests/test_importer_962_953_954.py`.
6. Offline ratchet: `tests/test_issue1186_migration_953_importer_links_offline.py`.

**Out of scope:** Live LCM (docs-only); #972/#973 import order (separate doc
ticket if needed); umbrella #1114 ws_map migration (open PR).

## Verification plan

- `python -m pytest tests/test_issue1186_migration_953_importer_links_offline.py -m "not requires_live_project" -q`
- Live: N/A (docs-only)