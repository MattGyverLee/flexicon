#
#   adhoc_prohibition.py
#
#   Class: AdhocProhibition
#          Wrapper for ad hoc morphosyntactic prohibition objects providing
#          unified interface access across multiple concrete types.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2025
#

"""
Wrapper class for ad hoc morphosyntactic prohibition objects.

``MoAdhocProhib`` is the abstract LCM base class. Every object in
``MoMorphData.AdhocCoProhibitionsOC`` is one of three concrete classes:

- ``MoAdhocProhibGr``: a named group of prohibitions
- ``MoMorphAdhocProhib``: morphemes (MSAs) that may not co-occur
- ``MoAlloAdhocProhib``: allomorphs (forms) that may not co-occur

The concrete classes share only ``Adjacency`` and ``Disabled``; the rest of
their fields differ (issue #937, checked against
``tests/contract/snapshots/liblcm_baseline.json`` and a live project):

==================== ===========================================================
Class                Fields the wrapper reads
==================== ===========================================================
MoAdhocProhibGr      Name (IMultiUnicode), Description (IMultiString),
                     MembersOC, Adjacency, Disabled
MoMorphAdhocProhib   FirstMorphemeRA (IMoMorphSynAnalysis), RestOfMorphsRS,
                     Adjacency, Disabled
MoAlloAdhocProhib    FirstAllomorphRA (IMoForm), RestOfAllosRS,
                     Adjacency, Disabled
==================== ===========================================================

There is no ``FeatureRA``, ``MorphemeRA``, ``ProhibitedMorphemeRA``,
``AllomorphRA`` or ``ProhibitedAllomorphRA`` on any of these interfaces.

The wrapper's own properties are read-only; assigning an LCM property
(e.g. ``wrapped.Adjacency = 2``) writes through to the LCM object (issue
#968). Create prohibitions with
``project.MorphRules.CreateAdhocProhibition`` and remove them with
``project.MorphRules.Delete``.

Example::

    from flexicon.code.Grammar.adhoc_prohibition import AdhocProhibition

    for raw in project.MorphRules.GetAllAdhocCoProhibitions():
        prohib = AdhocProhibition(raw)
        print(prohib.prohibition_type, prohib.adjacency, prohib.disabled)
        if prohib.is_morpheme_prohibition:
            msas = prohib.items          # [FirstMorphemeRA] + RestOfMorphsRS
        elif prohib.is_grammatical_prohibition:
            print(prohib.name, len(prohib.members))
"""

from ..Shared.wrapper_base import LCMObjectWrapper
from ..Shared.string_utils import best_analysis_text


# Concrete class name -> the LCM members this wrapper reads on it. The
# contract test (tests/test_adhoc_prohibition_contract.py) checks every
# entry against liblcm_baseline.json, so a member that does not exist on
# the real interface fails offline.
PROHIBITION_MEMBERS = {
    "MoAdhocProhibGr": ("Name", "Description", "MembersOC", "Adjacency", "Disabled"),
    "MoMorphAdhocProhib": ("FirstMorphemeRA", "RestOfMorphsRS", "Adjacency", "Disabled"),
    "MoAlloAdhocProhib": ("FirstAllomorphRA", "RestOfAllosRS", "Adjacency", "Disabled"),
}

# Concrete class name -> (first-item member, rest-of-items member).
_ITEM_MEMBERS = {
    "MoMorphAdhocProhib": ("FirstMorphemeRA", "RestOfMorphsRS"),
    "MoAlloAdhocProhib": ("FirstAllomorphRA", "RestOfAllosRS"),
}


