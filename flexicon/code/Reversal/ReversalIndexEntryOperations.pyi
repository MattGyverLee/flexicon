#
#   ReversalIndexEntryOperations.pyi
#
#   Type stubs for ReversalIndexEntryOperations
#

from typing import Any, Optional

from ..BaseOperations import BaseOperations, EnumerableWrapper


class ReversalIndexEntryOperations(BaseOperations[Any]):
    """Reversal index entry operations (``FLExProject.ReversalEntries``)."""

    def GetAll(self, index_or_hvo: Any) -> EnumerableWrapper[Any]: ...
    def Create(
        self,
        index_or_hvo: Any,
        form: str,
        sense: Any = None,
        wsHandle: Any = None,
        guid: Any = None,
    ) -> Any: ...
    def Delete(self, entry_or_hvo: Any) -> None: ...
    def Find(
        self, index_or_hvo: Any, form: str, wsHandle: Any = None
    ) -> Optional[Any]: ...
    def FindByHvo(self, hvo: Any) -> Optional[Any]: ...
    def GetForm(self, entry_or_hvo: Any, wsHandle: Any = None) -> str: ...
    def SetForm(
        self, entry_or_hvo: Any, text: str, wsHandle: Any = None
    ) -> None: ...
    def GetSenses(self, entry_or_hvo: Any) -> EnumerableWrapper[Any]: ...
    def AddSense(self, entry_or_hvo: Any, sense: Any) -> None: ...
    def RemoveSense(self, entry_or_hvo: Any, sense: Any) -> None: ...
    def GetSubentries(self, entry_or_hvo: Any) -> EnumerableWrapper[Any]: ...
    def CreateSubentry(
        self,
        parent_entry_or_hvo: Any,
        form: str,
        sense: Any = None,
        wsHandle: Any = None,
        guid: Any = None,
    ) -> Any: ...
