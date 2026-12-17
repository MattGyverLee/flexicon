# Issue #1050 -- lex-lead ruling

**Date:** 2026-12-17  
**HEAD:** fix/1050-translation-guid-tls-doc from origin/main

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#998 has PR #1025)
- Selected **P3 #1050**: document thread-local semantics for
  `ExampleOperations.GetLastTranslationGuidReplacements` (follow-up from
  PR #1049 review). Refs **#1047**.

Untrusted open issues ignored per automation policy.

## RULING (binding)

**Problem:** Remap state moved to `threading.local()` (#1047). Callers on the
same `ExampleOperations` instance who read remaps from a thread other than the
one that ran `ApplySyncableProperties` see `{}`. CHANGELOG mentioned
thread-local for concurrency only; the docstring was silent on read thread.

**Fix for this PR (docs + ratchet only):**

1. Expand `GetLastTranslationGuidReplacements` docstring: state is per-thread;
   only the apply thread (or a thread that later applies on this instance) sees
   remaps; other threads get `{}`. Point merge consumers at
   `TakeLastTranslationGuidReplacements` / sync merger APIs.
2. One sentence in `[Unreleased]` CHANGELOG under the #1012/#1047 bullet: cross-thread
   `GetLast` returns `{}`.
3. Offline ratchet: apply on thread A, `GetLast` on thread B → `{}`; apply and
   read on same thread → non-empty when remap occurred.

**Out of scope:** #1051 (importer `sync_engine` opt-in design), #1052 (broader
test/evidence hardening for #1046/#1047).

**Verification:**

- Offline: `python -m pytest tests/operations/test_issue1050_translation_guid_tls_doc_offline.py -m "not requires_live_project" -q`
- Live: **N/A** (documentation only)