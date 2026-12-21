# Issue #1253 -- offline evidence

## Command

```text
python -m pytest tests/test_issue1253_function_reference_pronunciation_icmmedia_ratchet.py -m "not requires_live_project" -q
```

## run_mode

Not applicable (no `tests/live_status.json` write path for doc-only ratchet).

## Pre-state (main)

`docs/FUNCTION_REFERENCE.md` Phase 8 listed `GetMediaFiles` / `AddMediaFile` /
`RemoveMediaFile` with **Replaces** lines only — no `ICmMedia` return or
parameter contract (#828).

## Post-state

Same file documents `ICmMedia` returns, `ICmMediaFactory`/`MediaFileRA` on
`AddMediaFile`, and `RemoveMediaFile` acceptors; introductory #828 note points
to `MIGRATION_GUIDE.md`.

## Result

**PASS** — ratchet test green (see pytest output in CI / local run).