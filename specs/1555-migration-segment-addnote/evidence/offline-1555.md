# Issue #1555 offline evidence

**Command:**

```text
python3 -m pytest tests/test_issue1555_migration_guide_segment_addnote_offline.py -m "not requires_live_project" -q
```

**run_mode:** mock (no live gate for this slice)

**Pre-state:** `docs/MIGRATION_GUIDE.md` had no `#1278` / `AddNote` migration section.

**Post-state:** Bottom section
`## New: segment note write API (AddNote / CreateNote, issue #1278, 4.14.0)` documents
raw LCM vs `project.Segments.AddNote` / `CreateNote`.

**Result:** PASS (1 passed)

**Live LCM:** N/A per lex-lead ruling (docs-only).