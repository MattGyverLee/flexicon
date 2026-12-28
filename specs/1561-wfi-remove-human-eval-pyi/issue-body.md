## Problem

`WfiAnalysisOperations.RemoveAllHumanEvaluations` returns an `int` count of
human evaluations removed at runtime, but
`flexicon/code/TextsWords/WfiAnalysisOperations.pyi` annotates the method as
`-> None`. Pyright/mypy therefore reject assigning or printing the return
value even though the implementation and docstring document the int contract
(issue #582 recipe).

## Evidence (main, 2026-12-28)

- Runtime: `WfiAnalysisOperations.py` ends with
  `return before - _human_evaluation_count()`.
- Stub: `RemoveAllHumanEvaluations(...) -> None: ...`

## Acceptance

- `.pyi` return annotation is `int`.
- Offline ratchet pins the corrected annotation.
- Minimal `[Unreleased]` **Fixed** `CHANGELOG.md` entry.

Live LCM: N/A (typing-only).