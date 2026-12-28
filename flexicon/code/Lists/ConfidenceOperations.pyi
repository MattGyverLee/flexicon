#
#   ConfidenceOperations.pyi
#
#   Type stubs for ConfidenceOperations
#

from typing import Any, List, NoReturn, Optional

from ..BaseOperations import BaseOperations


class ConfidenceOperations(BaseOperations[Any]):
    """Confidence level (quality rating) operations for notebook records."""

    def GetAnalysesWithConfidence(self, level_or_hvo: Any) -> List[Any]: ...
    def GetGlossesWithConfidence(self, level_or_hvo: Any) -> NoReturn: ...
    def GetDefault(self) -> Optional[Any]: ...