# FlexLibs → Flexicon Migration Guide

Flexicon is a major version upgrade (2.0) with improvements to API consistency and user experience. This guide covers breaking changes and how to update your scripts.

> **[WARN] Newest breaking change:**
> [`Transaction()` is a real unit of work under `undoable=True`](#breaking-change-transaction-is-a-real-unit-of-work-under-undoabletrue-4140).
> `undoable=True` scripts that call `SaveChanges()` inside a `Transaction()`
> block, or that expect writes made before an exception in the block to
> survive, are affected. Sections in this guide are appended in the order
> they were written; the newest is at the bottom.

## Breaking Change: Empty Multistring Field Handling

### What Changed

Flexicon **automatically converts FLEx's empty placeholder ("***") to Python's empty string ("")** in all functions that return multistring field values (glosses, definitions, forms, etc.).

| Behavior | FlexLibs (v1.x) | Flexicon (v2.0) |
|----------|-----------------|------------------|
| `LexiconGetSenseGloss(sense)` | Returns `"***"` | Returns `""` |
| `sense.Gloss.BestAnalysisAlternative.Text` | Returns `"***"` | Still returns `"***"` (raw C# result) |
| Requires `BestStr()` wrapping? | Sometimes | No (automatic) |

### Why This Changed

**Consistency Problem in FlexLibs:**
- Most methods use `or ""` fallback (don't explicitly handle "***")
- Some methods explicitly check for "***" (BestStr, custom fields)
- Users had to know which methods needed wrapping and which didn't

**Better UX in Flexicon:**
- All public functions automatically normalize empty strings
- Users write simpler, more Pythonic code
- No need to learn the "***" FLEx convention

### Migration: Check for "***"

If your script checks for the "***" placeholder, update it:

**Before (FlexLibs):**
```python
gloss = project.LexiconGetSenseGloss(sense)
if gloss == "***":
    print("Gloss is empty")
```

**After (Flexicon):**
```python
gloss = project.LexiconGetSenseGloss(sense)
if not gloss:  # or: if gloss == ""
    print("Gloss is empty")
```

### Migration: BestStr() Wrapping

If your script wrapped results with `BestStr()`, you can remove it:

**Before (FlexLibs):**
```python
# Sometimes needed because some methods return "***"
gloss = project.BestStr(sense.Gloss)
form = project.BestStr(entry.LexemeFormOA.Form)
definition = project.BestStr(sense.Definition)
```

**After (Flexicon):**
```python
# Not needed - these already return normalized strings
gloss = sense.Gloss.BestAnalysisAlternative.Text  # Still "***" if direct access
# Better: use the operation methods which do the normalization
# (This assumes we've created SenseOperations methods)
```

### Migration: Direct C# Field Access

If your script accesses C# objects directly (not through FlexLibs methods), you'll still get "***":

**Before (FlexLibs):**
```python
# Direct access - you see "***"
text = sense.Gloss.BestAnalysisAlternative.Text
if text == "***":
    print("Empty")
```

**After (Flexicon):**
```python
# Direct access still returns "***" (raw C#)
text = sense.Gloss.BestAnalysisAlternative.Text
if text == "***":
    print("Empty")  # Still need this check

# Better: use Flexicon operations methods
# (These do automatic conversion)
gloss = SenseOperations.GetGloss(sense)  # Returns ""
```

---

## Summary of Changes

| Feature | FlexLibs | Flexicon | Action |
|---------|----------|-----------|--------|
| Empty multistring handling | Inconsistent | Automatic (all functions) | Remove "***" checks, use `if not value:` instead |
| BestStr() utility | Available | Still available (but not needed) | Can remove from scripts |
| Direct C# field access | Returns "***" | Still returns "***" | If using direct access, keep "***" checks |
| Function return values | Mixed | Consistent "" | Update empty checks |

---

## Testing Your Migration

Quick checklist:
- [ ] Search your script for `== "***"` - change to `== ""` or `if not value:`
- [ ] Search for `BestStr()` calls - can usually remove them
- [ ] Test with entries/senses that have empty glosses/definitions
- [ ] Verify your conditional logic still works

---

## Questions?

See [CLAUDE.md](../CLAUDE.md) for more details on FLEx conventions and data handling.

---

## v2 to v3 Migration

Flexicon v3.0.0 (April 7, 2026) introduced two breaking changes. If you are upgrading from
any v2.x release, check both sections below.

### 1. Removed: `project.Reversal` API

The bundled `project.Reversal` namespace was removed entirely. Replace each call with the
equivalent modular API:

| v2.x (removed) | v3.0 replacement |
|---|---|
| `project.Reversal.GetAllIndexes()` | `project.ReversalIndexes.GetAll()` |
| `project.Reversal.GetAll(index)` | `project.ReversalEntries.GetAll(index)` |
| `project.Reversal.GetForm(entry)` | `project.ReversalEntries.GetForm(entry)` |
| `project.Reversal.SetForm(entry, text)` | `project.ReversalEntries.SetForm(entry, text)` |
| `project.Reversal.Create(index, form, ws)` | `project.ReversalEntries.Create(index, form, ws)` |
| `project.Reversal.AddSense(entry, sense)` | `project.ReversalEntries.AddSense(entry, sense)` |
| `project.ReversalIndex(ws)` | `project.ReversalIndexes.Find(ws)` |

**Before (v2.x):**
```python
for index in project.Reversal.GetAllIndexes():
    ws = index.WritingSystem
    for entry in project.Reversal.GetAll(index):
        print(project.Reversal.GetForm(entry))
```

**After (v3.0):**
```python
for index in project.ReversalIndexes.GetAll():
    ws = index.WritingSystem
    for entry in project.ReversalEntries.GetAll(index):
        print(project.ReversalEntries.GetForm(entry))
```

See [REVERSAL_API_MIGRATION.md](REVERSAL_API_MIGRATION.md) for the complete 20-method table
and additional code examples.

### 2. Lists Consolidation (GROUP 8)

`AgentOperations`, `PublicationOperations`, `TranslationTypeOperations`, and `OverlayOperations`
now inherit from `PossibilityItemOperations`. For most callers **no code changes are needed** —
the same CRUD methods are available under the same names.

Known caveats:
- `AgentOperations` (#54) and `OverlayOperations` (#149) have partial parent-class fit problems;
  a small number of inherited methods may not function correctly in edge cases.

See [RELEASE_v3_0_0.md](internal/RELEASE_v3_0_0.md) for the full consolidation table and change details.

---

# v2.4 → v2.5 Migration

## Breaking Change: `flat=` → `recursive=` on hierarchical-list `GetAll`

### What Changed

Every hierarchical-list `GetAll()` accessor (POS, LexSense, SemanticDomain, Anthropology, Location, Publication, PossibilityLists, plus the inline `GetSubcategories` / `GetSubdomains` / `GetSubitems` helpers) standardized on a single parameter name. The old `flat=` is renamed to `recursive=` and the default is now `recursive=True` -- the intuitive "give me everything under this node" query is the one with no argument.

| Behavior | v2.4 | v2.5 |
|---|---|---|
| `POS.GetAll()` (no args) | Top-level only (~30) | All POSs including subcategories (~80) |
| `POS.GetAll(flat=True)` | Returns all | Raises `TypeError` |
| `POS.GetAll(recursive=False)` | -- | Top-level only |
| `LexEntry.GetAvailableMorphTypes(include_subcategories=True)` | Worked | Raises `TypeError` |
| `LexEntry.GetAvailableMorphTypes(recursive=True)` | -- | Works |
| `FLExProject.GetAllSemanticDomains(flat=True)` | Works | Raises `TypeError` |

### Why This Changed

The intuitive query ("give me everything under this category") was the harder one to spell when `flat=False` was the default for some accessors and `flat=True` for others. Standardizing on `recursive=True` as the default for collection queries lets the common case stay simple and the specialized case (`recursive=False`) stay explicit. See #100 and #101 for the full story.

### Migration: rename `flat=` to `recursive=`

**Before (v2.4):**
```python
poses = project.POS.GetAll(flat=True)
domains = project.SemanticDomains.GetAll(flat=True)
```

**After (v2.5):**
```python
poses = project.POS.GetAll()              # recursive by default
domains = project.SemanticDomains.GetAll()
# or, for top-level only:
top_poses = project.POS.GetAll(recursive=False)
```

### Migration: `include_subcategories=` -> `recursive=`

**Before:**
```python
mt = project.LexEntry.GetAvailableMorphTypes(include_subcategories=True)
```

**After:**
```python
mt = project.LexEntry.GetAvailableMorphTypes(recursive=True)
```

## Behavior Change: counting queries default to FLEx UI parity (direct-only)

### What Changed

Counting queries (`POSOperations.GetEntryCount`, `SemanticDomainOperations.GetSenseCount`) default to `recursive=False` -- they count only objects tagged with the requested category exactly, matching every count column FLEx itself surfaces (Categories tool, Lexicon Browse view, Tools > Statistics). The previous v2.4 default of `recursive=True` for `GetEntryCount` was reverted in #101 because users would see flexicon reporting ~3x the counts FLEx shows and assume flexicon was wrong.

The two distinct user questions:

- "How many entries match this tag?"             -> `GetEntryCount(noun)`            (direct, FLEx UI parity)
- "How many entries match this tag or descendants?" -> `GetEntryCount(noun, recursive=True)`

**No caller code change is required for the common path.** If you previously relied on the brief recursive=True default that shipped between d423e83 and the #101 revert, pass it explicitly.

### Migration

**Before (v2.4 / d423e83):**
```python
n = project.POS.GetEntryCount(noun)               # rolled up descendants
```

**After (v2.5):**
```python
n = project.POS.GetEntryCount(noun)               # direct-tagged only (FLEx UI parity)
n = project.POS.GetEntryCount(noun, recursive=True)  # roll up
n = project.SemanticDomains.GetSenseCount(dom)    # direct-tagged only
n = project.SemanticDomains.GetSenseCount(dom, recursive=True)  # roll up
```

### Migration: Detect-and-Fix Recipe

```bash
# Find all callers using the old flat= kwarg
rg --type py 'GetAll\(.*flat='
rg --type py 'GetAvailableMorphTypes\(.*include_subcategories='
```

Replace `flat=` with `recursive=` (same boolean value). Replace `include_subcategories=True` with `recursive=True`.

---

# v4.6 -> next Migration

## Breaking Change: `project.GramCat` now addresses the Part of Speech list

### What Changed

`GramCatOperations` walked `LangProject.MsFeatureSystemOA.TypesOC`, a
collection of `IFsFeatStrucType`. That was the wrong collection. An
`IFsFeatStrucType` is a structural template for feature structures -- it
declares which features may co-occur inside an `IFsFeatStruc` -- and it is
never a grammatical category.

At list level a grammatical category **is** a Part of Speech: `IPartOfSpeech`
in `LangProject.PartsOfSpeechOA`, the list `POSOperations` already owns
completely. So `GramCatOperations` is now a thin deprecated subclass of
`POSOperations`, and `project.GramCat` returns an instance of it that
addresses `PartsOfSpeechOA`.

`project.GramCat` is **not** `project.POS`. It is a distinct, lazily created
and then cached `GramCatOperations` instance -- `project.GramCat is
project.POS` evaluates to `False`. The distinction is deliberate: it is what
keeps `GramCat.Create()`'s explanatory override reachable on the path real
callers take (see below). `Create` is the only member that differs; everything
else is inherited unchanged, so both spellings address the same list and
return the same objects.

| Behavior | v4.6 and earlier | next release |
|---|---|---|
| `project.GramCat` | A separate `GramCatOperations` over `MsFeatureSystemOA.TypesOC` | A deprecated `GramCatOperations` -- a `POSOperations` subclass -- over `PartsOfSpeechOA`, created once and cached per project |
| `project.GramCat is project.POS` | `False` (different classes, different lists) | Still `False` -- a distinct instance addressing the same list, not the same object |
| `GramCat.GetAll()` | `IFsFeatStrucType` (feature-structure types) | `IPartOfSpeech` (categories) |
| `GramCat.GetAll(recursive=True)` | Silently truncated -- the elements are not possibilities and have no `SubPossibilitiesOS` | Descends the real category hierarchy |
| `GramCat.GetName(x)` / `SetName(x, n)` | Named a feature-structure type | Names a category |
| `GramCat.GetSubcategories(x)` | Could not work | Delegates to `POSOperations.GetSubcategories` |
| `GramCat.Create(name)` / `Create(name, parent)` | Wrote a stray `IFsFeatStrucType` into the feature system | Raises `FP_ParameterError` and writes nothing |
| `GramCat.Delete(x)` / `Duplicate(x)` | Addressed `TypesOC` | Address `PartsOfSpeechOA` |
| `GramCatOperations(project)` | Silent | Emits `DeprecationWarning` |
| First `project.GramCat` access | Silent | Emits `DeprecationWarning` -- the property constructs `GramCatOperations` on first access, so the warning fires once per project and later accesses reuse the cached instance silently |
| `GramCat.Find(...)` / `GramCat.Exists(...)` | Advertised by the type stub, `AttributeError` at runtime | Genuinely resolve, inherited from `POSOperations` |
| `POSOperations.GetParent(pos)` | Absent | Returns the owning `IPartOfSpeech`, or `None` for a top-level category |

`project.GramCat` is retained as a **deprecated discoverability spelling** so
that callers thinking in FLEx UI terms (Grammar > Categories) can still find
the wrapper. Removal is scheduled for the **v5.0.0** boundary. New code should
spell it `project.POS`.

### Why This Changed

Three FLEx concepts wear confusingly similar names. They are different LCM
classes, and only the first is a category (#276):

| You mean | FLEx calls it | LCM | Flexicon API |
|---|---|---|---|
| The inventory of categories | Grammar > Categories | `IPartOfSpeech` in `PartsOfSpeechOA` | `project.POS` (formerly `project.GramCat`) |
| A sense's "Grammatical Info." | Lexicon sense field | the MSA, `ILexSense.MorphoSyntaxAnalysisRA` | `project.Senses.GetGrammaticalInfo(sense)`, `project.MSA.*` |
| A feature-structure template | Grammar > Features (type list) | `IFsFeatStrucType` in `MsFeatureSystemOA.TypesOC` | `project.InflectionFeatures.TypeFind` / `TypeCreate` |

`GramCat` served the third while its name, its module placement and its own
docstrings promised the first. Because `IFsFeatStrucType` is not an
`ICmPossibility`, every hierarchy feature it advertised was unreachable. The
fix is subtraction plus one backfill (`POSOperations.GetParent`), not a second
CRUD surface over the category list.

### Migration: browsing, naming and deleting categories

No signature change -- but the objects you get back are different, so any code
that inspected them as feature-structure types needs revisiting.

**Before (v4.6):**
```python
for cat in project.GramCat.GetAll():          # IFsFeatStrucType
    print(project.GramCat.GetName(cat))
```

**After:**
```python
for pos in project.POS.GetAll():              # IPartOfSpeech
    print(project.POS.GetName(pos), project.POS.GetAbbreviation(pos))

# Hierarchy actually works now:
for sub in project.POS.GetSubcategories(pos, recursive=True):
    assert project.POS.GetParent(sub) is not None
```

### Migration: `GramCat.Create()` raises -- pick a replacement

`GramCat.Create(name, parent=None)` is retained with its old signature only so
that an existing caller gets an explanatory `FP_ParameterError` instead of a
bare `TypeError` about a missing `abbreviation`. It raises **before any
write**; nothing is created and no transaction is opened.

You get that error on the path a real caller takes -- through
`project.GramCat`, with the old two-argument-or-fewer call shape:

```python
>>> project.GramCat.Create("Transitive")
Traceback (most recent call last):
  ...
FP_ParameterError: GramCat.Create() has been removed (issue #276): it never
created a grammatical category. It created a stray IFsFeatStrucType in the
feature system (LangProject.MsFeatureSystemOA.TypesOC), which is a structural
template for feature structures, not a category. A list-level grammatical
category is a Part of Speech: use project.POS.Create(name, abbreviation) for
a top-level category, or project.POS.AddSubcategory(parent, name,
abbreviation) for a subcategory. If you did want a feature-structure type,
use project.InflectionFeatures.TypeCreate(name, abbreviation).
```

This is why `project.GramCat` is a distinct `GramCatOperations` instance
rather than `project.POS` itself. Had the property simply returned
`project.POS`, the call above would have reached `POSOperations.Create(name,
abbreviation)` and raised `TypeError: POSOperations.Create() missing 1
required positional argument: 'abbreviation'` -- which names neither the
replacement nor the reason -- and the explanatory error would only ever have
been reachable by constructing `GramCatOperations` by hand, which no existing
caller does.

There is no correct behaviour to preserve here: every `GramCat.Create` call
ever made added a stray `IFsFeatStrucType` to the feature system, not a
category. Creating a category genuinely requires an abbreviation -- it is what
interlinear renders -- so `POSOperations.Create` is not being softened to
accept the old call shape.

**Before (v4.6):**
```python
cat = project.GramCat.Create("Transitive")
sub = project.GramCat.Create("Transitive", parent=verb)
```

**After:**
```python
# Top-level category:
cat = project.POS.Create("Transitive", "tr")

# Subcategory:
sub = project.POS.AddSubcategory(verb, "Transitive Verb", "vt")

# If you actually wanted a feature-structure type:
ftype = project.InflectionFeatures.TypeCreate("Common agreement", "tCommonAgr")
```

### Migration: you actually wanted the feature-structure types

Everything the old implementation touched now lives on
`project.InflectionFeatures`:

| Old | New |
|---|---|
| `project.GramCat.GetAll()` | `project.InflectionFeatures.TypeFind(name)` for lookup by name |
| `project.GramCat.Create(name)` | `project.InflectionFeatures.TypeCreate(name, abbreviation)` |

### Migration: you actually wanted the sense's "Grammatical Info."

That field is the MSA, not a category:

```python
info = project.Senses.GetGrammaticalInfo(sense)       # the MSA composite
pos = project.Senses.GetPartOfSpeechObject(sense)     # just the category behind it
```

Use `project.MSA.*` to build one.

### [WARN] Hand clean-up: stray feature-structure types from pre-#276 `GramCat.Create`

Issue #293 documents the follow-up to the #276 behaviour fix. The old
`GramCat.Create` wrote one stray `IFsFeatStrucType` per call into
`LangProject.MsFeatureSystemOA.TypesOC`. flexicon no longer creates these,
but **already-written strays remain** until a linguist removes them in FLEx.

#### How to tell whether you are affected

You are affected if **either** is true:

1. **Project data:** the FLEx project was ever modified by
   `project.GramCat.Create(...)` (or direct `GramCatOperations.Create`) while
   running flexicon **before issue #276** (approximately flexicon 4.6.x and
   earlier in the 4.x line). Expect **one stray per successful `Create` call**.
2. **Scripts only:** your codebase still contains `GramCat.Create(` (see the
   detect recipe below). That does not prove strays exist in every project you
   open today, but any project those scripts ever wrote to should be checked.

This guide does **not** claim how many strays exist in any particular
project; no orphan scan was run (see
`specs/_archive/closed/276-gramcat-collection/evidence/domain-ruling.md`, Q4).

#### Where to look in FLEx

Open **Grammar > Features**. Strays appear as **top-level entries in the
feature *type* list** (not under a POS category). Names often look like
**part-of-speech or grammatical-category labels** you once passed to
`GramCat.Create` -- for example **"1st person"** or **"Transitive"** sitting
alongside legitimate structural types such as **"tCommonAgr"**. That
juxtaposition is the usual clue.

They are harmless to analysis output when nothing references them (nothing
reads a type absent a `TypeRA` reference), but they **corrupt the Features
inventory as presented** to a linguist.

#### How to check a candidate before deleting

For each suspicious type name:

1. Ask whether you (or an old script) ever meant that string to be a **feature-
   structure type** created via `InflectionFeatures.TypeCreate`. If yes, treat
   it as legitimate unless you have other evidence.
2. In FLEx, attempt to delete the entry from the Features UI. If the type is
   **referenced** (for example by a `TypeRA` on a feature structure), FLEx
   **warns or blocks** deletion -- **stop and investigate**; do not force-remove
   from a script.
3. When in doubt, **keep the entry** and rename or document it after consulting
   the project owner.

#### How to remove a confirmed stray

Remove it **only through the FLEx UI** (Grammar > Features). Do **not** delete
`IFsFeatStrucType` objects from Python, bulk SQL, or a one-off script. flexicon
provides **no** auto-migration tool for this, and **none is planned**:

- A stray is **indistinguishable** from a type legitimately created by
  `InflectionFeatures.TypeCreate`.
- A stray may since have been **referenced** via `TypeRA`; automated deletion
  risks breaking live analysis data.

#### What to do going forward

| Intent | API |
|--------|-----|
| List-level grammatical category (Part of Speech) | `project.POS.Create(name, abbreviation)` or `project.POS.AddSubcategory(parent, name, abbreviation)` |
| Genuine feature-structure type | `project.InflectionFeatures.TypeCreate(name, abbreviation)` |
| Sense "Grammatical Info." (MSA composite) | `project.MSA.*` / `project.Senses.GetGrammaticalInfo(sense)` |

`project.GramCat.Create` now **raises** `FP_ParameterError` and writes nothing
(see above).

### Migration: Detect-and-Fix Recipe

```bash
# Every call through the deprecated spelling:
rg --type py 'project\.GramCat\.'

# The calls that now raise:
rg --type py 'GramCat\.Create\('

# Direct construction of the deprecated class:
rg --type py 'GramCatOperations\('
```

Then replace `project.GramCat.` with `project.POS.` throughout, and handle
each `Create` call per the table above. To surface remaining uses at runtime:

```bash
python -W error::DeprecationWarning your_script.py
```

### What If I Can't Migrate Yet?

Pin `pyflexicon==4.6.0`. No back-compat shim is provided, and none is planned:
the old `GramCat` write path produced incorrect data rather than different
data. Read-only callers get a longer runway -- `project.GramCat` keeps
resolving, to a deprecated wrapper over the POS list, until it is removed at
v5.0.0. Expect one `DeprecationWarning` per project in the meantime.

---

## New: the portable module shape for FlexTools modules

### What Changed

`FLExProject.FromOpenProject(donor)` is new. It returns the full flexicon facade
over a cache **someone else already opened** -- normally the project FlexTools
handed your `Main()`.

```python
from flexicon import FLExProject

def Main(project, report, modifyAllowed):
    fx = FLExProject.FromOpenProject(project)   # identical under FlexTools and the MCP
    lex, variants = fx.LexEntry, fx.Variants
```

This is the shape to write from now on. It opens nothing, closes nothing, and
behaves the same in both hosts:

- **Under FlexTools**, `project` is a *flexlibs* `FLExProject` -- the shallow
  stable wrapper, ~40 functions. `FromOpenProject` attaches a flexicon view to
  its live cache and you get the deep API.
- **Under the FlexToolsMCP runner**, `project` is *already* a flexicon
  `FLExProject`, so `FromOpenProject` returns it unchanged
  (`FromOpenProject(x) is x`). Adding the line costs nothing and changes nothing.

One module source, both hosts, no branching.

### Why This Changed -- and why `from flexicon import FLExProject` alone was never enough

Our template has told people for years to import from flexicon explicitly, with
the warning that otherwise "your code will silently use the wrong (stable)
version". Half of that was right and half of it was never true.

**Right:** the two libraries genuinely differ, and getting the shallow one when
you wanted the deep one is a real and confusing failure.

**Never true:** importing a *class* has no effect on the *instance* someone else
constructed and handed you. FlexTools builds `project` from `flexlibs` before
your module is even imported. After

```python
from flexicon import FLExProject      # binds a name in your module
```

the parameter `project` is still the flexlibs object it always was, and
`project.LexEntry` still resolves against flexlibs. The import was a dead line.
It bound a name nothing used -- which is why the old advice appeared to work:
scripts that only touched the ~40 functions both wrappers share behaved
identically, and the ones that reached further failed in ways that looked like
missing APIs rather than like a wrong object.

`FromOpenProject()` is what that import was always trying to be. It makes the
imported class load-bearing: you use it to *convert* the instance you were given,
rather than hoping the import changed it.

### Migration: rewrite the first line of `Main()`

**Before -- works under the MCP, silently shallow under FlexTools:**
```python
from flexicon import FLExProject, LexEntryOperations   # the second name is unused

def Main(project, report, modifyAllowed):
    for entry in project.LexEntry.GetAll():            # flexlibs under FlexTools
        ...
```

**After -- portable:**
```python
from flexicon import FLExProject

def Main(project, report, modifyAllowed):
    fx = FLExProject.FromOpenProject(project)
    for entry in fx.LexEntry.GetAll():                 # flexicon in both hosts
        ...
```

Then use `fx` everywhere you used `project`. To find modules still needing it:

```bash
rg --type py -l 'def Main\(project' | xargs rg -l -v 'FromOpenProject'
```

### What a view will and will not do

An attached view is a view over a cache it does not own, so the lifecycle calls
that would end the host's session are refused rather than obeyed:

| Call | On an attached view |
|---|---|
| `Transaction()` | Supported -- use it |
| `UndoableOperation()` | `FP_TransactionError`; the host holds a session-long non-undoable envelope |
| `SaveChanges()` | `FP_RuntimeError`; the host owns the save |
| `CloseProject()` | Silent no-op -- returns `None`, never raises |

**The host saves, not your module.** Just return when you are done; FlexTools
persists on close. Verified live on two projects -- see
`docs/TRANSACTION_GUIDE.md`, "Special Case: Attached View".

A donor missing `project` or `writeEnabled` raises `FP_ParameterError` naming
every absent attribute and the donor's module, instead of an `AttributeError`
fifty frames deep inside an operation.

### Resolving objects: navigate, do not resolve a bare GUID

Unrelated to the bridge, but it bites first-time users of the shape above.
`project.Object(guid)` returns the object at its **base** `ICmObject` type:

```python
sense = fx.Object("07086e7d-...")
fx.Senses.GetGloss(sense)
# AttributeError: 'ICmObject' object has no attribute 'Gloss'
```

Objects reached by navigation come back correctly typed, so prefer that and skip
the cast entirely:

```python
sense = fx.LexEntry.GetAllSenses(entry)[0]
fx.Senses.GetGloss(sense)                    # fine
```

### What If I Can't Migrate Yet?

Nothing breaks. `FromOpenProject()` is purely additive -- existing modules keep
working exactly as before, including the ones with the dead import. You only need
the new line when you want the deep API under FlexTools.

Two environment failures are worth knowing about, because neither reads as one:

- `pyflexicon` **not installed** -> `ImportError` at module import, before
  `Main()` runs. FlexTools shows a load traceback naming a package.
- `pyflexicon` installed but **predating this release** -> imports cleanly, then
  dies on the first line of `Main()` with
  `AttributeError: type object 'FLExProject' has no attribute 'FromOpenProject'`.

Both mean the module is fine and the environment is not. `pip install -U
pyflexicon` in the Python that FlexTools runs -- which is not necessarily the one
on your `PATH`. Note also that `importlib.metadata.version("pyflexicon")` can
disagree with `flexicon.version` on editable installs, so trust the capability,
not the number:

```python
hasattr(FLExProject, "FromOpenProject")   # the only reliable probe
```

---

## Breaking Change: EtymologyOperations -- GetLanguage / SetLanguage deprecated (issue #325)

- `project.Etymology.GetLanguage(etym)` is deprecated. It now emits a
  `[WARN]` logger message and returns `project.Etymology.GetLanguages(etym)[0]`
  or `None`. Use `GetLanguages()` for the full ordered list.
- `project.Etymology.SetLanguage(etym, lang)` is deprecated. It now emits a
  `[WARN]` logger message and calls `SetLanguages([lang])`, replacing any
  existing sequence with a single-element list. Use `SetLanguages()` to set
  multiple languages.
- **NOTE: Prior to this fix, both methods were silently non-functional**
  (`LanguageRA` does not exist on the LCM). Any code that relied on
  `GetLanguage()` always returning `None`, or on `SetLanguage()` being a
  safe no-op, should be reviewed. The methods now operate correctly through
  `LanguageRS`.
- New methods: `GetLanguages(etym)` -> `list[ICmPossibility]` (ordered),
  `SetLanguages(etym, langs)` -> replaces entire `LanguageRS` sequence.

---

## Breaking Change: Sync payload key renames (issue #325)

Code that directly inspects dicts from `GetSyncableProperties` or constructs
dicts for `ApplySyncableProperties` must be updated:

- **EtymologyOperations**: Key `"LanguageRA"` replaced by `"language_rs"`.
  Old value: `str` GUID or `None`. New value: `list[str]` of GUID strings (empty
  list if no languages set). Update any equality checks or dict constructors
  targeting `"LanguageRA"`.

- **EtymologyOperations**: Key `"LanguageNotesRA"` removed. It was always
  `None`; remove any code that referenced it. The `"Source"` key (backed by
  `LanguageNotes` IMultiString) is unchanged.

- **LexReferenceOperations**: Key `"ReferenceTypeRA"` replaced by
  `"owner_guid"` (str GUID of the owning `ILexRefType`). New key `"targets_rs"`
  added (list of GUID strings, ordered). Note: providing a different
  `owner_guid` in an `ApplySyncableProperties` call is a structural change
  (delete old reference, create under new type) -- not an in-place update.

- **TextOperations**: Key `"MediaFilesRC"` replaced by `"media_uris"`
  (list of dicts: `{"uri": str, "file_guid": str|null}`). The old key was never
  populated; this is a functional replacement. Live verification of populated
  media requires a project with configured media files.

---

## Change: Sync payload key removal (issue #325)

- **LexSenseOperations**: Key `"DoNotShowMainEntryInRC"` removed from
  `GetSyncableProperties` output. It was always `frozenset()` (absent LCM
  field on `ILexSense`). Remove any code that branched on this key in sense
  sync dicts. Entry-level `DoNotShowMainEntryInRC` handling in
  `LexEntryOperations` is unchanged.

---

## Change: Sync payload addition (issue #325)

- **TextOperations**: Key `"Name"` added to `GetSyncableProperties` output
  (MultiString dict, same structure as `"Description"`). Sync comparisons and
  merges for texts now include the text title. Purely additive; no existing
  payload key is removed or renamed.

---

## Change: ConstChartMovedText Create model (issue #325)

- `IConstChartMovedTextMarker` must be created through
  `project.ConstChartMovedText.Create(word_group, preposed=...)`, which inserts
  the marker into `row.CellsOS` before setting properties. Do not instantiate
  via the factory and set `Preposed` on an unowned marker (raises
  `NullReferenceException`). `IConstChartWordGroup.MovedTextMarkerOA` does not
  exist; use `GetWordGroup(marker)` or read `WordGroupRA` on the marker.

---

## Change: AffixSlot wrapper (issue #542)

`AffixTemplate.prefix_slots` / `.suffix_slots` / `.proclitic_slots` /
`.enclitic_slots`, `POSOperations.GetAffixSlots`, and
`POSOperations.CreateAffixSlot` now return `AffixSlot` wrapper objects
instead of raw `IMoInflAffixSlot` objects. This is the read-side fix for
`IMoInflAffixSlot.Name` being an `IMultiUnicode`, not a string --
`slot.Name` used to require a manual `.BestAnalysisAlternative.Text` (or
similar) to print.

### What still works unchanged

Attribute access passes straight through to the wrapped LCM object, so
existing code keeps working without modification:

```python
slot = project.POS.CreateAffixSlot(verb, "PossConcord")
slot.Hvo          # still works (proxied)
slot.Name         # still an IMultiUnicode (proxied) -- use slot.name for text
slot.Optional     # still works (proxied)

# Passing the wrapper into another Operations method still works -- every
# resolver that accepts a slot unwraps AffixSlot automatically:
project.MorphRules.AddSlotToTemplate(template, slot, "prefix")
project.MSA.SetInflAffMsaSlots(sense, [slot])
```

### New, simpler reads

```python
slot.name       # str, "***" normalized to "" -- was slot.Name.BestAnalysisAlternative.Text
slot.optional   # bool -- was slot.Optional (still works, but .optional matches the other wrappers)
slot.affixes    # list[IMoInflAffMsa] filling the slot
```

### What breaks

Code that performs a pythonnet interface cast on the returned value, or
an `isinstance` check against the raw LCM interface, now fails because
`AffixSlot` is a plain Python wrapper object, not something pythonnet can
cast:

**Before:**
```python
slot = project.POS.CreateAffixSlot(verb, "PossConcord")
raw = IMoInflAffixSlot(slot)          # TypeError: object does not implement IMoInflAffixSlot
if isinstance(slot, IMoInflAffixSlot):  # never true; also never was, pre-#542
    ...
```

**After:**
```python
slot = project.POS.CreateAffixSlot(verb, "PossConcord")
raw = IMoInflAffixSlot(slot.lcm_object)   # unwrap first, then cast
if isinstance(slot, AffixSlot):
    ...
```

`slot.lcm_object` is the public unwrap property on every flexicon wrapper
(`LCMObjectWrapper.lcm_object`); it is the same object `AffixSlot.__init__`
was constructed from. Do not reach into `slot._obj` directly -- it is the
same value, but `lcm_object` is the supported public accessor.

---

## Breaking Change: new lexicon items publish everywhere again (issue #545)

4.10.0 made every flexicon-created entry, sense, subsense, and example
invisible in every publication until a caller opted it back in (the #338
default, which seeded `DoNotPublishInRC` with every publication on each
new item). 4.11.0 backs that out: like the FLEx GUI, a new item is
visible in every publication until a caller excludes it explicitly with
`AddDoNotPublishIn` (now also available at sense level --
`LexSenseOperations.AddDoNotPublishIn`).

### Who is affected

Only scripts written against 4.10.0 that relied on new items being born
excluded -- either by never calling the opt-back-in, or by working
around the missing sense-level call with raw LCM
(`sense.DoNotPublishInRC.Add(pub)`). Scripts written against 4.9.0 or
earlier already lived with publish-everywhere and are unaffected.

### Before (4.10.0) / After (4.11.0)

```python
entry = project.LexEntry.Create("word")
# 4.10.0: entry.DoNotPublishInRC holds every publication -> hidden everywhere
# 4.11.0: entry.DoNotPublishInRC is empty -> visible everywhere (FLEx GUI default)

# To hide an item from a publication under 4.11.0, exclude it explicitly:
project.LexEntry.AddDoNotPublishIn(entry, publication)
project.Senses.AddDoNotPublishIn(sense, publication)  # new in 4.11.0 (#545)
```

---


---

## Breaking Change: `InflectionClassCreate(name)` now requires `pos=` or `parent=`

### What Changed

`InflectionFeatureOperations.InflectionClassGetAll/Create/Delete` used
`MorphologicalDataOA.ProdRestrictOA` as the inflection-class store. That list
holds **exception features** (the FLEx UI term; LCM calls the list
`ProdRestrict`), not inflection classes. Inflection classes are owned by
`IPartOfSpeech.InflectionClassesOC`, or by a parent class's `SubclassesOC`.
(issue 631)

So a class can no longer be created from a name alone: it has to be told
which part of speech or parent class owns it.

### Before / After

```python
# BEFORE (wrote an IMoInflClass into the exception-features list)
ic = project.InflectionFeatures.InflectionClassCreate("First Declension")

# AFTER -- under a part of speech
noun = project.POS.Find("Noun")
ic = project.InflectionFeatures.InflectionClassCreate("First Declension", pos=noun)

# AFTER -- as a subclass of an existing class
sub = project.InflectionFeatures.InflectionClassCreate("Irregular", parent=ic)
```

`InflectionClassCreate("X")` with neither argument raises `FP_ParameterError`
naming both options. If both are given, `parent` wins; a warning naming both
is logged when the parent is not owned by that `pos`.

### Exception features

Use the new helpers for the `ProdRestrictOA` items:
`InflectionFeatures.ExceptionFeatureGetAll()`, `ExceptionFeatureFind(name)`,
`ExceptionFeatureCreate(name, abbreviation=None)`.

### Related behaviour changes (issue 630)

- `MSAOperations.GetExceptionFeatures/AddExceptionFeature/RemoveExceptionFeature`
  now work on affix MSAs and take `side="from"|"to"`.
- `GetExceptionFeatures` on an unclassified affix MSA, or on an inflectional
  affix MSA with `side="to"`, logs a warning and returns `[]`. Add/Remove still
  raise `FP_ParameterError`.
- `ChangeAffixVariant` now copies the "from" exception features between
  inflectional and derivational affixes and warns about what is really lost.

---

## Breaking Change: Pronunciation media is `ICmMedia`, not `ICmFile` (issue #828)

### What Changed

`ILexPronunciation.MediaFilesOS` owns `ICmMedia` objects. Each `ICmMedia`
*references* the `ICmFile` (the LinkedFiles path) through `MediaFileRA` and
carries its own `Label`. flexicon previously created an `ICmFile` and put it
straight into `MediaFilesOS` -- the wrong element type -- so the media
methods never worked as documented. 4.13.1 corrects this:

- `project.Pronunciations.AddMediaFile(pron, path, label=None)` now returns
  the **`ICmMedia`** it creates (previously documented as `ICmFile`). It is the
  same type `GetMediaFiles` returns.
- `project.Pronunciations.RemoveMediaFile(pron, media_or_hvo)` now **raises
  `FP_ParameterError`** when the media is not in that pronunciation, or when
  the object has no media collection. It previously returned without
  raising.
- A rejected `AddMediaFile` no longer copies the file into LinkedFiles first.
- Additive: `RemoveMediaFile` and `MoveMediaFile` accept an `ICmMedia`, its
  HVO, or the `ICmFile` it references.
- `Pronunciations.Duplicate(deep=True)` and `LexEntry.Duplicate(deep=True)`
  now copy each `ICmMedia` (new `ICmMedia`, same `ICmFile`, label copied).

### Before / After

```python
# BEFORE (4.13.0 and earlier)
f = project.Pronunciations.AddMediaFile(pron, "C:/audio/word.wav")
print(f.InternalPath)                 # assumed an ICmFile

# AFTER (4.13.1)
media = project.Pronunciations.AddMediaFile(pron, "C:/audio/word.wav",
                                            label="Speaker 1")
print(media.MediaFileRA.InternalPath)  # the ICmFile is one hop away

# Removing: pass the ICmMedia, its HVO, or the ICmFile
project.Pronunciations.RemoveMediaFile(pron, media)
```

Code that wrapped `RemoveMediaFile` in a "remove if present" pattern must
now catch `FP_ParameterError` or check `GetMediaFiles(pron)` first.

### Notebook records (`IRnGenericRec`, DataNotebook)

The same **`MediaFilesOS` element type** applies to notebook records, not only
pronunciations (`docs/API_ISSUES_CATEGORIZED.md`, Category 8):

- `project.DataNotebook.GetMediaFiles(record)` returns **`ICmMedia`** objects
  from `MediaFilesOS`, not bare LinkedFiles **`ICmFile`** catalog entries.
- `project.DataNotebook.AddMediaFile(record, media_file)` accepts a catalog
  **`ICmFile`** (or an **`ICmMedia`** already on that record) and stores
  **`ICmMedia`** in `MediaFilesOS`, with `MediaFileRA` pointing at the file
  (issue **#1259**).
- `project.DataNotebook.RemoveMediaFile` resolves **`ICmMedia`**, its HVO, or
  the referenced **`ICmFile`** (issues **#682**, **#828**).

Use `project.Media.Create` / `Find` for the LinkedFiles **`ICmFile`** catalog;
use `GetMediaFiles` return values (or their `.MediaFileRA`) when you need
paths and labels on the file behind a notebook attachment.

```python
record = project.DataNotebook.Find("Interview 1")
catalog = project.Media.Find("interview.wav")
project.DataNotebook.AddMediaFile(record, catalog)

for media in project.DataNotebook.GetMediaFiles(record):
  path = media.MediaFileRA.InternalPath
```

---

## Change: `LexReferences.GetAll` works (issue #829)

`project.LexReferences.GetAll(...)` read `ReferringLexReferences`, which
does not exist on `ILexSense` or `ILexEntry`, and raised on every call. It
now returns references project-wide (no argument), per sense, and per
entry (the entry's own references plus those of its senses and subsenses),
de-duplicated by HVO. No working caller can break; code that caught the
old exception as a "not supported" signal should drop that handling.

---

## Breaking Change: Allomorph inflection classes are affix-only (issue #830)

### What Changed

`InflectionClassesRC` exists only on `IMoAffixForm` (`MoAffixAllomorph` and
`MoAffixProcess`). `MoStemAllomorph` has no such field; a stem's inflection
class lives on its MSA (`InflectionClassRA`, atomic and per sense).
`Allomorphs.GetInflectionClasses`, `AddInflectionClass` and
`RemoveInflectionClass` were written against stem allomorphs and never worked
there. In 4.13.1 they operate on affix allomorphs:

| Call | Affix allomorph / affix process | Stem allomorph | Other class |
|---|---|---|---|
| `GetInflectionClasses` | the classes (was: always `[]`) | `[]` (unchanged) | `[]` |
| `AddInflectionClass` | adds, idempotent by HVO | raises `FP_ParameterError` | raises `FP_ParameterError` |
| `RemoveInflectionClass` | removes, no-op if absent | raises `FP_ParameterError` | raises `FP_ParameterError` |

The stem error names `project.MSA.SetInflectionClass`. In 4.13.0 the methods
only accepted stem allomorphs: `GetInflectionClasses` returned `[]` for every
allomorph (non-stem was filtered out, and `IMoStemAllomorph` has no
`InflectionClassesRC`), `AddInflectionClass` / `RemoveInflectionClass` raised
`FP_ParameterError` on affix allomorphs, and on stem allomorphs they failed on
the missing field.

### Before / After

```python
# BEFORE (4.13.0 and earlier): aimed at stem allomorphs
project.Allomorphs.AddInflectionClass(stem_allo, infl_class)

# AFTER (4.13.1): affix allomorphs
project.Allomorphs.AddInflectionClass(affix_allo, infl_class)

# For a stem, set the class on the MSA
project.MSA.SetInflectionClass(msa, infl_class)
```

### Who Is Affected

Callers that pass a stem allomorph: Get still returns `[]`, but Add and Remove
now raise `FP_ParameterError` (they failed on the missing field before), so
move that logic to `project.MSA.SetInflectionClass`. Callers that passed an
affix allomorph previously got an error from Add / Remove and `[]` from Get;
they now get working behaviour.

---

## Deprecation: `Examples` media methods are withdrawn (issue #831)

### What Changed

`ILexExampleSentence` has no `MediaFilesOS`, so the media methods never worked.
Example audio appears to be a file name stored in the audio writing-system
alternative of `Example` (observed in surveyed projects; not yet exercised by
flexicon tests). In 4.13.1 all five methods emit a `DeprecationWarning` and are
removed in 5.0:

| Method | 4.13.1 behaviour |
|---|---|
| `AddMediaFile`, `RemoveMediaFile`, `MoveMediaFile` | raise `FP_ParameterError` unconditionally, before any file copy or transaction (no write-enabled check) |

The writers previously raised `FP_ReadOnlyError` (project not write-enabled) or
`FP_NullParameterError` (`None` argument). They now raise `FP_ParameterError`
first, so `except` clauses that caught those types must catch
`FP_ParameterError`. The old return values are gone: `AddMediaFile` returned an
`ICmFile` and `MoveMediaFile` returned a `bool`.
| `GetMediaFiles` | returns `[]` |
| `GetMediaCount` | returns `0` |

### Before / After

```python
# BEFORE (4.13.0 and earlier)
project.Examples.AddMediaFile(example, "C:/audio/word.wav")

# AFTER (4.13.1): illustrative only. Audio file names were observed in the
# audio writing-system alternative in surveyed projects; this route is not yet
# exercised by flexicon tests. audio_ws_handle is a placeholder.
project.Examples.SetExample(example, "word.wav", wsHandle=audio_ws_handle)
```

There is no dedicated example-audio Operations API in 4.14.0: the five
withdrawn media methods remain the only surface until 5.0 removes them.
Continue using the audio writing-system alternative via `SetExample` (see
`_EXAMPLE_MEDIA_WITHDRAWN` in `ExampleOperations` for the exact withdrawal
message).

### Who Is Affected

Anyone calling an `Examples` media method. Writers now raise; readers silently
return an empty result, so check readers for code that relied on a count.

---

## Breaking Change: Dependent clauses take chart rows (issue #832)

### What Changed

`IConstChartClauseMarker.DependentClausesRS` holds `IConstChartRow` objects, not
markers. In 4.13.1:

- `AddDependentClause(marker_or_hvo, row_or_hvo)` and
  `InsertDependentClause(marker_or_hvo, index, row_or_hvo)` take an
  `IConstChartRow` or its HVO. The second argument was renamed (it was a
  marker); positional calls are unaffected, keyword callers must rename. A
  marker or any non-row object raises `FP_ParameterError`.
- `GetDependentClauses` returns `IConstChartRow`.
- `RemoveDependentClause` is unchanged (index-based).
- Add is idempotent by HVO.

Caveat: these methods write only `DependentClausesRS`. FLEx also sets the row's
`ClauseType` (Dependent, Speech, or Song) and the
`StartDependentClauseGroup` / `EndDependentClauseGroup` flags. A row left
`Normal` with both flags `False` is a state FLEx essentially never produces,
so flexicon logs `[WARN]` when the added row is `Normal` but does not change
those fields for you. There is no Operations helper in 4.14.0: set
`IConstChartRow.ClauseType` and the group flags through raw LCM before or
after the call, as FieldWorks would.

```python
# AFTER AddDependentClause: set row fields yourself when FLEx would
project.ConstChartClauseMarkers.AddDependentClause(marker, row)
# On the IConstChartRow (resolve from row_or_hvo as needed):
row.ClauseType = ...  # Dependent, Speech, or Song -- SIL.LCModel ClauseTypes
row.StartDependentClauseGroup = True
row.EndDependentClauseGroup = False
```

### Before / After

```python
# BEFORE (4.13.0 and earlier)
project.ConstChartClauseMarkers.AddDependentClause(marker, other_marker)

# AFTER (4.13.1)
project.ConstChartClauseMarkers.AddDependentClause(marker, row)  # or row.Hvo
```

### Who Is Affected

Callers passing a marker as the second argument (it previously never produced a
valid collection) and keyword callers using the old parameter name.

---

## Breaking Change: `Transaction()` is a real unit of work under `undoable=True` (4.14.0)

### What Changed

On a project opened with `writeEnabled=True` and `undoable=True` (the
default since 4.4.0), `project.Transaction(label)` now opens a liblcm
unit of work, exactly like `UndoableOperation(label)`. Before 4.14.0 it
returned a label that opened nothing: each Operations call inside the
block committed its own unit of work, and a raw LCM write inside the
block failed with `InvalidOperationException: Not in the right state to
register a change`.

| Behaviour inside `with project.Transaction(...)` (`undoable=True`) | Before 4.14.0 | 4.14.0 |
|------|------|------|
| Raw LCM write (`obj.Field = ...`, `set_String`) | Raises `InvalidOperationException` | Works |
| Exception leaves the block | Earlier Operations calls in the block stay committed | Everything written in the block is rolled back, then the exception is re-raised |
| Ctrl+Z / `project.Undo()` after the block | One step per Operations call | One step for the whole block, named by `label` |
| `project.SaveChanges()` inside the block | Saved | Raises `FP_TransactionError` (a unit of work is open) |
| Nested `Transaction()` / `UndoableOperation()` | Each committed separately | Joins the outer block; the outermost block owns commit and rollback |

Unchanged: `undoable=False` projects, read-only projects, and views from
`FromOpenProject()` (always `undoable=False`) still get the no-rollback
label.

### Migration

```python
# BEFORE: saved inside the block
with project.Transaction("import"):
    for word in words:
        project.LexEntry.Create(word, "stem")
    project.SaveChanges()          # 4.14.0: raises FP_TransactionError

# AFTER: save once the block has exited
with project.Transaction("import"):
    for word in words:
        project.LexEntry.Create(word, "stem")
project.SaveChanges()
```

```python
# BEFORE: relied on partial progress surviving a failure
try:
    with project.Transaction("import"):
        for word in words:
            project.LexEntry.Create(word, "stem")   # a failure on word 50 ...
except Exception:
    pass                                         # ... kept words 1-49

# AFTER: to keep partial progress, give each item its own block
for word in words:
    try:
        with project.Transaction(f"import {word}"):
            project.LexEntry.Create(word, "stem")
    except Exception as e:
        print(f"skipped {word}: {e}")
```

### Who Is Affected

`undoable=True` callers that call `SaveChanges()` inside a `Transaction()`
block, that catch an exception from a `Transaction()` block and expect the
writes before it to remain, or that count on one Ctrl+Z step per
Operations call.

## Behaviour Change: `MergeOperations` errors keep their type (issue #954, 4.14.0)

### What Changed

`flexicon.sync.MergeOperations.create_object`, `update_object` and
`delete_object` no longer wrap every failure in `RuntimeError("Object
creation failed: ...")`. The original exception propagates: an
`FP_ParameterError` from a refused value, a .NET exception from the LCM, a
`TypeError` from a bug. The one data condition `merge_ops` raised as a bare
`RuntimeError` is now `FP_RuntimeError`.

### Migration

```python
# BEFORE: every failure was a RuntimeError
try:
    merger.create_object(target_ops, source_obj, source_ops, parent_obj=entry)
except RuntimeError as e:
    log(e)

# AFTER: catch data errors by type; let programming errors surface
from flexicon.code.exceptions import FP_RuntimeError

try:
    merger.create_object(target_ops, source_obj, source_ops, parent_obj=entry)
except FP_RuntimeError as e:   # refused value, missing writing system, ...
    log(e)
```

### HierarchicalImporter import errors (issue #934, with #954)

`HierarchicalImporter` records a per-object failure in `SyncResult.errors`
only when `flexicon.sync.dependency_resolver.is_import_data_error(exc)` is
true. That covers `FP_RuntimeError`, `ValueError`, and LCM `.NET` exceptions
(`IMPORT_DATA_ERRORS`). **`FP_ReadOnlyError` is never treated as a per-object
data error** -- the whole import cannot proceed.

With **#954**, merge paths raise `FP_RuntimeError` for merge data conditions
instead of a plain `RuntimeError`. The importer **does not unwrap
`RuntimeError.__cause__`** to recover an inner exception, and a bare
`RuntimeError` is **not** classified as importable data. Programming errors
(`TypeError`, `AttributeError`, ...) propagate so bugs cannot hide inside
`SyncResult` (issue #934).

```python
# BEFORE (4.13.x mental model): catch RuntimeError around import; expect
# wrapped merge failures and sometimes __cause__ chaining
try:
    result = importer.import_with_dependencies("LexEntry", guids)
except RuntimeError as e:
    inner = getattr(e, "__cause__", e)
    log(inner)

# AFTER (4.14.0): data errors are typed; let programming errors raise
from flexicon.code.exceptions import FP_RuntimeError

try:
    result = importer.import_with_dependencies("LexEntry", guids)
except FP_RuntimeError as e:
    log(e)  # also appears on result.errors when raised per-object inside import
# TypeError / AttributeError from a bug: do not swallow -- fix the script
```

Offline contract: `flexicon/sync/tests/test_importer_resolver_933_934_927.py`
and `flexicon/sync/tests/test_importer_962_953_954.py`.

### Who Is Affected

Scripts that call `MergeOperations` directly and catch `RuntimeError`.
`SyncEngine`, `SelectiveImport` and `HierarchicalImporter` follow the rules
above; `FP_RuntimeError` is not a subclass of `RuntimeError`.

---

## Breaking Change: `flexlibs2` import alias removed at v5.0.0 (issue #240)

### What Changed

The distribution **`pyflexicon`** installs the **`flexicon`** package. A
compatibility package **`flexlibs2`** still re-exports the same modules so
legacy FlexTools / FlexTrans scripts on disk keep working:

```python
import flexlibs2
from flexlibs2 import FLExProject
from flexlibs2.code.lcm_casting import cast_to_concrete
```

Each `flexlibs2.*` import resolves to the **same module object** as the
matching `flexicon.*` path (identity is preserved for `isinstance` checks).
Importing `flexlibs2` emits a **`DeprecationWarning`** naming removal in
**v5.0.0**.

Nothing inside the shipped library may import `flexlibs2`; that boundary is
enforced by `tests/test_flexlibs2_alias_ratchet.py` (issue **#240**).

### Migration

```python
# BEFORE (legacy scripts, still works until v5.0.0)
import flexlibs2 as fl
project = fl.FLExProject.Open(path, writeEnabled=False)

# AFTER (preferred for all new and maintained code)
import flexicon
project = flexicon.FLExProject.Open(path, writeEnabled=False)
```

Replace every `flexlibs2` prefix with `flexicon` in your script tree, including
deep paths such as `flexlibs2.code.Grammar.*` → `flexicon.code.Grammar.*`.

To fail fast on any remaining alias use while you migrate:

```bash
python -W error::DeprecationWarning your_script.py
```

### Who Is Affected

Maintainers of FlexTools modules, FlexTrans pipelines, or ad hoc scripts that
still spell the old import name. After **v5.0.0** those imports will raise
`ModuleNotFoundError`; pin an earlier flexicon release only as a short-term
bridge while you update imports.

Offline documentation lock:
`tests/test_issue1222_migration_flexlibs2_offline.py`.

---

## Behaviour Change: Grammar LCM class names match the contract baseline (issue #960, 4.14.0)

### What Changed

**#960** adds an offline contract over every Grammar `*Operations.py`
module: each `ClassName` string passed to `_Resolve` / `resolve`, each
discriminator tuple (for example `_FEAT_DEFN_CLASSES`), and related literals
must name an interface present in
`tests/contract/snapshots/liblcm_baseline.json`, or one of the documented
abstract LCM bases (`MoAdhocProhib`, `MoCompoundRule`, `PhSegmentRule`,
`PhPhonRule`, `CmObject`). The guard is
`tests/test_grammar_lcm_class_names_contract.py`; it prevents the class of
bugs where Operations code invents a non-existent LCM type (issue #923).

As part of the same fix, `FsOpenFeature` was removed from
`_FEAT_DEFN_CLASSES` in `InflectionFeatureOperations` and
`PhonFeatureOperations`. The LCM model has no `IFsOpenFeature`; treating it
like `FsClosedFeature` / `FsComplexFeature` was incorrect.

### Migration

```python
# BEFORE (4.13.x): subclassing or patching Grammar operations could use
# invented ClassName strings; feature-definition routing included FsOpenFeature.
class_name = "FsOpenFeature"  # not in liblcm_baseline.json

# AFTER (4.14.0): only baseline-backed names (plus the abstract-base allowlist)
# pass the contract test; FsOpenFeature is not a feature-definition kind (#960)
# Use FsClosedFeature / FsComplexFeature (or the concrete feature type) instead.
```

Forks that added custom Grammar `*Operations` modules or extended resolver
tuples should run:

```text
python -m pytest tests/test_grammar_lcm_class_names_contract.py -m "not requires_live_project" -q
```

and align any new `ClassName` literals with `liblcm_baseline.json`.

Offline behaviour lock: `tests/test_grammar_lcm_class_names_contract.py`.
Live LCM: not required (static contract over source and baseline JSON).

### Who Is Affected

Maintainers with private Grammar operation subclasses or monkeypatches that
introduce new LCM `ClassName` strings without updating the baseline snapshot.
End-user scripts that only call public `FLExProject` Grammar APIs and do not
patch resolvers are unaffected.

---

## Behaviour Change: ad hoc prohibition name and description accessors (issue #967, 4.14.0)

### What Changed

Morpheme (`MoMorphAdhocProhib`) and allomorph (`MoAlloAdhocProhib`) ad hoc
co-prohibitions have no `Name` or `Description` fields on the LCM type.
**#967** stops `MorphRuleOperations` from treating them like grammatical
groups (`MoAdhocProhibGr`):

| Call | Morpheme / allomorph prohibition | Grammatical prohibition |
|------|----------------------------------|-------------------------|
| `GetName` / `GetDescription` | Returns `""` (no LCM field) | Returns stored text |
| `SetName` / `SetDescription` | No-op; does not open a transaction | Writes to LCM |
| `SetName(..., "")` | Still raises `FP_ParameterError` (empty name rejected before the no-op guard) | Writes or raises per usual rules |

`GetAllAdhocCoProhibitions()` docstring now states that only the grammatical
kind carries `Name` / `Description`. Wrapper `AdhocProhibition.name` /
`description` follow the same empty-string semantics on morpheme and allomorph
kinds (see also **#937**).

### Migration

```python
# BEFORE (4.13.x): callers could see AttributeError or assumed a name existed
morph_prohib = project.MorphRules.GetAllAdhocCoProhibitions()[0]
name = morph_prohib.Name  # direct LCM access fails on morpheme types

# AFTER (4.14.0): use MorphRuleOperations; expect "" and no-op sets (#967)
name = project.MorphRules.GetName(morph_prohib)  # ""
project.MorphRules.SetName(morph_prohib, "ignored")  # no-op, not an error
project.MorphRules.SetDescription(morph_prohib, "ignored")  # no-op
```

```python
# Grammatical groups behave as before
gr = project.MorphRules.CreateAdhocProhibitionGrammatical("My group", "notes")
project.MorphRules.SetName(gr, "Renamed")
assert project.MorphRules.GetName(gr) == "Renamed"
```

Offline behaviour lock:
`tests/operations/test_issue967_adhoc_prohibition_name_offline.py`.
Live verification: `specs/issue-967/evidence/live-967.md`.

### Who Is Affected

Scripts that called `MorphRuleOperations.GetName` / `SetName` /
`GetDescription` / `SetDescription` on morpheme or allomorph prohibitions and
relied on an exception, or that stored a non-empty name for those types.
Expect empty strings and silent no-op writes instead.

## Behaviour Change: `HierarchicalImporter` construction and lookup (#892, 4.14.0)

### What Changed

The public `flexicon.sync.HierarchicalImporter` could not be constructed in
4.13.x: `__init__` passed `(source_project, target_project)` to
`MergeOperations`, which accepts only the **target** project, so every call
raised `TypeError` before any import ran.

4.14.0 fixes construction and lookup:

| Behaviour | Before 4.14.0 | 4.14.0 |
|-----------|---------------|--------|
| `HierarchicalImporter(src, tgt)` | Always `TypeError` on `MergeOperations(...)` | Succeeds; merger is `MergeOperations(target_project)` only |
| Resolve object by GUID inside importer | N/A (never constructed) | `project.Object(guid)` on source/target |
| Unknown GUID | N/A | `FP_ParameterError` from `Object` → reported as a resolve/import error |
| `import_related(..., validate_references=...)` | Ignored | Honoured (same as `import_with_dependencies`) |

Creating objects through the importer (owned senses, examples, several types) may
still fail at merge time; see the **#926 / #932** migration entry when present.

### Migration

```python
# BEFORE (4.13.x): construction failed immediately
from flexicon.sync import HierarchicalImporter

importer = HierarchicalImporter(source, target)  # TypeError

# AFTER (4.14.0): construct, then run imports
importer = HierarchicalImporter(source, target)
result = importer.import_with_dependencies("LexEntry", [entry_guid], dry_run=True)
if result.num_errors:
    for err in result.get_errors():
        print(err)
```

```python
# AFTER (4.14.0): unknown GUIDs are data errors on the result, not uncaught exceptions
result = importer.import_with_dependencies("LexEntry", ["00000000-0000-0000-0000-000000000000"])
assert any(e.operation == "resolve" for e in result.errors)
```

```python
# AFTER (4.14.0): related import can skip reference validation when appropriate
result = importer.import_related(entry_guid, validate_references=False)
```

### Who Is Affected

Any script that imports `HierarchicalImporter` from `flexicon.sync` (including
demos added after the package rename). Integrators who worked around the
`TypeError` by avoiding the class should switch back to the supported importer
for dependency-aware copies; pair this entry with later 4.14.0 importer sections
(#933 / #934 / #927, #926 / #932, and dry-run counters).

## Behaviour Change: `HierarchicalImporter` resolver maps and error policy (#933 / #934 / #927, 4.14.0)

### What Changed

**#933 -- `DependencyResolver` maps.** Ownership and reference maps were
checked against live LCM interfaces. A sense's `MorphoSyntaxAnalysisRA` is an
entry-owned MSA, not a POS; with `resolve_references=True` the old map tried to
import the MSA as a part of speech. The resolver now reads POS through the cast
MSA (`PartOfSpeechRA`, or `FromPartOfSpeechRA` / `ToPartOfSpeechRA` on a
derivational MSA) and does not put the MSA in the graph. Bogus or unreadable
map entries were removed (`VariantEntryTypesRS`, `PhonEnvironmentsRC`,
`VariantFormEntryBackRefs`). Each object is cast to its concrete interface
before properties are read, because collection items and atomic references
often return a base interface that hides derived members. A map entry whose
suffix the ownership map cannot read (RS / RC where unsupported) raises
`ValueError` at resolver construction instead of being silently skipped.
Entry refs, entry-owned MSAs, pictures, extended notes and allomorph phone
environments are deliberately not followed (no faithful create path).

**#934 -- importer exceptions and dry runs.** `HierarchicalImporter` records
only data errors per object (`IMPORT_DATA_ERRORS`: `FP_RuntimeError` except
`FP_ReadOnlyError`, `ValueError`, and .NET exceptions from the LCM). Programming
errors (`TypeError`, `AttributeError`, …) propagate. Unsupported types raise
`FP_ParameterError` from `_get_operations` and stay per-object data errors. A
dry run increments `SyncResult.num_would_create` (and `would_create()`) instead
of counting would-be creates as `num_skipped`; `summary()` shows the counter
only when non-zero. With **#954**, `MergeOperations` keeps typed failures so
importers no longer depend on unwrapping `RuntimeError.__cause__`.

**#927 -- `import_related` and diagnostics.** `import_related` accepts an
optional `config` and honours `allow_cycles` and `validate_all` (shared
planning with `import_with_dependencies`). Cycle breaking closes an open cycle
list so the edge back to the start is considered. Log lines and
`CircularDependencyError` messages use ASCII (`->`), not emoji.

| Behaviour | Before 4.14.0 | 4.14.0 |
|-----------|---------------|--------|
| Sense MSA in resolver graph | Imported/cast as POS | POS read through MSA; MSA omitted |
| Importer `except Exception` | Programming errors logged as import errors | Only `IMPORT_DATA_ERRORS` recorded |
| Dry run counts | Objects to create counted as skipped | `num_would_create` / `would_create()` |
| `import_related` cycles / validation | Ignored ad hoc | `config.allow_cycles`, `config.validate_all` |

### Migration

```python
# BEFORE: dry-run "skipped" included objects that would be created
result = importer.import_with_dependencies(entry_guid, dry_run=True)
if result.num_skipped:
    print("nothing to do")  # misleading — creations were in num_skipped

# AFTER: inspect would-create separately
result = importer.import_with_dependencies(entry_guid, dry_run=True)
if result.would_create():
    print(f"would create {result.num_would_create} object(s)")
if result.num_errors:
    print(result.get_errors())
```

```python
# BEFORE: catching Exception swallowed importer bugs
try:
    importer.import_with_dependencies(entry_guid)
except Exception as e:
    log_import_failure(e)

# AFTER: catch data errors; let programming errors surface (or handle explicitly)
from flexicon.sync.dependency_resolver import is_import_data_error

try:
    importer.import_with_dependencies(entry_guid)
except Exception as e:
    if is_import_data_error(e):
        log_import_failure(e)
    raise
```

```python
# AFTER (4.14.0): related import honours config flags
from flexicon.sync import ImportConfig

cfg = ImportConfig(allow_cycles=False, validate_all=True)
result = importer.import_related(entry_guid, config=cfg)
```

Sense POS / domain relinking (#953) and default validation with
`importing_guids` (#962) are documented in their own migration entries.
Typed `MergeOperations` errors are **#954** (section above).

### Who Is Affected

Scripts driving `HierarchicalImporter` dry runs, log parsers expecting every
failure in `SyncResult.errors`, and tools calling `import_related` without
passing `ImportConfig`. Integrators who relied on broad `except Exception`
around imports to mask `TypeError` / `AttributeError` in custom Operations
wrappers.

## Behaviour Change: `HierarchicalImporter` creates owned objects under their owner (#926 / #932, 4.14.0)

### What Changed

`HierarchicalImporter` and `MergeOperations.create_object` no longer create
senses, subsenses, examples, allomorphs, pronunciations and similar owned
types with no owner. Each owned object is created under the target object
built from its source owner in the dependency graph, using an explicit per-class
`CREATE_STRATEGIES` table instead of guessing `Create()` arguments from
`GetForm` / `GetName`.

| Behaviour | Before 4.14.0 | 4.14.0 |
|-----------|---------------|--------|
| Owned object import | Often `Create()` with no parent; wrong guesses for many types | `parent_obj` required; recipe per Operations class |
| Graph type lookup | `project.LexSense` (no such accessor) | Maps to `Senses`, `Allomorphs`, ... |
| Root GUID fetch | Bare `ICmObject` hid `SensesOS` | `cast_to_concrete` before reading owned members |
| Entry + senses | Blank extra sense; lexeme form duplicated as allomorph | `create_blank_sense=False`; lexeme maps to `LexemeFormOA` |
| Empty required text | LCM error deep in `Create()` | `FP_ParameterError` naming the field before `Create()` |
| `SyncEngine` / `SelectiveImport` owned create | Confusing LCM failure | Clear `FP_ParameterError` (no parent passed) |

Unsupported types and morph types without a creation path still raise
`FP_ParameterError`. Cross-project morph types continue to match by analysis-language
name; only plain values cross projects.

### Migration

```python
# BEFORE (4.13.x): importer could "succeed" but omit the owned tree
importer = HierarchicalImporter(source, target)
result = importer.import_with_dependencies(entry_guid)
# entry in target with no senses — no error

# AFTER (4.14.0): use HierarchicalImporter for owned trees; cast lookups are internal
importer = HierarchicalImporter(source, target)
result = importer.import_with_dependencies(entry_guid)
assert result.num_created > 0  # senses/examples created under the target entry
```

```python
# BEFORE: direct MergeOperations.create_object on a sense without parent_obj
merger.create_object(target_sense_ops, source_sense, source_sense_ops)

# AFTER: pass the target owner (or use HierarchicalImporter)
merger.create_object(
    target_sense_ops,
    source_sense,
    source_sense_ops,
    parent_obj=target_entry,
)
```

Custom tools that called `create_object` on owned types from `SyncEngine` or
`SelectiveImport` (no parent in those call paths) must route through
`HierarchicalImporter`, supply `parent_obj`, or expect `FP_ParameterError`.

Writing-system behaviour for create-time text is covered separately (#891,
#939). Sense POS / domain relinking during import is **#953**; default
validation with `importing_guids` is **#962**.

### Who Is Affected

Scripts using `HierarchicalImporter` for entry or sub-lexicon import, and any
caller of `MergeOperations.create_object` on owned types without `parent_obj`.
Integrators upgrading from 4.13.x who relied on partial imports with no error.

## Behaviour Change: `HierarchicalImporter` default validation accepts real entries (#962, 4.14.0)

### What Changed

With `validate_references=True` (the default), `HierarchicalImporter` now
passes the GUIDs of every object it can create in the current dependency graph
to `LinguisticValidator.validate_before_create(..., importing_guids=...)`.
References, owners, and owned examples or subsenses among those GUIDs count as
satisfied instead of being reported as missing in the target.

The validator also checks the **part of speech behind the sense's MSA** —
`PartOfSpeechRA` on stem / unclassified affix MSAs, or `From` /
`ToPartOfSpeechRA` on derivational MSAs — not the sense's owned
`MorphoSyntaxAnalysisRA` object (MSAs are owned by the entry and are created on
the target during import, so they were never in the target when validation ran).

| Behaviour | Before 4.14.0 | 4.14.0 |
|-----------|---------------|--------|
| Entry import with default validation | Spurious CRITICAL/WARNING results (MSA "missing", same-run imports counted absent) | Validation matches what the importer can create in one run |
| POS behind sense grammar | Validated via owned MSA object | Validated via POS reference on the cast MSA |
| `SelectiveImport` validation | Same bug class when references omitted | `importing_guids` not passed (unchanged contract: ensure references exist or disable validation) |

Morph types (`MoMorphType`) still have no import path and must already exist in
the target project.

### Migration

```python
# BEFORE (4.13.x): many scripts disabled validation because the default lied
importer = HierarchicalImporter(source, target, validate_references=False)

# AFTER (4.14.0): keep the default; only disable when you intentionally skip checks
importer = HierarchicalImporter(source, target)  # validate_references=True
```

```python
# BEFORE: assumed every referenced POS had to exist in the target before import
# (because validation reported them missing even when the same run would create them)

# AFTER: import POS / domains / subcategories in the same dependency graph;
# owner chains for referenced sub-POS / sub-domains are pulled in as OWNERSHIP
# edges (#953). Morph types must still be pre-seeded in the target.
```

Custom callers that invoke `LinguisticValidator.validate_before_create`
directly should pass `importing_guids` when validating objects that will be
created together in one batch (same set the importer derives from its graph).

### Who Is Affected

Scripts using `HierarchicalImporter` with the default
`validate_references=True`, especially entry/sense imports that previously set
`validate_references=False` as a workaround, and tooling that reuses
`LinguisticValidator` outside the importer.

---

## Behaviour change: pronunciation and notebook `Title` use `{ws_id: text}` (#970, 4.14.0)

### What Changed

**#957** (see also open migration work **#1156**) moved LexSense, LexEntry, and
Example single `ITsString` fields to `{ws_id: text}` in
`GetSyncableProperties` / `ApplySyncableProperties`. **#970** extends the same
read and apply contract to:

| Operations class | Fields now `{ws_id: text}` on get |
|------------------|-----------------------------------|
| `PronunciationOperations` | `CVPattern`, `Tone` |
| `DataNotebookOperations` | `Title` on notebook records |

Before 4.14.0 these three fields were exported as plain `str` (when non-empty)
and applied through the base loop's legacy branch into the **target default
analysis writing system**, which mis-tagged text when source and target default
analysis writing systems differed (same class of bug as pre-#957 `Source` /
`Reference`).

Plain `str` values on apply are still accepted and still land in the default
analysis writing system, matching the #957 legacy path.

### Migration

```python
# BEFORE (4.13.x): hand-built pronunciation payload used bare strings
props = {"CVPattern": "CV", "Tone": "H"}

# AFTER (4.14.0): match GetSyncableProperties — dict per writing system
props = {"CVPattern": {"en": "CV"}, "Tone": {"en-fonipa": "H"}}
pron_ops.ApplySyncableProperties(pronunciation, props, ws_map=my_ws_map)
```

```python
# Notebook record title (#970)
props = {"Title": {"en": "Field note 12"}}
notebook_ops.ApplySyncableProperties(record, props, ws_map=my_ws_map)
```

### Who Is Affected

Integrators that build or consume sync property dicts by hand for pronunciations
or notebook records, or tests that assert bare `str` for `CVPattern`, `Tone`, or
`Title` in `GetSyncableProperties` output.

**Related:** #955, #956, #957, #970; migration notes for the #957 field set in
**#1156**.

## Behaviour Change: `CompareTo()` returns `CompareToDifferences` (issue #1007, 4.14.0)

### What Changed

`Operations.CompareTo()` still reports `(is_different, differences)`, but
`differences` is now a `CompareToDifferences` mapping (#1007). Every key is a
property name whose value is a two-tuple `(source_value, target_value)`, so the
documented iteration idiom stays safe:

```python
for name, (left, right) in differences.items():
    ...
```

Guid-only properties (for example `TranslationsOC` row `Guid` drift marked by
#995) are listed in the mapping for inspection, with their names collected on
`differences.guid_only_keys`. There is no `__guid_only_keys__` entry inside the
dict anymore — that interim shape broke unpack loops.

| Payload shape | Before 4.14.0 (#1007) | 4.14.0 |
|------|------|------|
| Iterate `differences.items()` as pairs | Could raise on a synthetic metadata key | Always `(v1, v2)` per key |
| Read guid-only property names | Not supported consistently | `differences.guid_only_keys` (tuple) |
| Type of `differences` | Plain `dict` | `CompareToDifferences` (`dict` subclass) |

`flexicon.sync` and merge paths read `guid_only_keys` via `getattr` and, from
#1082 onward, call `compareto_has_substantive_differences()` before treating
drift as substantive. See **CompareTo `guid_only_keys` on sync gates** when
that section is present in this guide.

### Migration

```python
# BEFORE (interim / brittle): skip magic keys by hand
for key, val in differences.items():
    if key.startswith("__"):
        continue
    left, right = val

# AFTER: unpack every entry; read metadata on the mapping object
from flexicon.code.Shared.compare_to import CompareToDifferences

is_different, differences = entry_ops.CompareTo(
    source_entry, target_entry, ops1=source_ops, ops2=target_ops
)
assert isinstance(differences, CompareToDifferences) or hasattr(
    differences, "guid_only_keys"
)
for name, (left, right) in differences.items():
    handle(name, left, right)
guid_only = getattr(differences, "guid_only_keys", ())
```

When deciding whether drift is user-visible, prefer
`compareto_has_substantive_differences(differences)` (#1082) or the built-in
sync APIs instead of reimplementing guid-only rules.

### Who Is Affected

Scripts that call `CompareTo()` directly, log difference dicts, or fork diff
logic outside `flexicon.sync`. Behaviour reference:
`tests/operations/test_issue1007_compareto_differences_contract.py`.
See also **#995** (example translation GUID-only CompareTo), **#1082** (sync gates).

## Behaviour change: `AllomorphOperations.Delete` promotes the first alternate (#945, 4.14.0)

### What Changed

Deleting an entry's **lexeme form** while `AlternateFormsOS` still has members
now succeeds and leaves the entry with a valid lexeme form. The **first**
alternate becomes the new lexeme form; LCM moves that object into `LexemeFormOA`
and deletes the old lexeme form.

Before 4.14.0 the implementation removed the first alternate from
`AlternateFormsOS` **before** assigning it to `LexemeFormOA`. Removing an owned
object from its owning sequence deletes it in the LCM, so the assignment always
raised `LcmObjectDeletedException` and the entry was left inconsistent.
Workarounds that manually promoted an alternate before calling `Delete` are no
longer required.

Deleting the lexeme form when there are **no** alternates still clears
`LexemeFormOA` to `None`. Deleting an **alternate** (not the lexeme form) is
unchanged: the object is removed from `AlternateFormsOS` only.

### Migration

```python
# BEFORE: failed when alternates existed (manual promotion was a workaround)
project.Allomorphs.Delete(lexeme_allomorph)  # -> LcmObjectDeletedException

# AFTER: first alternate becomes the lexeme form automatically
project.Allomorphs.Delete(lexeme_allomorph)
assert entry.LexemeFormOA.Hvo == first_alternate.Hvo
```

Re-read the entry from the LCM after delete if you cache allomorph handles;
promotion reuses the alternate's identity (same HVO), but the old lexeme form
object is deleted (`IsValidObject` is false).

Offline regression: `tests/operations/test_allomorph_delete_lexeme_form_offline.py`.
Live proof on `target_sandbox`: `tests/operations/test_allomorph_delete_lexeme_form_live.py`
(`specs/945-allomorph-delete-lexeme-form/evidence/`).

### Who Is Affected

Scripts that delete lexeme forms on entries with alternates, or that caught
`LcmObjectDeletedException` and treated it as expected behaviour. UI-oriented
lexicon editors that mirror FieldWorks lexeme-form promotion should align with
the automatic promotion semantics above.

---

## Behaviour change: sync merge keeps each writing-system alternative (#891, #939, #928, 4.14.0)

### What Changed

`MergeOperations.copy_properties` (and every merge path that copies multistring
text) used to read the source with a default-writing-system getter and write
everything into the **target default** writing system. When the projects used
different defaults (`pt` vs `en`, or a Sena 3 analysis tag vs Target `etu`),
later alternatives overwrote earlier ones under the wrong language (#891).

From 4.14.0 each source alternative is written to the target writing system with
the **same Id**: exact tag match first, then a case/separator-tolerant match.
An alternative whose writing system the target does not have is **skipped** and
logged at WARNING; it is never folded into the default. If one source Id maps to
two distinct target writing systems, `FP_ParameterError` is raised (surfaced from
`create_object` / `update_object` as a data error). Properties that are already
equal are not rewritten.

Follow-up **#939** / **#928** applied the same rules to paths that still used
default-WS-only getters:

| Path | Before | 4.14.0 |
|------|--------|--------|
| `copy_properties` fallback (ops without `GetSyncableProperties`) | Default WS only | Per-alternative #891 rules |
| `update_object(fields=[...])` | Default WS only | Per-alternative #891 rules |
| `create_object` create-time text (`CREATE_STRATEGIES`) | Default WS text into target default | Each WS the target has; optional `ws_map` (#929) |
| Etymology `Form` / `Gloss` on `Create()` | Passed to `Create()` once | Copied per WS after create |

When **none** of an object's text is in a writing system the target has, it is
not created (WARNING, `create_object` returns `None`) unless another imported
object depends on it; then it is created with FLEx's `***` placeholder in the
default slot (`needed_by_others` from `HierarchicalImporter`).

Cross-project **Id** mismatches without a `ws_map` still make alternatives look
"missing" even when the languages are the same string; pass `ws_map` on
`SyncEngine.sync`, `SelectiveImport`, and `HierarchicalImporter` entry points
(#929, #1064) or reconcile writing systems before diffing.

The wider **which fields** merge applies beyond gloss/form text is documented in
the **#941 / #952** section when issue **#1194** lands; this section is only
about **where each alternative is written**.

### Migration

```python
# AFTER: optional ws_map on merge -- Ids on the target project
merger.copy_properties(
    target_sense_ops,
    target_sense,
    source_sense,
    source_sense_ops,
    ws_map={3: 5, 7: 7},  # source WS id -> target WS id
)
```

Re-run a diff after upgrade if you sync between projects with different default
writing systems or inactive store tags (#997). Inspect logs for WARNING lines
about skipped alternatives instead of assuming silent success.

Offline regression for per-WS copy: `flexicon/sync/tests/test_merge_ops_writing_systems.py`.
Live cross-project checks: `tests/operations/test_issue891_merge_ops_ws_live.py`.

### Who Is Affected

Scripts that call `MergeOperations` directly, or that relied on merge/import
before 4.14.0 when multistring text appeared only under the target default
writing system. `SyncEngine`, `SelectiveImport`, and `HierarchicalImporter`
inherit the behaviour through `merge_ops`.

## Behaviour Change: CompareTo `guid_only_keys` on sync gates (issue #1082, 4.14.0)

### What Changed

`Operations.CompareTo()` can mark some reported property differences as
**guid-only**: the differences mapping exposes `guid_only_keys`, and only
properties outside that set are substantive (#1082).

`DiffEngine` and `MergeOperations.update_object` now call
`compareto_has_substantive_differences()` after `CompareTo()`. When every
remaining entry is guid-only, they treat the object as **unchanged** — no
MODIFIED row in diff output and no `copy_properties` on update. Translation
row drift explained by a prior `translation_guid_replacements` map (#1012,
#1019) is still evaluated before this short-circuit.

| Situation | Before 4.14.0 (#1082) | 4.14.0 |
|------|------|------|
| CompareTo lists only `guid_only_keys` properties | Diff reports MODIFIED; merge runs `copy_properties` | Diff unchanged; merge skips copy |
| CompareTo lists substantive + guid-only properties | Both paths process all listed keys | Substantive keys still drive diff/merge |
| Only `TranslationsOC` Guid drift, explained by remap map | Could still MODIFIED / copy | Remap check may clear drift (#1012) |
| CompareTo with `ws_map` reconciliation (#1074) | N/A to guid-only gate | `ws_map` applied first; guid-only gate runs on remaining differences |

### Migration

Integrators rarely call `CompareTo()` directly; sync and merge do. If you
mirror sync diff/merge logic or interpret CompareTo payloads yourself:

```python
# BEFORE: any non-empty differences dict meant "modified"
is_different, differences = source_ops.CompareTo(
    source_obj, target_obj, ops1=source_ops, ops2=target_ops
)
if is_different:
    merger.copy_properties(...)   # ran even when only guid-only keys differed

# AFTER: rely on flexicon.sync paths, or check substantive keys
from flexicon.code.Shared.compare_to import compareto_has_substantive_differences

is_different, differences = source_ops.CompareTo(
    source_obj, target_obj, ops1=source_ops, ops2=target_ops
)
if is_different and compareto_has_substantive_differences(differences):
    merger.copy_properties(...)
```

Use `SyncEngine.compare` / `SyncEngine.sync` or `MergeOperations.update_object`
rather than reimplementing this gate. Pair with `translation_guid_replacements`
from the prior apply or import run when diffing translation rows (#1012).

### Who Is Affected

Custom sync tooling that called `CompareTo()` and treated any `is_different`
as proof of substantive drift, or that ran `copy_properties` without the
guid-only filter. Runtime behaviour reference:
`tests/test_issue1082_compareto_guid_only_offline.py`,
`flexicon/sync/tests/test_diff_compareto_guid_only_1082.py`,
`flexicon/sync/tests/test_merge_ops_compareto_guid_only_1082.py`.
See also **#1012** (translation Guid remap), **#1074** (CompareTo `ws_map`).

---

## Behaviour change: `SyncEngine` forwards `ws_map` on compare (issue #1064, 4.14.0)

### What Changed

Cross-project sync compares multistring fields using writing-system Ids. From
**#949**, `DiffEngine.compare` accepts `ws_map` `{source_ws_id: target_ws_id}` so
Gloss or Analysis text that differs only by Id mapping is not treated as
substantive drift.

Before **#1064**, `MergeOperations` create/update paths could honour `ws_map` while
the **compare** step inside `SyncEngine.sync` omitted it. Integrators therefore saw
false **modified** counts when they passed `ws_map` only to `sync()`, or when they
called `SyncEngine.compare` without the same map the merge path would use.

| Surface | 4.14.0 behaviour |
|---------|------------------|
| `SyncEngine.compare` | Accepts `ws_map` and forwards it to `DiffEngine.compare` (#1064). |
| `SyncEngine.sync` | Passes the same `ws_map` into the internal `compare` before create/update/delete (#1064). |
| `FieldMatchStrategy` | When the strategy instance has no embedded map, `compare` may still apply `ws_map` via `_strategy_with_ws_map` (#1066). |

CompareTo-time reconciliation for mapped multistrings is **#1074** (**#1170**). Broad
`ws_map` / `sync_engine` / translation Guid migration is **#1114**.

### Migration

```python
from flexicon.sync import SyncEngine

ws_map = {"aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee": "ffffffff-1111-2222-3333-444444444444"}

engine = SyncEngine(source_project, target_project)

# Diff-only: pass ws_map here or mapped fields look modified (#1064).
preview = engine.compare(object_type="LexEntry", ws_map=ws_map)
print(preview.num_modified)

# Full sync: one map for compare and apply (#1064 + merge path #941).
result = engine.sync(object_type="LexEntry", ws_map=ws_map)
```

```python
# BEFORE 4.14.0 (pitfall): custom pipeline that compared without ws_map
diff = engine.compare("LexSense")  # missing ws_map
engine.sync("LexSense", ws_map=ws_map)  # diff and apply disagree on "modified"

# AFTER: use the same ws_map on compare and sync
diff = engine.compare("LexSense", ws_map=ws_map)
if diff.num_modified:
    engine.sync("LexSense", ws_map=ws_map)
```

### Who Is Affected

Scripts that call `SyncEngine.compare` or rely on the pre-sync diff inside
`SyncEngine.sync` when source and target projects use different writing-system
Ids for the same analysis language. Offline behaviour reference:
`tests/test_issue1064_sync_engine_compare_ws_map_offline.py`.

---

## Behaviour change: each sync create gets its own translation Guid remap bucket (issue #1071, 4.14.0)

### What Changed

**#1071** isolates translation-row Guid remap metadata **per create** on the
merge path:

| Surface | 4.14.0 behaviour |
|---------|------------------|
| `MergeOperations.create_object` | Calls `begin_per_object_translation_guid_capture` immediately before `copy_properties`, clearing stale remap state on the merger and on the target `ExampleOperations` instance (#1047). |
| `SyncEngine.sync` create changes | When `create_object` regenerated translation identities, the create `SyncChange` may include `details["translation_guid_replacements"]` for **that object only**, mirroring the update path (#1019). |
| `SyncResult.translation_guid_replacements` | Cumulative map across the whole sync pass; engine `compare()` on the next run can treat explained guid-only drift as unchanged (#1012, #1082). |

Before **#1071**, remap state from one create could leak into the next create's
`SyncChange.details` or into ops-local readers, so multi-create sync passes were
hard to audit. Import create `SyncChange.details` for **#1078** and lexeme-form
prelude **#1080** build on the same per-object capture; broad `ws_map` /
`sync_engine` wiring is **#1114**; import-focused **#1168** documents the import
slice without replacing this per-create contract.

### Migration

```python
from flexicon.sync import SyncEngine

engine = SyncEngine(source_project, target_project)
result = engine.sync(changes)

# Read remaps per create, not only from the top-level result dict.
for change in result.changes:
    if change.change_type != "create":
        continue
    details = change.details or {}
    per_object = details.get("translation_guid_replacements") or {}
    if per_object:
        print(change.object_guid, per_object)

# Whole-pass map for the next compare():
print(result.translation_guid_replacements)
```

```python
# Custom merge: each create_object resets ops-local remap readers (#1050).
merger = MergeOperations(target_project)
for source in sources:
    merger.begin_per_object_translation_guid_capture(target_project.Examples)
    created = merger.create_object(
        target_project.LexEntry,
        source,
        source_ops,
        target_ops,
        parent_obj=entry,
    )
    # Prefer merger.details_for_last_translation_guid_replacements() or
    # TakeLastTranslationGuidReplacements() on the same thread that ran apply.
```

Do not assume `GetLastTranslationGuidReplacements()` after a second
`create_object` without an intervening `TakeLast…` still shows the first
object's remaps (#1019). Thread-local reads return `{}` off the applying thread
(**#1050**).

### Who Is Affected

Scripts that call `MergeOperations.create_object` in a loop, or that audit
`SyncResult.changes` after `SyncEngine.sync`, and need accurate per-row
translation Guid remap metadata. Offline behaviour references:
`flexicon/sync/tests/test_merge_translation_guid.py` and issue **#1078** importer
tests.

---

## Behaviour change: sync merge copies the full syncable payload (issues #941, #952, 4.14.0)

### What Changed

`MergeOperations.copy_properties` is the shared apply path behind
`SyncEngine.sync`, `SelectiveImport`, and `HierarchicalImporter` when an
object's properties are copied onto an existing target row.

Before 4.14.0 it read the source with `GetSyncableProperties` but wrote only
six hard-coded keys (form, gloss, definition, and similar scalars). Publication
settings, sense notes, etymology languages, example translations, feature
structures, and most references were **silently not synced** (#941). An
allomorph's `MorphTypeRA` arrived as a GUID string and was passed to
`SetMorphType`, which raised `TypeError`; the morph type was skipped with a
WARNING and never copied (#952).

From 4.14.0 the merge path sends the differing keys from the source payload to
the target ops `ApplySyncableProperties(..., fill_gaps=False, ws_map=ws_map)`
inside one transaction. Each Operations class handles its own shapes (for
example rebuilding `TranslationsOC` or publication settings). Keys whose source
value already equals the target's are omitted. Unresolved `*RA` GUID strings are
looked up in the **target** project and assigned when the object exists;
morph-type GUIDs are shared across projects and resolve the same way (#952).

| Topic | Before 4.14.0 | 4.14.0 (#941 / #952) |
|-------|----------------|----------------------|
| Fields synced by `copy_properties` | Six scalar keys only | Full `GetSyncableProperties` surface via `ApplySyncableProperties` |
| Allomorph morph type | Skipped (`TypeError` on GUID string) | Applied when stem/affix class matches |
| `HomographNumber` | Not in the six-key table | Still not copied (target assigns its own homographs) |
| Empty source value (`None`, `""`) | N/A | Does **not** clear a non-empty target |
| `ApplySyncableProperties` failure | Often logged per property | Propagates; `create_object` deletes the row it just created |

Optional `ws_map` on merge/import entry points remaps writing-system Ids across
projects (#929, #1064). Translation-row `Guid` remap hand-off and `sync_engine`
wiring are documented separately when issue **#1114** lands; this section is only
about **which fields** merge apply copies.

### Migration

```python
from flexicon.sync import MergeOperations

merger = MergeOperations(target_project)

# Same entry point as before, but apply now runs the target class's full sync
# surface (example translations, publications, MSA features, morph type, ...).
changed = merger.copy_properties(
    target_entry_ops,
    target_entry,
    source_entry,
    source_entry_ops,
    ws_map={3: 3},  # optional cross-project WS id map
)
```

Callers that assumed only gloss/definition-like text synced should re-run a diff
after upgrade: objects that looked unchanged before may now pick up publication
or translation data. If you depend on **not** overwriting target-only fields,
use selective import filters or a custom merge -- empty source strings still do
not clear the target.

For morph types, ensure the source morph type's stem/affix kind matches the
target allomorph's LCM class; a stem-to-affix mismatch is skipped with a WARNING
rather than corrupting the form.

Offline regression for importer integration with the wider merge surface:
`flexicon/sync/tests/test_importer_962_953_954.py`.

### Who Is Affected

Scripts that call `MergeOperations.copy_properties` directly, or that used merge/
import before 4.14.0 and assumed the six-key limitation still applies.
`SyncEngine`, `SelectiveImport`, and `HierarchicalImporter` inherit the new
behaviour automatically.

---

## Behaviour change: `skip_existing=False` re-import must not duplicate owned children (issue #978, 4.14.0)

### What Changed

`HierarchicalImporter` uses `DependencyConfig.skip_existing` (default **True**).
With `skip_existing=True`, the dependency resolver stops when an object's GUID
is already in the target -- the usual one-shot import path.

With **`skip_existing=False`**, the resolver still walks an entry's owned tree
even when that entry already exists in the target (for example to refresh data
after a partial first pass). Entries, senses and examples keep their **source
GUID** from 4.14.0 (#973), so a second pass finds them and skips creation.

Before **#978**, alternate forms (`Allomorphs`), pronunciations and etymologies
were still created with **new** GUIDs each time. A re-import with
`skip_existing=False` therefore **duplicated** those owned children under the
same target entry. From 4.14.0 the importer passes each source GUID into
``Create(..., guid=...)`` for those types (same pattern as entries and senses),
so a second run locates the rows already under the owner and does not create
them again.

| Situation | Before 4.14.0 (`skip_existing=False`) | 4.14.0 (#978) |
|-----------|----------------------------------------|---------------|
| Second hierarchical import of the same entry | Duplicate allomorphs / pronunciations / etymologies | Owned children found by source GUID; counts unchanged |
| Default `skip_existing=True` re-run | Entry skipped (unchanged) | Unchanged |

### Migration

```python
from flexicon.sync import HierarchicalImporter
from flexicon.sync.dependency_resolver import DependencyConfig

# Non-default: refresh an entry subtree even when the entry GUID exists.
config = DependencyConfig(skip_existing=False)
importer = HierarchicalImporter(source_project, target_project)

result = importer.import_with_dependencies("LexEntry", [entry_guid], config=config)
# Safe to repeat: alternate forms, pronunciations and etymologies are not
# duplicated on a second run (offline regression: flexicon/sync/tests/test_importer_978.py).

result2 = importer.import_with_dependencies("LexEntry", [entry_guid], config=config)
```

If you relied on counting owned children to detect a re-import, switch to stable
keys (form text, order, or GUID) -- duplicate rows from 4.13.x are data to clean
up manually, not something a third import removes.

### Who Is Affected

Scripts that set `DependencyConfig(skip_existing=False)` on
`HierarchicalImporter.import_with_dependencies` or `import_related`, especially
automated re-runs against the same target. Callers using the default
`skip_existing=True` are unaffected.

### Related shipped issues

Source GUID retention and sibling import order: **#972**, **#973** (see also
cron doc issue **#1152** when that migration section lands). Translation-row
Guid remap and `sync_engine` wiring are separate (**#1051**, **#1114**).

---

## Behaviour Change: `HierarchicalImporter` owns a `SyncEngine` (issue #1051, 4.14.0)

### What Changed

**#1051** makes translation-row Guid remap hand-off **unconditional** on
hierarchical import. Every import run updates a pair-scoped
``SyncEngine.translation_guid_replacements`` map (the same finalize path as
**#1046**), not only when the caller remembered ``sync_engine=``.

| Caller | 4.13.x | 4.14.0 (#1051) |
|--------|--------|----------------|
| ``HierarchicalImporter(source, target)`` | Remaps on ``SyncResult`` only if you passed ``sync_engine`` | A dedicated ``SyncEngine(source, target)`` is created; read ``importer.sync_engine`` |
| ``HierarchicalImporter(..., sync_engine=engine)`` | Shared map when passed | Unchanged — explicit engine still wins |
| Follow-on ``compare()`` / ``sync()`` | Easy to drop remaps between import and diff | Use ``importer.sync_engine`` or the engine you passed in |

``SyncResult.translation_guid_replacements`` still lists remaps for **that**
import run; the engine map is **cumulative** across runs on the same pair.

Offline contracts: ``tests/operations/test_issue1051_importer_sync_engine_offline.py``,
``flexicon/sync/tests/test_sync_engine_translation_guid_remap.py`` (see ``#1051:`` cases).

### Migration

```python
# BEFORE (4.13.x): remaps reached SyncEngine only when you wired sync_engine yourself
importer = HierarchicalImporter(source, target)
result = importer.import_with_dependencies("LexEntry", [entry_guid])
# engine.translation_guid_replacements stayed empty unless you built one earlier

# AFTER (4.14.0): default engine is always available (#1051)
importer = HierarchicalImporter(source, target)
result = importer.import_with_dependencies("LexEntry", [entry_guid])
engine = importer.sync_engine
diff = engine.compare(
    "LexEntry",
    translation_guid_replacements=engine.translation_guid_replacements,
)
```

```python
# Shared import + sync workflow: pass one SyncEngine for both steps
from flexicon.sync import HierarchicalImporter, SyncEngine

engine = SyncEngine(source, target)
importer = HierarchicalImporter(source, target, sync_engine=engine)
result = importer.import_with_dependencies("LexEntry", [entry_guid])
assert result.translation_guid_replacements
engine.sync("LexEntry")  # same cumulative remap map
```

Demos: ``examples/hierarchical_import_demo.py`` (default ``importer.sync_engine``),
``examples/sync_hierarchical_demo.py`` (explicit shared engine).

### Who Is Affected

Integrators that run hierarchical import and a separate compare/sync pass on the
same project pair. Sibling docs: **#1046** / **#1166** (remap reach on merge paths),
**#1060** / **#1176** (``SelectiveImport`` engine hand-off), **#1114** (broad
``ws_map`` and ``translation_guid_replacements`` kwargs).

---

## Behaviour Change: `AdhocProhibition` exposes real LCM members (issue #937, 4.14.0)

### What Changed

**#937** aligns the `AdhocProhibition` wrapper, `ProhibitionCollection`, and
`docs/USAGE_PROHIBITIONS.md` with the LCM. Ad hoc co-prohibitions are one of
three concrete types (`MoAdhocProhibGr`, `MoMorphAdhocProhib`, `MoAlloAdhocProhib`);
the wrapper no longer advertises members that no interface has.

| Surface | Before 4.14.0 (stale guide / wrapper) | 4.14.0 |
|--------|----------------------------------------|--------|
| Morpheme / allomorph “name” | Some call paths raised or implied a `Name` field | Wrapper `name` / `description` are `""`; use `adjacency`, `disabled`, `first_item`, `items` |
| Fictional refs | `FeatureRA`, `MorphemeRA`, `ProhibitedMorphemeRA`, `AllomorphRA`, ... | Removed; read morphemes via `FirstMorphemeRA` + `RestOfMorphsRS` (and allomorph analogues) through `items` |
| Bulk access | Assumed `GetAllAdhocCoProhibitions()` returned a collection | Wrap the iterable: `ProhibitionCollection(project.MorphRules.GetAllAdhocCoProhibitions())` |
| `MorphRuleOperations.GetName` / `SetName` on morpheme or allomorph prohibitions | Could fail when the LCM type has no `Name` | **#967:** getters return `""`, setters no-op (grammatical groups unchanged) |

Contract: `tests/test_adhoc_prohibition_contract.py` against
`tests/contract/snapshots/liblcm_baseline.json`.

### Migration

```python
# BEFORE (4.13.x): fictional wrapper attributes or raw interface guessing
prohib = project.MorphRules.GetAllAdhocCoProhibitions()[0]
# prohib.MorphemeRA  # never existed on the LCM interface

# AFTER (4.14.0): wrap once, read the unified surface (#937)
from flexicon.code.Grammar.prohibition_collection import ProhibitionCollection

for prohib in ProhibitionCollection(project.MorphRules.GetAllAdhocCoProhibitions()):
    if prohib.is_grammatical_prohibition:
        print(prohib.name, len(prohib.members))
    else:
        for msa_or_form in prohib.items:
            print(msa_or_form.ShortName)
```

```python
# BEFORE: GetName could raise on a morpheme prohibition
name = project.MorphRules.GetName(morph_prohib)

# AFTER (#967): empty string when the type has no Name field
name = project.MorphRules.GetName(morph_prohib)  # ""
project.MorphRules.SetName(morph_prohib, "ignored")  # no-op, not an error
```

### Who Is Affected

Scripts that imported `AdhocProhibition` members from an old usage guide, or that
called `MorphRuleOperations.GetName` / `SetName` on morpheme or allomorph
prohibitions expecting a name or an exception. Full property tables live in
`docs/USAGE_PROHIBITIONS.md`.

---

## Behaviour Change: hierarchical import relinks senses to POS and domains (issue #953, 4.14.0)

### What Changed

**#953** finishes `HierarchicalImporter` imports by relinking each sense the run
created to grammatical and semantic metadata in the **target** project:

| Step | 4.14.0 behaviour |
|------|------------------|
| Morphosyntactic analysis | Each new sense gets an MSA on its **entry** (`MSAOperations.CreateStem` / `CreateInflAff` / `CreateUnclassifiedAffix` / `CreateDerivAff`) of the same **class** as the source MSA, named against the mapped POS. |
| Shared source MSA | Senses that shared one source MSA share the new MSA (`Senses.SetGrammaticalInfo`). |
| Part of speech | Resolved to the object this import created from the source reference, else the target object with the same GUID. |
| Semantic domains | Attached with `Senses.AddSemanticDomain` using the same resolution rule. |
| Sub-POS / sub-domains | `DependencyResolver` adds **OWNERSHIP** edges for owner chains so nested categories import before dependents (#953). |

**Not** relinked or copied by this pass: inflection class, affix slots, and
feature values on the MSA (text and scalar sync still follow `copy_properties` /
`ApplySyncableProperties` elsewhere).

Default pre-create validation (**#962**) now checks the POS behind the cast MSA
(not the entry-owned MSA handle in the target), and `validate_before_create(...,
importing_guids=...)` treats references satisfied by objects created in the same
import graph. Merge error types for importer failures are documented above
(**#954**).

### Migration

```python
# BEFORE (4.13.x): imported senses often had no POS / domains in the target
importer.import_with_dependencies(source_project, entry_guids)
# MorphoSyntaxAnalysisRA and SemanticDomains might be missing or stale

# AFTER (4.14.0): rely on the built-in post-create relink (#953)
importer.import_with_dependencies(source_project, entry_guids)
for sense in created_senses:
    assert sense.MorphoSyntaxAnalysisRA  # MSA on the entry, POS wired
    assert sense.SemanticDomainsOC.Count >= expected_domains
```

```python
# Custom validation: pass the GUID set this run can create (#962)
graph_guids = {node.guid for node in importer.pending_nodes}
validator.validate_before_create(obj, importing_guids=graph_guids)
```

### Who Is Affected

Scripts that call `HierarchicalImporter` directly and previously patched POS,
MSA, or semantic-domain links by hand after import. `SelectiveImport` uses a
subset of the same validation rules but does not perform the full **#953**
relink pass.

Live verification: `specs/962-953-954-importer-links/evidence/live-962-953-954.md`.
Offline behaviour tests: `flexicon/sync/tests/test_importer_962_953_954.py`.
Import order / source-GUID preservation siblings: **#972** / **#973** (see
`CHANGELOG.md`). Writing-system maps on hierarchical import: **#1062** /
migration umbrella **#1114**.

---

## Behaviour Change: translation Guid remap reads vs consumption (issue #1019, 4.14.0)

### What Changed

**#1019** separates **reading** translation-row Guid remaps from **consuming**
them on shared ``ExampleOperations``:

| API | Behaviour |
|-----|-----------|
| ``GetLastTranslationGuidReplacements()`` | Returns a copy of remaps from the most recent ``ApplySyncableProperties`` on this thread; leaves the bucket intact. |
| ``TakeLastTranslationGuidReplacements()`` | Returns the same map and **clears** the bucket so later applies cannot leak state (#1019). |
| ``flexicon.sync`` merge paths | Call ``TakeLast…`` (or discard stale ops state at ``update_object`` start, **#1047**) and accumulate remaps on ``MergeOperations`` / ``SyncResult``. |

After engine merge, a direct ``GetLast…`` on ``project.Examples`` is often
``{}`` even when remaps were recorded during the merge, because the merger
already took them.

Thread-local storage (**#1050**, migration **#1134**) still applies: only the
thread that ran ``ApplySyncableProperties`` has bucket state. Engine-level remap
maps (**#1114**) are the durable source for the next ``compare()`` /
``sync()`` pass.

### Migration

```python
# AFTER a direct ApplySyncableProperties (custom script, same thread):
props = {...}
project.Examples.ApplySyncableProperties(example, props)
remap = project.Examples.GetLastTranslationGuidReplacements()
if remap:
    record_for_next_diff(remap)

# OR consume explicitly so a later apply cannot see stale remaps:
remap = project.Examples.TakeLastTranslationGuidReplacements()
```

```python
# BEFORE (4.13.x mental model): poll GetLast after SyncEngine.merge
result = engine.sync(...)
remap = project.Examples.GetLastTranslationGuidReplacements()  # often {}

# AFTER (4.14.0): read engine / merger aggregates
result = engine.sync(...)
cumulative = result.translation_guid_replacements
per_update = merger.GetLastUpdateTranslationGuidReplacements()
```

```python
# Custom MergeOperations.update_object wrapper: do not assume GetLast survives
merger.update_object(target_ops, source_obj, source_ops, ...)
# merger already called TakeLast on target_ops.Examples — read merger state.
```

### Who Is Affected

Scripts that call ``ExampleOperations.ApplySyncableProperties`` directly and
then hand remaps to a custom diff engine, or that read ``GetLast…`` after
``flexicon.sync`` merge/update paths. See **#1114** for ``translation_guid_replacements``
on ``SyncEngine`` / importers; **#1134** for cross-thread ``GetLast…`` returning
``{}``; offline behaviour: ``tests/operations/test_issue1019_translation_guid_stale_offline.py``.

---

## Behaviour Change: homograph numbers in merge and compare (issues #941, #1037, #1086, #1096)

### What Changed

Cross-project sync treats **homograph numbers** differently for **LexEntry**
vs **Variant** (`ILexEntryRef`) payloads:

| Surface | LexEntry merge | Variant merge |
|---------|----------------|---------------|
| ``HomographNumber`` in sync payload | Usually absent or ignored for apply | **#1037** exports the **owning entry** homograph on ``GetSyncableProperties`` |
| ``MergeOperations`` apply (**#941**) | ``NOT_COPIED`` — target project keeps its own numbering | **#1086** applies homograph to the owner entry (``NOT_COPIED`` only skips LexEntry-style merges) |
| CompareTo / diff gates (**#1096**) | Homograph-only drift is **non-actionable** (merge will not copy it) | Owning-entry homograph drift stays **actionable** |

``flexicon.sync`` uses ``compareto_has_merge_actionable_differences`` (in
``flexicon.code.Shared.compare_to``) alongside the **#1082** ``guid_only_keys``
gate. Custom scripts that call ``CompareTo`` or walk diff payloads by hand
should use the same helper instead of treating every differing key as a required
update.

See migration **#1122** for the general ``update_object`` CompareTo gate
story; **#1120** documents the same homograph rules in ``API_ISSUES_CATEGORIZED``
(**#941** section).

### Migration

```python
# BEFORE: homograph-only LexEntry drift looked like a required sync update
diff = target_ops.CompareTo(target_entry, source_props)
if diff:
    schedule_modified(target_entry)  # perpetual MODIFIED when only HomographNumber differs

# AFTER (4.14.0): ignore NOT_COPIED keys unless you are on VariantOperations
from flexicon.code.Shared.compare_to import compareto_has_merge_actionable_differences

if compareto_has_merge_actionable_differences(diff, target_ops):
  schedule_modified(target_entry)
```

```python
# Variant payloads carry owner homograph — merge apply must honour it (#1037 / #1086)
props = variant_ops.GetSyncableProperties(variant_ref)
assert "HomographNumber" in props  # owning LexEntry number for sync
# flexicon.sync MergeOperations forwards this to the target owner entry on apply
```

```python
# LexEntry merge still never copies source homograph scalars (#941)
merger.copy_properties(target_entry, source_props, LexEntryOperations, ...)
# HomographNumber in source_props is skipped; target numbering unchanged
```

### Who Is Affected

Integrators running custom merge or diff logic outside ``flexicon.sync`` who
assumed ``HomographNumber`` in a CompareTo dict always implies a write, or who
sync variants without reading the owning-entry homograph field. Offline
behaviour references: ``flexicon/sync/tests/test_merge_ops_apply_syncable.py``
(homograph never copied on LexEntry apply) and
``tests/test_issue1096_lexentry_homograph_compare_offline.py`` (#1096 gate).

---

## Behaviour change: translation-row compare helpers for custom diffs (issue #1057, 4.14.0)

### What Changed

**#995 / #1007** — `ExampleOperations.CompareTo` returns
``CompareToDifferences``: a dict of ``{property: (left, right)}`` tuples so
``for name, (a, b) in differences.items()`` stays safe. When ``TranslationsOC``
differs only by per-row ``Guid`` strings (same gloss/type at each index), the
property still appears in the dict but is also listed on
``differences.guid_only_keys`` so sync callers can treat it as cosmetic drift.

**#1057 / #1048** — That row-equality logic is public in
``flexicon.code.Shared.compare_to``:

| Helper | Use when |
|--------|----------|
| ``translation_rows_equal_modulo_guid(rows1, rows2)`` | Comparing two ``TranslationsOC`` payload lists before/after apply |
| ``compareto_has_substantive_differences(differences)`` | Deciding whether a CompareTo payload has drift beyond ``guid_only_keys`` (#1082) |

``flexicon.sync`` uses these helpers instead of private ``ExampleOperations``
compare utilities. Custom merge or diff scripts should too.

Migration siblings: **#1148** documents ``guid_only_keys`` on example compare;
**#1122** documents merge ``update_object`` CompareTo gates.

### Migration

```python
# STILL VALID: tuple unpacking on CompareToDifferences (#1007)
diff = example_ops.CompareTo(left, right_props)
for name, (a, b) in diff.items():
    print(name, a, "->", b)

# NEW (4.14.0): skip cosmetic translation identity drift
if "TranslationsOC" in diff.guid_only_keys:
    actionable = {
        k: v for k, v in diff.items() if k not in diff.guid_only_keys
    }
```

```python
# BEFORE: hand-rolled translation row compare (misses type/GUID edge cases)
def rows_match(a, b):
    return [r.get("Translation") for r in a] == [r.get("Translation") for r in b]

# AFTER (#1057): shared helper ignores per-row Guid only
from flexicon.code.Shared.compare_to import translation_rows_equal_modulo_guid

if translation_rows_equal_modulo_guid(src_rows, tgt_rows):
    ...  # text/type match; Guid churn alone is not substantive
```

```python
# Gate custom sync on substantive drift (#1082)
from flexicon.code.Shared.compare_to import compareto_has_substantive_differences

diff = ops.CompareTo(target_obj, props)
if not compareto_has_substantive_differences(diff):
    return  # guid-only translation drift or empty diff
```

### Who Is Affected

Integrators that call ``CompareTo`` or walk property diffs outside
``flexicon.sync`` and either break on Guid-only ``TranslationsOC`` churn or
reimplemented row comparison against ``ExampleOperations`` internals.

Offline behaviour proof: ``tests/operations/test_issue995_example_compareto_offline.py``,
``tests/operations/test_issue1007_compareto_differences_contract.py``.

---

## Behaviour Change: example translations keep their GUID when synced (issue #985, 4.14.0)

### What Changed

**#985** makes example translation sync **GUID-stable**:

| Surface | 4.14.0 behaviour |
|---------|------------------|
| ``GetSyncableProperties`` | Each ``TranslationsOC`` row includes a ``Guid`` string. |
| ``ApplySyncableProperties`` | Matches payload rows to translations the example already owns by ``Guid``: update in place, create missing rows (using the source ``Guid`` when valid), remove any translation not listed. |
| Rows without ``Guid`` | Still accepted; a new identity is assigned on create (as before). |
| ``Guid`` owned elsewhere | Raises ``FP_ParameterError`` before writing; the example is unchanged. |

Before **#985**, apply cleared ``TranslationsOC`` and recreated every row under
new Guids, so cross-project sync and round-trips produced perpetual
``TranslationsOC`` identity drift even when text was unchanged.

Create-row Guid recovery (**#1008**, migration **#1140**) and
``CompareTo`` ``guid_only_keys`` (**#995**, migration **#1148**) are siblings;
translation Guid remap plumbing (**#1012**, migration **#1114**) records when
apply regenerates a row identity.

### Migration

```python
# BEFORE (4.13.x mental model): apply always recreated translations
props = source_ops.GetSyncableProperties(source_ex)  # no per-row Guid
target_ops.ApplySyncableProperties(target_ex, props)
# target translations get new Guids every sync pass

# AFTER (4.14.0): export and honour Guid on each row
props = source_ops.GetSyncableProperties(source_ex)
for row in props.get("TranslationsOC") or []:
    assert "Guid" in row  # stable identity for cross-project sync
target_ops.ApplySyncableProperties(target_ex, props)
```

```python
# Same project: strip Guid before copy, or apply raises FP_ParameterError (#985)
props = project.Examples.GetSyncableProperties(ex_a)
for row in props.get("TranslationsOC") or []:
    row.pop("Guid", None)
project.Examples.ApplySyncableProperties(ex_b, props)
```

```python
# Legacy target rows: GUID-only drift until one successful re-sync
diff = target_ops.CompareTo(target_ex, props)
if diff and diff.get("guid_only_keys"):
    # cosmetic drift only — see #995 / #1082
    ...
```

### Who Is Affected

Custom sync or merge scripts that call ``ExampleOperations.ApplySyncableProperties``
directly, or that assumed translation rows were disposable on every apply.
See **#1140** for malformed/clashing create-row Guids (**#1008**); **#1148**
for filtering ``guid_only_keys`` on compare; **#1114** for engine-level
``translation_guid_replacements``. Offline behaviour proof:
`tests/operations/test_issue985_986_translations_offline.py`.

---

## Behaviour Change: selective import hands off translation Guid remaps (issue #1060, 4.14.0)

### What Changed

**#1060** makes `SelectiveImport` participate in the same translation-row Guid
remap pipeline as bidirectional sync (#1012, #1046):

| Surface | 4.14.0 behaviour |
|---------|------------------|
| ``SelectiveImport.__init__`` | Optional ``sync_engine``; when omitted, constructs a dedicated ``SyncEngine`` for the source/target pair (#1051 parity). |
| ``import_new_objects`` / ``import_by_filter`` | After each run, copies ``MergeOperations`` per-run remaps onto ``SyncResult.translation_guid_replacements`` and merges them into ``sync_engine.translation_guid_replacements``. |
| Follow-on ``compare()`` | Pass the same ``sync_engine`` (or read ``importer.sync_engine``) so explained ``TranslationsOC`` Guid drift is not reported as MODIFIED. |

Before **#1060**, selective import could regenerate translation Guids during
``create_object`` but dropped the merger map, so ``result.translation_guid_replacements``
stayed empty and the next diff against the same projects still showed unexplained
translation Guid drift.

Per-create audit metadata on ``SyncChange.details`` is **#1078** (#1168);
cumulative engine reach for hierarchical import is **#1046** (#1166). **#1060** is
the selective-import surfacing and default-engine slice.

### Migration

```python
from flexicon.sync import SelectiveImport, SyncEngine

# BEFORE (4.13.x mental model): import returned changes but no remap hand-off
selector = SelectiveImport(source, target)
result = selector.import_new_objects("LexEntry", created_after=backup_time)
engine = SyncEngine(source, target)
engine.compare("LexEntry")  # false translation Guid drift after import

# AFTER (4.14.0): reuse the importer's engine (created by default)
selector = SelectiveImport(source, target)
result = selector.import_new_objects("LexEntry", created_after=backup_time)
run_remaps = result.translation_guid_replacements  # dict for this import
changes = selector.sync_engine.compare("LexEntry")
```

```python
# Share one engine across import and sync runs (#1046)
engine = SyncEngine(source, target)
selector = SelectiveImport(source, target, sync_engine=engine)
selector.import_new_objects("LexExampleSentence", created_after=backup_time)
engine.sync("LexExampleSentence")  # same cumulative translation_guid_replacements
```

### Who Is Affected

Workflows that import new lexical material into a stable project, then run
``compare()`` or ``sync()`` on the same pair in the same session without passing
remap state. See sibling migration **#1114** for ``ws_map`` on import surfaces;
**#1168** for per-create ``SyncChange.details``; **#1166** for hierarchical
``sync_engine`` reach. Offline behaviour proof: `tests/operations/test_issue1060_selective_import_guid_offline.py`.

---

## Behaviour Change: cross-project multistring compare (issues #949 / #976, 4.14.0)

### What Changed

Before **#949**, sync diff fallback and `FieldMatchStrategy` called getters
such as `GetForm(obj)` with **no writing-system argument**. Each side returned
text in **that project's default** analysis writing system. When source
default was `pt` and target default was `en`, the same underlying gloss could
read as different strings and sync reported **MODIFIED** or failed to match
objects that were actually aligned.

**#976** (on `main` as the #949 read-side fix) compares multistring fields
**per writing-system handle** via `MergeOperations._read_source_alternatives`,
in both:

- `DiffEngine._compare_objects` getter fallback (when `CompareTo()` is unavailable), and
- `FieldMatchStrategy` key-field matching (`match_strategies.py`).

Optional ``ws_map`` remaps source ws Ids to target Ids so the same logical
language line compares even when handles differ between projects. **#1064** /
**#1066** / **#1074** forward ``ws_map`` on engine compare and reconcile
`CompareTo()` payloads; they do not replace the per-WS read semantics from
#949.

| Scenario | Before 4.14.0 (#949 unfixed) | After #949 / #976 |
|----------|------------------------------|-------------------|
| Same text, different default WS per project | Often **MODIFIED** / non-match | **UNCHANGED** when per-handle text agrees |
| Same text, same tag, different ws **Id** handles | **MODIFIED** / non-match | Pass ``ws_map`` on compare/sync |

### Migration

```python
# BEFORE (4.13.x mental model): one "gloss string" per object per project
engine = SyncEngine(source, target)
changes = engine.compare("LexSense")  # false drift when defaults differ (pt vs en)

# AFTER (4.14.0): per-WS compare; remap Ids when projects disagree on handles
ws_map = {
    str(source.AnalysisWritingSystem.Id): str(target.AnalysisWritingSystem.Id),
    # ... other paired writing systems ...
}
changes = engine.compare("LexSense", ws_map=ws_map)
engine.sync("LexSense", ws_map=ws_map)
```

```python
# Field-based matching (allomorph form keys) uses the same per-WS reads (#949)
from flexicon.sync.match_strategies import FieldMatchStrategy

strategy = FieldMatchStrategy(key_fields=["form"])
engine.compare("MoStemAllomorph", match_strategy=strategy, ws_map=ws_map)
```

### Who Is Affected

Cross-project sync or import between FLEx projects whose default analysis
writing systems differ, or whose stored ws Ids differ for the same language
tags. See sibling migration **#1114** for where to pass ``ws_map`` on import
paths; **#1172** / **#1066** for compare-level ``ws_map`` on custom
`FieldMatchStrategy`; **#1074** for `CompareTo` diff filtering. Offline proof:
`flexicon/sync/tests/test_diff_match_writing_systems_949.py`.

---

## Behaviour Change: FieldMatchStrategy honours compare `ws_map` (issue #1066, 4.14.0)

### What Changed

**#1064** added optional `ws_map` on `SyncEngine.compare` / `sync` and threaded
it into `DiffEngine.compare`. Custom **field matching** (`FieldMatchStrategy`)
compares configured key fields (often multistrings such as allomorph **form**)
using each project's writing-system handles. **#1066** forwards the
compare-level `ws_map` into `FieldMatchStrategy` when the strategy instance
does not already define `ws_map`, so objects match across projects whose
writing-system Ids differ but text is the same.

| Surface | Before #1066 | After #1066 |
|---------|--------------|-------------|
| `engine.compare(..., match_strategy=FieldMatchStrategy(...), ws_map=...)` | `ws_map` on compare did not reach field keys; false **NEW** when only ws Ids differed | Compare-level map applied to field matching |
| `FieldMatchStrategy(..., ws_map={...})` | N/A | Explicit strategy map unchanged (wins over compare map) |
| Registered / shared strategy instances | N/A | Not mutated; compare wraps a copy when needed |

CompareTo `ws_map` reconciliation (**#1074**) and merge `update_object`
CompareTo gates (**#1122**) are separate paths.

### Migration

```python
from flexicon.sync import SyncEngine
from flexicon.sync.match_strategies import FieldMatchStrategy

ws_map = {"en-GB": "en"}  # source Id -> target Id for this pair
strategy = FieldMatchStrategy(key_fields=["form"])

engine = SyncEngine(source, target)
changes = engine.compare(
    "Allomorph",
    match_strategy=strategy,
    ws_map=ws_map,
)
# Allomorphs with the same form text under mapped ws Ids align as UNCHANGED
# instead of spurious NEW.
```

```python
# Optional: bake ws_map into the strategy instead of passing on compare
strategy = FieldMatchStrategy(key_fields=["form"], ws_map={"en-GB": "en"})
engine.compare("Allomorph", match_strategy=strategy)  # strategy map used
```

### Who Is Affected

Scripts that register `FieldMatchStrategy` for types without stable Guids and
pass `ws_map` on compare after **#1064**, or that still set `ws_map` only on
the strategy when they meant compare-level forwarding. See sibling migration
**#1114** for general `ws_map` / `sync_engine` hand-off; **#1074** for
CompareTo diff filtering. Offline proof:
`flexicon/sync/tests/test_issue1066_field_match_ws_map_offline.py`,
`tests/test_issue1066_field_match_ws_map_offline.py`.

---

## Behaviour Change: CompareTo diff honours `ws_map` (issue #1074, 4.14.0)

### What Changed

**#1064** threaded optional `ws_map` through `SyncEngine.compare` /
`sync`, import entry points, and merge create/update paths. The **getter
fallback** compare path already aligned multistring keys under `ws_map`
(#949). **#1074** applies the same rules when `DiffEngine._compare_objects`
uses `Operations.CompareTo()`: property-level differences whose values are
equal under `ws_map` are dropped before the object is reported modified.

| CompareTo property | `ws_map` handling (#1074) |
|--------------------|---------------------------|
| Multistring dicts (`Gloss`, `Form`, …) | Compared via `_same_value(..., ws_map)` |
| `TranslationsOC` rows | Non-`Translation` fields strict; each row's `Translation` multistring through `ws_map` |

`guid_only_keys` and `translation_guid_replacements` reconciliation (#1012,
#1082) still run **after** the `ws_map` filter on the remaining differences.

### Migration

```python
from flexicon.sync import SyncEngine

# Map source writing-system Ids to target Ids for this project pair.
ws_map = {"aaaa1111-en-GB": "bbbb2222-en"}

engine = SyncEngine(source, target)
changes = engine.compare(
    "LexEntry",
    ws_map=ws_map,
    translation_guid_replacements=engine.translation_guid_replacements,
)

result = engine.sync("LexEntry", ws_map=ws_map)
# Pass the same ws_map on sync that you pass on compare; CompareTo-only
# multistring drift keyed by unmapped ws Ids is no longer reported as MODIFIED.
```

```python
# BEFORE (4.13.x / pre-#1074): CompareTo reported MODIFIED when Gloss differed
# only by ws Id (e.g. en-GB vs en) even when ws_map was set on compare.

# AFTER (4.14.0): false MODIFIED from unmapped multistring keys is suppressed
# when values match under ws_map.
```

### Who Is Affected

Callers who enabled `ws_map` on `SyncEngine` after **#1064** but still saw
CompareTo-driven false modifications on multistrings or example translations.
See sibling migration **#1114** for `ws_map` / `sync_engine` hand-off;
**#1122** for merge `update_object` CompareTo gates (#1076/#1084/#1082), which
are separate from diff-path **#1074**. Offline proof:
`flexicon/sync/tests/test_diff_compareto_ws_map_1074.py`,
`tests/test_issue1074_diff_compareto_ws_map_offline.py`.

---

## Behaviour Change: create `SyncChange.details` carry translation Guid remaps (issue #1078, 4.14.0)

### What Changed

When a create path regenerates translation-row Guids during merge (#1012,
#1008), **#1078** attaches the same per-object remap metadata that
`SyncEngine.sync` already surfaced on create changes (#1071). Each successful
create `SyncChange` may include:

```python
details = {
    "translation_guid_replacements": {
        "<payload-guid>": "<assigned-guid>",
        ...
    }
}
```

populated from `MergeOperations.details_for_last_translation_guid_replacements()`.

| Path | Create `SyncChange.details` |
|------|----------------------------|
| `SyncEngine.sync` | Present when the create regenerated translation Guids |
| `SelectiveImport.import_new_objects` / `import_by_filter` | Same |
| `HierarchicalImporter` create / lexeme-form `copy_properties` | Same |

Cumulative maps (`SyncResult.translation_guid_replacements`,
`sync_engine.translation_guid_replacements`, #1046, #1051, #1060) are unchanged:
they still aggregate remaps for the whole run. **#1078** makes per-object audit
possible without inferring remaps from the cumulative map alone.

### Migration

```python
from flexicon.sync import SelectiveImport

selector = SelectiveImport(source, target)
result = selector.import_new_objects("LexEntry", [str(entry_guid)])

for change in result.changes:
    if change.operation != "create":
        continue
    remaps = (change.details or {}).get("translation_guid_replacements")
    if remaps:
        log_object_remaps(change.object_guid, remaps)

# Cumulative map (whole import) -- still read for compare hand-off:
assert result.translation_guid_replacements is not None  # may be {}
```

```python
# BEFORE (4.13.x / pre-#1078): create changes had details=None even when
# translation Guids were regenerated during the create.

# AFTER (4.14.0): inspect change.details on each create row when building
# audit logs or replaying explained translation Guid drift.
```

### Who Is Affected

Scripts that iterate `SyncResult.changes` after selective or hierarchical
import (or `SyncEngine.sync`) and assumed `details` was always empty on
creates. See sibling migration **#1114** for `ws_map` and shared
`sync_engine`; **#1166** / **#1046** for cumulative engine remap reach.
Offline proof: `tests/test_issue1078_import_create_syncchange_guid_offline.py`.

---

## Behaviour Change: importers surface translation Guid remaps on the sync engine (issue #1046, 4.14.0)

### What Changed

When an import regenerates translation-row Guids during merge (`#1012`),
**#1046** copies the merger's per-run remap dict onto:

- `SyncResult.translation_guid_replacements` on the import return value, and
- `sync_engine.translation_guid_replacements` when an engine is wired (default
  engines are created when `sync_engine` is omitted, per **#1051**;
  `SelectiveImport` follows the same finalize path as **#1060**).

Without this hand-off, a follow-up `SyncEngine.compare()` on the same
source/target pair can report unexplained translation Guid drift because the
compare step never saw the payload→assigned identities from import.

| Integration | Supported | Unsupported |
|-------------|-----------|-------------|
| `HierarchicalImporter(..., sync_engine=engine).import_with_dependencies(...)` | Remaps on `result` **and** `engine` | Calling private `_finalize_translation_guid_replacements` after manual `create_object` (#1052) |
| `SelectiveImport(..., sync_engine=engine).import_new_objects(...)` | Same | Reading only ops-local remap dicts without `sync_engine` |
| Later `engine.compare(..., translation_guid_replacements=engine.translation_guid_replacements)` | Drift explained | Dropping the engine map between import and compare |

### Migration

```python
from flexicon.sync import HierarchicalImporter, SyncEngine
from flexicon.sync.dependency_resolver import DependencyConfig

engine = SyncEngine(source, target)
importer = HierarchicalImporter(source, target, sync_engine=engine)

result = importer.import_with_dependencies(
    "LexEntry",
    [str(entry_guid)],
    config=DependencyConfig(resolve_references=False),
    validate_references=False,
)
assert result.translation_guid_replacements
assert engine.translation_guid_replacements

diff = engine.compare(
    "LexEntry",
    translation_guid_replacements=engine.translation_guid_replacements,
)
```

```python
# Manual merge + private finalize is not a public contract (#1052 ratchet).
# Use the importer entry points above, or SyncEngine.sync, instead.
```

### Who Is Affected

Scripts that import lexicon objects and run a separate compare/sync pass on the
same project pair without threading translation Guid remaps through a shared
`SyncEngine`. See sibling migration **#1114** for `ws_map` and
`translation_guid_replacements` kwargs; **#1164** / **#1047** for stale ops
remap discard when mixing direct `ApplySyncableProperties` with manual
`MergeOperations.update_object`. Live proof:
`tests/operations/test_issue1046_1047_translation_guid_live.py`;
offline ratchet: `tests/operations/test_issue1052_translation_guid_hardening_offline.py`.

---

## Behaviour Change: merge clears stale translation Guid remaps on ops (issue #1047, 4.14.0)

### What Changed

Translation-row **Guid remap** state lives on the shared
`ExampleOperations` instance and is **thread-local** (#1047). Each
`ApplySyncableProperties` that regenerates create-row translation identities
records mappings until something calls
`TakeLastTranslationGuidReplacements()` (or the reader APIs documented under
#1050).

Before calling `copy_properties` or `CompareTo`, **`MergeOperations.update_object`**
and **`begin_per_object_translation_guid_capture`** discard any leftover remap
still sitting on `target_ops` from an earlier direct apply on the same thread.
That prevents one merge/update from attaching another object's translation-row
identities. Remaps produced **during** the merge copy are taken on the merger
via `GetLastUpdateTranslationGuidReplacements()` and accumulated on
`GetTranslationGuidReplacements()` (#1012, #1019).

| Call pattern | Stale ops remap before merge | Remaps from this merge |
|--------------|------------------------------|------------------------|
| `Examples.ApplySyncableProperties` then `merger.update_object` | **Dropped** at update start (#1047) | Recorded on merger only if this update regenerates rows |
| `merger.update_object` only | N/A | Same as above |
| `TakeLastTranslationGuidReplacements()` between apply and merge | Already consumed; merge starts clean | As above |

### Migration

```python
# BEFORE (unsafe assumption): apply, then merge on the same ops without reading remaps
project.Examples.ApplySyncableProperties(example, payload)
merger.update_object(target_ex, source_ex, source_ops, project.Examples)
# Stale remaps from the apply were cleared — not forwarded (#1047)

# AFTER: capture remaps you still need before merge, or let SyncEngine own the hand-off
replacements = project.Examples.TakeLastTranslationGuidReplacements()
merger.update_object(
    target_ex,
    source_ex,
    source_ops,
    project.Examples,
    translation_guid_replacements=replacements or None,
)
```

```python
# Prefer engine/import paths that accumulate on MergeOperations / SyncEngine
engine = SyncEngine(source, target)
engine.sync("LexEntry", translation_guid_replacements=engine.translation_guid_replacements)
# See sibling migration **#1114** for ws_map and shared sync_engine kwargs.
```

### Who Is Affected

Custom scripts that mix **direct** `ApplySyncableProperties` on examples with
**manual** `MergeOperations.update_object` on the same project/thread, and
expected ops-local remap dicts to survive into the merge without calling
`TakeLastTranslationGuidReplacements()` first. Release context: `CHANGELOG`
`[Unreleased]` **#1012** / **#1047** bullets; live regression
`tests/operations/test_issue1046_1047_translation_guid_live.py`.

---

## Change: grammar and entry-type sync fields (#826 slice #872-#882, 4.14.0)

### What Changed

The initial **#826** lexicon sync sweep left several grammar and
**LexEntryType** surfaces absent from `GetSyncableProperties` /
`ApplySyncableProperties`. 4.14.0 fills that gap (issues **#872**,
**#874**, **#876**, **#878**, **#880**, **#882**). Payload keys are
**additive**; no existing sync key was renamed or removed.

| Area | Operations surface | New or completed keys (representative) |
|------|-------------------|----------------------------------------|
| Metathesis rules | `PhonologicalRuleOperations` | `"StrucChange"` (plain string on `PhMetathesisRule` only, #872) |
| Ad hoc co-prohibitions | `MorphRuleOperations` | `"Adjacency"` (`int`, morph/ad hoc paths, #874) |
| Phonological features | `PhonologicalFeatureOperations` | Gloss bracket metadata (#876): `"GlossAbbreviation"`, `"RightGlossSep"`, `"ShowInGloss"` |
| Irregular inflection types | `VariantOperations.GetTypeSyncableProperties` | `"GlossPrepend"`, `"GlossAppend"` multistring dicts (#878); `"InflFeats"`, `"InflFeatsGuid"`, `"slots_rc"` (#880) |
| Plain entry types | `VariantOperations.GetTypeSyncableProperties` | `"Name"`, `"Abbreviation"`, `"Description"`, `"ReverseAbbr"` multistring dicts (#882) |

`flexicon.sync` `DiffEngine` / `MergeOperations` pick up these properties
automatically when the underlying Operations classes expose them. Custom
tools that hand-compare `GetSyncableProperties` dicts may see **new**
differences on the first compare after upgrade even when project data did
not change on disk.

### Migration

```python
# BEFORE (4.13.x): variant type sync dicts often omitted names/abbreviations
type_props = project.Variants.GetTypeSyncableProperties(variant_type)
# => {} or only partial fields

# AFTER (4.14.0): expect multistring dicts when the FLEx object has text
type_props = project.Variants.GetTypeSyncableProperties(variant_type)
# => {"Name": {ws_id: "Minor Entry"}, "Abbreviation": {...}, ...}  (#882)
```

```python
# Custom equality / golden-file tests: allow superset or compare per-key
source = source_ops.GetSyncableProperties(obj)
target = target_ops.GetSyncableProperties(matched)
extra = set(target) - set(source)
# extra may include "StrucChange", "Adjacency", ... after upgrade (#826 slice)
```

When constructing `ApplySyncableProperties` payloads manually, include the
new keys only when you intend to copy that data; omitted keys are not
cleared by apply (unchanged `BaseOperations` merge semantics).

### Who Is Affected

Integrators with stored sync snapshots, bespoke diff views, or tests that
assert exact payload key sets for grammar rules, ad hoc prohibitions,
phonological features, or variant / inflection **entry types**. Release note
summary: `CHANGELOG` `[Unreleased]` bullet **#826 sync field surface**
(sibling issue **#1104**).

---

## Behaviour change: collection membership is HVO-based (#893, 4.14.0)

### What Changed

Every find, test, insert, move and remove of an owning or reference collection
member (`...OS` / `...OC` / `...RS` / `...RC`) now goes through
`flexicon.code.Shared.collection_membership.Members`, reached from Operations
classes as `self._Members(owner, "PropertyName")`. The suffix sets the
collection kind; it is never inferred from the .NET type (pythonnet generic
checks are unreliable).

pythonnet can return different proxy objects for the same LCM object, so
Python `x in collection` and `==` against collection members were unsafe.
Membership is decided by **HVO** in one place.

| Collection kind | Property suffix | Not found on `remove` | Duplicate on `add` |
|-----------------|-------------------|------------------------|--------------------|
| Owning sequence / collection | `...OS` / `...OC` | raises `FP_ParameterError` | n/a (sequence rules apply) |
| Reference collection (set) | `...RC` | no-op | no-op (set semantics) |
| Reference sequence (list) | `...RS` | no-op | allowed (duplicates legal) |

`VariantOperations.Delete` is the one **caller-visible** behaviour fix: passing
an `ILexEntryRef` that is not in its owning entry's `EntryRefsOS` used to return
silently and delete nothing; it now raises `FP_ParameterError` before opening a
transaction (API rule 5).

### Migration

```python
# BEFORE: proxy identity on a .NET owning collection
if bad_ref in entry.EntryRefsOS:
    entry.EntryRefsOS.Remove(bad_ref)   # can miss when proxies differ

# AFTER: use Operations paths (preferred) or the same HVO rule internally
project.Variants.Delete(bad_ref)        # raises if not in EntryRefsOS (4.14.0)
```

```python
# Extension / fork authors mirroring Operations collection writes:
members = self._Members(sense, "ExamplesOS")
member = members.require(example)           # validate outside the bracket
with self._TransactionCM("Delete example"):
    members.remove(member)                  # mutate inside the bracket
```

Custom scripts that hand-roll `for x in coll: if int(x.Hvo) == ...` should
switch to the public Operations reorder/delete APIs, or import `Members` with an
explicit kind (`"OS"`, `"OC"`, `"RS"`, `"RC"`) and the same not-found table
above.

### Who Is Affected

Integrators that manipulate `...OS` / `...OC` / `...RS` / `...RC` collections
directly, tests that asserted `VariantOperations.Delete` was a silent no-op for
a detached `ILexEntryRef`, and forks that duplicated per-method HVO loops
instead of `_Members`.

---

## Behaviour change: variant ILexEntryRef sync exports owning-entry fields (#884 / #826, 4.14.0)

### What Changed

`VariantOperations.GetSyncableProperties` / `ApplySyncableProperties` now
round-trip reference-sequence membership and **owning-entry** lexicon fields on
each `ILexEntryRef`, not only ref-level scalars (`RefType`, `HideMinorEntry`).

| Payload area | Before 4.14.0 | 4.14.0 |
|--------------|---------------|--------|
| Reference sequences (#884) | Omitted from variant sync payloads | Ordered GUID lists: `show_complex_forms_in_rs`, `variant_entry_types_rs`, `component_lexemes_rs`, `complex_entry_types_rs`, `primary_lexemes_rs` |
| Owning-entry surface form (#886 / #888) | Not on the variant dict | `LexemeForm` and `CitationForm` as `{ws_id: text}` multistring dicts (same shape as `LexEntryOperations`) |
| Owning-entry prose fields (#1029–#1035) | Not exported | `Comment`, `Bibliography`, `LiteralMeaning`, `SummaryDefinition`, `Restrictions` as multistring dicts |
| Owning-entry homograph (#1037) | Not exported | `HomographNumber` as `int` (including `0`) |
| Owning-entry publication RCs (#1039) | Not exported | `DoNotPublishInRC` / `DoNotShowMainEntryInRC` as `frozenset` of publication GUID strings |
| Owning-entry import residue (#1041) | Not exported | `ImportResidue` as `{ws_id: text}` |

On **apply**, `VariantOperations` rebuilds each `*RS` list (warn-and-skip for
GUIDs missing in the target project), then delegates the owner-entry keys to
`LexEntryOperations.ApplySyncableProperties` on the typed owner entry with the
same `ws_map` / `fill_gaps` you pass to the variant call.

**Homograph on LexEntry merge vs variant:** sync merge still treats
`LexEntry.HomographNumber` as `NOT_COPIED` when copying a bare entry (#941), so
the target assigns its own homograph numbers. **Variant** payloads are the
supported path to align the owning entry's homograph through merge (#1037); omit
`HomographNumber` when you want the target entry's current number kept.

### Migration

```python
# BEFORE (4.13.x): hand-built variant payload = ref scalars only
props = {"RefType": 0, "HideMinorEntry": 0}

# AFTER (4.14.0): match GetSyncableProperties — RS lists + owner fields
props = {
    "RefType": 0,
    "variant_entry_types_rs": [str(variant_type_guid)],
    "component_lexemes_rs": [str(component_guid)],
    "LexemeForm": {"en": "dog"},
    "CitationForm": {"en": "dog"},
    "HomographNumber": 1,
}
project.Variants.ApplySyncableProperties(variant_ref, props, ws_map=my_ws_map)
```

```python
# Reading a variant for GramTrans-style export
variant = project.Variants.GetAll(entry)[0]
payload = project.Variants.GetSyncableProperties(variant)
# payload now includes owner-entry multistrings — do not strip them when
# round-tripping unless you intend to leave those entry fields unchanged.
```

### Who Is Affected

Integrators that build or consume `ILexEntryRef` property dicts outside
`MergeOperations.copy_properties`, GramTrans-style variant transfer scripts,
and tests that assert on pre-4.14 variant sync shapes (ref scalars only).

---

## Behaviour change: sync payload shape for references, lexeme form, and single strings (#955 / #956 / #957, 4.14.0)

### What Changed

Direct callers of `GetSyncableProperties` / `ApplySyncableProperties` (outside
`MergeOperations.copy_properties`) now round-trip three field kinds that used to
be wrong or silently dropped:

| Area | Before 4.14.0 | 4.14.0 |
|------|---------------|--------|
| `*RA` keys whose value is a GUID string (#955) | Skipped silently in the base apply loop | Resolved in the target project and assigned (WARNING + skip on unsafe morph-type flip, missing GUID, wrong-type MSA, and similar guards) |
| `LexEntry` payload key `LexemeForm` (#956) | Dropped (no matching ILexEntry attribute) | Applied to `LexemeFormOA.Form` with `ws_map` / `fill_gaps`; entry with no lexeme-form allomorph logs WARNING and skips |
| Single `ITsString` fields on LexSense / LexEntry / Example (#957) | `Get` returned plain `str`; `Apply` forced default analysis WS | `Get` returns `{ws_id: text}`; `Apply` writes in that writing system (plain `str` still accepted as legacy) |

Fields in the #957 shape change: LexSense `Source`, `ScientificName`, and
`ImportResidue`; LexEntry `ImportResidue`; Example `Reference`. Not converted:
writing-system-neutral index text such as `LexPronunciation.CVPattern` /
`PhonMetathesisRule.StrucChange` (still plain `str`).

`None` never clears a reference under #955; under `fill_gaps=True` an existing
reference is kept when the payload omits or supplies `None`.

### Migration

```python
# BEFORE (4.13.x): hand-built payload used a bare string for Source
props = {"Source": "Smith 1990"}  # read shape depended on version; apply used analysis WS only

# AFTER (4.14.0): match GetSyncableProperties — dict per writing system
props = {"Source": {"en": "Smith 1990"}}
entry_ops.ApplySyncableProperties(sense, props, ws_map=my_ws_map)
```

```python
# BEFORE: MorphTypeRA GUID in payload was ignored by base apply
props = {"MorphTypeRA": str(morph_type_guid), "Form": {"en": "dog"}}
allomorph_ops.ApplySyncableProperties(allomorph, props)  # MorphTypeRA unchanged

# AFTER (4.14.0): resolve and assign (or WARNING + skip on refusal)
allomorph_ops.ApplySyncableProperties(allomorph, props, ws_map=my_ws_map)
```

```python
# Lexeme form on entry sync (#956)
props = {"LexemeForm": {"en": "dog"}}
entry_ops.ApplySyncableProperties(entry, props, ws_map=my_ws_map)
# Requires an existing LexemeFormOA on the entry; does not create one from props alone.
```

### Who Is Affected

Integrators that build or consume sync property dicts by hand, GramTrans-style
transfer scripts, or tests that assert on pre-4.14 payload shapes (bare `str`
for single-string fields, or `*RA` / `LexemeForm` keys that appeared in
`GetSyncableProperties` but did nothing on apply).

---

## Behaviour change: wrapper assignment writes through to the LCM (#968, 4.14.0)

### What Changed

`LCMObjectWrapper` (and subclasses such as `AdhocProhibition`) route property
reads through `__getattr__`, but before 4.14.0 they had no `__setattr__`.
Assigning a public LCM property on the wrapper created a **Python attribute on
the wrapper** that shadowed the LCM member: later reads on **that wrapper**
returned the new value while the LCM object was unchanged, so the write looked
like it succeeded.

From 4.14.0, assignment uses the same resolution order as reads (concrete type
first, then base interface). LCM errors (read-only property, wrong value type)
still propagate. A name that neither the wrapper class nor the wrapped LCM object
has now raises `AttributeError` instead of silently setting wrapper state.

| Situation | Before 4.14.0 | 4.14.0 |
|-----------|---------------|--------|
| `wrapper.Adjacency = 2` on an ad hoc prohibition | Shadow on wrapper; LCM unchanged | `Adjacency` updated on the LCM object |
| Fresh wrapper on same LCM object | May not see the shadowed value | Sees LCM truth |
| `wrapper.TypoName = 1` (unknown public name) | Silent shadow on wrapper | `AttributeError` |
| `wrapper._cache = {}` | On wrapper (unchanged) | On wrapper (unchanged) |

Not breaking for correct code: scripts that used `lcm_object` or Operations
setters already wrote the LCM. The change fixes misleading shadow assignment and
surfaces typos.

### Migration

```python
# BEFORE (4.13.x): assignment on the wrapper did not persist to the LCM
rule = phonRuleOps.GetAll()[0]
rule.Adjacency = 2
assert rule.Adjacency == 2          # True on the same wrapper instance
assert rule.lcm_object.Adjacency != 2  # LCM unchanged — data loss

# AFTER (4.14.0): use the wrapper or the LCM object; both see the same value
rule.Adjacency = 2
assert rule.lcm_object.Adjacency == 2
assert phonRuleOps.GetAll()[0].Adjacency == 2  # new wrapper, same LCM
```

```python
# Prefer Operations methods when they exist; wrappers are for reads and
# occasional direct LCM fields without a setter wrapper yet.
prohibition.Disabled = True   # writes through (#968)
# prohibition.disable = True  # 4.14.0: AttributeError (typo), not a silent shadow
```

### Who Is Affected

Scripts that assigned LCM properties on wrapper instances returned from
`GetAll()`, smart collections, or `cast_to_concrete()`-style helpers without
going through `lcm_object` or an Operations setter, and any code that
accidentally relied on shadow attributes masking LCM state.

---

## Behaviour change: hierarchical import keeps source order and GUIDs (#972, #973, 4.14.0)

### What Changed

`HierarchicalImporter` used to create sibling senses, subsenses and examples in
**GUID string order** because `DependencyGraph.get_import_order` broke ties by
sorting GUIDs (#972). Each `Create` appends to its owner's collection, so sense
numbers in the target could disagree with the source even when the lexical data
matched.

The importer also minted **new GUIDs** for every object it created (#973). A
second import pass could not find those rows under the source GUID and created
duplicates. From 4.14.0, objects the importer creates for entries, senses,
examples, parts of speech, semantic domains, allomorphs, pronunciations and
etymologies keep their **source GUID**. Supported ``Create`` methods accept an
optional ``guid=`` (default ``None``: a fresh GUID, unchanged for ordinary
callers).

| Situation | Before 4.14.0 | 4.14.0 |
|-----------|---------------|--------|
| Three senses added in source order | Often renumbered in GUID order | Same sequence as the source graph |
| Re-run hierarchical import on same GUIDs | Duplicate entries/senses/examples | Existing target objects found and skipped |
| Script calls ``LexEntry.Create(..., guid=...)`` | Not supported | Optional; same contract as the importer |

### Migration

```python
# BEFORE (4.13.x): assumed sense 1 in the target matched sense 1 in the source
# after import — check by gloss, not index, when comparing projects.

# AFTER (4.14.0): sibling order matches the source; still verify by stable keys.
from flexicon.sync import HierarchicalImporter

importer = HierarchicalImporter(source_project, target_project)
result = importer.import_objects(entry_guids, "LexEntry")
# Re-import is idempotent when target objects exist under the same GUIDs:
result2 = importer.import_objects(entry_guids, "LexEntry")
assert result2.num_skipped >= result.num_created
```

```python
# Mirror the importer when creating owned objects in your own script:
entry = target.LexEntry.Create("lemma", guid=str(source_entry.Guid))
sense = target.Senses.Create(entry.SensesOS[0], "gloss", guid=str(source_sense.Guid))
```

### Who Is Affected

Workflows that run `HierarchicalImporter` more than once against the same target,
tools that compared imported entries by sense index, and custom import scripts that
need stable cross-project GUIDs without going through merge sync.

---

## Behaviour change: example translation rows keep untyped text (#986, 4.14.0)

### What Changed

`ExampleOperations.ApplySyncableProperties` no longer drops a translation row
because it has no type or because the type GUID from a source project is absent
in the target (#986). Untyped rows stay untyped; nested translation types can be
matched by ``TypeName`` / ``TypeAbbrev`` when the GUID does not map (#994). With
``strict_translation_types=True``, an unresolvable type raises
``FP_ParameterError`` instead of logging and skipping the row. Every row is
checked in a planning pass **before** any write, so a rejected payload leaves the
example and its existing translations unchanged.

Before 4.14.0, missing or unknown types often meant the translation text never
reached the LCM, with only a log warning.

| Situation | Before 4.14.0 | 4.14.0 (default) |
|-----------|---------------|------------------|
| Row has translation text, no ``TypeRA`` | Often dropped | Applied as untyped |
| ``TypeRA`` GUID missing in target | Often dropped | Matched by name/abbrev when possible, else untyped + warning |
| Type cannot be resolved and ``strict_translation_types=True`` | Dropped with warning | ``FP_ParameterError``; no partial write |

This is separate from **translation GUID retention** (#985) and **create-row Guid
recovery** (#1008); it only governs whether the row text and ``TypeRA`` survive
apply.

### Migration

```python
# BEFORE (4.13.x): assumed missing types were skipped — no error, but text lost
props = source_ops.GetSyncableProperties(source_ex)
target_ops.ApplySyncableProperties(target_ex, props)

# AFTER (4.14.0): untyped and resolvable rows apply; validate strict payloads first
from flexicon import FP_ParameterError

props = source_ops.GetSyncableProperties(source_ex)
try:
    target_ops.ApplySyncableProperties(
        target_ex,
        props,
        strict_translation_types=True,
    )
except FP_ParameterError as e:
    # Add the translation type to the target, or set TypeRA to None in the payload
    raise
```

```python
# Cross-project sync: prefer leaving TypeRA None when the target has no matching type
for row in props.get("TranslationsOC", ()):
    if row.get("TypeRA") and not target_has_type(row["TypeRA"]):
        if not row.get("TypeName") and not row.get("TypeAbbrev"):
            row["TypeRA"] = None  # keep text without a type (#986)
```

### Who Is Affected

Custom import or merge scripts that call ``ExampleOperations.ApplySyncableProperties``
directly and relied on unknown translation types being skipped silently, and sync
pipelines that must now add missing types or clear ``TypeRA`` when text should land
without a label.

---

## Behaviour change: `ExampleOperations.CompareTo` flags translation Guid-only drift (#995, 4.14.0)

### What Changed

When two examples differ only in ``TranslationsOC`` **row GUIDs** (same translation
text and ``TypeRA`` at each index), ``ExampleOperations.CompareTo`` still reports a
difference but marks the property on ``CompareToDifferences.guid_only_keys`` (issue
#995). The tuple is exposed alongside the normal ``differences`` mapping; iterating
``for key, (old, new) in differences.items()`` is unchanged (#1007).

Before 4.14.0, the same Guid-only drift either looked like a full content change or
was harder to filter without reimplementing row-by-row comparison.

| Situation | Before 4.14.0 | 4.14.0 |
|-----------|---------------|--------|
| Same translation text/type, different row GUIDs | Actionable diff only via ad hoc comparison | ``is_diff=True``; ``"TranslationsOC" in differences.guid_only_keys`` |
| Real text or type change on a row | Reported in ``differences`` | Unchanged — not listed in ``guid_only_keys`` |

This is separate from **create-row Guid recovery** on apply (#1008): updates still match
translations the example already owns by GUID (#985). When apply **regenerated**
identities, use ``GetLastTranslationGuidReplacements`` / ``translation_guid_replacements``
(#1012) on the next sync compare so explained Guid drift is dropped (#1082).

### Migration

```python
# BEFORE (4.13.x): any CompareTo difference triggers an update
is_diff, differences = source_ops.CompareTo(source_ex, target_ex)
if is_diff:
    target_ops.ApplySyncableProperties(target_ex, source_ops.GetSyncableProperties(source_ex))

# AFTER (4.14.0): skip updates when the only drift is cosmetic translation Guids
is_diff, differences = source_ops.CompareTo(source_ex, target_ex)
guid_only = getattr(differences, "guid_only_keys", ())
if is_diff and not (
    len(differences) == 1 and "TranslationsOC" in guid_only
):
    target_ops.ApplySyncableProperties(
        target_ex, source_ops.GetSyncableProperties(source_ex)
    )
```

```python
# Sync stack: prefer engine compare + translation_guid_replacements over hand-rolled gates
diff = engine.compare(
    "LexEntry",
    translation_guid_replacements=engine.translation_guid_replacements,
)
# DiffEngine / merge update_object honour guid_only_keys when configured (#1082)
```

### Who Is Affected

Custom sync or diff scripts that call ``ExampleOperations.CompareTo`` directly and
treat every reported difference as data to copy, especially after examples were
synced once under 4.13.x (Guid-only drift until re-synced per CHANGELOG).

---

## Added: `FP_FieldWorksNotFoundError` when FieldWorks is missing (4.14.0)

### What Changed

flexicon 4.14.0 raises **`FP_FieldWorksNotFoundError`** (a subclass of
`FP_ProjectError`) when FieldWorks cannot be located or the resolved directory
is not a usable FLEx install. Typical causes:

- No FieldWorks registry entry on the machine
- `FLEXICON_FW_DIR` points at a missing or unreadable directory
- The directory exists but does not contain required LCM assemblies
  (for example `FieldWorks.exe` / expected DLLs)

The exception carries:

- **`.path`** — the directory flexicon tried
- **`.source`** — how that path was chosen (`FLEXICON_FW_DIR`, registry, …)
- A message with a short remediation hint (fix the env var, install FieldWorks, …)

Before 4.14.0, the same failures surfaced as less specific `FP_ProjectError`
text or opaque import errors during assembly load.

| Situation | Before 4.14.0 | 4.14.0 |
|-----------|---------------|--------|
| Bad / missing FLEx install path | Generic project or load failure | `FP_FieldWorksNotFoundError` with `.path` / `.source` |
| Valid install, bad project file | `FP_FileNotFoundError` / other `FP_ProjectError` | Unchanged |

### Migration

```python
# BEFORE (4.13.x): catch only the base project error
from flexicon import FLExProject
from flexicon import FP_ProjectError

try:
    project = FLExProject.Open(project_path)
except FP_ProjectError as e:
    raise SystemExit(f"Cannot open FLEx: {e}") from e

# AFTER (4.14.0): distinguish "FW not installed / misconfigured" from project errors
from flexicon import FLExProject, FP_ProjectError, FP_FieldWorksNotFoundError

try:
    project = FLExProject.Open(project_path)
except FP_FieldWorksNotFoundError as e:
    raise SystemExit(
        f"FieldWorks install problem at {e.path!r} ({e.source}): {e}"
    ) from e
except FP_ProjectError as e:
    raise SystemExit(f"Cannot open project: {e}") from e
```

```python
# HEADLESS / CI: set FLEXICON_FW_DIR only when you mean to override discovery
import os
os.environ["FLEXICON_FW_DIR"] = r"C:\Program Files\SIL\FieldWorks 9"
# A typo here now raises FP_FieldWorksNotFoundError before any project I/O
```

Existing `except FP_ProjectError` and broad `except Exception` handlers continue
to catch `FP_FieldWorksNotFoundError` because it is a subclass.

### Who Is Affected

Scripts and FlexTools modules that open projects on machines where FieldWorks may
be absent (CI agents, shared servers, mis-set `FLEXICON_FW_DIR`), and operators who
want a single exception type to detect install/configuration problems versus
per-project open failures.

---

## Behaviour change: `VariantOperations.Delete` rejects orphans (4.14.0)

### What Changed

`VariantOperations.Delete(variant_or_hvo)` now verifies that the
`ILexEntryRef` is still listed on its owning entry's `EntryRefsOS` before it
opens a transaction. If the reference is missing from that sequence (stale
handle, wrong entry, or a ref already removed), the call raises
`FP_ParameterError` instead of returning with no effect.

| Situation | Before 4.14.0 | 4.14.0 |
|-----------|---------------|--------|
| Variant ref not in owner `EntryRefsOS` | Silent no-op (nothing deleted) | `FP_ParameterError` before any write |
| Valid ref in `EntryRefsOS` | Removes the reference | Unchanged |

This is a bug fix (API rule 5): the silent path looked successful while leaving
orphaned or wrong references linked.

### Migration

```python
# BEFORE (4.13.x): assumed Delete was idempotent on stale refs
stale_ref = ...  # handle from cache; entry no longer lists it
project.Variants.Delete(stale_ref)   # appeared to succeed

# AFTER (4.14.0): treat a refused delete as a caller bug or stale state
from flexicon.code.FLExProject import FP_ParameterError

try:
    project.Variants.Delete(stale_ref)
except FP_ParameterError as e:
    log(e)   # re-fetch variants from project.Variants.GetAll(entry) if needed
```

```python
# OPTIONAL: guard before delete when membership is uncertain
variants = list(project.Variants.GetAll(entry))
if variant in variants:  # or compare HVO / Guid
    project.Variants.Delete(variant)
```

### Who Is Affected

Scripts that call `Variants.Delete` with handles cached across edits, or that
interpret a successful return as proof the variant link was removed regardless
of `EntryRefsOS` membership.

---

## Behaviour change: `Phonemes.Create()` seeds the first code (4.14.0)

### What Changed

`Phonemes.Create(representation)` now gives the new phoneme **one code** whose
representation matches `representation`, as the FieldWorks UI does. A phoneme
with no code is invisible to HermitCrab. `Phonemes.ImportCatalog()` creates
phonemes through `Create()`, so catalog-imported phonemes carry that initial code
as well.

| Sequence | Before 4.14.0 | 4.14.0 |
|----------|---------------|--------|
| `Create("/p/")` only | Often no codes until `AddCode` | One code `"/p/"` |
| `Create("/p/")` then `AddCode(phoneme, "/p/")` | Single code (idempotent habit) | **Duplicate** codes |

### Migration

```python
# BEFORE (4.13.x habit): Create then seed the primary code explicitly
phoneme = project.Phonemes.Create("/p/")
project.Phonemes.AddCode(phoneme, "/p/")   # looked harmless

# AFTER (4.14.0): Create already seeds the primary code
phoneme = project.Phonemes.Create("/p/")
# project.Phonemes.GetCodes(phoneme) == ["/p/"]
project.Phonemes.AddCode(phoneme, "[pʰ]")  # allophones only
```

```python
# ImportCatalog() paths inherit Create() behaviour — drop redundant AddCode
# for the same string you passed to Create / catalog primary representation.
```

### Who Is Affected

Scripts and importers that call `Phonemes.Create()` (or `ImportCatalog()`) and
still call `AddCode` with the same representation to “ensure” a primary code.

---

## Behaviour change: example translation create rows recover unusable Guids (issue #1008, 4.14.0)

### What Changed

`ExampleOperations.ApplySyncableProperties` remaps `TranslationsOC` on an
example. For each row this example **already owns**, updates still match by
payload `Guid` (#985). For rows that **create** a new `ICmTranslation`, an
unusable `Guid` is no longer left to fail deep in the LCM or escape as
`FP_ParameterError` on cross-example sync copies.

| Situation on a create row | Before (4.13.x) | 4.14.0 |
|---------------------------|-----------------|--------|
| Malformed `Guid` string | Undefined failure | Warning logged; fresh LCM identity assigned (#1008) |
| Duplicate `Guid` within the same payload | Undefined | Warning logged; fresh identity for the duplicate row |
| `Guid` already used on another object in the project | Often `FP_ParameterError` or LCM refusal | Warning logged; fresh identity on the new row |
| Update to an owned translation | Matched by `Guid` | Unchanged (#985) |

Each payload `Guid` → assigned `Guid` pair from the apply is available from
`GetLastTranslationGuidReplacements()` on the same thread (#1012). Sync and
import paths accumulate these maps as `translation_guid_replacements` so later
`DiffEngine` / `CompareTo` passes can treat explained Guid-only drift as
unchanged.

### Migration: stop assuming payload Guids survive create rows

```python
# BEFORE (4.13.x): cached payload Guid for a row copied from another example
props = {"TranslationsOC": [{"Guid": foreign_guid, "Translation": {"en": "text"}}]}
project.Example.ApplySyncableProperties(target_example, props)
# Might raise or leave target inconsistent when foreign_guid is in use elsewhere.

# AFTER (4.14.0): read remaps after apply when you persist or diff payloads
project.Example.ApplySyncableProperties(target_example, props)
remap = project.Example.GetLastTranslationGuidReplacements()
if remap:
    # e.g. foreign_guid.lower() -> newly_assigned_guid
    ...
```

Sync callers should use merger / `SyncResult` remap state after
`create_object` or `copy_properties`, not only direct `ExampleOperations`
reads (#1019, #1071).

### Migration: merge and import pipelines

```python
# BEFORE: expected MODIFIED when only translation row Guids differed after a remint
diff = engine.compare(source_ops, target_ops)
# False positives when create-row Guids were regenerated on import.

# AFTER (4.14.0): pass cumulative translation_guid_replacements on compare/sync
diff = engine.compare(
    source_ops, target_ops, translation_guid_replacements=result.translation_guid_replacements
)
```

See `CHANGELOG` `[Unreleased]` for thread-local remap reads (#1050) and
`ws_map` / `sync_engine` wiring when you upgrade sync tooling beyond this
apply-time contract.

### Who Is Affected

Scripts that copy example payloads between projects or examples and reuse
translation `Guid` values, that catch `FP_ParameterError` around
`ApplySyncableProperties` expecting clash failures, or that diff sync payloads
without feeding prior Guid remap maps (#1012).

---

## Behaviour change: object-or-HVO parameters use `_Resolve` (issue #922, 4.14.0)

### What Changed

Operations methods that take an LCM object or HVO now resolve the argument through
`BaseOperations._Resolve` instead of inline `project.Object` calls (#922). Callers
may pass a live LCM object, a flexicon wrapper, an HVO (`int`), or a GUID
(`str` or `System.Guid`). Subclasses match: a `PartOfSpeech` is accepted wherever a
`CmPossibility` is expected.

| Behaviour | Before (4.13.x) | After (4.14.0) |
|-----------|-----------------|----------------|
| Wrong Python type (e.g. a bare `str` name) | Often failed deep in the method with `AttributeError` | `FP_ParameterError` at the Operations boundary |
| Wrong LCM class (e.g. `LexSense` where `LexEntry` is required) | Undefined: sometimes used, sometimes failed late | `FP_ParameterError` naming expected vs actual class |
| GUID / HVO only in hand | Caller called `project.Object` first | May pass GUID or HVO directly where documented |
| `ParagraphOperations.GetOwningText` / `DiscourseOperations.GetOwningText` on a `StText` not owned by `Text` | Returned the non-text owner (e.g. Scripture `ScrSection`) | Raises `FP_ParameterError` (bug fix; API rule 5) |

`None` still raises `FP_NullParameterError` on parameters that document `None` as invalid.

### Migration: pass GUIDs or HVOs directly

```python
# BEFORE (4.13.x): materialize before every Operations call
entry_hvo = 12345
entry = project.Object(entry_hvo)
project.LexSense.Create(entry, gloss="stem")

# AFTER (4.14.0): pass HVO or GUID where the method accepts entry_or_hvo
project.LexSense.Create(entry_hvo, gloss="stem")
project.LexSense.Create("{aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee}", gloss="stem")
```

### Migration: catch `FP_ParameterError` for caller mistakes

```python
# BEFORE: broad except or AttributeError far from the call site
try:
    project.Text.SetGenre(text, bad_object)
except AttributeError as e:
    log(e)

# AFTER: catch parameter errors at the boundary (#922)
from flexicon.code.FLExProject import FP_ParameterError

try:
    project.Text.SetGenre(text, bad_object)
except FP_ParameterError as e:
    log(e)   # e.g. "Expected a CmPossibility; got a LexEntry."
```

### Who Is Affected

Integrations that passed opaque handles (GUID strings, HVO integers, wrappers) through
custom helpers before calling Operations, or that caught generic exceptions expecting
late failures when the wrong object type was supplied.

---

## Added: paragraph style operations (`StStyles`, #1045, 4.14.0)

### What Changed

4.14.0 exposes **`FLExProject.StStyles`** (`StStyleOperations`) for user-created
paragraph styles on `LangProject.StylesOC`. GramTrans and other transfer tools
can enumerate styles by name, serialize scalar fields for cross-project compare,
and copy a style (including **`Rules`**) without hand-rolling LCM factory calls
(#1045).

| Capability | API |
|------------|-----|
| Find / list | `StStyles.FindByName(name)`, `GetAll(user_created_only=True)` |
| Compare / patch scalars | `GetSyncableProperties(style)`, `ApplySyncableProperties(style, props)` |
| Full copy with formatting rules | `CopyFromStyle(source_style, name=..., guid=...)` |

`GetSyncableProperties` emits scalar fields (`Name`, `Type`, `Context`, …) plus
`BasedOnGuid` and `NextGuid`. `ApplySyncableProperties` resolves those GUIDs on
the target project (warn-and-skip when a referenced style is missing). **`Rules`**
(`ITsTextProps`) are not flattened in the property dict; use **`CopyFromStyle`**
for a complete in-process duplicate including formatting rules.

`CopyFromStyle` requires **`IStStyleFactory`** on the LCM build; otherwise it
raises `FP_ParameterError`.

### Migration

```python
# BEFORE (4.13.x): walk StylesOC and no reviewed create/sync surface
styles = list(project.lp.StylesOC)
by_name = {s.Name: s for s in styles}
src = by_name.get("MyUserStyle")

# AFTER (4.14.0): StStyles for enumerate, sync, and copy (#1045)
src = project.StStyles.FindByName("MyUserStyle")
if src is not None:
  props = project.StStyles.GetSyncableProperties(src)
  existing = project.StStyles.FindByName(props["Name"])
  if existing is None:
    project.StStyles.CopyFromStyle(src, guid=props["Guid"])
  else:
    project.StStyles.ApplySyncableProperties(existing, props)
```

```python
# Property sync does not replace Rules; use CopyFromStyle for full transfer
props = project.StStyles.GetSyncableProperties(source_style)
# props omit flattened Rules — copying Rules requires:
new_style = project.StStyles.CopyFromStyle(
  source_style,
  name="MyUserStyle",
  guid=str(source_style.Guid),
)
```

### Who Is Affected

Tools that transfer user-created paragraph styles between FLEx projects
(for example GramTrans #311) and previously relied on raw `StylesOC` iteration
or undocumented LCM factories.

---

## Behaviour change: translation Guid remap reads are thread-local (#1050, 4.14.0)

### What Changed

When `ApplySyncableProperties` assigns fresh identities to new example
translation rows (#1008, #1012), `ExampleOperations` records payload
``Guid`` → assigned ``Guid`` mappings for sync callers. That bucket is
**per-thread** on the operations instance (#1047, #1050):

| Call | Same thread as the apply | Different thread |
|------|--------------------------|------------------|
| `GetLastTranslationGuidReplacements()` | Returns the remap dict (may be empty) | Always `{}` |
| `TakeLastTranslationGuidReplacements()` | Returns and clears the dict | Always `{}` |

`flexicon.sync` merge paths consume remaps with `TakeLast…` on the merge
thread, so a direct `GetLast…` immediately after `MergeOperations.update_object`
is often `{}` even when remaps were forwarded to `SyncResult`,
`SyncChange.details`, or `SyncEngine.translation_guid_replacements` (#1019).
Pass `translation_guid_replacements` into the next `compare()` / `sync()` call
rather than re-reading per-instance ops getters.

### Migration

```python
# WRONG (4.14.0): worker thread applies, main thread polls GetLast...
import threading

remap_holder = {}

def apply_on_worker():
    project.Example.ApplySyncableProperties(example, props)
    remap_holder["map"] = project.Example.GetLastTranslationGuidReplacements()

threading.Thread(target=apply_on_worker).start()
threading.Thread(target=apply_on_worker).join()
assert remap_holder["map"] == {}  # cross-thread read is always empty

# RIGHT: read remaps on the thread that ran ApplySyncableProperties
def apply_and_record():
    project.Example.ApplySyncableProperties(example, props)
    return project.Example.GetLastTranslationGuidReplacements()

remap = apply_and_record()
```

```python
# WRONG: expect GetLast... after merge still shows remaps
merger.update_object(target_ops, source_obj, source_ops, ...)
print(target_ops.GetLastTranslationGuidReplacements())  # often {}

# RIGHT: read from SyncEngine / SyncResult / compare kwargs (#1012, #1019)
engine.sync("LexEntry", translation_guid_replacements=engine.translation_guid_replacements)
```

### Who Is Affected

Integrators that call `ApplySyncableProperties` from a pool thread but read
`GetLastTranslationGuidReplacements` on another thread, or that debug sync by
polling per-instance ops getters after `flexicon.sync` merge instead of
`translation_guid_replacements` on the engine or result.

---

## Behaviour change: writing-system store vs active union (#997, 4.14.0)

### What Changed

On live LCM, ``ServiceLocator.WritingSystems.AllWritingSystems`` is only the
**active** vernacular/analysis union. The full LDML catalog lives on
``WritingSystemManager.WritingSystems``. Before 4.14.0, ``ExistsInStore`` and
tag/handle resolution could miss stored-but-inactive writing systems (for
example an inactive ``fr.ldml`` tag), so Ensure/Create and sync export behaved
as if those tags did not exist.

| API | 4.13.x expectation | 4.14.0 |
|-----|-------------------|--------|
| ``ExistsInStore`` / ``_GetWSByTag`` | Often consulted only the active union | Reads the LDML store (mock-safe fallback when the manager exposes no iterable collection) |
| ``GetAll()`` | Active writing systems | Unchanged (still active-only) |
| ``GetAllInStore()`` | (not available) | Lists **every** tag in the LDML store |
| ``GetSyncableProperties(..., include_stored_inactive=...)`` | Always active union only | Default ``False``; ``True`` exports multistring text in stored inactive writing systems for sync |
| ``FLExProject.GetMultiStringDict(..., include_stored_inactive=...)`` | Active union only | Same opt-in as sync export |

Capability ``sync-stored-writing-systems`` on ``flexicon.CAPABILITIES`` advertises
the opt-in export path. Sync **apply** still targets active writing systems unless
you remap with ``ws_map`` (see the 4.14.0 sync migration notes in sibling releases).

### Migration: detect inactive stored tags

```python
import flexicon

# BEFORE: only active tags — inactive store entries were invisible
active = project.WritingSystems.GetAll()
print(project.WritingSystems.ExistsInStore("fr.ldml"))  # often False while tag sat in store

# AFTER: store-wide enumeration and lookup (#997)
if project.WritingSystems.ExistsInStore("fr.ldml"):
    for ws in project.WritingSystems.GetAllInStore():
        if ws.Id == "fr.ldml":
            ...
```

### Migration: export inactive store text for sync

```python
# Default export — active union only (unchanged)
props = entry_ops.GetSyncableProperties(entry)

# Opt in when a field has alternatives only in stored inactive writing systems
props = entry_ops.GetSyncableProperties(entry, include_stored_inactive=True)
texts = project.GetMultiStringDict(sense.Gloss, include_stored_inactive=True)
```

### Who Is Affected

Scripts that called ``ExistsInStore`` or tag resolution assuming it reflected the
full LDML store, or that sync between projects with text in **stored inactive**
writing systems and never saw those alternatives in ``GetSyncableProperties``.

---

## Behaviour change: lexeme-form import translation Guid bucket (4.14.0)

### What Changed

`HierarchicalImporter` maps the source lexeme form onto the target entry's
existing `LexemeFormOA` and copies properties with `MergeOperations.copy_properties`
instead of calling `create_object` for that morph. Before 4.14.0 the per-object
translation Guid remap bucket on `MergeOperations` was not reset on that path,
so `GetLastUpdateTranslationGuidReplacements()` could report remaps from a
**prior** object in the same import run even when the lexeme-form copy was a
no-op (**#1080**).

4.14.0 calls `MergeOperations.begin_per_object_translation_guid_capture`
immediately before the lexeme-form `copy_properties` shortcut — the same
prelude used by `create_object` and `update_object` (**#1071**). Create
`SyncChange.details` from import now include translation-row Guid remaps when
the lexeme-form path regenerates identities (**#1078**).

### Migration: treat lexeme-form import like other merge apply paths

```python
# BEFORE (4.13.x): reading remaps right after lexeme-form copy could be stale
importer.import_with_dependencies("LexEntry", guids)
stale = merger.GetLastUpdateTranslationGuidReplacements()  # prior object's remaps

# AFTER (4.14.0): bucket cleared per object; only remaps from this copy count
# (HierarchicalImporter calls begin_per_object_translation_guid_capture for you)
importer.import_with_dependencies("LexEntry", guids)
remaps = merger.GetLastUpdateTranslationGuidReplacements()

engine.compare(
    "LexEntry",
    translation_guid_replacements=importer.sync_engine.translation_guid_replacements,
)
```

Custom importers that call `copy_properties` on a lexeme form without going
through `HierarchicalImporter` must call
`merge_ops.begin_per_object_translation_guid_capture(target_entry_ops)` before
that copy if they forward `GetLastUpdateTranslationGuidReplacements()` to
`SyncEngine.compare` or attach `translation_guid_replacements` to change
details.

### Who Is Affected

Scripts that import entries with the hierarchical lexeme-form shortcut and
consume per-object translation Guid remap metadata without resetting the
`MergeOperations` bucket between objects.

---

## New: C4 grammar `SpecGuid` on feature-structure sync (4.14.0)

### What Changed

4.14.0 preserves **closed/complex feature-spec row identity** when grammar
objects sync through `GetSyncableProperties` / `ApplySyncableProperties`:

| Piece | Where | Behaviour |
|-------|--------|-----------|
| Export **#1068** | `NaturalClassOperations`, `PhonemeOperations` | Legacy flat-list `Features` entries may include ``SpecGuid`` (the ``IFsClosedValue`` / row GUID) alongside ``FeatureGuid`` / ``ValueGuid`` |
| Apply **#998 / #1026** | `BaseOperations._ApplyFeatureStrucSpecMap` | Recursive C4 dicts and legacy flat lists honour optional ``SpecGuid``; when present, the target row is created or matched with that GUID via ``_CreateWithGuid`` |

Omitting ``SpecGuid`` still works (LCM assigns fresh row identities). Stripping
it on a custom transfer path drops stable closed-spec identity across projects.

### Migration: keep `SpecGuid` in hand-edited payloads

```python
# BEFORE (4.13.x): exporter omitted row GUID; apply always minted new closed values
features = [
    {"FeatureGuid": feat_guid, "ValueGuid": val_guid},
]

# AFTER (4.14.0): round-trip the row GUID when your workflow copies sync JSON
features = [
    {
        "FeatureGuid": feat_guid,
        "ValueGuid": val_guid,
        "SpecGuid": closed_row_guid,  # from GetSyncableProperties; do not discard
    },
]
target_ops.ApplySyncableProperties(props, fill_gaps=False)
```

GramTrans-style callers that filter unknown keys must **allowlist ``SpecGuid``**
on feature rows and nested C4 value dicts. ``flexicon.sync`` merge paths pass
properties through unchanged.

### Who Is Affected

Scripts that serialize phoneme or natural-class feature structures outside
``flexicon.sync``, or that post-process ``GetSyncableProperties`` output before
``ApplySyncableProperties``.

---

## Behaviour change: `MergeOperations.update_object` CompareTo gates (4.14.0)

### What Changed

Before 4.14.0, `MergeOperations.update_object` ran `copy_properties`
whenever `CompareTo()` reported any drift. On cross-project sync that
produced spurious writes and false "updated" counts when the only
differences were:

| Drift shape | Fixed in | Gate on `update_object` |
|-------------|----------|-------------------------|
| Multistring / example translation text differs only by writing-system Id | **#1076** | Re-filter CompareTo through `ws_map` before copying |
| Example `TranslationsOC` differs only by per-row `Guid` explained by a prior remap | **#1084** | Honour `translation_guid_replacements` on the CompareTo payload |
| CompareTo lists only keys in `guid_only_keys` (translation-row Guid identity) | **#1082** | Skip copy when no substantive properties remain |

`SyncEngine.sync` forwards `ws_map` and `translation_guid_replacements` to
both `compare()` and each `update_object` call, so apply matches diff when
you use one engine for the pair (#1012).

### Migration: use the same maps on sync that you use on compare

```python
# BEFORE (4.13.x): sync always copied when CompareTo saw ws Id mismatch
engine.sync("LexEntry")  # wrote analysis text into wrong WS slot

# AFTER (4.14.0): pass ws_map on sync (and compare) for the same pair
ws_map = build_ws_map(source, target)
engine.compare("LexEntry", ws_map=ws_map)
engine.sync("LexEntry", ws_map=ws_map)

# Round-trip: forward cumulative translation Guid remaps on both steps
remaps = engine.translation_guid_replacements
engine.compare(
    "LexSense",
    ws_map=ws_map,
    translation_guid_replacements=remaps,
)
engine.sync(
    "LexSense",
    ws_map=ws_map,
    translation_guid_replacements=remaps,
)
```

Direct `MergeOperations.update_object(...)` callers must pass the same
keyword arguments when they rely on CompareTo short-circuiting.

### Who Is Affected

Scripts that call `MergeOperations.update_object` directly, or that
observed unnecessary `copy_properties` runs / inflated update counts when
syncing between projects with different writing-system Ids or regenerated
example translation Guids. No API removal: omitting the keywords keeps the
legacy "copy on any CompareTo drift" path except where `CompareTo` itself
now reports `guid_only_keys` (#1082).

---

## New: cross-project writing-system map and translation Guid remaps (4.14.0)

### What Changed

4.14.0 adds optional **writing-system remapping** and **translation-row Guid remap
hand-off** across the sync stack. These are additive keywords; omitting them keeps
the pre-4.14.0 behaviour (match writing systems by Id, compare translation Guids
literally).

| Feature | Entry points | Purpose |
|---------|----------------|---------|
| `ws_map={source_ws_id: target_ws_id}` | `SyncEngine.compare` / `sync`, `SelectiveImport.import_new_objects` / `import_by_filter`, `HierarchicalImporter.import_with_dependencies` / `import_related`, `MergeOperations.create_object` / `update_object` / `copy_properties` | Steer copied multistring text and CompareTo diffs when source and target projects use different writing-system Ids for the same language (#929, #1064, #1074) |
| `sync_engine=` | `HierarchicalImporter(...)`, `SelectiveImport(...)` | Share one `SyncEngine` so translation-row Guid remaps from import accumulate for a later `compare()` on the same pair (#1046, #1051, #1060) |
| `translation_guid_replacements` | `SyncEngine.compare` / `sync`; `SyncResult` / create `SyncChange.details` | Treat translation-row Guid-only drift as explained after apply/import regenerated identities (#1012, #1019, #1071, #1078) |

`HierarchicalImporter` still creates a dedicated `SyncEngine` when you do not pass
one; read `importer.sync_engine.translation_guid_replacements` after import before
calling `compare()`.

### Migration: pass `ws_map` when Ids differ

```python
# BEFORE (4.13.x): Sena analysis "pt" vs Target "en" — false MODIFIED diffs
diff = engine.compare("LexEntry")
engine.sync("LexEntry")

# AFTER (4.14.0): map source WS Ids to the target project's Ids
ws_map = {"abcd1234": "efgh5678"}  # build from your projects' writing systems
diff = engine.compare("LexEntry", ws_map=ws_map)
engine.sync("LexEntry", ws_map=ws_map)

importer = HierarchicalImporter(source, target)
importer.import_with_dependencies("LexEntry", [str(entry.Guid)], ws_map=ws_map)
```

Unmapped writing systems still match by Id. A missing target writing system logs a
WARNING and skips that alternative, same as merge copy rules (#939).

### Migration: hand off translation Guid remaps across import and compare

```python
importer = HierarchicalImporter(source, target)  # owns a dedicated SyncEngine
result = importer.import_with_dependencies("LexEntry", [str(entry.Guid)])
engine = importer.sync_engine

# Next compare sees explained translation-row Guid churn from the import
diff = engine.compare(
    "LexEntry",
    ws_map=ws_map,
    translation_guid_replacements=engine.translation_guid_replacements,
)
```

To run selective import and sync on one shared engine:

```python
engine = SyncEngine(source, target)
selector = SelectiveImport(source, target, sync_engine=engine)
selector.import_new_objects("LexEntry", guids)
engine.sync("LexEntry", translation_guid_replacements=engine.translation_guid_replacements)
```

### Who Is Affected

Scripts that sync or import between projects whose writing-system catalogs use
different Ids, or that run `compare()` after import without forwarding
`translation_guid_replacements` and therefore saw spurious MODIFIED rows for
example translations.

---

## Behaviour Change: `SaveChanges()` depth guard and `CloseProject()` persistence (issue #243, 4.14.0)

### What Changed

Issue **#243** tightened how owned projects flush work to disk when a liblcm unit
of work is open:

| Call | When `CurrentDepth > 0` | Under `undoable=False` (session-long envelope) |
|---|---|---|
| `SaveChanges()` | Raises `FP_TransactionError` before `usm.Save()` is attempted | Same refusal -- do **not** call mid-session; use `CloseProject()` to persist |
| `CloseProject()` on an **owned** project | Ends the non-undoable envelope when needed, then calls `usm.Save()` | Guards `EndNonUndoableTask()` so a raise there cannot skip `usm.Save()` |

Before the guard, a mid-session `SaveChanges()` under `undoable=False` could reach
liblcm, fail with `"Commit at wrong place."`, and collapse the session envelope as a
side effect -- discarding in-memory work with nothing written to disk.

Attached views from `FromOpenProject()` are unchanged: `CloseProject()` and
`SaveChanges()` remain host-owned (see the FlexTools bridge section above).

### Migration

```python
# undoable=True (default since 4.4.0): flush AFTER the transaction block exits
with project.Transaction("batch"):
    project.LexEntry.Create("word", "stem")
# CurrentDepth is back to 0 here -- safe
project.SaveChanges()

# undoable=False: never call SaveChanges() while HasOpenSessionTask() is true
project = FLExProject.OpenProject(path, writeEnabled=True, undoable=False)
project.LexEntry.Create("word", "stem")
project.CloseProject()  # ends envelope, then saves
```

Catch `FP_TransactionError` instead of liblcm `InvalidOperationException` when a
`SaveChanges()` call is refused.

This pairs with the [`Transaction()` unit-of-work](#breaking-change-transaction-is-a-real-unit-of-work-under-undoabletrue-4140)
section: together they describe when writes commit, roll back, and how to persist
without destroying the session envelope.

### Who Is Affected

Long-running scripts opened with `undoable=False`, batch tools that called
`SaveChanges()` between Operations batches, and code that caught liblcm commit errors
instead of `FP_TransactionError`. Full mode notes and measured incident context:
`docs/TRANSACTION_GUIDE.md` (issue #243).

---

## New: custom field shape metadata (`GetFieldShape`, issues #1369/#1274, 4.14.0)

### What Changed

Cross-project tools that replicate custom-field **schema** used to raw-cast
`IFwMetaDataCacheManaged` and call `GetDstClsId`, `GetFieldListRoot`, and related
MDC helpers for each field id (flid). `GetFieldShape` (#1369, completed under
#1274) returns the full shape on the supported surface, and `CreateField`
accepts it back, so replication needs no raw MDC access at either end:

| Need | Before | After (4.14.0+) |
|---|---|---|
| Destination class for a list-backed or object-valued field | `GetDstClsId(flid)` on a raw MDC cast | `project.CustomFields.GetFieldShape(flid)["destinationClassId"]` (and `destinationClassName`) |
| List root identity | `GetFieldListRoot(flid)` (returns a Guid) | `GetFieldShape(flid)["listRootId"]` (Guid string, `""` when not a list field) |
| Field type and WS selector | `GetFieldType` / `GetFieldWs` separately | `GetFieldShape(flid)["fieldType"]`, `["wsSelector"]` (also under the historical `writingSystem` key) |
| Name, label, help, owner | `GetFieldName` / `GetFieldLabel` / ... separately | `["name"]`, `["label"]`, `["helpString"]`, `["ownerClassId"]` |

`GetAllFields(owner_class)` still returns `(flid, label)` pairs only; enumerate
labels with `GetAllFields`, then call `GetFieldShape` per flid when shape
metadata is required.

### Migration

```python
for flid, label in project.CustomFields.GetAllFields("LexSense"):
    shape = project.CustomFields.GetFieldShape(flid)
    print(label, shape["fieldType"], shape["destinationClassName"],
          shape["listRootId"])

# Replicate a list-backed field on another project: CreateField takes
# the shape back. ReferenceAtom/ReferenceCollection require list_root;
# text fields take ws_selector=shape["wsSelector"] instead; shape
# parameters that do not apply to a type are refused, never dropped.
shape = source.CustomFields.GetFieldShape(source_flid)
project.CustomFields.CreateField(
    "LexSense", shape["label"], "ReferenceAtom",
    destination_class=shape["destinationClassId"],
    list_root=shape["listRootId"],
    help_string=shape["helpString"],
)
```

Create fields between operations, not inside an open UnitOfWork (under
`undoable=False` creation is always refused) — see `docs/CUSTOM_FIELDS.md`
for the transaction-safety rules and the full type matrix.

### Who Is Affected

Scripts that harvest custom-field definitions for replication (for example
GramTrans schema copy) and still depend on direct
`IFwMetaDataCacheManaged` access for destination class or list root, or on
raw `AddCustomField` to recreate them. See also
`docs/FUNCTION_REFERENCE.md` (`project.CustomFields.GetFieldShape`) and
`docs/CUSTOM_FIELDS.md`.

---

## New: segment note write API (`AddNote` / `CreateNote`, issue #1278, 4.14.0)

### What Changed

Interlinear segment notes are owned `ICmBaseAnnotation` objects on
`ISegment.NotesOS` (not LangProject `AnnotationsOC`). Issue **#1278** adds a
write path alongside the existing read helper `project.Segments.GetNotes`.

| Need | Before (raw LCM) | After (4.14.0+) |
|---|---|---|
| Append a note to a segment | `ICmBaseAnnotationFactory.Create()`, `NotesOS.Add()`, set `Comment` / `DateCreated` inside your own UOW | `project.Segments.AddNote(segment_or_hvo, text, wsHandle=None, guid=None)` |
| Reproduce a note from another project | Manually assign `Guid` on the new annotation | Pass `guid=` (string or `System.Guid`) to `AddNote` |
| Synonym for create | N/A | `project.Segments.CreateNote(...)` (alias of `AddNote`) |

Notes are stored in the analysis writing system by default; pass
`wsHandle=` when the source project used a different WS.

### Migration

```python
segment = project.Segments.GetAll(paragraph)[0]

# Read (unchanged)
notes = project.Segments.GetNotes(segment)

# Write -- replaces raw factory + NotesOS.Add
note = project.Segments.AddNote(segment, "Check speaker tag")
# Cross-project copy:
note = project.Segments.AddNote(segment, comment_text, guid=source_note.Guid)

assert note in project.Segments.GetNotes(segment)
```

Use `project.Notes.GetContent(note)` when you need normalized note text on
read-back (same pattern as other `ICmBaseAnnotation` helpers).

### Who Is Affected

Transfer tools that created segment notes with raw `ISegment.NotesOS` and
`ICmBaseAnnotationFactory` instead of the supported Operations surface.
Catalog rows: `docs/FUNCTION_REFERENCE.md`
(`project.Segments.AddNote` / `CreateNote`).
