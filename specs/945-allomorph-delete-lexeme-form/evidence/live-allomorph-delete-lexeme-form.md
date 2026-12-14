# Live verification evidence -- PR #945

`AllomorphOperations.Delete` on an entry's lexeme form that has alternates
removed the first alternate from `AlternateFormsOS` (which deletes it) and
then assigned it to `LexemeFormOA`, which raised
`LcmObjectDeletedException`. The fix assigns the alternate while it is
still owned by `AlternateFormsOS`; LCM moves it into the lexeme form and
deletes the old lexeme form.

## Project

`target_sandbox` only: a fresh tempdir copy of
`tests/fixtures/Target 2026-07-06 0218.fwbackup` (copied from the main
checkout; the file is git-ignored). The real Target and Sena 3 projects were
not opened or written.

Environment: Windows 11, Python 3.14.5, FieldWorks 9. Branch head at the time
of the run: `2bc47fec`.

## Command

```
$env:FLEXLIBS_REQUIRE_LIVE = "1"
python -m pytest tests/operations/test_allomorph_delete_lexeme_form_live.py -m requires_live_project -q
```

(Bash-tool equivalent used: `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest
tests/operations/test_allomorph_delete_lexeme_form_live.py -m
requires_live_project -q -p no:cacheprovider`.)

## `run_mode`

`tests/live_status.json` -> `"run_mode": "live"` after the final (fixed)
run, with `Allomorph.delete` status `pass`.

## Pre-state and post-state (read back from the LCM)

Same steps as the test (entry `TEST_walk`, stem; alternates `TEST_walked`,
`TEST_walking`), run in a throwaway print-only test against a fresh
`target_sandbox`. The post-state was read by re-fetching the entry with
`project.Object(hvo)`, not from the objects passed in. Hvos are specific to
that sandbox.

| | Lexeme form (hvo, form) | AlternateFormsOS | Old lexeme form `IsValidObject` |
|---|---|---|---|
| Pre  | 10443, `TEST_walk` | [(10445, `TEST_walked`), (10446, `TEST_walking`)] | True |
| Post | 10445, `TEST_walked` | [(10446, `TEST_walking`)] | False |

The first alternate became the lexeme form and kept its hvo, so it was moved
rather than copied. The old lexeme form was deleted, not orphaned.

## Negative control

With `owner.AlternateFormsOS.RemoveAt(0)` put back before the assignment
(the pre-fix code), the same live test failed:

```
E   SIL.LCModel.LcmObjectDeletedException: Using deleted object: 651c14ea-d29f-4804-b54c-21cb2b4cce06.
E      at SIL.LCModel.DomainImpl.LexEntry.SetLexemeFormOA(IMoForm val, Boolean forDeleteObj)
1 failed in 2.09s
```

The transaction rolled back. The source file was then restored with
`git checkout` and the test rerun.

## Result

```
1 passed in 2.00s
```

[PASS] live, fixed code. [FAIL] as expected with the bug put back.
