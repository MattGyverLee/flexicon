# -*- coding: utf-8 -*-
#
#   flexicon.code.Shared.object_resolution
#
#   Typed object resolution: the ClassName -> concrete interface lookup.
#
#   Decision record: docs/decisions/02-typed-object-resolution.md.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

"""
Typed object resolution.

pythonnet exposes an LCM object only through the interface it was handed
out as: an element of ``PossibilitiesOS`` is an ``ICmPossibility`` even when
it is a ``PartOfSpeech``, and ``ServiceLocator.GetObject(hvo)`` returns a
bare ``ICmObject``. Every property of the object's own class is reachable
only after a **cast** to its **concrete interface**.

The concrete interface is derived from the class name: ``"I" + ClassName``
in ``SIL.LCModel``. ``INTERFACE_EXCEPTIONS`` lists the class names for which
that rule fails; an entry goes there only when the live ClassName walk
(``tests/object_resolution/test_classname_walk_live.py``) proves it, never
by judgement.

``resolve()`` looks HVOs and GUIDs up through an injected repository (any
object with ``GetObject(hvo_or_guid)``), so this module depends on neither
``BaseOperations`` nor ``FLExProject``. ``BaseOperations._Resolve`` passes
an adapter over ``FLExProject.Object``, which is the project's
``ServiceLocator.GetObject``; offline tests pass a fake.

``SIL.LCModel`` is imported lazily, on the first lookup, so importing this
module (or flexicon) needs no FieldWorks install.
"""

import logging
import uuid

from ..exceptions import FP_ParameterError

logger = logging.getLogger(__name__)

#: Class names whose concrete interface is not ``"I" + ClassName``, mapped to
#: ``(interface name or None, reason)``. Filled only from the live walk's
#: evidence; see the module docstring.
INTERFACE_EXCEPTIONS = {}


class LcmInterfaces:
    """
    The live ClassName -> concrete interface lookup.

    Calling it with a class name returns the ``SIL.LCModel`` interface type,
    or ``None`` when there is none (or ``SIL.LCModel`` cannot be imported).
    Results are cached per name and per ``SIL.LCModel`` module object, so
    a test that swaps in a stub module never leaves its answers behind.
    """

    def __init__(self):
        self._cache = {}

    def __call__(self, class_name):
        try:
            import SIL.LCModel as lcm
        except ImportError:
            return None
        key = (lcm, class_name)
        try:
            return self._cache[key]
        except KeyError:
            pass
        interface = self._load(lcm, class_name)
        self._cache[key] = interface
        return interface

    @staticmethod
    def _load(lcm, class_name):
        if class_name in INTERFACE_EXCEPTIONS:
            name = INTERFACE_EXCEPTIONS[class_name][0]
            if name is None:
                return None
        else:
            name = "I" + class_name
        interface = getattr(lcm, name, None)
        # Only a real CLR type counts: offline, SIL.LCModel may be a mock
        # whose every attribute exists.
        return interface if isinstance(interface, type) else None


#: The lookup every caller uses unless it injects its own.
INTERFACES = LcmInterfaces()


def interface_for(class_name, interfaces=None):
    """
    The concrete interface for an LCM class name, or ``None``.

    Args:
        class_name: An LCM class name, e.g. ``"PartOfSpeech"``.
        interfaces: The lookup to use; defaults to the live one. Offline
            tests pass a fake (any callable from class name to type).

    Returns:
        The interface type (``IPartOfSpeech``), or ``None`` if there is none.
    """
    if not isinstance(class_name, str) or not class_name:
        return None
    return (interfaces or INTERFACES)(class_name)


def is_a(class_name, expected, interfaces=None):
    """
    True if an object of ``class_name`` satisfies ``expected``.

    Subclass-aware: a ``PartOfSpeech`` is a ``CmPossibility``, and every
    class is a ``CmObject``. Decided by interface assignability, which
    mirrors the LCM model's class hierarchy (proven by the live walk).

    Args:
        class_name: The object's ``ClassName``.
        expected: An LCM class name, or a tuple of names (any one matches).
        interfaces: The lookup to use; defaults to the live one.

    Returns:
        bool. ``False`` when either name has no interface.
    """
    names = expected if isinstance(expected, tuple) else (expected,)
    for name in names:
        # Every LCM class is a CmObject (the live walk proves it).
        if class_name == name or name == "CmObject":
            return True
    actual = interface_for(class_name, interfaces)
    if actual is None:
        return False
    for name in names:
        wanted = interface_for(name, interfaces)
        if wanted is not None and issubclass(actual, wanted):
            return True
    return False


# ---- unwrapping and casting -------------------------------------------


def unwrap(obj):
    """
    The raw LCM object behind a flexicon wrapper; anything else unchanged.

    ``LCMObjectWrapper`` and ``PythonicWrapper`` both proxy attribute access
    to the object they hold, so they are recognised by type, never by
    ``hasattr``. Never raises; idempotent.
    """
    # Imported here: the wrapper modules cast through this module, so a
    # module-level import would be circular.
    from ..PythonicWrapper import PythonicWrapper, unwrap as _unwrap_pythonic
    from .wrapper_base import LCMObjectWrapper

    if isinstance(obj, LCMObjectWrapper):
        return obj.lcm_object
    if isinstance(obj, PythonicWrapper):
        return _unwrap_pythonic(obj)
    return obj


