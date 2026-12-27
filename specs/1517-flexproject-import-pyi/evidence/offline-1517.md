# Offline evidence -- issue #1517

**Command:**

```
python -m pytest tests/test_issue1517_flexproject_import_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** N/A (ratchet does not touch `tests/live_status.json`; no LCM import)

**Pre-state:** `FLExProject.pyi` imported `AllomorphOperations` from `.Grammar`, `MediaOperations` / `FilterOperations` from `.TextsWords` (those modules do not exist).

**Post-state:** Stub imports from `.Lexicon.AllomorphOperations`, `.Shared.MediaOperations`, and `.Shared.FilterOperations`.

**Live LCM:** N/A per lex-lead ruling (typing-only).

**Result:** PASS (4 tests)