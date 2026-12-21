# Issue #1112 -- offline evidence

## Command

```
python3 -m unittest tests.test_issue1112_api_issues_941_ws_map_offline -v
```

## Result

PASS (1 test). `run_mode`: N/A (docs-only ratchet).

## Pre-state

`docs/API_ISSUES_CATEGORIZED.md` **#941 / #952** `ws_map` bullet ended with
`HierarchicalImporter` does not pass one yet.

## Post-state

Same section documents `import_with_dependencies` / `import_related` forwarding (#929 / #1062).