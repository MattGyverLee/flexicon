#
#   PersonOperations.pyi
#
#   Type stubs for PersonOperations
#

from typing import Any, Dict, List, NoReturn, Optional, Tuple

from ..BaseOperations import BaseOperations, EnumerableWrapper


class PersonOperations(BaseOperations[Any]):
    """People (consultants, speakers, researchers) operations."""

    def GetAll(self) -> EnumerableWrapper[Any]: ...
    def Create(
        self, name: str, wsHandle: Optional[Any] = None
    ) -> Any: ...
    def Delete(self, person_or_hvo: Any) -> None: ...
    def Exists(self, name: str, wsHandle: Optional[Any] = None) -> bool: ...
    def Find(self, name: str, wsHandle: Optional[Any] = None) -> Optional[Any]: ...
    def GetName(
        self, person_or_hvo: Any, wsHandle: Optional[Any] = None
    ) -> str: ...
    def SetName(
        self,
        person_or_hvo: Any,
        name: str,
        wsHandle: Optional[Any] = None,
    ) -> None: ...
    def GetGender(
        self, person_or_hvo: Any, wsHandle: Optional[Any] = None
    ) -> int: ...
    def SetGender(
        self,
        person_or_hvo: Any,
        gender: int,
        wsHandle: Optional[Any] = None,
    ) -> None: ...
    def GetDateOfBirth(self, person_or_hvo: Any) -> str: ...
    def SetDateOfBirth(self, person_or_hvo: Any, date_str: str) -> None: ...
    def GetEmail(
        self, person_or_hvo: Any, wsHandle: Optional[Any] = None
    ) -> NoReturn: ...
    def SetEmail(
        self,
        person_or_hvo: Any,
        email: str,
        wsHandle: Optional[Any] = None,
    ) -> NoReturn: ...
    def GetPhone(
        self, person_or_hvo: Any, wsHandle: Optional[Any] = None
    ) -> NoReturn: ...
    def SetPhone(
        self,
        person_or_hvo: Any,
        phone: str,
        wsHandle: Optional[Any] = None,
    ) -> NoReturn: ...
    def GetAddress(
        self, person_or_hvo: Any, wsHandle: Optional[Any] = None
    ) -> str: ...
    def SetAddress(
        self,
        person_or_hvo: Any,
        address: str,
        wsHandle: Optional[Any] = None,
    ) -> None: ...
    def GetEducation(
        self, person_or_hvo: Any, wsHandle: Optional[Any] = None
    ) -> str: ...
    def SetEducation(
        self,
        person_or_hvo: Any,
        education: str,
        wsHandle: Optional[Any] = None,
    ) -> None: ...
    def GetPositions(self, person_or_hvo: Any) -> List[Any]: ...
    def AddPosition(self, person_or_hvo: Any, position: Any) -> None: ...
    def Duplicate(
        self,
        person_or_hvo: Any,
        insert_after: bool = True,
        deep: bool = False,
    ) -> Any: ...
    def GetSyncableProperties(
        self, item: Any, include_stored_inactive: bool = False
    ) -> Dict[str, Any]: ...
    def CompareTo(
        self,
        item1: Any,
        item2: Any,
        ops1: Optional["PersonOperations"] = None,
        ops2: Optional["PersonOperations"] = None,
    ) -> Tuple[bool, Dict[str, Any]]: ...
    def GetGuid(self, person_or_hvo: Any) -> Any: ...
    def GetDateCreated(self, person_or_hvo: Any) -> Any: ...
    def GetDateModified(self, person_or_hvo: Any) -> Any: ...
    def GetResidences(self, person_or_hvo: Any) -> List[Any]: ...
    def AddResidence(self, person_or_hvo: Any, location: Any) -> None: ...
    def GetLanguages(self, person_or_hvo: Any) -> List[Any]: ...
    def AddLanguage(self, person_or_hvo: Any, language: Any) -> None: ...
    def GetNotes(
        self, person_or_hvo: Any, wsHandle: Optional[Any] = None
    ) -> NoReturn: ...
    def AddNote(
        self,
        person_or_hvo: Any,
        note: str,
        wsHandle: Optional[Any] = None,
    ) -> NoReturn: ...