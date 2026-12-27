#
#   VirtualOrderingOperations.py
#
#   Class: VirtualOrderingOperations
#          Read and sync operations for LCM VirtualOrdering objects (custom
#          manual sequence overrides on virtual reference-sequence fields).
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import logging

logger = logging.getLogger(__name__)

from SIL.LCModel import IVirtualOrderingFactory, IVirtualOrderingRepository

from ..BaseOperations import BaseOperations, OperationsMethod, wrap_enumerable
from ..exceptions import FP_NullParameterError, FP_ParameterError


class VirtualOrderingOperations(BaseOperations):
    """
    Operations for reading and syncing VirtualOrdering objects in a FLEx project.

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

    @OperationsMethod
    def GetByField(self, source, field):
        """
        Return the virtual ordering for ``source`` and ``field``, if any.

        Args:
            source: Owner object (``ICmObject``) for ``SourceRA``.
            field (str): Virtual or real field name (for example ``Subentries``).

        Returns:
            IVirtualOrdering or None: The matching row, or ``None`` when absent.

        Raises:
            FP_NullParameterError: If ``source`` or ``field`` is None.
            FP_ParameterError: If ``field`` is empty or whitespace-only.
        """
        if source is None:
            raise FP_NullParameterError("source")
        if field is None:
            raise FP_NullParameterError("field")
        field_name = str(field).strip()
        if not field_name:
            raise FP_ParameterError("field cannot be empty")

        for vo in self.GetBySource(source):
            if getattr(vo, "Field", None) == field_name:
                return vo
        return None

    @OperationsMethod
    def Create(self, source, field, guid=None):
        """
        Create a new VirtualOrdering for a source object and virtual field name.

        ``IVirtualOrdering`` is an unowned LCM class; FLEx inserts these rows
        when a user overrides alphabetical sort on subentries or complex-form
        back-reference lists. Transfer workflows create the row on the target,
        then call ``ApplySyncableProperties`` to populate ``ItemsRS``.

        Args:
            source: Owner object (``ICmObject``) for ``SourceRA``.
            field (str): Virtual or real field name (for example
                ``VisibleComplexFormBackRefs`` or ``Subentries``).
            guid: Optional GUID for the new ordering when reproducing from another
                project.

        Returns:
            IVirtualOrdering: The newly created virtual ordering.

        Raises:
            FP_ReadOnlyError: If the project is not write-enabled.
            FP_NullParameterError: If ``source`` or ``field`` is None.
            FP_ParameterError: If ``field`` is empty or an ordering already exists
                for the same ``source`` and ``field``.
        """
        self._EnsureWriteEnabled()
        if source is None:
            raise FP_NullParameterError("source")
        if field is None:
            raise FP_NullParameterError("field")
        if not str(field).strip():
            raise FP_ParameterError("field cannot be empty")

        source_obj = self._Resolve(source, "CmObject")
        field_name = str(field).strip()

        if self.GetByField(source_obj, field_name) is not None:
            raise FP_ParameterError(
                f"VirtualOrdering already exists for field '{field_name}' "
                f"on the given source"
            )

        factory = self.project.project.ServiceLocator.GetService(
            IVirtualOrderingFactory
        )
        with self._TransactionCM("Create VirtualOrdering"):
            vo = self._CreateWithGuid(factory, guid, "IVirtualOrdering")
            vo.SourceRA = source_obj
            vo.Field = field_name
            return vo

    def _locate_in_repository(self, virtual_ordering):
        """Return the repository instance matching ``virtual_ordering`` HVO, or None."""
        hvo = getattr(virtual_ordering, "Hvo", None)
        if hvo is None:
            return None
        target_hvo = int(hvo)
        for candidate in self.GetAll():
            if int(getattr(candidate, "Hvo", -1)) == target_hvo:
                return candidate
        return None

    @staticmethod
    def _validate_virtual_ordering_shape(virtual_ordering):
        for attr in ("SourceRA", "Field", "ItemsRS", "Guid"):
            if not hasattr(virtual_ordering, attr):
                raise FP_ParameterError(
                    "virtual_ordering must expose SourceRA, Field, ItemsRS, and Guid"
                )

    @OperationsMethod
    def Delete(self, virtual_ordering_or_hvo):
        """
        Delete a VirtualOrdering from the project.

        Transfer workflows use this before ``Create`` when a stale manual-order
        row blocks the same ``(source, field)`` pair on the target project.

        Args:
            virtual_ordering_or_hvo: The ``IVirtualOrdering`` object or its HVO.

        Raises:
            FP_ReadOnlyError: If the project is not write-enabled.
            FP_NullParameterError: If ``virtual_ordering_or_hvo`` is None.
            FP_ParameterError: If the object is not a virtual ordering or is not
                present in ``IVirtualOrderingRepository``.
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(virtual_ordering_or_hvo, "virtual_ordering_or_hvo")

        vo = self._Resolve(virtual_ordering_or_hvo, "CmObject")
        self._validate_virtual_ordering_shape(vo)

        located = self._locate_in_repository(vo)
        if located is None:
            raise FP_ParameterError("VirtualOrdering not found in project")

        with self._TransactionCM("Delete VirtualOrdering"):
            located.Delete()

    @OperationsMethod
    def GetSyncableProperties(self, virtual_ordering, include_stored_inactive=False):
        """
        Export syncable properties for cross-project transfer (issue #1377).

        Args:
            virtual_ordering (IVirtualOrdering): Virtual ordering object.
            include_stored_inactive: Unused; signature matches other operations.

        Returns:
            dict: ``Field`` (str) and ``MemberGuids`` (ordered GUID strings).
        """
        desc = self.GetDescriptor(virtual_ordering)
        return {
            "Field": desc["field"],
            "MemberGuids": list(desc["member_guids"]),
        }

    @OperationsMethod
    def ApplySyncableProperties(
        self, virtual_ordering, props, ws_map=None, fill_gaps=False
    ):
        """
        Apply ``GetSyncableProperties`` output onto a target virtual ordering.

        Replaces ``ItemsRS`` from ``MemberGuids``, resolving each GUID in the
        target project. Missing GUIDs are skipped with a ``[WARN]`` log entry.

        Args:
            virtual_ordering (IVirtualOrdering): Target virtual ordering.
            props (dict): Property bag from ``GetSyncableProperties``.
            ws_map: Unused (no multilingual fields on virtual orderings).
            fill_gaps: Unused; accepted for API parity with other operations.
        """
        self._EnsureWriteEnabled()

        if virtual_ordering is None:
            raise FP_NullParameterError("virtual_ordering")
        if not isinstance(props, dict):
            raise FP_ParameterError(
                f"ApplySyncableProperties: props must be a dict, got "
                f"{type(props).__name__}"
            )
        if not hasattr(virtual_ordering, "ItemsRS"):
            raise FP_ParameterError(
                "virtual_ordering must expose ItemsRS for ApplySyncableProperties"
            )

        member_guids = props.get("MemberGuids")
        if member_guids is None:
            return
        if not isinstance(member_guids, list):
            raise FP_ParameterError(
                "ApplySyncableProperties: MemberGuids must be a list when present"
            )

        rs = virtual_ordering.ItemsRS
        incoming = [str(guid) for guid in member_guids if guid is not None]
        try:
            current = [self._guid_str(member) for member in rs]
        except Exception:
            current = []

        if current == incoming:
            return

        resolved = []
        for guid_str in incoming:
            try:
                resolved.append(self._Resolve(guid_str, "CmObject"))
            except Exception as exc:
                logger.warning(
                    "[WARN] ApplySyncableProperties: ItemsRS GUID %s not found "
                    "in target project -- skipped (%s)",
                    guid_str,
                    exc,
                )

        with self._TransactionCM("Apply VirtualOrdering ItemsRS"):
            rs.Clear()
            for obj in resolved:
                rs.Add(obj)