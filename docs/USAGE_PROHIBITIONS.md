# Morphosyntactic Prohibitions Usage Guide

**Version:** v2.3+ (member surface corrected in issue #937)
**API:** flexicon.code.Grammar
**Classes:** AdhocProhibition, ProhibitionCollection
**Base Class:** LCMObjectWrapper, SmartCollection

---

## Overview

Ad hoc co-occurrence prohibitions tell the FLEx parser which morphemes or
allomorphs may not appear together in a word. They live in
`MoMorphData.AdhocCoProhibitionsOC`. `MoAdhocProhib` is the abstract LCM
base class; every stored prohibition is one of three concrete classes:

| Concrete class | Wrapper type | What it holds |
|----------------|--------------|---------------|
| `MoAdhocProhibGr` | `"Grammatical"` | A named group: `Name`, `Description`, and other prohibitions owned in `MembersOC` |
| `MoMorphAdhocProhib` | `"Morpheme"` | Morphemes (MSAs, `IMoMorphSynAnalysis`): `FirstMorphemeRA` + `RestOfMorphsRS` |
| `MoAlloAdhocProhib` | `"Allomorph"` | Allomorphs (forms, `IMoForm`): `FirstAllomorphRA` + `RestOfAllosRS` |

All three also have `Adjacency` (int) and `Disabled` (bool). Nothing else is
shared: only the group has `Name`/`Description`, and no class has a
`FeatureRA`, `MorphemeRA`, `ProhibitedMorphemeRA`, `AllomorphRA` or
`ProhibitedAllomorphRA` (earlier versions of this guide showed those; they
never existed). The member list is checked against
`tests/contract/snapshots/liblcm_baseline.json` by
`tests/test_adhoc_prohibition_contract.py`.

---

## The AdhocProhibition Wrapper

`GetAllAdhocCoProhibitions()` yields raw LCM objects typed as the base
interface. Wrap them to get one read surface across all three classes,
without checking `ClassName` or casting:

```python
from flexicon import FLExProject
from flexicon.code.Grammar.prohibition_collection import ProhibitionCollection

project = FLExProject()
project.OpenProject("my project")

# ProhibitionCollection wraps each raw object in an AdhocProhibition
prohibitions = ProhibitionCollection(project.MorphRules.GetAllAdhocCoProhibitions())

for prohib in prohibitions:
    print(prohib.prohibition_type, prohib.adjacency, prohib.disabled)

    if prohib.is_grammatical_prohibition:
        print(f"  Group: {prohib.name} ({len(prohib.members)} members)")
    else:
        # Morpheme -> MSAs, Allomorph -> forms; first item first
        for item in prohib.items:
            print(f"  {item.ShortName}")

project.CloseProject()
```

To wrap a single object, use `AdhocProhibition(raw)` from
`flexicon.code.Grammar.adhoc_prohibition`.

The wrapper is read-only. To change a prohibition, use
`project.MorphRules` (`SetDisabled`, `SetName` / `SetDescription` on a
group) or the concrete LCM object (see below).

---

## Wrapper Properties

| Property | Grammatical | Morpheme | Allomorph |
|----------|-------------|----------|-----------|
| `guid` | GUID string | GUID string | GUID string |
| `class_type` | `"MoAdhocProhibGr"` | `"MoMorphAdhocProhib"` | `"MoAlloAdhocProhib"` |
| `prohibition_type` | `"Grammatical"` | `"Morpheme"` | `"Allomorph"` |
| `adjacency` | `Adjacency` | `Adjacency` | `Adjacency` |
| `disabled` | `Disabled` | `Disabled` | `Disabled` |
| `name` | best analysis `Name` | `""` | `""` |
| `description` | best analysis `Description` | `""` | `""` |
| `members` | `MembersOC`, wrapped | `[]` | `[]` |
| `first_item` | `None` | `FirstMorphemeRA` | `FirstAllomorphRA` |
| `items` | `[]` | `FirstMorphemeRA` + `RestOfMorphsRS` | `FirstAllomorphRA` + `RestOfAllosRS` |

`items` is the same list `CreateAdhocProhibition(kind, items=...)` takes.
Read `items` rather than `MorphemesRS` / `AllomorphsRS`, which read back
empty after creation.

Capability checks: `is_grammatical_prohibition`, `is_morpheme_prohibition`,
`is_allomorph_prohibition`.

Unknown attribute names fall through to the concrete LCM object and raise
`AttributeError` if the interface does not have them.

---

## Creating Prohibitions

`project.MorphRules.CreateAdhocProhibition(kind, ...)` creates one in
`MoMorphData.AdhocCoProhibitionsOC` and returns the new LCM object. `kind`
is `"Grammatical"`, `"Morpheme"` or `"Allomorph"` (or the real LCM class
names `MoAdhocProhibGr`, `MoMorphAdhocProhib`, `MoAlloAdhocProhib`).

```python
# Morpheme prohibition: items are morpheme ANALYSES (IMoMorphSynAnalysis,
# i.e. an entry's MSAs). First item -> FirstMorphemeRA, rest -> RestOfMorphsRS.
prohib = project.MorphRules.CreateAdhocProhibition(
    "Morpheme", items=[msa1, msa2], adjacency=1, disabled=False)

# Allomorph prohibition: items are allomorph forms (IMoForm).
prohib = project.MorphRules.CreateAdhocProhibition("Allomorph", items=[form1, form2])

# Grammatical prohibition: only this kind has Name/Description.
prohib = project.MorphRules.CreateAdhocProhibition(
    "Grammatical", name="No double plural", description="...")

project.MorphRules.Delete(prohib)   # pairs with Delete
```

Member fields differ per kind (verified by live reflection): only
`MoAdhocProhibGr` has `Name`/`Description`/`MembersOC`; the morpheme kind
uses `FirstMorphemeRA` / `RestOfMorphsRS` (`IMoMorphSynAnalysis`); the
allomorph kind uses `FirstAllomorphRA` / `RestOfAllosRS` (`IMoForm`).
`MorphemesRS` / `AllomorphsRS` are read-only and read back empty after
creation -- read the `First*` / `RestOf*` fields. Items and kind-specific
arguments are validated before anything is written. Empty `items` is allowed for
the Morpheme and Allomorph kinds but logs a warning, since the rule is
incomplete until members are set.

---

## Filtering Collections

```python
prohibitions = ProhibitionCollection(project.MorphRules.GetAllAdhocCoProhibitions())

grammatical = prohibitions.grammatical_prohibitions()
morpheme = prohibitions.morpheme_prohibitions()
allomorph = prohibitions.allomorph_prohibitions()

# Same thing by name or abbreviation (case-insensitive)
morpheme = prohibitions.filter(prohibition_type="Morph")

# Custom predicates; every filter returns a new ProhibitionCollection
active = prohibitions.where(lambda p: not p.disabled)

# Morpheme prohibitions that mention a given MSA
uses_msa = prohibitions.morpheme_prohibitions().where(
    lambda p: any(item.Guid == msa.Guid for item in p.items))

# Chain filters
active_allo = prohibitions.allomorph_prohibitions().where(lambda p: not p.disabled)
```

`print(prohibitions)` shows the type breakdown:

```
ProhibitionCollection (12 items)
  MoAdhocProhibGr: 5 (42%)
  MoMorphAdhocProhib: 4 (33%)
  MoAlloAdhocProhib: 3 (25%)
```

---

## Accessing Concrete Interfaces (Advanced)

`as_grammatical_prohibition()`, `as_morpheme_prohibition()` and
`as_allomorph_prohibition()` return the concrete interface
(`IMoAdhocProhibGr`, `IMoMorphAdhocProhib`, `IMoAlloAdhocProhib`), or `None`
if the prohibition is another type. Use them for writes the operations
class does not cover, inside a write-enabled project:

```python
concrete = prohib.as_morpheme_prohibition()
if concrete:
    concrete.Adjacency = 2
    concrete.FirstMorphemeRA = msa
    concrete.RestOfMorphsRS.Add(other_msa)
```

---

## API Reference

### AdhocProhibition

**Properties:** `class_type`, `guid`, `prohibition_type`, `adjacency`,
`disabled`, `name`, `description`, `members`, `first_item`, `items`,
`is_grammatical_prohibition`, `is_morpheme_prohibition`,
`is_allomorph_prohibition`

**Methods:** `as_grammatical_prohibition()`, `as_morpheme_prohibition()`,
`as_allomorph_prohibition()`, `get_property(name, default=None)`

### ProhibitionCollection

`ProhibitionCollection(items)` accepts raw `IMoAdhocProhib` objects or
`AdhocProhibition` wrappers. Supports `len()`, indexing, slicing and
iteration.

**Methods:** `filter(prohibition_type=None, where=None)`, `where(predicate)`,
`grammatical_prohibitions()`, `morpheme_prohibitions()`,
`allomorph_prohibitions()`

---

## Testing

```
python -m pytest tests/test_prohibition_wrappers.py tests/test_adhoc_prohibition_contract.py -m "not requires_live_project" -q
```

The live round trip for each concrete class is
`tests/operations/test_issue937_adhoc_prohibition_wrapper_live.py`
(sandbox copies only; see `CLAUDE.md` for the live invocation).

---

## See Also

- [Phonological Rules Usage](USAGE_PHONOLOGICAL_RULES.md) - Similar wrapper pattern
- [Compound Rules Usage](USAGE_COMPOUND_RULES.md) - Another morphological rule type
- [API_DESIGN_PHILOSOPHY.md](API_DESIGN_PHILOSOPHY.md) - Design philosophy
