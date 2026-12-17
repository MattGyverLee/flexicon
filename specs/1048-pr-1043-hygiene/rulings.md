# Issue #1048 -- lex-lead ruling

**Date:** 2026-12-17  
**Issue:** #1048 (P3) -- PR #1043 hygiene (shared translation-row helper, newlines, live evidence)

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#998 has PR #1025)
- Selected **#1048** (P3, no open PR; author MattGyverLee)

## RULING (binding)

1. Move translation row equality (modulo per-row ``Guid``) to
   ``flexicon.code.Shared.compare_to.translation_rows_equal_modulo_guid``;
   ``ExampleOperations.CompareTo`` and ``DiffEngine._compare_objects`` call it.
   Drop the ``ExampleOperations`` import from ``flexicon/sync/diff.py``.
2. Ensure a final newline on the #1012/#1019 test and evidence files and on
   the #1012 sync translation-guid unit tests listed in #1048.
3. Remove unused ``G_CLASH`` from ``test_issue1012_translation_guid_replacement_live.py``.
4. In ``specs/1012-translation-guid-replacement/evidence/live-1012.md``, use
   literal fixture GUID strings from the live test (not angle-bracket placeholders).

**Out of scope:** Re-running live LCM tests on this cloud agent; behaviour unchanged.

## Verification plan

- Offline: ``python -m pytest flexicon/sync/tests/test_diff_translation_guid_remap.py tests/operations/test_issue995_example_compareto_offline.py tests/operations/test_issue1012_translation_guid_replacement_offline.py -q``
- Live: N/A (refactor + docs only)
- Evidence: ``specs/1048-pr-1043-hygiene/evidence/live-1048.md``