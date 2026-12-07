# 01: Collection membership by HVO

Status: accepted (grilling session, 2026-12-07). Source: candidate 1 in
[`docs/architecture-backlog.md`](../architecture-backlog.md).

## Problem

pythonnet can hand back different proxy objects for the same LCM object: a
collection may yield bare interface views while a caller holds a cast handle
from `Object(hvo)` or a flexicon wrapper. Proxy identity is therefore not
object identity, and `Remove`, `in`, and `==` silently miss. The fix so far has
been to compare by HVO, one collection at a time: 137 commits since 2026-08-01.
The correct helpers exist privately in `BaseOperations`, and nothing else
calls them.

## Decisions

1. **Scope.** Every identity check on an owning or reference collection
   (`OS`, `OC`, `RS`, `RC`) moves onto one module, however it is spelled:
   `int(x.Hvo) == …` (about 60 sites), the collection cases among about 118
   bare `x.Hvo == …` comparisons, about 90 direct `.Remove(x)` calls, and Python
   `x in collection`. Also covered are the three private copies
   (`LexEntryOperations.__OwningSequenceContainsHvo`,
   `LexSenseOperations.__OwningSequenceContainsHvo`,
   `MorphRuleOperations.__FindMemberByHvo`) and the `BaseOperations` Move,
   Sort, and Swap helpers.
2. **Not-found rule, by collection kind** (follows liblcm, never a per-call
   flag):
   - Owning sequence or collection (`OS`/`OC`): removing an absent item raises
     `FP_ParameterError`.
   - Reference collection (`RC`, an `ILcmSet`): set semantics. Adding a member
     already present is a no-op; removing an absent one is a no-op.
   - Reference sequence (`RS`, an `ILcmList`): list semantics. `add` always
     appends, because duplicates are legal (a segment's `AnalysesRS`, a rule
     context's `MembersRS`). Removing an absent item is a no-op. Callers that
     need uniqueness check `contains` first.
3. **Location.** `flexicon/code/Shared/collection_membership.py`, one class
   `Members`. It does not depend on `BaseOperations` or `FLExProject`, and it
   unwraps flexicon wrapper objects itself.
4. **Access.** `BaseOperations` gains `self._Members(owner, "SensesOS")`; the
   suffix sets the kind. Code that already holds a collection uses
   `Members(collection, kind="RC")`. The kind is never inferred from the .NET
   type, because generic-interface checks through pythonnet are unreliable.
5. **Validate before the bracket.** The module never opens a transaction
   bracket; each caller keeps its own undo label. Callers call `require`
   before `_TransactionCM` and `remove` inside it, so a rejected call leaves
   no empty entry on the FLEx undo stack (rule D5).
6. **No other public change.** The only behaviour change is that
   `VariantOperations.Delete` now raises for a reference that is not in
   `EntryRefsOS`, where it used to do nothing. Recorded under "Changed" in
   the 4.14.0 `CHANGELOG.md`; not treated as breaking, because the silent
   no-op was a bug (API rule 5).

## Interface

| Method | Accepts | Result |
|---|---|---|
| `index_of(x)` | object, wrapper, or HVO | position, or `-1` |
| `contains(x)` | object, wrapper, or HVO | `bool` |
| `get(x)` | object, wrapper, or HVO | the collection's own proxy, or `None` |
| `require(x)` | object, wrapper, or HVO | the collection's own proxy, or raises `FP_ParameterError` |
| `remove(x)` | object, wrapper, or HVO | removes; not-found per decision 2 |
| `add(x)` | object or wrapper | adds; `RC` duplicate is a no-op |
| `insert_after(anchor, x)` | object or wrapper | inserts after `anchor` |
| `move_to(x, index)` | object, wrapper, or HVO | reorders (owning sequences) |

`index_of`, `contains`, and `get` find members with one `ToHvoArray()` call.
`add` and `insert_after` take no bare HVO, which keeps the module
project-free; callers resolve an HVO first (candidate 2, typed object
resolution, later makes that one call).

Usage shape:

```python
members = self._Members(sense, "ExamplesOS")
member = members.require(example)           # validate, outside the bracket
with self._TransactionCM("Delete example"):
    members.remove(member)                  # mutate, inside the bracket
```

## Delivery order

1. A checked-in inventory of every site, each marked *collection* or
   *single object*.
2. Live baseline: the full live suite on unchanged code.
3. The module and its offline tests.
4. `BaseOperations` moved onto it; its private helpers deleted.
5. One commit per domain folder: Lexicon, Grammar, Notebook, Lists,
   TextsWords, Discourse, then the rest.
6. Delete the per-issue source-grep ratchets; add the AST check and its
   allowlist.
7. The four per-kind live gates, then the live suite again, compared with the
   baseline.

## Test plan

- **Offline:** behaviour tests through `Members` against a fake collection
  that implements the liblcm surface the module uses, one group per kind.
- **Live:** one gate per kind (`OS`, `OC`, `RS`, `RC`) on `target_sandbox`,
  reading results back from the LCM. Existing live gates stay.
- **Repo-wide check:** an AST check, not a text search. Outside
  `collection_membership.py` it flags `.Hvo` comparisons inside a `for`,
  comprehension, or `any()`/`all()` over an attribute ending
  `OS`/`OC`/`RS`/`RC`; `.Remove(`, `.IndexOf(`, or `.Contains(` called directly
  on such an attribute; and `x in <such attribute>`. `Add`/`Insert` are not
  flagged. Genuine exceptions go in an allowlist, one reason per entry.
- **Live evidence:** `FLEXLIBS_REQUIRE_LIVE=1`, `tests/live_status.json`
  showing `"run_mode": "live"`, and evidence under `specs/…/evidence/`.

## Out of scope

- Comparisons between single objects (for example, "is this allomorph the
  entry's lexeme form").
- `Add`/`Insert` of new or resolved objects.
- `RemoveOwned(item)` via `_GetTypedOwner` + `OwningFlid`: a follow-up that
  needs live proof first.
- Typed object resolution (backlog candidate 2).

## Risks

- The `.fwbackup` fixtures live only in the main checkout's
  `tests/fixtures/` (gitignored); copy them into the implementation worktree,
  or `FLEXLIBS_REQUIRE_LIVE=1` fails.
- Live runs need a Full access session: pythonnet loads from the user
  site-packages, which the sandbox cannot read.
- `ToHvoArray` through pythonnet is proven only once the per-kind live gates
  pass.
- The inventory must separate collection checks from single-object ones, or
  the AST check's allowlist grows long.
