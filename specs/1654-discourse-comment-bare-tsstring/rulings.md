# Issue #1654 -- lex-lead ruling

## Question

Should `DiscourseOperations.SetCellContent` / `GetCellContent` treat
`cell.Comment` as either an `IMultiString` or a bare `ITsString`, matching
the existing `Label` branch (issue #352 / #290)?

## Diagnosis

- `SetCellContent` already branches on `hasattr(cell.Label, "set_String")`
  and assigns via `_MakeTsString` for bare `ITsString` row labels.
- The `Comment` branch always called `.set_String`; `GetCellContent` only
  attempted `.get_String` and swallowed errors, so bare `ITsString` comments
  could not round-trip.
- Chart row callers may pass objects exposing `Comment` without multistring
  APIs; parity with `Label` is the house Category-8 pattern.

## Ruling

| Item | Decision |
|------|----------|
| **API** | **GO** -- no signature change; behaviour only. |
| **Scope** | `SetCellContent` / `GetCellContent` Comment branches only. |
| **Tests** | Offline AST ratchet + mocked round-trip; live optional on FLEx runner (`test_352` row-label live test unchanged). |
| **Live** | **REQUIRED** on a FLEx-capable runner when a concrete cell type with bare `Comment` is identified; cron VM may record FAIL: unverified. |
| **Docs** | One-line CHANGELOG + FUNCTION_REFERENCE note on Label/Comment shapes. |

**Verdict: APPROVED -- implement #1654.**