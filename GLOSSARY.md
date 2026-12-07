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
