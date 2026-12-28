# Custom Fields — Creation, Shape, Values, and Transaction Safety

## TL;DR

`CustomFields.CreateField` creates every field type the FLEx Custom Fields
dialog can create — text (single/multi-WS), multiparagraph (`StText`),
number, date, and list-backed references — provided no UnitOfWork is open:
open the project with `undoable=True` (the default) and call it between
operations, not inside an `UndoableOperation`/`Transaction` block. Under
`undoable=False` the session-long envelope is always open, so creation is
refused there. **Never bypass the wrapper with raw
`IFwMetaDataCacheManaged.AddCustomField`** — see "The corruption
mechanism" below.

## The type matrix

One table (`_CUSTOM_FIELD_TYPE_SPECS` in
`flexicon/code/System/CustomFieldOperations.py`) drives every verb, so
create/shape/get/set/clear cover the same types (issues #1274/#1275):

| `field_type` | Stored type | Shape parameters | `GetValue` | `SetValue` accepts |
|---|---|---|---|---|
| `String` | String | `ws_type` analysis/vernacular, or `ws_selector` | ITsString | str |
| `MultiString` / `MultiUnicode` | MultiString / MultiUnicode | `ws_type` analysis/vernacular/all, or `ws_selector` | ITsString | str |
| `Integer` | Integer | — | int | int |
| `GenDate` | GenDate | — | GenDate | GenDate, DateTime, or `"YYYY-MM-DD"` |
| `ReferenceAtom` (alias `ReferenceAtomic`) | ReferenceAtom | `list_root` required; `destination_class` defaults to CmPossibility | str (short name) | possibility name/object; `None`/`""` clears |
| `ReferenceCollection` | ReferenceCollection | `list_root` required; `destination_class` defaults to CmPossibility | list of str | list of names/objects; `[]` clears |
| `OwningAtomic` (alias `Multiparagraph`) | OwningAtomic | `destination_class` defaults to StText | list of paragraph str | list of paragraph str |

`ClearValue` works for every type (integer → 0, date → empty, references
removed, paragraphs removed, strings emptied). Shape parameters that do
not apply to a type are refused with `FP_ParameterError`, never silently
dropped — a dropped destination class is how a replicated field ends up
pointing at the wrong class with no error anywhere.

## Replicating a field from another project

`GetFieldShape(flid)` returns everything `CreateField` needs, so no raw
metadata-cache access is required:

```python
shape = source.CustomFields.GetFieldShape(source_flid)
# shape: fieldType, name, label, helpString, ownerClassId, wsSelector,
#        listRootId (Guid string, "" when not a list field),
#        destinationClassId, destinationClassName
project.CustomFields.CreateField(
    "LexSense", shape["label"], "ReferenceAtom",
    destination_class=shape["destinationClassId"],
    list_root=shape["listRootId"],
    help_string=shape["helpString"],
)
```

For text fields pass `ws_selector=shape["wsSelector"]` to reproduce the
exact writing-system selector.

## Why creation is refused inside an open UnitOfWork

Schema creation follows FLEx's own dialog recipe
(`AddCustomFieldDlg.SaveCustomFieldsToDB`): a liblcm `FieldDescription`
whose `UpdateCustomField()` runs inside its own non-undoable unit of work.
For a new field that sequence calls `mdc.AddCustomField(...)`, then
`mdc.UpdateCustomField(...)`, then — for value types — registers every
existing owner instance as modified (`RegisterObjectAsModified`), which is
the step that makes the schema persist alongside the data.

A non-undoable task cannot nest inside an already-open task: beginning a
second task makes liblcm roll back the open unit of work before throwing.
So `CreateField` checks `ActionHandlerAccessor.CurrentDepth` first and
refuses with `FP_TransactionError` while any UnitOfWork is open, rather
than destroying the caller's in-progress work. This is a flexicon policy
about the safe recipe, not an LCM prohibition — `AddCustomField` itself
never consults the undo stack.

## The corruption mechanism (issue #21)

If you bypass `CreateField` and call raw LCM `AddCustomField` from inside
an open UoW, the following happens — silently, without error:

1. `mdc.AddCustomField(class, name, type, listClid)` returns a flid. The
   field exists in the **in-memory** MDC. `FindField(class, name)`
   immediately returns that flid; everything looks correct.
2. You proceed to call `SetValue(obj, name, value, ws)` on N objects. Each
   succeeds in memory.
3. `project.SaveChanges()` raises `InvalidOperationException: Commit at
   wrong place`. If your script doesn't error-check the save, you may not
   notice.
4. On script exit, the underlying `.fwdata` write completes — but the
   schema addition is **not** persisted alongside it, because raw
   `AddCustomField` skips `RegisterObjectAsModified`. The data writes
   referencing the new field name are persisted; the field definition is
   not.
5. On next FLEx UI open: **"Project contains a corrupted record.
   FieldWorks will have to close. Error Details: Fieldname '*Plural*'
   does not exist."** The user is forced to either (a) manually create the
   field in the FLEx UI with the *exact* same name/type/WS to reconnect to
   the orphan data, or (b) discard the entries.

This is the failure mode that produced issue #21. The session that caused
it created 1,392 senses with stranded `Plural` data references.

## Recommended workflow

```python
project = FLExProject()
project.OpenProject("MyProject", writeEnabled=True)  # undoable=True default
project.CustomFields.CreateField("LexSense", "Region", "ReferenceAtom",
                                list_root="<possibility-list Guid>")
# ... then populate values, inside UndoableOperation blocks if wanted
project.CloseProject()
```

## See also

- Issues #20, #21 — original refusal and corruption-on-reopen postmortem
- Issues #1274, #1275 — full field shape, destination class, multiparagraph values
- `docs/TRANSACTION_GUIDE.md` — Phase 1 vs Phase 2 transaction modes
- `flexicon/code/System/CustomFieldOperations.py` — the type table and guard
