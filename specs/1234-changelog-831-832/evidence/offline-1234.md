# Offline evidence -- issue #1234

**Command:**

```text
python -m pytest tests/test_issue1234_changelog_831_832_offline.py -m "not requires_live_project" -q
```

**run_mode:** N/A (docs-only change; no `requires_live_project` collection)

**Pre-state (main):** `CHANGELOG.md` contained `purpose-built methods are planned for 4.14.0` under the #831 deprecated bullet and `A helper that sets those fields is planned for 4.14.0` under the #832 fixed bullet.

**Post-state (branch):** Both bullets document the current contract without a 4.14.0 delivery promise; ratchet test passes.

**Result:** PASS (offline)