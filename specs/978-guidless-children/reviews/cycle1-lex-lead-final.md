# Issue #978 — lex-lead cycle 1 (final)

## Question

After the #978 fix, live `skip_existing=False` re-import reported
`num_created=1` while alternate forms stayed at eight items with the same
source GUIDs. Is #978 incomplete? Should we file follow-up work?

## Diagnosis

- **#978 bug class:** owned children (alternate forms, pronunciations,
  etymologies) were created with **new** GUIDs, so a re-run could not find
  them under the source GUID and **added duplicates under the same entry**.
- **Observed post-fix:** re-run did **not** duplicate those children; GUID
  sets and counts on `AlternateFormsOS` / `PronunciationsOS` / `EtymologyOS`
  were stable. `Create(guid=)` live checks passed for all three Operations
  types.
- **`num_created=1`:** first pass on the chosen Sena 3 entry left the sense
  **without** a usable `MorphoSyntaxAnalysisRA` (warnings: target lacks
  MSA GUID `7f1f379b-…`, gloss dropped for missing `pt` WS). That is the
  #953 / #962 / #939 family (reference graph and writing systems), not
  GUID-less owned factories.
- **`skip_existing=False` semantics:** the resolver still walks the graph
  when the entry already exists. Objects **already in the target under
  source GUID** are skipped; objects **still missing** from the target may
  be created on a later pass. That is backfill, not the duplicate-sibling
  defect #978 names.

## Ruling

| Item | Decision |
|------|----------|
| **#978 merge / close** | **GO.** Acceptance = owned allomorph / pronunciation / etymology children keep source GUIDs and are not re-created on re-run. Met offline and live. |
| **`num_created=1` on re-run** | **Out of scope for #978.** Not a duplicate-child regression; do not block the PR on zero `num_created`. |
| **New GitHub issue** | **Do not file** from this finding alone. No duplicate of an existing open issue; behavior matches `skip_existing=False` backfill after a partial first import. |
| **Live test contract** | **APPROVED:** assert stable child GUIDs and counts, not `rerun.num_created == 0`. |
| **Docs** | Update `docs/API_ISSUES_CATEGORIZED.md` Category 8 / importer GUID bullet: allomorphs, pronunciations, etymologies now take `guid=` via `_CreateOwnedWithGuid` (same concrete `Create(Guid)` path as #973). Optional one sentence: `skip_existing=False` may still increment `num_created` when references (MSA, POS, morph type) were missing after the first pass. |

## Optional later work (not authorised)

If product wants **“second pass creates nothing when the entry tree is
already complete”**, that is a **new** design ticket (stricter idempotency
for `skip_existing=False`), not a #978 follow-up. Default priority would be
**P3** unless it is shown to duplicate user-visible data in production
corpora.

**Verdict: APPROVED — ship #978; close #978 on merge.**