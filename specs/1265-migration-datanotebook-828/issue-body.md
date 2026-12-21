## Problem

`docs/MIGRATION_GUIDE.md` section **Breaking Change: Pronunciation media is `ICmMedia`,
not `ICmFile` (issue #828)** documents `ILexPronunciation.MediaFilesOS` only. Notebook
records (`IRnGenericRec`) expose the same **`MediaFilesOS` / `ICmMedia` + `MediaFileRA`**
shape; `DataNotebookOperations.AddMediaFile` links an existing LinkedFiles **`ICmFile`**
by wrapping it in **`ICmMedia`** (#1259).

Integrators who read only the pronunciation section still treat notebook
`GetMediaFiles` results as catalog **`ICmFile`** objects and may call
`MediaFilesOS.Add(icmfile)` or pass them to path helpers without `MediaFileRA`.

## Expected

- Extend the #828 migration section (or an adjacent 4.14.0 note) with a **DataNotebook /
  notebook record** bullet covering `project.DataNotebook.GetMediaFiles` /
  `AddMediaFile` / `RemoveMediaFile` and the `ICmMedia` vs `ICmFile` split.
- Pointer to Category 8 in `docs/API_ISSUES_CATEGORIZED.md`.
- Offline ratchet on `docs/MIGRATION_GUIDE.md`.

## Priority

**P3** — documentation; runtime behaviour is addressed in #1259 / #1260.

## Related

#828, #682, #1257, #1259, `flexicon/code/Notebook/DataNotebookOperations.py`