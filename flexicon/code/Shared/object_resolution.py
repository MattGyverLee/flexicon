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

``SIL.LCModel`` is imported lazily, on the first lookup, so importing this
module (or flexicon) needs no FieldWorks install.
"""

import logging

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
    Results are cached per name.
    """

    def __init__(self):
        self._cache = {}

    def __call__(self, class_name):
        try:
            return self._cache[class_name]
        except KeyError:
            pass
        interface = self._load(class_name)
        self._cache[class_name] = interface
        return interface

    @staticmethod
    def _load(class_name):
        if class_name in INTERFACE_EXCEPTIONS:
            name = INTERFACE_EXCEPTIONS[class_name][0]
            if name is None:
                return None
        else:
            name = "I" + class_name
        try:
            import SIL.LCModel as lcm
        except ImportError:
            return None
        return getattr(lcm, name, None)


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
        if class_name == name:
            return True
    actual = interface_for(class_name, interfaces)
    if actual is None:
        return False
    for name in names:
        wanted = interface_for(name, interfaces)
        if wanted is not None and issubclass(actual, wanted):
            return True
    return False