def concrete(obj, interfaces=None):
    """
    ``obj`` cast to its concrete interface; total.

    The implementation behind the public ``cast_to_concrete``: an object
    with no ``ClassName``, a class name with no interface, and a cast that
    fails all return ``obj`` unchanged. Never raises.
    """
    try:
        class_name = obj.ClassName
        interface = interface_for(class_name, interfaces)
    except Exception:
        return obj
    if interface is None:
        logger.debug("concrete: ClassName %r has no interface; returning "
                     "the object unchanged", class_name)
        return obj
    try:
        return interface(obj)
    except Exception:
        logger.debug("concrete: cast to %r failed for ClassName %r; "
                     "returning the object unchanged", interface, class_name)
        return obj


def typed_owner(obj):
    """
    ``obj.Owner`` cast to its concrete interface, or ``None``.

    ``Owner`` is typed as the base ``ICmObject``, which hides the owner's
    collections (``SensesOS``, ``AnnotationsOC``, ...). Returns ``None`` if
    ``obj`` is ``None``, has no ``Owner``, or is unowned.
    """
    obj = unwrap(obj)
    if obj is None:
        return None
    owner = getattr(obj, "Owner", None)
    if owner is None:
        return None
    return concrete(owner)


def typed_elements(collection):
    """
    A new list of ``collection``'s elements, each cast to its concrete
    interface. ``None`` yields ``[]``. Total: unrecognised elements come
    back unchanged.
    """
    if collection is None:
        return []
    return [concrete(item) for item in collection]


# ---- resolution ---------------------------------------------------------

# Python values that can never denote an LCM object.
_NON_LCM_TYPES = (bytes, bytearray, float, complex, list, tuple, dict, set,
                  frozenset)


def _describe(expected):
    if isinstance(expected, tuple):
        return " or ".join(expected)
    return expected


def _is_clr_guid(value):
    kind = type(value)
    return kind.__name__ == "Guid" and kind.__module__ == "System"


def _guid_key(text, expected):
    """A ``System.Guid`` for a GUID string (the text itself without CLR)."""
    try:
        canonical = str(uuid.UUID(text.strip()))
    except (ValueError, AttributeError):
        raise FP_ParameterError(
            f"Expected a {_describe(expected)} (object, HVO or GUID); got "
            f"str {text!r}, which is not a GUID. To look an object up by "
            f"its name or form, use the matching Find method first."
        ) from None
    try:
        from System import Guid
    except ImportError:
        return canonical
    return Guid(canonical)


def _lookup(repo, key, expected):
    try:
        obj = repo.GetObject(key)
    except AttributeError:
        # A coding mistake behind the lookup, not a missing object: never
        # relabel it as a bad argument (#261).
        raise
    except Exception as exc:
        raise FP_ParameterError(
            f"No {_describe(expected)} with "
            f"{'HVO' if isinstance(key, int) else 'GUID'} {key}: no such "
            f"object in the project."
        ) from exc
    if obj is None:
        raise FP_ParameterError(
            f"No {_describe(expected)} with key {key}: no such object."
        )
    return obj


def resolve(x, expected, repo, allow_none=False, *, interfaces=None):
    """
    Resolve ``x`` to a live LCM object of class ``expected``, cast to its
    concrete interface.

    Args:
        x: An LCM object, a flexicon wrapper, an HVO (``int``), or a GUID
            (``str`` or ``System.Guid``).
        expected: The LCM class name the object must be ("is a", so
            subclasses match), or a tuple of names (any one matches).
        repo: Looks HVOs and GUIDs up: anything with
            ``GetObject(hvo_or_guid)``. Live, the project's
            ``ServiceLocator``.
        allow_none: Return ``None`` for ``None`` instead of raising.
        interfaces: The ClassName -> interface lookup; defaults to the live
            one. Offline tests pass a fake.

    Returns:
        The object, cast to its concrete interface (``None`` only when
        ``x`` is ``None`` and ``allow_none`` is set).

    Raises:
        FP_ParameterError: ``x`` is ``None`` (without ``allow_none``), not an
            LCM object/HVO/GUID, an unknown HVO or GUID, a deleted object
            (``IsValidObject`` False), or not of class ``expected``.
    """
    obj = unwrap(x)
    if obj is None:
        if allow_none:
            return None
        raise FP_ParameterError(
            f"Expected a {_describe(expected)} (object, HVO or GUID); got None."
        )
    if isinstance(obj, bool) or isinstance(obj, _NON_LCM_TYPES):
        raise FP_ParameterError(
            f"Expected a {_describe(expected)} (object, HVO or GUID); got "
            f"{type(obj).__name__}."
        )
    if isinstance(obj, int):
        obj = _lookup(repo, obj, expected)
    elif isinstance(obj, str):
        obj = _lookup(repo, _guid_key(obj, expected), expected)
    elif _is_clr_guid(obj):
        obj = _lookup(repo, obj, expected)

    # A deleted object keeps its .NET reference but its services are torn
    # down, so check validity before reading anything else from it.
    if getattr(obj, "IsValidObject", None) is False:
        raise FP_ParameterError(
            f"Expected a {_describe(expected)}; the object passed has been "
            f"deleted or is otherwise invalid."
        )
    try:
        class_name = obj.ClassName
    except Exception:
        class_name = None
    if not isinstance(class_name, str):
        raise FP_ParameterError(
            f"Expected a {_describe(expected)} (object, HVO or GUID); got "
            f"{type(obj).__name__}, which is not an LCM object."
        )
    if not is_a(class_name, expected, interfaces):
        raise FP_ParameterError(
            f"Expected a {_describe(expected)}; got a {class_name}."
        )
    return concrete(obj, interfaces)
