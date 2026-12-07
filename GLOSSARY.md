# flexicon

A Python library for reading and writing FieldWorks Language Explorer (FLEx)
projects through the Language and Culture Model (LCM).

## Language

### Object identity

**HVO**:
The integer handle LCM assigns to an object for the lifetime of an open
project. Two references denote the same object exactly when their HVOs are
equal.
_Avoid_: id, handle (alone), object id

**Membership by HVO**:
Deciding whether an object belongs to an **owning collection** or
**reference collection** by comparing **HVOs**, never by comparing the objects
themselves.
_Avoid_: identity check, proxy equality

**Resolve / resolver**:
To turn whatever a caller passed for an object (an LCM object, a **wrapper**,
an **HVO**, or a GUID) into the live LCM object, checked to be of an expected
class ("is a", so a `PartOfSpeech` satisfies `CmPossibility`) and **cast** to
its **concrete interface**. A resolver is code that does this; flexicon has
one, `resolve()` in `Shared/object_resolution.py`.
_Avoid_: lookup, fetch, get-object

**Concrete interface**:
The `SIL.LCModel` interface named after an object's own `ClassName`
(`"I" + ClassName`, e.g. `IPartOfSpeech` for a `PartOfSpeech`). Only through
it does pythonnet expose every property the object has.
_Avoid_: concrete type, derived type

**Cast**:
Re-viewing an LCM object through another interface (`IPartOfSpeech(obj)`),
usually its **concrete interface**. A cast changes what pythonnet exposes,
never the object; a cast alone is not a type check.
_Avoid_: convert, coerce

**Wrapper**:
A flexicon `LCMObjectWrapper` or `PythonicWrapper` object holding a raw LCM
object. Only that object: never "a missing Operations method".
_Avoid_: proxy (the pythonnet object is the proxy)

### Collections

**Owning sequence**:
An ordered collection whose members are owned by the object holding it;
removing a member deletes it. Property names end in `OS`.
_Avoid_: child list

**Owning collection**:
An unordered collection whose members are owned by the object holding it.
Property names end in `OC`.

**Reference sequence**:
An ordered list of references to objects owned elsewhere. The same object may
appear more than once. Property names end in `RS`.
_Avoid_: link list

**Reference collection**:
An unordered set of references to objects owned elsewhere. Each object appears
at most once. Property names end in `RC`.
_Avoid_: reference list
