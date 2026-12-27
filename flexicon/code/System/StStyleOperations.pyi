#
#   StStyleOperations.pyi
#
#   Type stubs for StStyleOperations
#

from typing import Any, Dict, List, Optional

from ..BaseOperations import BaseOperations


class StStyleOperations(BaseOperations[Any]):
    """Paragraph style (IStStyle) operations on LangProject.StylesOC."""

    def GetAll(self, user_created_only: bool = False) -> List[Any]: ...
    def FindByName(self, name: str) -> Optional[Any]: ...
    def GetSyncableProperties(
        self, item_or_hvo: Any, include_stored_inactive: bool = False
    ) -> Dict[str, Any]: ...
    def ApplySyncableProperties(
        self,
        item_or_hvo: Any,
        props: Dict[str, Any],
        ws_map: Any = None,
        fill_gaps: bool = False,
    ) -> None: ...
    def CopyFromStyle(
        self, source_style: Any, name: Optional[str] = None, guid: Optional[str] = None
    ) -> Any: ...