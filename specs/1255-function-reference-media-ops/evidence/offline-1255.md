# Issue #1255 -- offline evidence

**Command:**

```
python -m pytest tests/test_issue1255_function_reference_media_ops_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** N/A (no live session; docs-only change)

**Pre-state (FUNCTION_REFERENCE MediaOperations excerpt):**

- `Create` row cited `ICmMediaFactory.Create()`
- `GetLabel` / `SetLabel` cited `ICmMedia.Label`

**Post-state (read back from repo file after edit):**

- Rows cite `ICmFileFactory`, `ICmFile.InternalPath`, `ICmFile.Description`
- Section contains no `ICmMediaFactory` or `ICmMedia.Label`

**Result:** PASS (ratchet 1/1)