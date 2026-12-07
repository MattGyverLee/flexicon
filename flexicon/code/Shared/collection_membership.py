# -*- coding: utf-8 -*-
#
#   flexicon.code.Shared.collection_membership
#
#   Members: membership by HVO for LCM owning and reference collections
#   (OS, OC, RS, RC).
#
#   Decision record: docs/decisions/01-collection-membership.md.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

"""
Membership by HVO for LCM owning and reference collections.

pythonnet can hand back different proxy objects for the same LCM object: a
collection may yield bare interface views while a caller holds a cast handle
from ``Object(hvo)`` or a flexicon wrapper. Proxy identity is therefore not
object identity, and ``Remove``, ``in`` and ``==`` silently miss. ``Members``
decides membership by **HVO** and always hands the collection its own proxy.

Usage::

    members = self._Members(sense, "ExamplesOS")
    member = members.require(example)           # validate, outside the bracket
    with self._TransactionCM("Delete example"):
        members.remove(member)                  # mutate, inside the bracket

Not-found behaviour follows liblcm, by collection kind:

- ``OS`` / ``OC`` (owning): removing an absent item raises
  ``FP_ParameterError``.
- ``RC`` (reference collection, an ``ILcmSet``): set semantics. Adding a member
  already present and removing an absent one are both no-ops.
- ``RS`` (reference sequence, an ``ILcmList``): list semantics. ``add`` always
  appends, because duplicates are legal; removing an absent item is a no-op.

The kind is always given by the caller (the property-name suffix), never
inferred from the .NET type: generic-interface checks through pythonnet are
unreliable. ``Members`` never opens a transaction; callers keep their own
undo label and call ``require`` before ``_TransactionCM``.
"""

from ..exceptions import FP_ParameterError
from ..PythonicWrapper import PythonicWrapper, unwrap as _unwrap_pythonic
from .wrapper_base import LCMObjectWrapper

KINDS = ("OS", "OC", "RS", "RC")
_OWNING = ("OS", "OC")
_ORDERED = ("OS", "RS")


def _unwrap(obj):
    """The raw LCM object behind a flexicon wrapper; anything else unchanged."""
    if isinstance(obj, LCMObjectWrapper):
        return obj.lcm_object
    if isinstance(obj, PythonicWrapper):
        return _unwrap_pythonic(obj)
    return obj


def _hvo_of(item):
    """The HVO of an LCM object, flexicon wrapper, or bare HVO."""
    item = _unwrap(item)
    if isinstance(item, int) and not isinstance(item, bool):
        return item
    hvo = getattr(item, "Hvo", None)
    if hvo is None:
        raise FP_ParameterError(
            f"Expected an LCM object, wrapper, or int HVO, got "
            f"{type(item).__name__}."
        )
    return int(hvo)


