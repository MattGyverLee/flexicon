# Offline evidence -- issue #1515

**Command:**

```
python -m pytest tests/test_issue1515_flexproject_reversal_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** N/A (ratchet does not touch `tests/live_status.json`; no LCM import)

**Pre-state:** `FLExProject.pyi` imported `.Lexicon.ReversalOperations` (module does not exist); typed `ReversalIndexes` / `ReversalEntries` / phantom `Reversal` as `ReversalOperations`.

**Post-state:** Stub imports `ReversalIndexOperations` / `ReversalIndexEntryOperations`; accessors typed to match runtime; `Reversal` removed from stub.

**Live LCM:** N/A per lex-lead ruling (typing-only).

**Result:** PASS (4 tests)