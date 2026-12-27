#
#   ScrAnnotationsOperations.pyi
#
#   Type stubs for ScrAnnotationsOperations
#

from typing import Any, List, Optional

from ..BaseOperations import BaseOperations


class ScrAnnotationsOperations(BaseOperations[Any]):
    """Scripture book annotations operations."""

    def Create(
        self, book_or_hvo: Any, type: str = "note"
    ) -> Any: ...
    def Delete(self, annotations_or_hvo: Any) -> None: ...
    def GetForBook(self, book_or_hvo: Any) -> Optional[Any]: ...
    def GetNotes(self, annotations_or_hvo: Any) -> List[Any]: ...