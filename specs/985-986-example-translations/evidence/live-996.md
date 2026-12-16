# Live evidence: #996 (example translations persist after save and reopen)

Date: 2026-12-16. Branch `fix-996-1`.

## Command

```
$env:FLEXLIBS_REQUIRE_LIVE = "1"
python -m pytest tests/operations/test_issue985_986_translations_live.py -m requires_live_project -q -s
```

Fixture: `target_sandbox_path` (tempdir restore of `Target 2026-07-06 0218.fwbackup`,
`undoable=False`, test-owned open/close/reopen cycle). `tests/live_status.json`:
`"run_mode": "live"`.

Result: **2 passed in 2.52s** (original #985/#986 session test plus new #996 persistence test).

**[PASS]** Translation GUID, typed text/type, and untyped text survive `CloseProject()` and a fresh reopen.

## Values read back from the LCM (example re-fetched by GUID after reopen)

Translation GUIDs: `a0985986-0000-4000-8000-000000000001` (typed),
`a0985986-0000-4000-8000-000000000002` (untyped). Type GUID:
`80a0dddb-8b4b-4454-b872-88adec6f2aba`.

| Step | Translations on the example (text, type) |
|---|---|
| Pre-close (same session, after Apply) | `...0001`: "typed", type `80a0dddb-...`; `...0002`: "untyped", TypeRA None |
| After CloseProject + reopen (new FLExProject, read-only) | `...0001`: "typed", type `80a0dddb-...`; `...0002`: "untyped", TypeRA None |

HVOs are not stable across reopen (e.g. 10446 -> 6257 for `...0001`); assertions use GUID, text, and type only.