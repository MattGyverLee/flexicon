# Issue #1212 -- offline evidence

## Command

```
python -m unittest tests.test_issue1212_migration_926_owned_create_offline -v
```

## run_mode

N/A (docs-only change; no `requires_live_project` tests run)

## Result

PASS (1 test)

## Notes

Migration section appended to `docs/MIGRATION_GUIDE.md` per
`specs/1212-migration-926-owned-create/rulings.md`. Live LCM verification not
applicable.