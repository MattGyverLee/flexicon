# Issue #1092 -- offline evidence

**Command:** `python3 -m unittest tests.test_issue1092_changelog_1012_dedupe_offline -v`

**run_mode:** n/a (AST / source ratchet; no LCM session)

**Pre-state:** `[Unreleased]` #1012 Added bullet repeated #1046/#1047 paragraphs and contained an orphan ``payload Guid`` fragment.

**Post-state (source):** Single deduplicated bullet; ratchet asserts duplicate markers appear once and orphan fragment absent.

**Result:** PASS (cloud agent, 2026-12-18)

**Live LCM:** N/A (docs-only)