# Live evidence: #995 (CompareTo flags GUID-only translation drift)

Date: 2026-12-16. Branch `fix-evidence-1003-1006`. Tracker: #1006.

## Offline gate (PASS)

```text
python -m pytest tests/operations/test_issue995_example_compareto_offline.py -m "not requires_live_project" -q
4 passed in 0.82s
```

(Full repo offline gate: `python -m pytest -m "not requires_live_project" -q` — 3634 passed.)

## Live command

```text
$env:FLEXLIBS_REQUIRE_LIVE = "1"
python -m pytest tests/operations/test_issue995_example_compareto_live.py -m requires_live_project -q -s
```

Fixture: `target_sandbox` (`Target 2026-07-06 0218.fwbackup`).

`tests/live_status.json`: `"run_mode": "live"`.

Result: **1 passed in 3.18s** (same live session as #994 evidence run).

**[PASS]** `ExampleOperations.CompareTo` treats two examples as different when their translation rows match in text and type but differ only by translation GUID, and surfaces `__guid_only_keys__` = `TranslationsOC`.

## Values read back from the LCM (examples re-fetched by HVO before CompareTo)

Translation type on Target: `80a0dddb-8b4b-4454-b872-88adec6f2aba` (`Back translation` / `BT`).

| Object | Pre-state translations `(text, type GUID)` |
|--------|---------------------------------------------|
| `ex_a` | `a0985995-...0001`: (`TEST_995_compare`, `80a0dddb-...`) |
| `ex_b` | `a0985995-...0002`: (`TEST_995_compare`, `80a0dddb-...`) |

| Post-state (CompareTo output, no further LCM writes) | Value |
|-----------------------------------------------------|-------|
| `is_diff` | `True` |
| `__guid_only_keys__` | `('TranslationsOC',)` |
| `TranslationsOC` GUIDs compared | `...0001` vs `...0002` (text `TEST_995_compare`, same `TypeRA`, on both sides) |
| Vernacular `Example` field | differs (`TEST_995_a` vs `TEST_995_b`) — expected; translation GUID-only flag is independent |