#
#   VirtualOrderingOperations.pyi
#
#   Type stubs for VirtualOrderingOperations
#

from typing import Any, Dict, List, Optional

from ..BaseOperations import BaseOperations, EnumerableWrapper


class VirtualOrderingOperations(BaseOperations[Any]):
    """Read, create, delete, and sync VirtualOrdering sequence overrides."""

    def GetAll(
        self, source: Any = None, field: Optional[str] = None
    ) -> EnumerableWrapper[Any]: ...
    def GetDescriptor(self, virtual_ordering: Any) -> Dict[str, Any]: ...
    def GetBySource(self, source: Any) -> EnumerableWrapper[Any]: ...
    def GetByField(self, source: Any, field: str) -> Optional[Any]: ...
    def Create(self, source: Any, field: str, guid: Any = None) -> Any: ...
    def CreateOrUpdate(
        self,
        source: Any,
        field: str,
        member_guids: Optional[List[Any]] = None,
        guid: Any = None,
    ) -> Any: ...
    def Delete(self, virtual_ordering_or_hvo: Any) -> None: ...
    def GetSyncableProperties(
        self, virtual_ordering: Any, include_stored_inactive: bool = False
    ) -> Dict[str, Any]: ...
    def ApplySyncableProperties(
        self,
        virtual_ordering: Any,
        props: Dict[str, Any],
        ws_map: Any = None,
        fill_gaps: bool = False,
    ) -> List[str]: ...