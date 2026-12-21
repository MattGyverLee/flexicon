# Issue #1259 -- offline evidence

**Command:**

```
/usr/bin/python3 -m pytest tests/operations/test_issue1259_datanotebook_media_828_offline.py -m "not requires_live_project" -q
```

**run_mode:** N/A (no live session on this VM)

**Pre-state (source):**

- `AddMediaFile` called `MediaFilesOS.Add(media_file)` with catalog `ICmFile` only

**Post-state (source read-back):**

- `ICmMediaFactory` wrap path with `new_media.MediaFileRA = target`
- `__FindOwnedMedia` resolves ICmMedia / catalog ICmFile for remove

**Result:** PASS (1/1)