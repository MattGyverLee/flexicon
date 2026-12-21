# Issue #1243 -- lex-lead ruling

**Date:** 2026-12-21  
**Issue:** #1243 (P3) -- README.rst rename note says "previously named flexicon"

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Filed and selected **#1243** (P3, no open PR; author automation/cursor)

## RULING (binding)

1. In `README.rst` note, replace the self-referential sentence with accurate
   prose: flexicon was previously published as **flexlibs2** (PyPI
   ``pyflexlibs2``), consistent with the legacy import alias described in the
   same note.
2. Add `tests/test_readme_rename_prose_ratchet.py` that fails if
   `README.rst` contains the substring `previously named flexicon` (built via
   concatenation in the test so the ratchet file does not trip itself).
3. Do **not** rewrite historical release files; this is the live user-facing
   README only.

**Out of scope:** MIGRATION_GUIDE flexlibs2 section (#1222 has PR #1223).

## Verification plan

- Offline: `python -m pytest tests/test_readme_rename_prose_ratchet.py -q`
- Live: N/A (docs only)
- Evidence: `specs/1243-readme-rename-typo/evidence/offline-1243.md`