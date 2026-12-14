"""
Signature-faithful stand-ins for Operations classes (issues #926/#932).

Plain ``Mock()`` ops accept any arguments, which is how create_object's
guessed Create() calls went unnoticed. ``spec_ops`` returns a
``create_autospec`` instance of the real Operations class (so
``__class__`` and the attribute set are real) whose ``Create`` binds its
arguments against the real, undecorated ``Create`` signature and raises
TypeError on a mismatch, as the real method would.

Platform: Python.NET, FieldWorks 9+ (offline -- no project is opened)
Copyright (c) 2026 the flexicon contributors.
"""

import inspect
from unittest.mock import Mock, create_autospec


def real_create_signature(ops_cls):
    """Signature of ``ops_cls.Create`` with the @OperationsMethod wrapper removed."""
    for cls in ops_cls.__mro__:
        attr = cls.__dict__.get("Create")
        if attr is not None:
            return inspect.signature(getattr(attr, "func", attr))
    raise AttributeError(f"{ops_cls.__name__} has no Create")


def spec_ops(ops_cls, created=None):
    """
    An autospec'd ``ops_cls`` instance whose Create enforces the real signature.

    Create returns ``created`` (default: a new Mock per call) and records
    each bound call in ``ops.bound_calls`` as an ``inspect.BoundArguments``
    so tests can assert by parameter name.
    """
    ops = create_autospec(ops_cls, instance=True)
    sig = real_create_signature(ops_cls)
    ops.bound_calls = []

    def _create(*args, **kwargs):
        bound = sig.bind(None, *args, **kwargs)  # None stands in for self
        ops.bound_calls.append(bound)
        return created if created is not None else Mock(name=f"new_{ops_cls.__name__}")

    ops.Create = Mock(side_effect=_create)
    return ops