class AdhocProhibition(LCMObjectWrapper):
    """
    Wrapper for ad hoc morphosyntactic prohibition objects.

    Handles the three concrete types of prohibitions (MoAdhocProhibGr,
    MoMorphAdhocProhib, MoAlloAdhocProhib) transparently, providing
    common properties and capability checks without exposing ClassName
    or casting.

    Attributes:
        _obj: The base interface object (IMoAdhocProhib)
        _concrete: The concrete type object (IMoAdhocProhibGr,
                  IMoMorphAdhocProhib, or IMoAlloAdhocProhib)

    Example::

        for raw in project.MorphRules.GetAllAdhocCoProhibitions():
            wrapped = AdhocProhibition(raw)
            print(wrapped.prohibition_type, len(wrapped.items))
    """

    def __init__(self, lcm_obj):
        """
        Initialize wrapper with an IMoAdhocProhib object.

        Args:
            lcm_obj: An IMoAdhocProhib object (or derived type).
                    Automatically casts to concrete type.

        Example::

            raw = next(iter(project.MorphRules.GetAllAdhocCoProhibitions()))
            wrapped = AdhocProhibition(raw)
        """
        super().__init__(lcm_obj)

    @property
    def guid(self):
        """
        Get the GUID of this prohibition.

        Returns:
            str: The GUID as a string.

        Example::

            prohib_id = wrapped.guid
        """
        return str(self._obj.Guid)

    @property
    def prohibition_type(self):
        """
        Get a human-readable type identifier for this prohibition.

        Returns the prohibition type as a friendly string:
        - "Grammatical" for MoAdhocProhibGr
        - "Morpheme" for MoMorphAdhocProhib
        - "Allomorph" for MoAlloAdhocProhib
        - "Unknown" if type is not recognized

        Returns:
            str: Human-readable type name.

        Example::

            print(wrapped.prohibition_type)  # "Morpheme"
        """
        class_name = self.class_type

        if class_name == "MoAdhocProhibGr":
            return "Grammatical"
        elif class_name == "MoMorphAdhocProhib":
            return "Morpheme"
        elif class_name == "MoAlloAdhocProhib":
            return "Allomorph"
        else:
            return "Unknown"

    @property
    def is_grammatical_prohibition(self):
        """
        Check if this is a grammatical prohibition group (MoAdhocProhibGr).

        A group has a Name and Description and owns other prohibitions in
        MembersOC; it has no morpheme or allomorph items of its own.

        Returns:
            bool: True if this is a MoAdhocProhibGr, False otherwise.

        Example::

            if wrapped.is_grammatical_prohibition:
                print(wrapped.name, len(wrapped.members))
        """
        return self.class_type == "MoAdhocProhibGr"

    @property
    def is_morpheme_prohibition(self):
        """
        Check if this is a morpheme co-occurrence prohibition.

        Morpheme prohibitions restrict which morphemes can combine together.

        Returns:
            bool: True if this is a MoMorphAdhocProhib, False otherwise.

        Example::

            if wrapped.is_morpheme_prohibition:
                first_msa = wrapped.first_item
                all_msas = wrapped.items
        """
        return self.class_type == "MoMorphAdhocProhib"

    @property
    def is_allomorph_prohibition(self):
        """
        Check if this is an allomorph co-occurrence prohibition.

        Allomorph prohibitions restrict which allomorphs can combine.

        Returns:
            bool: True if this is a MoAlloAdhocProhib, False otherwise.

        Example::

            if wrapped.is_allomorph_prohibition:
                first_form = wrapped.first_item
                all_forms = wrapped.items
        """
        return self.class_type == "MoAlloAdhocProhib"

    # ---- Fields shared by all three concrete classes ----

    @property
    def adjacency(self):
        """
        Get the adjacency setting (LCM ``Adjacency``, an int).

        Present on all three concrete classes.

        Returns:
            int: The adjacency value.

        Example::

            print(wrapped.adjacency)
        """
        return int(self._concrete.Adjacency)

    @property
    def disabled(self):
        """
        Check whether this prohibition is disabled (LCM ``Disabled``).

        Present on all three concrete classes.

        Returns:
            bool: True if the prohibition is disabled.

        Example::

            active = [p for p in prohibitions if not p.disabled]
        """
        return bool(self._concrete.Disabled)

    # ---- MoAdhocProhibGr fields ----

    @property
    def name(self):
        """
        Get the best analysis name of a grammatical prohibition group.

        Only MoAdhocProhibGr has a Name; morpheme and allomorph
        prohibitions return "".

        Returns:
            str: The name, or "" if unset or not a group.

        Example::

            print(wrapped.name)
        """
        if not self.is_grammatical_prohibition:
            return ""
        return best_analysis_text(self._concrete.Name)

    @property
    def description(self):
        """
        Get the best analysis description of a grammatical prohibition group.

        Only MoAdhocProhibGr has a Description; morpheme and allomorph
        prohibitions return "".

        Returns:
            str: The description, or "" if unset or not a group.

        Example::

            print(wrapped.description)
        """
        if not self.is_grammatical_prohibition:
            return ""
        return best_analysis_text(self._concrete.Description)

    @property
    def members(self):
        """
        Get the prohibitions owned by a grammatical prohibition group.

        Reads MoAdhocProhibGr.MembersOC and wraps each member. Morpheme and
        allomorph prohibitions own nothing and return an empty list.

        Returns:
            list[AdhocProhibition]: The owned prohibitions, wrapped.

        Example::

            for child in wrapped.members:
                print(child.prohibition_type)
        """
        if not self.is_grammatical_prohibition:
            return []
        return [AdhocProhibition(m) for m in self._concrete.MembersOC]

    # ---- MoMorphAdhocProhib / MoAlloAdhocProhib fields ----

    @property
    def first_item(self):
        """
        Get the first morpheme or allomorph of the prohibition.

        Reads FirstMorphemeRA (an IMoMorphSynAnalysis) on a morpheme
        prohibition, or FirstAllomorphRA (an IMoForm) on an allomorph
        prohibition. A grammatical group has no items and returns None.

        Returns:
            The MSA or form, or None if unset or not applicable.

        Example::

            first = wrapped.first_item
        """
        members = _ITEM_MEMBERS.get(self.class_type)
        if members is None:
            return None
        return getattr(self._concrete, members[0])

    @property
    def items(self):
        """
        Get every morpheme or allomorph in the prohibition, in order.

        Returns the first item followed by the rest: FirstMorphemeRA +
        RestOfMorphsRS for a morpheme prohibition, FirstAllomorphRA +
        RestOfAllosRS for an allomorph prohibition. This is the same list
        ``CreateAdhocProhibition(kind, items=...)`` takes. A grammatical
        group has no items and returns an empty list.

        Returns:
            list: The MSAs (morpheme) or forms (allomorph).

        Example::

            for msa in wrapped.items:
                print(msa.Hvo)
        """
        members = _ITEM_MEMBERS.get(self.class_type)
        if members is None:
            return []
        first_name, rest_name = members
        first = getattr(self._concrete, first_name)
        result = [] if first is None else [first]
        result.extend(getattr(self._concrete, rest_name))
        return result

    # ---- Concrete-type escape hatches ----

    def as_grammatical_prohibition(self):
        """
        Return the concrete IMoAdhocProhibGr interface, if applicable.

        For advanced users who need the C# interface directly.

        Returns:
            IMoAdhocProhibGr: The concrete interface if this is a grammatical
                prohibition, None otherwise.

        Example::

            concrete = wrapped.as_grammatical_prohibition()
            if concrete:
                print(concrete.MembersOC.Count)
        """
        if self.is_grammatical_prohibition:
            return self._concrete
        return None

    def as_morpheme_prohibition(self):
        """
        Return the concrete IMoMorphAdhocProhib interface, if applicable.

        For advanced users who need the C# interface directly.

        Returns:
            IMoMorphAdhocProhib: The concrete interface if this is a morpheme
                prohibition, None otherwise.

        Example::

            concrete = wrapped.as_morpheme_prohibition()
            if concrete:
                first = concrete.FirstMorphemeRA
                rest = list(concrete.RestOfMorphsRS)
        """
        if self.is_morpheme_prohibition:
            return self._concrete
        return None

    def as_allomorph_prohibition(self):
        """
        Return the concrete IMoAlloAdhocProhib interface, if applicable.

        For advanced users who need the C# interface directly.

        Returns:
            IMoAlloAdhocProhib: The concrete interface if this is an
                allomorph prohibition, None otherwise.

        Example::

            concrete = wrapped.as_allomorph_prohibition()
            if concrete:
                first = concrete.FirstAllomorphRA
                rest = list(concrete.RestOfAllosRS)
        """
        if self.is_allomorph_prohibition:
            return self._concrete
        return None

    def __repr__(self):
        """
        Technical representation showing prohibition type.

        Returns:
            str: Representation like "AdhocProhibition(MoMorphAdhocProhib)"
        """
        return f"{type(self).__name__}({self.class_type})"

    def __str__(self):
        """
        Human-readable string representation.

        Returns:
            str: Description like "Morpheme prohibition (uuid...)"
        """
        return f"{self.prohibition_type} prohibition ({self.guid[:8]}...)"
