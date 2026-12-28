#
#   LocationOperations.pyi
#
#   Type stubs for LocationOperations
#

from typing import Any, Dict, List, NoReturn, Optional, Tuple

from ..BaseOperations import BaseOperations, EnumerableWrapper


class LocationOperations(BaseOperations[Any]):
    """Geographic locations and sublocations operations."""

    def GetAll(
        self, recursive: bool = True, **kwargs: Any
    ) -> List[Any]: ...
    def Create(
        self,
        name: str,
        wsHandle: Optional[Any] = None,
        alias: Optional[str] = None,
        parent: Optional[Any] = None,
    ) -> Any: ...
    def Delete(self, location_or_hvo: Any) -> None: ...
    def Find(self, name: str, wsHandle: Optional[Any] = None) -> Optional[Any]: ...
    def Exists(self, name: str) -> bool: ...
    def GetName(
        self, location_or_hvo: Any, wsHandle: Optional[Any] = None
    ) -> str: ...
    def SetName(
        self,
        location_or_hvo: Any,
        name: str,
        wsHandle: Optional[Any] = None,
    ) -> None: ...
    def GetAlias(
        self, location_or_hvo: Any, wsHandle: Optional[Any] = None
    ) -> str: ...
    def SetAlias(
        self,
        location_or_hvo: Any,
        alias: str,
        wsHandle: Optional[Any] = None,
    ) -> None: ...
    def GetCoordinates(self, location_or_hvo: Any) -> Optional[Tuple[float, float]]: ...
    def SetCoordinates(
        self, location_or_hvo: Any, latitude: float, longitude: float
    ) -> NoReturn: ...
    def GetElevation(self, location_or_hvo: Any) -> Optional[float]: ...
    def SetElevation(self, location_or_hvo: Any, elevation: float) -> NoReturn: ...
    def GetDescription(
        self, location_or_hvo: Any, wsHandle: Optional[Any] = None
    ) -> str: ...
    def SetDescription(
        self,
        location_or_hvo: Any,
        description: str,
        wsHandle: Optional[Any] = None,
    ) -> None: ...
    def GetRegion(self, location_or_hvo: Any) -> Optional[Any]: ...
    def SetRegion(self, location_or_hvo: Any, parent_location_or_hvo: Any) -> None: ...
    def GetSublocations(
        self, location_or_hvo: Any, recursive: bool = True
    ) -> List[Any]: ...
    def CreateSublocation(
        self,
        parent_location_or_hvo: Any,
        name: str,
        wsHandle: Optional[Any] = None,
        alias: Optional[str] = None,
    ) -> Any: ...
    def Duplicate(
        self,
        location_or_hvo: Any,
        insert_after: bool = True,
        deep: bool = True,
    ) -> Any: ...
    def GetSyncableProperties(
        self, item: Any, include_stored_inactive: bool = False
    ) -> Dict[str, Any]: ...
    def CompareTo(
        self,
        item1: Any,
        item2: Any,
        ops1: Optional["LocationOperations"] = None,
        ops2: Optional["LocationOperations"] = None,
    ) -> Tuple[bool, Dict[str, Any]]: ...
    def GetGuid(self, location_or_hvo: Any) -> Any: ...
    def GetDateCreated(self, location_or_hvo: Any) -> Any: ...
    def GetDateModified(self, location_or_hvo: Any) -> Any: ...
    def FindByCoordinates(
        self, latitude: float, longitude: float, radius_km: float = 10
    ) -> List[Any]: ...
    def GetNearby(
        self, location_or_hvo: Any, radius_km: float = 50
    ) -> List[Any]: ...