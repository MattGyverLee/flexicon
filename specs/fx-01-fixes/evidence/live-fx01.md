# Live LCM evidence -- fx-01-fixes (Transaction in undoable mode, Phonemes.Create code, FieldWorks-not-found error)

**Date:** 2026-12-11. **FieldWorks:** 9.3.10 (`FLEXICON_FW_DIR=C:\Program Files\SIL\FieldWorks 9`).
**Project:** a throwaway blank project created in a temp directory with
`LcmCache.CreateCacheWithNewBlankLangProj` (see `_create_blank_project` in the test file); deleted afterwards.

## Command

```powershell
$env:FLEXICON_FW_DIR = 'C:\Program Files\SIL\FieldWorks 9'
$env:FLEXLIBS_REQUIRE_LIVE = "1"
python -m pytest tests/operations/test_fx01_transaction_phoneme_live.py -m requires_live_project -q -p no:cacheprovider
```

`tests/live_status.json`: `"run_mode": "live"`.

## Result

7 passed. With the three source fixes stashed, the same file gives 7 failed (the fixes are what the tests exercise).

| Test | Pre-state read back | Post-state read back |
|------|---------------------|----------------------|
| `Transaction()` clean exit (undoable) | description = project name, `UndoableSequenceCount` = n | description = "fx01 committed", count = n+1, `CurrentDepth` 0; `Undo()` restores the old description |
| `Transaction()` exception (undoable) | description = project name | `RuntimeError` re-raised, description unchanged, count unchanged, `CurrentDepth` 0 |
| nested `Transaction()` + exception in outer | description = project name | description unchanged, `CurrentDepth` 0 |
| `Phonemes.Create("t")` (undoable and non-undoable) | no phoneme | `CodesOS` read from the LCM = `["t"]`, no `***` placeholder |
| `Create("p")` then `AddCode("pʰ")` | -- | codes = `["p", "pʰ"]` |

Before the fix a raw write inside `with project.Transaction(...)` in undoable mode raised
`InvalidOperationException: Not in the right state to register a change`.

Also run live: `tests/operations/test_phonemes.py` (15 passed after updating two tests that pinned the old
"Create leaves no code" contract). That file's fixture opens the first of `Sena 3`, `Test`, `SampleLexicon`
it finds, which on this machine is the Sena 3 sample project.

PASS
