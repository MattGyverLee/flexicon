#
#   PossibilityListOperations.pyi
#
#   Type stubs for PossibilityListOperations
#

from typing import Any, List, NoReturn, Optional, Tuple

from ..BaseOperations import BaseOperations


class PossibilityListOperations(BaseOperations[Any]):
    """Generic possibility list and item operations."""

    def GetAllLists(self) -> List[Any]: ...
    def CreateList(self, name: str, wsHandle: Optional[Any] = None) -> Any: ...
    def DeleteList(self, list_or_hvo: Any) -> NoReturn: ...
    def FindList(self, name: str, wsHandle: Optional[Any] = None) -> Optional[Any]: ...
    def CreateItemInListByName(
        self,
        list_name: str,
        item_name: str,
        wsHandle: Optional[Any] = None,
        parent: Optional[Any] = None,
    ) -> Any: ...
    def GetListName(
        self, list_or_hvo: Any, wsHandle: Optional[Any] = None
    ) -> str: ...
    def SetListName(
        self,
        list_or_hvo: Any,
        name: str,
        wsHandle: Optional[Any] = None,
    ) -> None: ...
    def GetItems(self, list_or_hvo: Any, recursive: bool = True) -> List[Any]: ...
    def CreateItem(
        self,
        list_or_hvo: Any,
        name: str,
        wsHandle: Optional[Any] = None,
        parent: Optional[Any] = None,
    ) -> Any: ...
    def DeleteItem(self, item_or_hvo: Any) -> None: ...
    def Duplicate(
        self, item_or_hvo: Any, insert_after: bool = True, deep: bool = True
    ) -> Any: ...
    def GetSyncableProperties(
        self, item: Any, include_stored_inactive: bool = False
    ) -> dict[str, Any]: ...
    def CompareTo(
        self,
        item1: Any,
        item2: Any,
        ops1: Optional[Any] = None,
        ops2: Optional[Any] = None,
    ) -> Tuple[bool, Any]: ...
    def FindItem(
        self, list_or_hvo: Any, name: str, wsHandle: Optional[Any] = None
    ) -> Optional[Any]: ...
    def GetItemName(
        self, item_or_hvo: Any, wsHandle: Optional[Any] = None
    ) -> str: ...
    def SetItemName(
        self,
        item_or_hvo: Any,
        name: str,
        wsHandle: Optional[Any] = None,
    ) -> None: ...
    def GetItemAbbreviation(
        self, item_or_hvo: Any, wsHandle: Optional[Any] = None
    ) -> str: ...
    def SetItemAbbreviation(
        self,
        item_or_hvo: Any,
        abbr: str,
        wsHandle: Optional[Any] = None,
    ) -> None: ...
    def GetItemDescription(
        self, item_or_hvo: Any, wsHandle: Optional[Any] = None
    ) -> str: ...
    def SetItemDescription(
        self,
        item_or_hvo: Any,
        description: str,
        wsHandle: Optional[Any] = None,
    ) -> None: ...
    def GetSubitems(
        self, item_or_hvo: Any, recursive: bool = True, **kwargs: Any
    ) -> List[Any]: ...
    def GetParentItem(self, item_or_hvo: Any) -> Optional[Any]: ...
    def MoveItem(
        self, item_or_hvo: Any, new_parent_or_hvo: Optional[Any] = None
    ) -> None: ...
    def GetDepth(self, item_or_hvo: Any) -> int: ...
    def GetListGuid(self, list_or_hvo: Any) -> Any: ...
    def GetItemGuid(self, item_or_hvo: Any) -> Any: ...
    def GetItemHvo(self, item: Any) -> int: ...
    def GetListHvo(self, poss_list: Any) -> int: ...