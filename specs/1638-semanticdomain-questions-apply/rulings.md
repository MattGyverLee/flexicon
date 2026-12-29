# Issue #1638 -- lex-lead ruling

## Question

Should `SemanticDomainOperations` override `ApplySyncableProperties` to apply
the aggregated `Questions` dict emitted by `GetSyncableProperties`?

## Diagnosis

- `GetSyncableProperties` exports `Questions` as `{ws_id: newline-joined text}`.
- `ICmSemanticDomain` has `QuestionsOS` (owning sequence), not a `Questions`
  multistring; `BaseOperations._apply_props_loop` silently skips the dict.
- `tests/test_ratchet_sync_completeness.py` documented the drop as
  `alias-apply-drop` pending a design ruling (#352 umbrella).
- `Duplicate` already rebuilds `QuestionsOS` per question with
  `ICmDomainQFactory` -- the apply path should mirror that structure.

## Ruling

| Item | Decision |
|------|----------|
| **API** | **GO** -- override `ApplySyncableProperties`; pop `Questions`, rebuild `QuestionsOS`, delegate other keys to `super()`. |
| **Shape** | Split each WS blob on `\n`; one `ICmDomainQ` per line index; set `Question` per resolved target WS handle. |
| **fill_gaps** | Skip `Questions` when `fill_gaps` and `QuestionsOS.Count > 0`. |
| **`.pyi`** | Add `ApplySyncableProperties` stub. |
| **Live** | **REQUIRED** -- round-trip `GetSyncableProperties` -> clear -> `ApplySyncableProperties` -> `GetQuestions` on `target_sandbox`. |
| **Scope** | Remove sync-completeness allowlist entries for `Questions`; no rename of the `Questions` sync key. |

**Verdict: APPROVED -- implement #1638.**