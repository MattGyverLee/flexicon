# Spec: typed object resolution

Source: [decision 02](../../docs/decisions/02-typed-object-resolution.md)
(backlog candidate 2, grilled and accepted 2026-12-07). Vocabulary:
[`GLOSSARY.md`](../../GLOSSARY.md) (**resolve / resolver**, **concrete
interface**, **cast**, **wrapper**, **HVO**). Precedent for structure,
inventory, evidence and AST contract: decision 01 and
`specs/collection-membership/`.

## Problem Statement

A flexicon caller hands an Operations method "the thing": an LCM object it
got from a collection, a wrapper it got from `GetAll()`, an HVO it stored, or
a GUID it read from a file. Whether that works depends on which of 110
private resolvers the method happens to use. Some accept GUIDs, most do not.
Some check the type by `ClassName`, some by a try-cast, about half not at
all, so a sense passed where an entry belongs is silently accepted and fails
later with a raw `AttributeError`, or quietly does the wrong thing. Results
come back through `cast_to_concrete`, whose ClassName → interface table is
kept by hand: every class nobody registered yet comes back as a bare
`ICmObject`, and an entry is added only after a live failure (#836 CmMedia,
the "register feature-structure owner classes" commit). The `IFsClosedFeature`
guard sweep (#850–#870) is the same bug, fixed one method at a time.

## Solution

One module, `Shared/object_resolution.py`, **resolves** every object argument
the same way: it accepts an LCM object, a wrapper, an HVO or a GUID; checks
that the object **is a** member of the expected class (subclass-aware);
rejects deleted objects, unknown HVOs/GUIDs and wrong types with
`FP_ParameterError`; and returns it **cast** to its **concrete interface**.
The interface is derived from the class name (`"I" + ClassName`), not kept
by hand, and a live test walks every ClassName in Sena 3 to prove it. Every
private resolver and the `BaseOperations` unwrap/cast helpers move onto it,
and an AST contract keeps new ones from appearing.

## User Stories

1. As a script author, I want to pass an LCM object, a wrapper, an HVO or a
   GUID to any Operations method that takes an object, so that I do not need
   to know which input each method happens to support.
2. As a script author, I want a GUID string read from an export file to work
   wherever an HVO works, so that I can address objects across sessions.
3. As a script author, I want a `System.Guid` to work the same as its string
   form, so that GUIDs taken from LCM objects round-trip.
4. As a script author, I want passing a sense where an entry is expected to
   raise `FP_ParameterError` naming the expected and actual class, so that my
   mistake surfaces at the call, not three lines later as an `AttributeError`.
5. As a script author, I want a part of speech to be accepted wherever a
   possibility is expected, so that subclass objects are not rejected by an
   exact-name check.
6. As a script author, I want a complex feature passed where a closed feature
   is expected to be rejected with `FP_ParameterError`, so that feature-system
   methods never act on the wrong kind of feature.
7. As a script author, I want an HVO or GUID that names no object to raise
   `FP_ParameterError`, so that a stale reference is reported, not
   dereferenced.
8. As a script author, I want a deleted object (`IsValidObject` False) to be
   rejected with `FP_ParameterError`, so that I never write through a torn-down
   reference.
9. As a script author, I want `None` to be rejected unless the method
   documents it as optional, so that a missing argument is not mistaken for
   "clear the field".
10. As a script author, I want methods whose argument is genuinely optional to
    keep accepting `None`, so that "clear this reference" still works.
11. As a script author, I want the objects flexicon returns to expose every
    property of their class, so that I never meet `'ICmObject' object has no
    attribute ...` on a result.
12. As a script author, I want `cast_to_concrete` to keep working exactly as
    documented (total, never raising), so that my direct-LCM code does not
    change.
13. As a script author, I want `cast_to_concrete` to recognise every LCM
    class, so that a class nobody registered by hand is still cast.
14. As a script author, I want wrappers from `GetAll()` to round-trip into any
    method, so that I can pass results straight back.
15. As a flexicon maintainer, I want one resolver instead of 110, so that a
    fix to resolution lands once and applies everywhere.
16. As a flexicon maintainer, I want the ClassName → interface lookup to be
    derived, not hand-kept, so that a new class needs no table edit and no
    live failure to discover.
17. As a flexicon maintainer, I want any exception to the `"I" + ClassName`
    rule to be listed with a one-line reason proven by the live walk, so that
    the list cannot grow by guesswork.
18. As a flexicon maintainer, I want a live test that walks every ClassName in
    Sena 3 and proves each resolves to an interface, so that the derived
    lookup's biggest risk is checked against real data.
19. As a flexicon maintainer, I want `resolve` to take its object repository
    and interface lookup as parameters, so that it is tested offline with
    fakes and needs no `FLExProject` or `BaseOperations`.
20. As a flexicon maintainer, I want one `unwrap()` used by resolution and by
    `Members`, so that wrapper handling cannot drift between the two modules.
21. As a flexicon maintainer, I want an AST contract that fails on a new
    private `__Resolve*` / `__Get*Object` method or a direct
    `cast_to_concrete(` / `I<Name>(x)` cast outside the module, so that the
    duplication does not come back.
22. As a flexicon maintainer, I want the contract's allowlist to carry one
    reason per entry and to fail on stale entries, so that exceptions stay
    honest.
23. As a flexicon maintainer, I want the per-issue source-grep ratchets for
    resolvers and casts replaced by that contract, while their live gates
    stay, so that the behaviour stays covered without brittle text searches.
24. As a flexicon maintainer, I want a checked-in inventory of every resolver,
    helper call and cast, so that progress per domain folder is measurable.
25. As a flexicon maintainer, I want the live suite compared with a fresh
    baseline test by test, so that the migration provably adds no failure.
26. As a release manager, I want the newly raised wrong-type errors and the
    new GUID support recorded under "Changed" in the 4.14.0 changelog as bug
    fixes, so that users know what changed.
27. As a feature-system maintainer (candidate 3), I want the feature files
    touched only where their resolvers are swapped, so that the later
    consolidation starts from the same structure.

## Implementation Decisions

- **Module.** `Shared/object_resolution.py`, depending on neither
  `BaseOperations` nor `FLExProject`. Its interface:
  - `resolve(x, expected, repo, allow_none=False)`: the one resolver.
    `expected` is an LCM class name or a tuple of names. `repo` provides
    `GetObject(hvo_or_guid)`; live it is the project's `ServiceLocator`.
    Returns the object cast to its concrete interface.
  - `unwrap(x)`: the raw LCM object behind a wrapper, anything else
    unchanged; never raises.
  - The ClassName → concrete interface lookup: `"I" + ClassName` in
    `SIL.LCModel`, loaded lazily (importing flexicon needs no FieldWorks),
    cached, plus a hand-written exception list filled only from the live
    walk's evidence.
  - A total cast (`cast_to_concrete`'s implementation) and the cast-only
    helpers behind `_GetTypedOwner` / `_GetTypedElements`.
  - The interface lookup is an internal seam with two adapters: the live one
    and a fake used by the offline tests.
- **"Is a".** A class satisfies an expected class when its concrete interface
  is assignable to the expected class's interface (`IPartOfSpeech` to
  `ICmPossibility`); a tuple is satisfied by any member.
- **Errors.** Wrong type, unknown HVO/GUID, malformed GUID string, deleted
  object, a non-LCM value (str that is not a GUID, float, list, ...), and
  `None` without `allow_none` all raise `FP_ParameterError`.
- **Casting.** A cast that fails for an object that passed the type check
  returns the object uncast (only test doubles can reach that path; the live
  walk proves every real class casts).
- **BaseOperations.** Gains `self._Resolve(x, expected, allow_none=False)`.
  `_GetObject`, `_UnwrapLcm` and `_UnwrapLcmObject` are deleted; callers use
  `_Resolve(x, "CmObject")` or `unwrap()`. `_GetTypedOwner` and
  `_GetTypedElements` stay as thin delegations to the module.
  `_ValidateParam` keeps its own `IsValidObject` check.
- **`cast_to_concrete`.** Public and total, exactly as documented; rebuilt on
  the module's lookup, so its hand-kept table goes.
- **`Members`.** Imports `unwrap()` instead of its private copy.
- **Migration.** Every private resolver is replaced by `_Resolve` with the
  class it should have checked. One commit per domain folder: Lexicon,
  Grammar, Notebook, Lists, TextsWords, Discourse, then the rest. Feature
  files (candidate 3) only swap resolvers. Public signatures and returns do
  not change.

## Testing Decisions

- Tests exercise external behaviour at agreed seams only; no test reaches
  past an interface.
- **`resolve` (offline).** Table-driven tests through `resolve`, and through
  `_Resolve` on a minimal Operations object, with fake LCM objects, a fake
  repo and a fake interface lookup: each input shape, each error, subclass
  matching, tuples, `allow_none`, wrapper unwrapping.
- **Live ClassName walk.** One live test on `sena3_sandbox` walks every
  object's ClassName in Sena 3 and asserts each resolves to an interface that
  the object casts to; it also checks the lookup's "is a" against the model's
  own class hierarchy. Prior art: `tests/operations/test_target_live_smoke.py`.
- **AST contract.** Pure `ast`, like `tests/collection_membership/`: no new
  private `__Resolve*` / `__Get*Object`, no direct `cast_to_concrete(` or
  `I<Name>(x)` outside the module except allowlisted sites, one reason each;
  stale entries fail.
- **Ratchets.** The per-issue source-grep ratchets for resolvers and casts are
  deleted; their live gates stay.
- **Gate.** Offline: 0 failures. Live: no new failures against a fresh
  baseline on `main` (44dfe498), compared test by test from junit.

## Out of Scope

- Feature-system consolidation (candidate 3), syncable properties
  (candidate 4), the possibility-item hierarchy (candidate 5).
- `IFsClosedFeature` guards that catch the wrong exception type (#905),
  except where the guard is itself a resolver.
- Any public signature or return change other than the two noted.

## Further Notes

- The decision counted 108 resolvers; the inventory finds 110, plus 4
  methods that match the name pattern but resolve something else (a name or
  value), recorded with reasons.
- Live runs: detached, fixtures copied into each export, never two at once.
