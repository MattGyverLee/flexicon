# Live evidence: #971 copy_properties MorphTypeRA via ApplySyncableProperties

## Command

```powershell
cd C:\Users\thoua\.paseo\worktrees\2yrnx8yu\fix-987-971
$env:FLEXLIBS_REQUIRE_LIVE = "1"
python -m pytest tests/operations/test_issue971_copy_properties_morphtype_live.py -m requires_live_project -q -s
```

## run_mode

`tests/live_status.json`: `"run_mode": "live"`.

## Project

`target_sandbox` only.

## Readback

Prefix allomorph `MorphTypeRA` + `IsAbstract` before: `(kguidMorphPrefix, False)`.  
After `MergeOperations.copy_properties` from suffix+abstract source: `(kguidMorphSuffix, True)` re-read from LCM.

## Result

**[PASS]** 1 passed (2 passed total with #987 in one session).