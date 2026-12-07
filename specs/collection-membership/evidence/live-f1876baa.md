# Live check: Grammar and Notebook (#897, #898)

- **Commit:** `f1876baa` (Grammar migration #897 at `6200af29`, Notebook
  migration #898 at `f1876baa`; includes everything verified in
  `live-36462e5f.md`). Run from a clean `git archive f1876baa` export with
  the gitignored golden backups copied into `tests/fixtures/`, detached
  with `Start-Process`.
- **Command:** same as the baseline (`FLEXLIBS_REQUIRE_LIVE=1`,
  `python -m pytest -m requires_live_project -q -rfEs -p no:randomly
  -p no:cacheprovider --junitxml=<...>`).
- **Started / finished:** 2026-12-07 14:41:58 / 15:05:59 (1412.44 s).
- **`tests/live_status.json`:** `"run_mode": "live"`.
- **Result line:** `24 failed, 1267 passed, 41 skipped, 3956 deselected,
  2 xfailed, 59 warnings, 5 subtests passed in 1412.44s`
- **junit:** `live-f1876baa.junit.xml` in this folder.

## Comparison with `live-baseline.junit.xml` (test by test)

- New failures: **none**. The 24 failing tests are exactly the 24 listed in
  `live-baseline.md`.
- Fixed: none.
- Tests only in this run (4, all pass): the per-kind Members gates from #894.
- Tests only in the baseline: none.

An earlier attempt on `9d4e8875` (f1876baa plus an evidence-only commit) is
void: its export lacked the gitignored `.fwbackup` fixtures, so 757 live
tests errored at sandbox setup. It says nothing about the code.
