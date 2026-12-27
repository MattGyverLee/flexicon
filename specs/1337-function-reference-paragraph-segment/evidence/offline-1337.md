# Issue #1337 -- offline evidence

**Command:**

```
python -m pytest tests/test_issue1337_function_reference_paragraph_segment_offline.py -m "not requires_live_project" -q
```

**run_mode:** N/A (docs-only; no live_status.json update)

**Pre-state:** Phase 1 jumped from `TextOperations` to `WordformOperations`; no `ParagraphOperations` or `SegmentOperations` headings.

**Post-state:** Ratchet-pinned subsections document CRUD, `AppendSentence`, split/merge, sync pair, and #242 whitespace note on paragraph `Create`.

**Result:** PASS (1 test).