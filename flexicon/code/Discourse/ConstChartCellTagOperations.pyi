#
#   ConstChartCellTagOperations.pyi
#
#   Type stubs for ConstChartCellTagOperations
#

from typing import Any, Optional

from ..BaseOperations import BaseOperations, EnumerableWrapper


class ConstChartCellTagOperations(BaseOperations[Any]):
    """Per-cell constituent chart tag operations for discourse analysis."""

    def Create(
        self,
        row_or_hvo: Any,
        column: Any,
        marker: Any,
        index: Optional[int] = None,
    ) -> Any: ...
    def Delete(self, tag_or_hvo: Any) -> None: ...
    def Find(self, row_or_hvo: Any, column: Any) -> Optional[Any]: ...
    def GetAll(self, row_or_hvo: Any) -> EnumerableWrapper[Any]: ...
    def GetMarker(self, tag_or_hvo: Any) -> Any: ...
    def SetMarker(self, tag_or_hvo: Any, marker: Any) -> None: ...
    def GetColumn(self, tag_or_hvo: Any) -> Any: ...