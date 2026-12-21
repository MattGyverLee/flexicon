# Issue #1263 -- offline evidence

**Command:**

```
/usr/bin/python3 -m pytest tests/operations/test_issue1263_pronunciation_link_media_offline.py -m "not requires_live_project" -q
```

**run_mode:** N/A (no live session on this VM)

**Pre-state (source):**

- No `LinkMediaFile` on `PronunciationOperations`

**Post-state (source read-back):**

- `LinkMediaFile` wraps catalog `ICmFile`, dedupes via `__FindOwnedMedia`

**Result:** PASS