# Decision 02: Typed object resolution

Status: grilled 2026-12-07 (rounds 1–2, all recommendations accepted). Backlog candidate #2.

## Problem
There are 108 private `__ResolveX` / `__GetXObject` methods in about 50 Operations files. They disagree on:
- which inputs they accept (GUID or not);
- how they check type (`ClassName`, a try-cast, or no check at all).

`lcm_casting` has a hand-kept ClassName → interface table, and an entry gets added after each live failure (e.g. #836 CmMedia). The `IFsClosedFeature` guard sweep (#850–#870) is this bug.

## Decisions
1. **Scope.** One module, plus migrating all 108 private resolvers and the `BaseOperations` helpers `_GetObject`, `_UnwrapLcm`, `_UnwrapLcmObject`, `_GetTypedOwner` and `_GetTypedElements`. One branch, one commit per domain folder.
2. **Input.** Every resolve call accepts an LCM object, a flexicon wrapper, an HVO (int), or a GUID (str or `System.Guid`).
3. **Errors.**
   - A wrong type, an unknown HVO or an unknown GUID, or a deleted/invalid object (`IsValidObject is False`), raises `FP_ParameterError`.
   - `None` raises unless `allow_none=True`, in which case it returns `None`.
4. **Expected type.** Given as an LCM class name, or a tuple of names. The match is **subclass-aware** ("is a"), not exact `ClassName` equality. A `PartOfSpeech` satisfies `CmPossibility`; a complex feature fails `FsClosedFeature`.
5. **Cast table.**
   - The interface comes from the class name: `"I" + ClassName` in `SIL.LCModel`.
   - A hand-written exception list stays only for class names that the live walk proves missing or uncastable, each with a one-line reason. Entries are not chosen by judgement.
   - A live test walks every ClassName in Sena 3 and asserts each one resolves to an interface. **This is the biggest risk, so prove it first.**
6. **Location.**
   - `flexicon/code/Shared/object_resolution.py`, with no dependency on `BaseOperations` or `FLExProject`.
   - Public function: `resolve(x, expected, repo, allow_none=False)`. HVO and GUID lookups go through the injected `repo` (the project's ServiceLocator live, a fake offline).
   - `BaseOperations` gets a thin `self._Resolve(x, expected, allow_none=False)`.
   - `_GetObject` is deleted; its callers use `_Resolve(x, "CmObject")`.
7. **`cast_to_concrete`.** It stays **public and total**, exactly as documented: it never raises and returns the object unchanged when unrecognised. It is rebuilt on the module's ClassName lookup. `_GetTypedOwner` and `_GetTypedElements` stay as thin cast-only helpers on the module.
8. **Unwrapping.** A single `unwrap()` in `object_resolution` replaces `_UnwrapLcm`, `_UnwrapLcmObject`, and the private unwrapping inside `Shared/collection_membership.py` (`Members`, from decision 01), which now imports it.
9. **Stale objects.** `_ValidateParam` keeps its own `IsValidObject` check for callers that only validate.

## Tests
- **Offline:** table-driven tests through `resolve` / `_Resolve`, using fake objects, a fake repo and a fake interface lookup.
- **Live:** the walk over every ClassName in Sena 3.
- **Delete:** the per-issue source-grep ratchets for resolvers and casts. Their live gates stay.
- **AST contract:** fails on any new private `__Resolve*` / `__Get*Object` method, or any direct `cast_to_concrete(` / `I<Name>(x)` interface cast outside the module, except entries on an allowlist (each with a one-line reason).
- **Gate:** no new failures against a fresh live baseline taken on current `main` (44dfe498 or later). Offline is 0 failures on main.

## Public behaviour
- Public methods that silently accepted a wrong type now raise `FP_ParameterError`.
- Some methods now also accept GUIDs.
- Both go under "Changed" in `CHANGELOG.md` (Unreleased, targets 4.14.0) as bug fixes, not as a breaking change.
- No other signature or return changes.

## Commit order
1. Inventory of every resolver site, plus a fresh live baseline on current main.
2. The class-name-derived interface lookup, plus the live ClassName walk (de-risk first).
3. The `object_resolution` module and its offline tests.
4. The `BaseOperations` helpers onto the module; `Members` switches to `unwrap()`.
5. One commit per domain folder: Lexicon, Grammar, Notebook, Lists, TextsWords, Discourse, then the rest.
6. Add the AST contract and delete the grep ratchets.
7. A live rerun compared with the baseline, plus the CHANGELOG entry.

## GitHub authority (pre-approved by the user)
On branch `arch/typed-object-resolution`, the build may:
- file the tickets as issues (`enhancement` + `ready-for-agent`, with blocked-by links);
- close each issue once its live check passes;
- push the branch through the normal pre-push gate (never `--no-verify` or `FLEXICON_SKIP_OFFLINE_GATE`);
- open one PR, ready for review.

It may **not merge**. Merging needs a separate yes from the user.

## Glossary additions
- **resolve / resolver**
- **concrete interface**
- **cast**
- **wrapper**: the `LCMObjectWrapper` / `PythonicWrapper` object only, never "a missing Operations method".

## Out of scope
- The feature-system consolidation (candidate #3). Don't restructure the feature files beyond swapping their resolvers.
- Syncable properties (candidate #4).
- The possibility-item hierarchy (candidate #5).
- The `IFsClosedFeature` guards that catch the wrong exception type (noted in #905). They fall under resolve here only where the guard *is* a resolver; otherwise they belong to #3.

## Known risks
- The `.fwbackup` fixtures are gitignored. Copy them from the main checkout's `tests/fixtures/` into the worktree, and into any export used for a detached run.
- Run long live suites detached, poll the log files, and never run two live suites at once.
- Exit-58 crashes have happened during attached live runs.
- Some test fakes may lack the attributes the new module reads (see #1's `ToHvoArray` lesson).
