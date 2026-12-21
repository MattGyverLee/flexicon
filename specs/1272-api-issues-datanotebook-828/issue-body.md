Part of #828 (MediaFilesOS holds `ICmMedia`, not `ICmFile`).

## Problem

`docs/API_ISSUES_CATEGORIZED.md`, Category 8 (**Wrong element type**, issues #828–#832),
still lists only `PronunciationOperations.AddMediaFile` in the **Correct access** column for
the `MediaFilesOS` / `ICmFile` trap. Notebook records (`IRnGenericRec.MediaFilesOS`) had
the same wrong-element-type bug, fixed in #1259; `DataNotebookOperations.GetMediaFiles`,
`AddMediaFile`, and `RemoveMediaFile` follow the same `ICmMedia` contract documented in
`MIGRATION_GUIDE.md`, `CHANGELOG.md`, and `FUNCTION_REFERENCE.md` (#1257, #1265–#1270).

Readers consulting Category 8 for notebook media get incomplete guidance.

## Acceptance

- Category 8 `MediaFilesOS` row **Correct access** names `DataNotebookOperations` /
  `IRnGenericRec` parity with pronunciation media (#828, #1259).
- Offline ratchet pins the Category 8 subsection.

Live LCM: N/A (documentation only).