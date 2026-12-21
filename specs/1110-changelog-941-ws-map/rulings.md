# Issue #1110 -- lex-lead ruling

**Date:** 2026-12-18  
**HEAD:** `main` @ `41721433`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (sibling cron issues #1086–#1108 each have open PRs)
- Filed and selected **P3 #1110** (new): `[Unreleased]` #941 `ws_map` sub-note still claims `HierarchicalImporter` lacks `ws_map` after #1062

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. Under `[Unreleased]` → **Changed**, in the #941 sync bullet, replace the stale
   `does not take one yet` sentence with a pointer to `HierarchicalImporter`
   `ws_map` support (#929, #1062).
2. Do not duplicate the existing `[Unreleased]` **Fixed** #1062 bullet; only
   correct the contradictory #941 sub-note.
3. Offline ratchet: `tests/test_issue1110_changelog_941_ws_map_offline.py` forbids
   `does not take one yet` under `[Unreleased]` and asserts the #941 subsection
   names `HierarchicalImporter` and `#1062`.

**Out of scope:** Live LCM (docs-only); homograph / API_ISSUES siblings owned by
other open issues.

## Verification plan

- `python -m pytest tests/test_issue1110_changelog_941_ws_map_offline.py -m "not requires_live_project" -q`
- Live: N/A