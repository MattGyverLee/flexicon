#
#   MorphRuleOperations.pyi
#
#   Type stubs for MorphRuleOperations
#

from typing import Any, Dict, List, Optional, Tuple, Union

from ..BaseOperations import BaseOperations, EnumerableWrapper
from .affix_template import AffixTemplate
from .affix_template_collection import AffixTemplateCollection
from .compound_rule import CompoundRule
from .compound_rule_collection import CompoundRuleCollection


class MorphRuleOperations(BaseOperations[Any]):
    """Morphological rule, affix template, and ad hoc co-prohibition operations."""

    def GetAll(self) -> EnumerableWrapper[Union[CompoundRule, AffixTemplate]]: ...
    def GetAllCompoundRules(self) -> CompoundRuleCollection: ...
    def GetAllAffixTemplates(self) -> AffixTemplateCollection: ...
    def GetAllAffixTemplatesForPOS(self, pos_or_hvo: Any) -> AffixTemplateCollection: ...
    def GetAllAdhocCoProhibitions(self) -> EnumerableWrapper[Any]: ...
    def CreateCompoundRule(
        self, name: str, endocentric: bool = True, description: Optional[str] = None
    ) -> Any: ...
    def CreateAffixTemplate(
        self, pos_or_hvo: Any, name: str, description: Optional[str] = None
    ) -> Any: ...
    def AddSlotToTemplate(
        self, template: Any, slot: Any, side: str, index: Optional[int] = None
    ) -> Any: ...
    def MoveAffixTemplate(
        self, pos_or_hvo: Any, template_or_hvo: Any, new_index: int
    ) -> Any: ...
    def ReorderAffixTemplates(self, pos_or_hvo: Any, ordered_templates: Any) -> Any: ...
    def CreateAdhocProhibition(
        self,
        kind: str,
        items: Optional[List[Any]] = None,
        adjacency: Optional[int] = None,
        disabled: Optional[bool] = None,
        name: Optional[str] = None,
        description: Optional[str] = None,
    ) -> Any: ...
    def Delete(self, rule_or_hvo: Any) -> None: ...
    def GetName(
        self, rule_or_hvo: Any, wsHandle: Optional[Any] = None
    ) -> Optional[str]: ...
    def SetName(
        self, rule_or_hvo: Any, name: str, wsHandle: Optional[Any] = None
    ) -> None: ...
    def GetDescription(
        self, rule_or_hvo: Any, wsHandle: Optional[Any] = None
    ) -> Optional[str]: ...
    def SetDescription(
        self,
        rule_or_hvo: Any,
        description: str,
        wsHandle: Optional[Any] = None,
    ) -> None: ...
    def GetStratum(self, rule_or_hvo: Any) -> Any: ...
    def SetStratum(self, rule_or_hvo: Any, stratum: Any) -> None: ...
    def IsDisabled(self, rule_or_hvo: Any) -> bool: ...
    def SetDisabled(self, rule_or_hvo: Any, disabled: bool) -> None: ...
    def Duplicate(
        self, item_or_hvo: Any, insert_after: bool = True, deep: bool = True
    ) -> Any: ...
    def GetSyncableProperties(
        self, item: Any, include_stored_inactive: bool = False
    ) -> Dict[str, Any]: ...
    def ApplySyncableProperties(
        self,
        item: Any,
        props: Dict[str, Any],
        ws_map: Optional[Any] = None,
        fill_gaps: bool = False,
    ) -> Any: ...
    def CompareTo(
        self,
        item1: Any,
        item2: Any,
        ops1: Optional["MorphRuleOperations"] = None,
        ops2: Optional["MorphRuleOperations"] = None,
    ) -> Tuple[bool, Any]: ...