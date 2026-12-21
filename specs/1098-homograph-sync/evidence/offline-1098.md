# Offline verification -- issue #1098 homograph NOT_COPIED rollup

## Command

```bash
python3 -m unittest tests.test_issue1098_homograph_sync_offline tests.test_issue1086_variant_homograph_merge_offline -v
python3 -m unittest flexicon.sync.tests.test_diff_lexentry_homograph_not_modified_1096 flexicon.sync.tests.test_merge_ops_lexentry_homograph_compare_1096 -v
```

## run_mode

`mock` (no `tests/live_status.json` write; cloud agent has no LCM)

## Result

PASS -- offline unittest modules collected and assertions satisfied.

## Live

**FAIL: unverified** -- FieldWorks / `clr` not available on cloud VM.