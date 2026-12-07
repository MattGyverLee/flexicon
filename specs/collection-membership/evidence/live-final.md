# Final live check: the finished branch (#904)

- **Commit:** `60bb2a53`: every ticket #893-#903, the code-review fixes
  (`3f9abea2`) and the AnalysesRS fake fix. Run from a clean `git archive`
  export with the golden backups copied into `tests/fixtures/`, detached
  with `Start-Process`.
- **Command:** same as the baseline (`FLEXLIBS_REQUIRE_LIVE=1`,
  `python -m pytest -m requires_live_project -q -rfEs -p no:randomly
  -p no:cacheprovider --junitxml=<...>`).
- **Started / finished:** 2026-12-07 15:57:49 / 16:18:12 (1197.62 s).
- **`tests/live_status.json`:** `"run_mode": "live"`.
- **junit:** `live-final.junit.xml` in this folder.

## Counts against the baseline

| run | failed | passed | skipped | errors | xfailed |
|---|---|---|---|---|---|
| baseline (`c89f6b65`) | 24 | 1263 | 41 | 0 | 2 |
| final (`60bb2a53`) | 24 | 1267 | 41 | 0 | 2 |

The 4 extra passes are the per-kind Members gates (#894):
`TestMembersLiveOwningSequence`, `TestMembersLiveOwningCollection`,
`TestMembersLiveReferenceSequence` and `TestMembersLiveReferenceCollection`
in `test_collection_membership_live.py`.

## Tests whose outcome changed

- New failures: **none**. The 24 failing tests are exactly the 24 listed in
  `live-baseline.md`, all failing on unchanged code.
- Fixed: none. No test passed in the baseline and fails now.
- Only in the baseline: none.

## Runs that did not count

- `60bb2a53`, first attempt (15:35-15:57): 26 failed, 1263 passed, 43
  skipped. It overlapped another agent's full live suite, which ran until
  15:53 against the same sandbox projects. Two persistence probes failed,
  `test_issue242_whitespace_probe::test_p4_inmemory_vs_ondisk_persistence`
  and `test_issue243_closeproject_probe::test_p9_iundostackmanager_detector`:
  data written before close+reopen was missing ("0/25 entries persisted").
  Neither touches collection membership, and both pass in the rerun above.
- `37c11839`: 3 new ReplaceAnalysis failures caused by a test fake, fixed in
  `60bb2a53` (see `live-37c11839.md`).
- `9d4e8875`: void, because the export lacked the fixtures (see `live-f1876baa.md`).

## Per-batch coverage

#899-#902 (Lists, TextsWords, Discourse, rest) and #903 (contract) were
first run live together in `37c11839`, and they are clean in this run.