class Members:
    """
    Membership by HVO over one LCM collection.

    Args:
        collection: The LCM collection (``ILcmOwningSequence``,
            ``ILcmOwningCollection``, ``ILcmReferenceSequence`` or
            ``ILcmReferenceCollection``).
        kind: ``"OS"``, ``"OC"``, ``"RS"`` or ``"RC"``; sets the not-found
            and duplicate rules.
        name: Optional property name (e.g. ``"SensesOS"``) used in error
            messages.

    Raises:
        FP_ParameterError: If ``kind`` is not one of the four kinds.
    """

    def __init__(self, collection, kind, name=None):
        if kind not in KINDS:
            raise FP_ParameterError(
                f"Unknown collection kind {kind!r}; expected one of {KINDS}."
            )
        self._collection = collection
        self._kind = kind
        self._name = name or f"the {kind} collection"

    @property
    def kind(self):
        return self._kind

    # ---- lookup -------------------------------------------------------

    def index_of(self, item):
        """Position of ``item`` (object, wrapper, or HVO), or ``-1``."""
        target = _hvo_of(item)
        for index, hvo in enumerate(self._collection.ToHvoArray()):
            if int(hvo) == target:
                return index
        return -1

    def contains(self, item):
        """True if ``item`` (object, wrapper, or HVO) is a member."""
        return self.index_of(item) >= 0

    def get(self, item):
        """The collection's own proxy for ``item``, or ``None``."""
        index = self.index_of(item)
        if index < 0:
            return None
        member = self._member_at(index)
        if int(member.Hvo) != _hvo_of(item):
            # ToHvoArray order disagreed with enumeration order; fall back
            # to a scan rather than hand back the wrong object.
            target = _hvo_of(item)
            for candidate in self._collection:
                if int(candidate.Hvo) == target:
                    return candidate
            return None
        return member

    def require(self, item):
        """
        The collection's own proxy for ``item``.

        Raises:
            FP_ParameterError: If ``item`` is not a member.
        """
        member = self.get(item)
        if member is None:
            raise FP_ParameterError(
                f"HVO {_hvo_of(item)} is not a member of {self._name}"
            )
        return member

    # ---- mutation -------------------------------------------------------

    def remove(self, item):
        """
        Remove ``item`` (object, wrapper, or HVO).

        Raises:
            FP_ParameterError: If ``item`` is absent from an owning
                collection (``OS``/``OC``). Absent from ``RS``/``RC`` is a
                no-op.
        """
        if self._kind in _OWNING:
            member = self.require(item)
        else:
            member = self.get(item)
            if member is None:
                return
        self._collection.Remove(member)

    def add(self, item):
        """
        Add ``item`` (object or wrapper; not a bare HVO).

        ``RC`` is a set, so adding a member already present is a no-op.
        ``RS`` is a list: duplicates are legal and ``add`` always appends.
        """
        obj = self._object(item)
        if self._kind == "RC" and self.contains(obj):
            return
        self._collection.Add(obj)

    def insert_after(self, anchor, item):
        """
        Insert ``item`` (object or wrapper) directly after ``anchor``.

        Appends when ``anchor`` is absent, as the Duplicate methods always
        have. Only ordered collections (``OS``/``RS``) support this.
        """
        self._require_ordered("insert_after")
        obj = self._object(item)
        index = self.index_of(anchor)
        if index < 0:
            self._collection.Add(obj)
        else:
            self._collection.Insert(index + 1, obj)

    def move_to(self, item, index):
        """
        Move member ``item`` (object, wrapper, or HVO) to position ``index``.

        Raises:
            FP_ParameterError: If ``item`` is not a member.
            IndexError: If ``index`` is outside ``[0, Count - 1]``.
        """
        self._require_ordered("move_to")
        current = self.index_of(item)
        if current < 0:
            raise FP_ParameterError(
                f"HVO {_hvo_of(item)} is not a member of {self._name}"
            )
        count = self._collection.Count
        if index < 0 or index >= count:
            raise IndexError(f"Index {index} out of range [0, {count - 1}]")
        if current == index:
            return
        # MoveTo's destination is in pre-removal coordinates, so a forward
        # move targets one past the final position.
        dest = index + 1 if current < index else index
        self._collection.MoveTo(current, current, self._collection, dest)

    # ---- internals ------------------------------------------------------

    def _member_at(self, index):
        if self._kind in _ORDERED:
            return self._collection[index]
        # Owning and reference collections have no indexer.
        for position, member in enumerate(self._collection):
            if position == index:
                return member
        raise IndexError(index)

    def _object(self, item):
        obj = _unwrap(item)
        if isinstance(obj, int):
            raise FP_ParameterError(
                "add/insert_after take an LCM object or wrapper, not a bare "
                "HVO; resolve the HVO first."
            )
        if getattr(obj, "Hvo", None) is None:
            raise FP_ParameterError(
                f"Expected an LCM object or wrapper, got {type(obj).__name__}."
            )
        return obj

    def _require_ordered(self, operation):
        if self._kind not in _ORDERED:
            raise FP_ParameterError(
                f"{operation} needs an ordered collection (OS or RS); "
                f"{self._name} is {self._kind}."
            )
