#
#   StratumOperations.pyi
#
#   Type stubs for StratumOperations
#

from typing import Any, Optional, Tuple

from ..BaseOperations import BaseOperations, EnumerableWrapper


class StratumOperations(BaseOperations[Any]):
    """Morphological stratum operations."""

    def GetAll(self) -> EnumerableWrapper[Any]: ...
    def Find(self, name: str, wsHandle: Any = None) -> Optional[Any]: ...
    def Exists(self, name: str, wsHandle: Any = None) -> bool: ...
    def Create(
        self, name: str, abbreviation: str = "", wsHandle: Any = None
    ) -> Any: ...
    def Delete(self, stratum_or_hvo: Any) -> None: ...
    def GetName(self, stratum_or_hvo: Any, wsHandle: Any = None) -> str: ...
    def GetAbbreviation(self, stratum_or_hvo: Any, wsHandle: Any = None) -> str: ...
    def GetDescription(self, stratum_or_hvo: Any, wsHandle: Any = None) -> str: ...
    def GetSyncableProperties(
        self, item: Any, include_stored_inactive: bool = False
    ) -> dict[str, Any]: ...
    def ApplySyncableProperties(
        self,
        item: Any,
        props: Any,
        ws_map: Any = None,
        fill_gaps: bool = False,
    ) -> Any: ...
    def CompareTo(
        self, item1: Any, item2: Any, ops1: Any = None, ops2: Any = None
    ) -> Tuple[bool, Any]: ...