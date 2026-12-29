# Issue #1640 -- lex-lead ruling

## Question

Should `SemanticDomainOperations` expose `SetQuestions` as the write
symmetric to `GetQuestions`?

## Diagnosis

- `GetQuestions` aggregates `QuestionsOS` (`ICmDomainQ.Question` per line).
- `Duplicate` and `GetSyncableProperties` already read/write that structure;
  there is no public setter for direct edits after `Create` (#352 umbrella).
- Raw `ICmDomainQFactory` / `QuestionsOS` manipulation is the only workaround.

## Ruling

| Item | Decision |
|------|----------|
| **API** | **GO** -- `SetQuestions(domain, questions, wsHandle=None)` with standard write guards. |
| **Shape** | Split `questions` on `\n` (skip empty lines); one `ICmDomainQ` per index; set `Question` for the resolved WS handle only. |
| **Shorten** | When fewer lines than `QuestionsOS.Count`, clear the target WS on trailing items (preserve other WS). |
| **`.pyi`** | Add `SetQuestions` stub. |
| **Live** | **REQUIRED** -- `SetQuestions` then re-query `GetQuestions` on `target_sandbox`. |
| **Scope** | No change to sync export key names or #1638 apply path. |

**Verdict: APPROVED -- implement #1640.**