# Offline evidence: #1012 sync → compare remap forwarding

## Command

```bash
python3 -m pytest flexicon/sync/tests/test_issue1012_sync_compare_remap_offline.py flexicon/sync/tests/test_merge_ops_translation_guid_remap.py -m "not requires_live_project" -q
```

## run_mode

Cloud agent (no FieldWorks): offline unittest only; `tests/live_status.json` not updated (no live suite run).

## Result

**[PASS]** — see pytest exit line in commit message / CI.

## Live

**FAIL: unverified** on cloud agent (no LCM). Existing live proof for Apply remaps: `specs/1012-translation-guid-replacement/evidence/live-1012.md`.