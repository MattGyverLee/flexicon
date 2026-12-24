#
#   NoteOperations.pyi
#
#   Type stubs for NoteOperations
#

from typing import Any, Dict, Optional, Tuple, Union

from ..BaseOperations import BaseOperations, EnumerableWrapper


class NoteOperations(BaseOperations[Any]):
    """Discussion note operations on annotatable FLEx objects."""

    def GetAll(self, owner_object: Any) -> EnumerableWrapper[Any]: ...
    def Create(
        self,
        owner_object: Any,
        content: str,
        wsHandle: Optional[Any] = None,
    ) -> Any: ...
    def Delete(self, note: Any) -> None: ...
    def Duplicate(
        self,
        item_or_hvo: Any,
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
        ops1: Optional["NoteOperations"] = None,
        ops2: Optional["NoteOperations"] = None,
    ) -> Tuple[bool, Dict[str, Any]]: ...
    def GetContent(
        self, note: Any, wsHandle: Optional[Any] = None
    ) -> str: ...
    def SetContent(
        self,
        note: Any,
        text: str,
        wsHandle: Optional[Any] = None,
    ) -> None: ...
    def GetNoteType(self, note: Any) -> Optional[Any]: ...
    def SetNoteType(self, note: Any, note_type: Union[str, Any]) -> None: ...
    def GetDateCreated(self, note: Any) -> Optional[Any]: ...
    def GetDateModified(self, note: Any) -> Optional[Any]: ...
    def GetAuthor(self, note: Any) -> str: ...
    def SetAuthor(self, note: Any, author: Union[str, Any, None]) -> None: ...
    def GetReplies(self, note: Any) -> EnumerableWrapper[Any]: ...
    def AddReply(
        self,
        parent_note: Any,
        content: str,
        wsHandle: Optional[Any] = None,
    ) -> Any: ...
    def GetOwner(self, note: Any) -> Optional[Any]: ...
    def GetGuid(self, note: Any) -> Any: ...