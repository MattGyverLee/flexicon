# Transaction Guide: Safe Rollback Operations in Flexicon

> **Accuracy note (updated for 4.14.0).** What `Transaction()` does
> depends on how the project was opened:
>
> | Project | `Transaction()` returns | Exception leaving the block |
> |---|---|---|
> | `writeEnabled=True`, `undoable=True` (the default) | A real liblcm unit of work (`_NestingAwareTransaction`, same as `UndoableOperation()`) | **Rolled back**: everything written inside the block is undone, then the exception is re-raised |
> | `undoable=False`, read-only, or a `FromOpenProject()` view | The Phase 1 label (`_FLExTransaction`) | **Not rolled back**: the body runs and the exception is re-raised, nothing is undone (no rollback-to-mark API exists, issue #236) |
>
> Before 4.14.0 the first row also got the Phase 1 label, so raw LCM writes
> inside the block failed and nothing was rolled back. See
> `docs/MIGRATION_GUIDE.md`, "`Transaction()` is a real unit of work under
> `undoable=True`". The Phase 1 no-rollback behaviour is locked by
> `tests/test_transaction_honesty.py::TestTransactionHonesty::test_transaction_runs_body_and_reraises_without_rollback`;
> the class selection by
> `test_transaction_class_selected_by_undoable_and_write_enabled`.

## Overview

`project.Transaction(label)` groups a series of writes. Under the default
`undoable=True` it is atomic: the block commits as one named step in
FLEx's Ctrl+Z menu, or, if an exception leaves it, everything written
inside it is rolled back. Under the explicit `undoable=False` opt-out it
only labels and nests the writes; the atomicity unit in that mode is the
whole session (see `docs/EXCEPTION_HANDLING.md`).

## Quick Start

### Basic Transaction

```python
from flexicon import FLExProject

project = FLExProject()
project.OpenProject("MyProject", writeEnabled=True)

try:
    with project.Transaction("import batch"):
        project.LexEntry.Create("run", "stem")
        project.LexEntry.Create("walk", "stem")
        project.LexEntry.Create("jump", "stem")
    # If all three create calls succeed, changes are kept
except Exception as e:
    # If any call raises, rollback is attempted
    print(f"Import failed: {e}")
finally:
    project.CloseProject()
```

### Save Immediately After Success

For large imports or when you want to ensure data is persisted before continuing:

```python
with project.Transaction("import batch 1"):
    for word in batch1:
        project.LexEntry.Create(word["form"], "stem")

project.SaveChanges()  # Persist to disk immediately
print("Batch 1 saved successfully")

with project.Transaction("import batch 2"):
    for word in batch2:
        project.LexEntry.Create(word["form"], "stem")

project.SaveChanges()  # Persist batch 2
```

**Mode note (issue #243, spec.md C21):** this pattern is safe only under
`undoable=True` (the 4.4.0 default), where `CurrentDepth` is back to 0
once each `Transaction()` block exits. Under the explicit
`undoable=False` opt-out, the session-long envelope opened by
`OpenProject()` holds `CurrentDepth` at 1 for the whole session, so
`SaveChanges()` called anywhere mid-session -- including right after a
`Transaction()` block, as shown above -- raises `FP_TransactionError`.
Under `undoable=False`, save via `CloseProject()` instead.

---

## How It Works

### 1. Entering the Block

Under `undoable=True` on a write-enabled project, entering
`with project.Transaction(...)` opens a liblcm unit of work
(`UndoableUnitOfWorkHelper`), unless one is already open
(`CurrentDepth > 0`), in which case the block joins it. Raw LCM writes
(`obj.Field = ...`, `set_String`) work inside the block.

Under `undoable=False` nothing is opened: the session-long
non-undoable task from `OpenProject()` already covers the writes.

### 2. On Success (No Exception)

- Changes made inside the block are **kept**
- Under `undoable=True` the block is **one** Ctrl+Z step, named by `label`
- Changes are **not persisted to disk** until `SaveChanges()` (after the
  block) or `CloseProject()` is called

### 3. On Failure (Exception Raised)

- The original exception is **re-raised** (you still see the error)
- Under `undoable=True`, everything written inside the block is
  **rolled back** -- including Operations calls that succeeded earlier in
  the block. A joined (nested) block leaves rollback to the outermost one.
- Under `undoable=False`, **nothing is rolled back**; the writes made
  before the exception stay in the cache and are saved on `CloseProject()`
- Blocks that completed earlier are unaffected

### 4. Special Case: Read-Only Project

- If the project was opened with `writeEnabled=False`, transactions silently skip marking
- Write operations will fail at the individual operation level with `FP_ReadOnlyError`

### 5. Special Case: Attached View (`FromOpenProject()`)

An object obtained from `FLExProject.FromOpenProject(donor)` is a **view over a
cache someone else owns** -- typically the project FlexTools already opened and
handed to your `Main()`. Views are **Phase 1 unconditionally**, whatever mode the
host is in:

| Construct | On an attached view |
|---|---|
| `Transaction()` | **Supported.** Use this. |
| `UndoableOperation()` | **Refused** -- `FP_TransactionError` |
| `SaveChanges()` | **Refused** -- `FP_RuntimeError`; the host owns the save |
| `CloseProject()` | **Silent no-op** -- returns `None`, never raises |

`_undoable` is `False` on a view regardless of the donor's mode, because the host
holds a single session-long non-undoable task for the whole session. There is no
unit of work for a view to open, so `UndoableOperation()` cannot be honoured and
says so.

**You do not save; the host does.** A module writing through a view should simply
return when it is done. FlexTools persists the change when it closes the project.
This is verified, not assumed: a `Transaction()` write through an attached view
reaches the `.fwdata` on the host's save, on both a scratch project and Sena 3
(`evidence/t3_2_persistence_gate_scratch_2026-09-09.txt`,
`evidence/t3_2_persistence_gate_sena3_2026-09-09.txt`). No explicit
`MainCacheAccessor` flush is needed.

```python
from flexicon import FLExProject

def Main(project, report, modifyAllowed):
    fx = FLExProject.FromOpenProject(project)

    if modifyAllowed:
        with fx.Transaction("retag entries"):
            for entry in fx.LexEntry.GetAll():
                ...

    # No SaveChanges(), no CloseProject(). Just return.
```

Note the ordering asymmetry between the two refusals, which is deliberate:

- `SaveChanges()` checks for an attached view **before** the write-enabled check,
  so even a write-enabled view hears "the host owns the save" rather than a
  transaction-depth or read-only message that would blame the wrong thing.
- `UndoableOperation()` checks write-enabledness **first**, so a *read-only* view
  correctly hears `FP_ReadOnlyError`. A read-only view cannot write by any route,
  and pointing such a caller at `Transaction()` would be a wrong answer wearing
  the shape of a helpful one.

---

## Exception Handling

### Catching Transaction Errors

```python
from flexicon import FLExProject, FP_TransactionError

project = FLExProject()
project.OpenProject("MyProject", writeEnabled=True)

try:
    with project.Transaction("import entries"):
        for entry_data in data:
            entry = project.LexEntry.Create(entry_data["word"], "stem")
            # Assuming this might fail for some entries:
            project.Senses.Create(entry, entry_data["gloss"], "en")
except FP_TransactionError as e:
    # FP_TransactionError: raised if Transaction setup fails
    print(f"Transaction system error: {e}")
except Exception as e:
    # Original exception from inside the block
    print(f"Operation failed and was rolled back: {e}")
finally:
    project.CloseProject()
```

### Rollback Failure

In rare cases, the rollback operation itself might fail:

```
WARNING: Transaction 'import': ROLLBACK FAILED: [error details]
Project may be in inconsistent state. Consider closing without saving.
```

If you see this warning:
1. **Do NOT** call `SaveChanges()` or proceed with more operations
2. **Close** the project WITHOUT saving:
   ```python
   # In your except block:
   del project  # Closes without saving
   ```
3. **Reopen** the project and manually check/fix the data

### Escaping exceptions under `undoable=True`: the block's work IS discarded (issue #579)

The rollback story is mode-dependent. Under `undoable=True` (the
default), an exception escaping a `with project.UndoableOperation(...)`
block discards that block's mutations -- creates, field writes and
deletes are reverted, durably. Verified live: re-measurement with
creations inside the block and the same `FP_TransactionError` escaping
reads 0/10 in-memory and 0/10 after close-and-reopen (issue #579;
`specs/_archive/closed/243-closeproject-save-guard/evidence/live-p11-remeasure.md`),
and `tests/operations/test_undoable_mode_live.py::TestExceptionRollsBackLive`
covers creates, modifications and deletes.

Since 4.14.0 the same holds for `with project.Transaction(...)` on an
undoable, write-enabled project, which opens the same kind of unit of
work. Verified live for a raw field write (commit, rollback, and a nested
block joining the outer one):
`tests/operations/test_fx01_transaction_phoneme_live.py`,
`specs/fx-01-fixes/evidence/live-fx01.md`.

The inside/outside distinction is the whole of the earlier surprise:
work created *outside* the block, before it is entered, is NOT rolled
back -- each bare `Create` outside a block commits its own
per-operation `UnitOfWork`. That is what the original P-11 probe
measured (25/25 survival of the outside set), and it is the correct
outcome, not a rollback failure.

Under the explicit `undoable=False` opt-out, Phase 1 `Transaction()`
still attempts no rollback on exception (`mark_fn` None, issue #236);
see the accuracy note at the top. Combinations beyond what was measured remain
unclaimed.

---

## Nesting Transactions

Nested transactions are **allowed**:

```python
with project.Transaction("outer"):
    project.LexEntry.Create("word1", "stem")

    with project.Transaction("inner"):
        project.LexEntry.Create("word2", "stem")
        # If this fails and the exception leaves "outer" too...
    # ...under undoable=True both word1 and word2 are rolled back
```

**Key point:** under `undoable=True` the inner block joins the outer
unit of work; commit and rollback belong to the outermost block, and the
whole thing is one Ctrl+Z step named after it. Catching the exception
between the inner and outer block does not undo the inner writes on its
own. Under `undoable=False` neither level rolls anything back.

**Recommendation:** to keep partial progress when one item fails, use
separate `with` blocks at the same level rather than nesting.

---

## SaveChanges() Method

### Purpose

Save pending changes to disk **without closing the project**. Useful for:
- Checkpoints during long import operations
- Ensuring data is persisted before next step
- Reducing data loss risk if project crashes

### Usage

```python
with project.Transaction("batch 1"):
    for item in items[0:100]:
        project.LexEntry.Create(item["word"], "stem")

project.SaveChanges()  # Flush to disk

with project.Transaction("batch 2"):
    for item in items[100:200]:
        project.LexEntry.Create(item["word"], "stem")

project.SaveChanges()  # Flush again
```

**Mode note (issue #243, spec.md C21):** as above, this is safe only
under `undoable=True`. Under `undoable=False` the same code raises
`FP_TransactionError` at the `SaveChanges()` call, because the
session-long envelope holds `CurrentDepth` at 1 for the whole session --
use `CloseProject()` to persist under that mode instead.

### Notes

- **Guarded by transaction depth (issue #243, spec.md C21) -- this is the
  INVERSE of an earlier claim in this guide.** Calling `SaveChanges()`
  while a unit of work is open (`CurrentDepth > 0`, in EITHER mode) now
  raises `FP_TransactionError` **before** `usm.Save()` is ever attempted.
  Measured pre-guard behaviour was the opposite of "no side effects":
  under `undoable=False`, a mid-session `SaveChanges()` call reached
  `usm.Save()` anyway, which raised liblcm's `"Commit at wrong place."`
  **and collapsed the session-long envelope as a side effect**,
  discarding the whole pending change set (0/25 survivors measured,
  spec.md P-5/P-7/P-10 case C). Only call `SaveChanges()` when
  `CurrentDepth` is 0 -- after a `Transaction()`/`UndoableOperation()`
  block has exited, or via `CloseProject()` under `undoable=False`.
- **Read-only projects**: raises `FP_ReadOnlyError` if project is not write-enabled
- **Attached views**: raises `FP_RuntimeError` before either check above -- see
  "Special Case: Attached View". A view must not save; the host does. And unlike
  an owned project, the standing advice to "use `CloseProject()` instead" does
  **not** apply: on a view `CloseProject()` is a deliberate no-op, so following
  that advice would produce a green run that wrote nothing.
- **Session remains open**: the project stays open and usable after `SaveChanges()`

---

## When to Use Transactions

### ✅ Good Use Cases

- **Batch imports**: wrap multiple Create calls in a single transaction
  ```python
  with project.Transaction("import user data"):
      for row in csv_file:
          entry = project.LexEntry.Create(row["word"], "stem")
          project.Senses.Create(entry, row["definition"], "en")
  ```

- **Multi-step updates**: ensure all related changes succeed together
  ```python
  with project.Transaction("update entry and senses"):
      entry = project.LexEntry.Find("run")
      project.LexEntry.UpdateName(entry, "ran")
      # Also update related senses
      for sense in entry.senses:
          project.Senses.UpdateGloss(sense, new_gloss)
  ```

- **Conditional operations**: undo if validation fails
  ```python
  with project.Transaction("add entries if valid"):
      for entry_data in data:
          if not validate(entry_data):
              raise ValueError(f"Invalid: {entry_data}")
          project.LexEntry.Create(entry_data["word"], "stem")
  ```

### ❌ Avoid

- **Single operations**: no need for a transaction wrapper
  ```python
  # Don't do this:
  with project.Transaction("create entry"):
      project.LexEntry.Create("word", "stem")

  # Just do this:
  project.LexEntry.Create("word", "stem")
  ```

- **Very large batches**: consider chunking into smaller transactions
  ```python
  # Instead of one giant transaction with 100,000 items:
  for chunk in chunks(data, size=1000):
      with project.Transaction(f"import {chunk[0]} to {chunk[-1]}"):
          for item in chunk:
              project.LexEntry.Create(item["word"], "stem")
      project.SaveChanges()
  ```

---

## Undo Stack (`undoable=True`)

Phase 2 has shipped; `undoable=True` is the default since 4.4.0:

- `project.Transaction(label)` and `project.UndoableOperation(label)` each
  add one named step to FLEx's Ctrl+Z menu (since 4.14.0 for
  `Transaction()`)
- `project.Undo()` / `project.Redo()` call FLEx undo/redo
- Under `undoable=False`, nothing is added to the undo stack

---

## Troubleshooting

### "Transaction: no LCM rollback API found"

**What it means:** Flexicon could not locate the LCM APIs needed for rollback.

**Why it happens:** The LCM method names (Mark, RollbackToMark) may be named differently or unavailable in your FieldWorks version.

**What happens:** Transactions still execute, but **rollback on failure is NOT available**. If an error occurs, changes are NOT automatically reverted.

**Fix:**
1. See `docs/internal/RESEARCH_NEEDED.md` for the list of APIs being researched
2. Report this issue with your FW version to the Flexicon team

### Project appears inconsistent after rollback failure

**What to do:**
1. Do NOT call `SaveChanges()` or continue operations
2. Close the project WITHOUT saving:
   ```python
   import sys
   del project  # Closes without persisting
   sys.exit(1)  # Exit to prevent accidental save
   ```
3. Reopen the project in FLEx to check/repair data

### Transactions work, but changes aren't visible in FLEx

This is **expected**. Flexicon runs in `BeginNonUndoableTask()` mode, which means:
- Changes are **not added** to FLEx's undo stack
- Changes are **persisted to the database** but not shown in FLEx's UI
- You must **close the project** in Flexicon and **reopen it in FLEx** to see the changes

---

## API Reference

### FLExProject.Transaction(label="transaction")

**Parameters:**
- `label` (str): Description of the transaction, shown in logs and, under
  `undoable=True`, as the FLEx undo-menu entry. Default: `"transaction"`

**Returns:**
- A context manager: a real unit of work (`_NestingAwareTransaction`) on
  an undoable, write-enabled project; otherwise the Phase 1 label
  (`_FLExTransaction`)

**Raises:**
- Nothing on entry, except `FP_TransactionError` on an `undoable=False`
  project opened with `strict_transactions=True`
- Never suppresses an exception raised inside the block

**Example:**
```python
with project.Transaction("import batch") as txn:
    # Operations here
```

### FLExProject.SaveChanges()

**Parameters:** None

**Returns:** None

**Raises:**
- `FP_RuntimeError` - if called on an attached view (`FromOpenProject()`); checked
  first, because the host owns the save
- `FP_ReadOnlyError` - if project is not write-enabled

**Example:**
```python
project.SaveChanges()  # Persist pending changes
```

### FLExProject.FromOpenProject(donor)

Classmethod. Returns a full flexicon facade over a cache the host already opened.

**Parameters:**
- `donor`: whatever the host handed `Main()` -- a flexlibs `FLExProject`, or a
  flexicon one. Duck-typed; never `isinstance`-checked against flexlibs.

**Returns:**
- The donor itself, unchanged, if it is already a flexicon `FLExProject`
- Otherwise an attached view: `_undoable` is `False`, `writeEnabled` is borrowed
  from the donor verbatim, and the donor is never mutated

**Raises:**
- `FP_ParameterError` - if the donor lacks `project` or `writeEnabled`, naming
  every missing attribute and the donor's module

Opens nothing and closes nothing. See "Special Case: Attached View" for which
lifecycle calls a view refuses.

---

## See Also

- `docs/internal/RESEARCH_NEEDED.md` - Details on Phase 2 research and API verification
- `flexicon.code.transaction._NestingAwareTransaction` / `_FLExTransaction` - Internal context manager classes
- `FLExProject.OpenProject()` - How to open projects with write access
- `FLExProject.FromOpenProject()` - Attaching to a cache the host already opened
- `docs/MIGRATION_GUIDE.md` - The portable module shape for FlexTools modules
- `FP_ReadOnlyError`, `FP_TransactionError`, `FP_RuntimeError` - Exceptions

