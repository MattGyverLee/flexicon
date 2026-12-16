# Live evidence: #994 (translation type resolution)

Date: 2026-12-16. Branch `fix-evidence-1003-1006`. Tracker: #1003.

## Offline gate (PASS)

```text
python -m pytest -m "not requires_live_project" -q
3634 passed, 1399 deselected in 53.82s
```

## Live command

```text
$env:FLEXLIBS_REQUIRE_LIVE = "1"
python -m pytest tests/operations/test_issue985_986_translations_live.py -m requires_live_project -q -s
```

Fixture: `target_sandbox` (`Target 2026-07-06 0218.fwbackup` restored to a tempdir).

`tests/live_status.json`: `"run_mode": "live"` (`run_timestamp`: 2026-12-16T19:27:47Z).

Result: **4 passed in 3.18s** (includes #985/#986 session test, new #994 name/abbrev test, #996 persistence test; persistence is out of #994 scope but shares the file).

**[PASS]** Translation type resolution on a live LCM: GUID match, `TypeName` / `TypeAbbrev` fallback, untyped-with-warning when nothing matches, and `strict_translation_types=True` rejects without mutating stored translations.

Target's first translation type (read from `TranslationTagsOA.PossibilitiesOS[0]`): GUID `80a0dddb-8b4b-4454-b872-88adec6f2aba`, name `Back translation`, abbrev `BT`.

## Values read back from the LCM (re-query by example HVO after each Apply)

### `test_translation_guid_and_untyped_text` (#994 strict / unknown-GUID paths)

| Step | Translation rows on example (text, TypeRA GUID) |
|------|--------------------------------------------------|
| Pre (new example) | `{}` |
| After apply with known `TypeRA` + untyped row | `...0001`: `typed`, `80a0dddb-...`; `...0002`: `untyped`, `None` |
| After apply with unknown `TypeRA` `...00ff` (non-strict) | `...0001`: `retyped?`, `None` (text kept, type cleared); `...0002` unchanged |
| After `strict_translation_types=True` with unknown `TypeRA` (raised) | Same as previous row (**no change** — re-read matched pre-raise state) |

Strict raise message (not written to LCM): `Translation type a0985986-0000-4000-8000-0000000000ff is not in this project's translation types...`

### `test_translation_type_resolve_by_name_and_abbrev` (#994 label fallback)

| Step | Translation rows (text, TypeRA GUID) |
|------|--------------------------------------|
| Pre | `{}` |
| After apply: unknown `TypeRA` + `TypeName` = `Back translation` | `a0985994-...0001`: `by-name`, `80a0dddb-...` |
| After apply: unknown `TypeRA` + `TypeAbbrev` = `BT` | `a0985994-...0002`: `by-abbrev`, `80a0dddb-...` |
| After apply: unknown `TypeRA` + bogus `TypeName` | `a0985994-...0003`: `orphan-label`, `None` (untyped; logger warns) |