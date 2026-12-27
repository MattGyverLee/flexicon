# Offline evidence — issue #1315

**Command:**

```
python -m pytest tests/test_issue1315_function_reference_lexsense_picture_writes_offline.py -m "not requires_live_project" -q
```

**run_mode:** offline (no live session; docs-only slice)

**Pre-state:** Phase 7 listed `GetPictures` / `GetPictureCount` only; Phase 6
had an unread `PictureOperations` stub.

**Post-state:** Ratchet asserts required phrases present in Phase 7
`LexSenseOperations` block after edit.

**Result:** PASS (1 passed)