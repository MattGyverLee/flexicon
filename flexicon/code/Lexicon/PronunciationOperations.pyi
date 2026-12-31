#
#   PronunciationOperations.pyi
#
#   Type stubs for PronunciationOperations
#

from typing import Any, List, Optional, Tuple

from ..BaseOperations import BaseOperations, EnumerableWrapper


class PronunciationOperations(BaseOperations[Any]):
    """Pronunciation operations for lexical entries."""

    def GetAll(self, entry_or_hvo: Any = None) -> EnumerableWrapper[Any]: ...
    def Create(
        self,
        entry_or_hvo: Any,
        form: str,
        wsHandle: Any = None,
        guid: Any = None,
    ) -> Any: ...
    def Delete(self, pronunciation_or_hvo: Any) -> None: ...
    def Duplicate(
        self,
        item_or_hvo: Any,
        insert_after: bool = True,
        deep: bool = False,
    ) -> Any: ...
    def GetSyncableProperties(
        self, item: Any, include_stored_inactive: bool = False
    ) -> dict[str, Any]: ...
    def CompareTo(
        self, item1: Any, item2: Any, ops1: Any = None, ops2: Any = None
    ) -> Tuple[bool, Any]: ...
    def Reorder(self, entry_or_hvo: Any, pronunciation_list: Any) -> None: ...
    def GetForm(
        self, pronunciation_or_hvo: Any, wsHandle: Any = None
    ) -> str: ...
    def SetForm(
        self, pronunciation_or_hvo: Any, text: str, wsHandle: Any = None
    ) -> None: ...
    def GetCVPattern(self, pronunciation_or_hvo: Any, wsHandle: Any = None) -> str: ...
    def SetCVPattern(
        self, pronunciation_or_hvo: Any, text: str, wsHandle: Any = None
    ) -> None: ...
    def GetTone(self, pronunciation_or_hvo: Any, wsHandle: Any = None) -> str: ...
    def SetTone(
        self, pronunciation_or_hvo: Any, text: str, wsHandle: Any = None
    ) -> None: ...
    def GetMediaFiles(self, pronunciation_or_hvo: Any) -> List[Any]: ...
    def GetMediaCount(self, pronunciation_or_hvo: Any) -> int: ...
    def AddMediaFile(
        self,
        pronunciation_or_hvo: Any,
        file_path: str,
        label: Optional[str] = None,
    ) -> Any: ...
    def LinkMediaFile(
        self,
        pronunciation_or_hvo: Any,
        media_file: Any,
        label: Optional[str] = None,
    ) -> Any: ...
    def RemoveMediaFile(
        self, pronunciation_or_hvo: Any, media_or_hvo: Any
    ) -> None: ...
    def MoveMediaFile(
        self,
        media: Any,
        from_pronunciation_or_hvo: Any,
        to_pronunciation_or_hvo: Any,
    ) -> bool: ...
    def GetLocation(self, pronunciation_or_hvo: Any) -> Any: ...
    def SetLocation(self, pronunciation_or_hvo: Any, location: Any) -> None: ...
    def GetOwningEntry(self, pronunciation_or_hvo: Any) -> Any: ...
    def GetGuid(self, pronunciation_or_hvo: Any) -> Any: ...
