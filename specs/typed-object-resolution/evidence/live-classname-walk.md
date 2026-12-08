# Live ClassName walk (#908)

The de-risk step for decision 5: the concrete interface of every LCM class
is `"I" + ClassName` in `SIL.LCModel`, and "is a" by interface
assignability mirrors the model's class hierarchy.

- **Test:** `tests/operations/test_object_resolution_live.py`
  (`sena3_sandbox`: a fresh tempdir copy of the Sena 3 `.fwbackup`).
- **Command** (detached with `Start-Process`):

  ```
  $env:FLEXLIBS_REQUIRE_LIVE = "1"
  $env:OBJECT_RESOLUTION_WALK_OUT = "<path>\walk.json"
  python -m pytest tests/operations/test_object_resolution_live.py -m requires_live_project -v -s -p no:randomly -p no:cacheprovider
  ```

- **Finished:** 2026-12-07 23:11:30.
- **`tests/live_status.json`:** `"run_mode": "live"`.
- **Result line:** `2 passed in 16.39s`
- **Findings:** `live-classname-walk.json` in this folder.

## What the walk read back from the LCM

| Check | Result |
|---|---|
| Objects walked (`ObjectRepository.AllInstances()`) | 152,221 |
| Distinct ClassNames in Sena 3 | 91 |
| ClassNames with no `"I" + ClassName` interface | 0 |
| ClassNames whose objects do not cast to it | 0 |
| Casts that changed the reported ClassName | 0 |
| ClassNames whose interface is not an `ICmObject` | 0 |
| Model classes (metadata cache) | 193 |
| Model classes with no interface | 0 |
| Model classes where `is_a(class, base)` disagrees with the model | 0 |

`test_is_a_rejects_unrelated_and_sibling_classes` also passed live:
`PartOfSpeech` is a `CmPossibility`, `FsClosedFeature` is an `FsFeatDefn`,
`FsComplexFeature` is **not** an `FsClosedFeature`, `LexSense` is not a
`LexEntry`, `CmPossibility` is not a `PartOfSpeech`, and a tuple matches
any member.

## The exception list

`INTERFACE_EXCEPTIONS` in `Shared/object_resolution.py` stays **empty**: the
walk found no class name that is missing or uncastable. The old hand-kept
table in `lcm_casting` had 79 entries, and every one was `"I" + ClassName`.

## Runs that did not count

- 23:08: the walk itself raised, because the metadata cache throws
  `ArgumentException: CmObject has no base class` for the root class. That
  was a test bug, now handled.
- 23:10: every check came back clean, but the test's own sanity floor
  ("more than 100 ClassNames") was a guess; Sena 3 has 91. The floor is
  now 50.
