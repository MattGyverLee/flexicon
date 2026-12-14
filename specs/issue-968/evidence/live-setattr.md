# Live evidence: issue #968 (LCMObjectWrapper.__setattr__ write-through)

- Date: 2026-12-14, machine ltu-legion (live slot granted by chief of staff)
- Fixture: `sena3_sandbox` only (tempdir copy of `tests/fixtures/Sena 3 2026-06-09 1645.fwbackup`); no real project opened
- `tests/live_status.json`: `"run_mode": "live"`

## Command

```
$env:FLEXLIBS_REQUIRE_LIVE = "1"
python -m pytest tests/operations/test_issue968_wrapper_setattr_live.py -m requires_live_project -q -s -p no:cacheprovider
```

## Pre / post values read back from the LCM

The test creates a `MoMorphAdhocProhib` (adjacency=1, disabled=False), wraps
it as `AdhocProhibition`, assigns through the wrapper, then re-reads each
value from a freshly cast raw object (`cast_to_concrete(project.Object(hvo))`)
and from a new wrapper re-queried from `GetAllAdhocCoProhibitions()`.

| Check | Assignment | Pre | Post (raw LCM) | Post (fresh wrapper) |
|-------|-----------|-----|----------------|----------------------|
| 1. concrete-interface property | `w.Adjacency = 2` | 1 | 2 | 2 |
| 2. base-interface property | `w.Disabled = True` | False | True | True |
| 3. read-only LCM property | `w.Hvo = 1` | hvo | unchanged | -- raised `TypeError: property is read-only` |
| 4. unknown name (typo) | `w.Adjecency = 2` | -- | not on wrapper, not on LCM object | raised `AttributeError: Cannot set 'Adjecency': ...` |

In every case the name is absent from the wrapper's `__dict__` (no shadowing).
The prohibition is deleted in `finally:` and confirmed gone.

## Raw output

```
[EVIDENCE] Adjacency pre=1 post_raw=2 post_fresh_wrapper=2
[EVIDENCE] Disabled pre=False post_raw=True post_fresh_wrapper=True
[EVIDENCE] Hvo assignment raised TypeError: property is read-only
[EVIDENCE] typo assignment raised AttributeError: Cannot set 'Adjecency': neither 'AdhocProhibition' nor its wrapped LCM object has that attribute. To write an LCM property, use the operations class or set it on .lcm_object.
1 passed in 3.15s
```

## Result

PASS (live).
