# Issue #1650 -- lex-lead ruling

## Question

Should `LexSenseOperations.SetGloss` and `SetDefinition` wrap user text
with `TsStringUtils.MakeString()` before `IMultiString.set_String`, like
`Create` on the same class and the #348 write-path standard?

## Diagnosis

- `Create` already uses `MakeString` before `Gloss.set_String`.
- `SetGloss` / `SetDefinition` passed raw Python `str` with comments
  claiming LCM builds the `ITsString` internally; other Operations classes
  standardized on explicit `MakeString` for multistring writes.
- Live tests call `SetGloss` with raw str today; behavior may appear to
  work via pythonnet coercion but is inconsistent with documented LCM
  write guidance (`API_ISSUES_CATEGORIZED.md` Category 8).

## Ruling

| Item | Decision |
|------|----------|
| **API** | **GO** -- keep signatures; fix write path only. |
| **Scope** | `SetGloss` and `SetDefinition` only (no getters / Create changes). |
| **Tests** | Offline ratchet on `MakeString` in both methods; live round-trip on `target_sandbox`. |
| **Live** | **REQUIRED** on a FLEx-capable runner; cron VM records FAIL: unverified if no CLR. |
| **Docs** | One-line CHANGELOG Fixed + FUNCTION_REFERENCE note on `SetGloss`. |

**Verdict: APPROVED -- implement #1650.**