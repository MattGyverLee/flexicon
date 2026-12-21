(Copied from GitHub #1118 at filing time.)

## Problem

`docs/API_ISSUES_CATEGORIZED.md` **Issues #941 / #952** documents `copy_properties`, `ws_map` on merge calls, and casting before `CompareTo`, but it does not describe the **CompareTo short-circuit** behaviour that shipped on `main`:

- `MergeOperations.update_object` re-filters CompareTo differences through `ws_map` before calling `copy_properties` (**#1076**, building on **#1074** / **#949**);
- the same path honours cumulative `translation_guid_replacements` when only `TranslationsOC` Guid drift remains (**#1084**, **#1012**);
- `guid_only_keys` / `compareto_has_substantive_differences` suppresses spurious updates when only translation-row Guids differ (**#1082**).

## Expected

The #941 section records the update/compare gate behaviour and points to the closed implementation issues above.