#
#   VirtualOrderingOperations.py
#
#   Class: VirtualOrderingOperations
#          Read operations for LCM VirtualOrdering objects (custom manual
#          sequence overrides on virtual reference-sequence fields).
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import logging

logger = logging.getLogger(__name__)

from SIL.LCModel import IVirtualOrderingRepository

from ..BaseOperations import BaseOperations, OperationsMethod, wrap_enumerable
from ..exceptions import FP_NullParameterError, FP_ParameterError


class VirtualOrderingOperations(BaseOperations):
    """
    Operations for reading VirtualOrdering objects in a FLEx project.

    Virtual orderings capture user-defined sequence overrides for virtual
    reference-sequence fields (for example complex-form back-reference
    ordering on a lexical entry).

    Access via ``FLExProject.VirtualOrdering``.

    Example:
        >>> project = FLExProject()
        >>> project.OpenProject("MyProject")
        >>> for vo in project.VirtualOrdering.GetAll():
        ...     desc = project.VirtualOrdering.GetDescriptor(vo)
        ...     print(desc["field"], desc["member_guids"])
        >>> project.CloseProject()
    """

    def __init__(self, project):
        """
        Initialize VirtualOrderingOperations.

        Args:
            project: FLExProject instance
        """
        super().__init__(project)

    def _repository(self):
        return self.project.GetService(IVirtualOrderingRepository)

    @staticmethod
    def _guid_str(obj):
        if obj is None:
            return None
        guid = getattr(obj, "Guid", None)
        if guid is None:
            return None
        return str(guid)

    @staticmethod
    def _same_object(left, right):
        if left is None or right is None:
            return False
        if left is right:
            return True
        left_hvo = getattr(left, "Hvo", None)
        right_hvo = getattr(right, "Hvo", None)
        if left_hvo is not None and right_hvo is not None:
            return left_hvo == right_hvo
        return VirtualOrderingOperations._guid_str(left) == VirtualOrderingOperations._guid_str(right)

    @wrap_enumerable
    @OperationsMethod
    def GetAll(self):
        """
        Enumerate every VirtualOrdering in the project.

        Returns:
            EnumerableWrapper[IVirtualOrdering]: All virtual orderings.

        Notes:
            - Uses ``IVirtualOrderingRepository.AllInstances()``
            - Order is undefined; use ``GetDescriptor`` for field metadata
        """
        repo = self._repository()
        if repo is None:
            return
        for vo in repo.AllInstances():
            yield vo

    @OperationsMethod
    def GetDescriptor(self, virtual_ordering):
        """
        Serialize one virtual ordering for transfer or indexing.

        Args:
            virtual_ordering (IVirtualOrdering): Virtual ordering object.

        Returns:
            dict: Keys ``guid``, ``source_guid``, ``field``, ``member_guids``.

        Raises:
            FP_NullParameterError: If ``virtual_ordering`` is None.
            FP_ParameterError: If the object is not an ``IVirtualOrdering``.
        """
        if virtual_ordering is None:
            raise FP_NullParameterError("virtual_ordering")
        for attr in ("SourceRA", "Field", "ItemsRS", "Guid"):
            if not hasattr(virtual_ordering, attr):
                raise FP_ParameterError(
                    "virtual_ordering must expose SourceRA, Field, ItemsRS, and Guid"
                )

        source = virtual_ordering.SourceRA
        member_guids = []
        items = virtual_ordering.ItemsRS
        if items is not None:
            for item in items:
                member_guids.append(self._guid_str(item))

        return {
            "guid": self._guid_str(virtual_ordering),
            "source_guid": self._guid_str(source),
            "field": virtual_ordering.Field,
            "member_guids": member_guids,
        }

    @OperationsMethod
    def GetBySource(self, source):
        """
        Return virtual orderings owned by ``source`` (matching ``SourceRA``).

        Args:
            source: Owner object (``ICmObject``) whose virtual orderings are needed.

        Returns:
            list[IVirtualOrdering]: Matching virtual orderings (may be empty).

        Raises:
            FP_NullParameterError: If ``source`` is None.
        """
        if source is None:
            raise FP_NullParameterError("source")

        matches = []
        for vo in self.GetAll():
            if self._same_object(vo.SourceRA, source):
                matches.append(vo)
        return matches