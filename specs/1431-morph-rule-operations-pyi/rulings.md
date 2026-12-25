# Issue #1431 -- lex-lead ruling

## Question

Should `MorphRuleOperations.pyi` continue to carry the generic Operations
template (`Find`, `Exists`, `Create`, `GetGUID`, `__getattr__`), or mirror
the runtime morph-rule surface?

## Diagnosis

- **Runtime class** exposes 24 public methods: compound rules, affix templates,
  ad hoc prohibitions, metadata accessors, duplicate, and sync helpers.
- **Stub** advertised five template methods that are not defined on
  `MorphRuleOperations` and omitted fifteen runtime methods, so static
  analysis misled callers.

## Ruling

| Item | Decision |
|------|----------|
| **Fix shape** | Replace the template stub with a full public-method mirror; drop phantoms. |
| **Live LCM** | **N/A** -- typing-only change; no Operations write path touched. |
| **Tests** | Ratchet locks runtime/py i public method parity plus phantom guard. |
| **Verdict** | **APPROVED** -- ship on offline pytest green. |