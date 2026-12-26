#
#   LocalizedListsOperations.pyi
#
#   Type stubs for LocalizedListsOperations
#

from typing import Any

from ..BaseOperations import BaseOperations

from .LocalizedListsOperations import ImportLocalizedListsResult


class LocalizedListsOperations(BaseOperations[Any]):
    """Localized possibility-list translation-pack imports."""

    def Import(self, language_code: str, progress: Any = None) -> None: ...
    def ImportForAllAnalysisWritingSystems(
        self, progress: Any = None
    ) -> ImportLocalizedListsResult: ...