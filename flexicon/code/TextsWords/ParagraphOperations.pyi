#
#   ParagraphOperations.pyi
#
#   Type stubs for ParagraphOperations
#

from typing import Any, Dict, List, Optional, Tuple

from ..BaseOperations import BaseOperations, EnumerableWrapper


class ParagraphOperations(BaseOperations[Any]):
    """Paragraph CRUD and content operations for FLEx texts."""

    def Create(
        self,
        text_or_hvo: Any,
        content: str,
        wsHandle: Any = None,
        guid: Any = None,
    ) -> Any: ...
    def Delete(self, paragraph_or_hvo: Any) -> None: ...
    def Duplicate(
        self, item_or_hvo: Any, insert_after: bool = True, deep: bool = True
    ) -> Any: ...
    def GetSyncableProperties(
        self, item: Any, include_stored_inactive: bool = False
    ) -> Dict[str, Any]: ...
    def CompareTo(
        self,
        item1: Any,
        item2: Any,
        ops1: Optional["ParagraphOperations"] = None,
        ops2: Optional["ParagraphOperations"] = None,
    ) -> Tuple[bool, Any]: ...
    def GetAll(self, text_or_hvo: Any) -> EnumerableWrapper[Any]: ...
    def GetText(self, paragraph_or_hvo: Any, wsHandle: Any = None) -> str: ...
    def SetText(
        self, paragraph_or_hvo: Any, content: str, wsHandle: Any = None
    ) -> None: ...
    def GetSegments(self, paragraph_or_hvo: Any) -> List[Any]: ...
    def GetSegmentCount(self, paragraph_or_hvo: Any) -> int: ...
    def GetOwningText(self, paragraph_or_hvo: Any) -> Any: ...
    def InsertAt(
        self, text_or_hvo: Any, index: int, content: str, wsHandle: Any = None
    ) -> Any: ...