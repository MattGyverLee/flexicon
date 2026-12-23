# Issue #1278 offline evidence

**Command:**

```
python3 -m pytest tests/operations/test_issue1278_segment_add_note_offline.py -m "not requires_live_project" -q
```

**Result:** PASS (2/2)

**run_mode:** N/A (offline ratchet only; `tests/live_status.json` not written for this module)

**Pass line:** offline ratchet pins `AddNote` / `CreateNote` surface and live gate module.