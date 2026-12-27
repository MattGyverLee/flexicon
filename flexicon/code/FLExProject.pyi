#
#   FLExProject.pyi
#
#   Type stubs for FLExProject
#   Provides type hints for Pylance and IDE support
#
#   Platform: Python 3.8+
#   FieldWorks Version 9+
#
#   Copyright 2025
#

from typing import Any, Optional, Tuple, Union
from .Grammar.POSOperations import POSOperations
from .Grammar.PhonemeOperations import PhonemeOperations
from .Grammar.NaturalClassOperations import NaturalClassOperations
from .Grammar.EnvironmentOperations import EnvironmentOperations
from .Lexicon.AllomorphOperations import AllomorphOperations
from .Grammar.MorphRuleOperations import MorphRuleOperations
from .Grammar.InflectionFeatureOperations import InflectionFeatureOperations
from .Grammar.GramCatOperations import GramCatOperations
from .Grammar.PhonologicalRuleOperations import PhonologicalRuleOperations
from .Grammar.PhonFeatureOperations import PhonFeatureOperations
from .Grammar.StratumOperations import StratumOperations
from .Lexicon.LexEntryOperations import LexEntryOperations
from .Lexicon.MSAOperations import MSAOperations
from .Lexicon.LexSenseOperations import LexSenseOperations
from .Lexicon.ExampleOperations import ExampleOperations
from .Lexicon.LexReferenceOperations import LexReferenceOperations
from .Lexicon.SemanticDomainOperations import SemanticDomainOperations
from .Reversal.ReversalIndexEntryOperations import ReversalIndexEntryOperations
from .Reversal.ReversalIndexOperations import ReversalIndexOperations
from .Lexicon.PronunciationOperations import PronunciationOperations
from .Lexicon.VariantOperations import VariantOperations
from .Lexicon.EtymologyOperations import EtymologyOperations
from .TextsWords.TextOperations import TextOperations
from .TextsWords.ParagraphOperations import ParagraphOperations
from .TextsWords.SegmentOperations import SegmentOperations
from .TextsWords.WordformOperations import WordformOperations
from .TextsWords.WfiAnalysisOperations import WfiAnalysisOperations
from .TextsWords.WfiGlossOperations import WfiGlossOperations
from .TextsWords.WfiMorphBundleOperations import WfiMorphBundleOperations
from .Shared.MediaOperations import MediaOperations
from .TextsWords.DiscourseOperations import DiscourseOperations
from .Shared.FilterOperations import FilterOperations
from .Notebook.NoteOperations import NoteOperations
from .Notebook.PersonOperations import PersonOperations
from .Notebook.LocationOperations import LocationOperations
from .Notebook.AnthropologyOperations import AnthropologyOperations
from .Notebook.DataNotebookOperations import DataNotebookOperations
from .Lists.PossibilityListOperations import PossibilityListOperations
from .Lists.LocalizedListsOperations import LocalizedListsOperations
from .Lists.PublicationOperations import PublicationOperations
from .Lists.TranslationTypeOperations import TranslationTypeOperations
from .Lists.OverlayOperations import OverlayOperations
from .Lists.ConfidenceOperations import ConfidenceOperations
from .Lists.AgentOperations import AgentOperations
from .System.WritingSystemOperations import WritingSystemOperations
from .System.StStyleOperations import StStyleOperations
from .System.CustomFieldOperations import CustomFieldOperations
from .System.ProjectSettingsOperations import ProjectSettingsOperations
from .System.AnnotationDefOperations import AnnotationDefOperations
from .System.CheckOperations import CheckOperations
from .Scripture.ScrDraftOperations import ScrDraftOperations
from .Scripture.ScrBookOperations import ScrBookOperations
from .Scripture.ScrNoteOperations import ScrNoteOperations
from .Scripture.ScrSectionOperations import ScrSectionOperations
from .Scripture.ScrTxtParaOperations import ScrTxtParaOperations
from .Scripture.ScrAnnotationsOperations import ScrAnnotationsOperations
from .Discourse.ConstChartOperations import ConstChartOperations
from .Discourse.ConstChartRowOperations import ConstChartRowOperations
from .Discourse.ConstChartWordGroupOperations import ConstChartWordGroupOperations
from .Discourse.ConstChartMovedTextOperations import ConstChartMovedTextOperations
from .Discourse.ConstChartMarkerOperations import ConstChartMarkerOperations
from .Discourse.ConstChartCellTagOperations import ConstChartCellTagOperations
from .Discourse.ConstChartClauseMarkerOperations import ConstChartClauseMarkerOperations
from .Parser.ParserOperations import ParserOperations
from .Shared.VirtualOrderingOperations import VirtualOrderingOperations

# Exception classes
class FP_ProjectError(Exception):
    message: str
    def __init__(self, message: str) -> None: ...

class FP_FileNotFoundError(FP_ProjectError): ...
class FP_FileLockedError(FP_ProjectError): ...
class FP_MigrationRequired(FP_ProjectError): ...
class FP_ReadOnlyError(FP_ProjectError): ...
class FP_NullParameterError(FP_ProjectError): ...
class FP_ParameterError(FP_ProjectError): ...

# Attached-view surface (FromOpenProject). Declared at module scope because a
# .pyi shadows the runtime module for type checkers: without these, the lazy
# `from .FLExProject import _IsAttachedView, _ATTACHED_VIEW_UNDOABLE_REFUSAL`
# in undoable_operation.py reads as an unknown import symbol even though it
# resolves correctly at runtime. Private by name, but genuinely imported
# across modules, so the stub has to carry them.
_ATTACHED_VIEW_SAVE_REFUSAL: str
_ATTACHED_VIEW_UNDOABLE_REFUSAL: str
_ATTACHED_VIEW_ABORT_REFUSAL: str

def _IsAttachedView(obj: Any) -> bool: ...

class FLExProject:
    writeEnabled: bool
    ProjectName: str
    ProjectPath: str

    # Low-level LCM API properties (for advanced use)
    project: Any  # Direct access to FdoCache
    lp: Any  # Direct access to LangProject (LcmCache.LanguageProject)
    lexDB: Any  # Direct access to LexDb (LangProject.LexDbOA)

    # Present ONLY on a view built by FromOpenProject(); absent on a project
    # this object opened itself. Every lifecycle guard branches on it.
    _attached_donor: Any

    # Grammar operations
    @property
    def POS(self) -> POSOperations: ...
    @property
    def Phonemes(self) -> PhonemeOperations: ...
    @property
    def NaturalClasses(self) -> NaturalClassOperations: ...
    @property
    def Environments(self) -> EnvironmentOperations: ...
    @property
    def Allomorphs(self) -> AllomorphOperations: ...
    @property
    def MorphRules(self) -> MorphRuleOperations: ...
    @property
    def InflectionFeatures(self) -> InflectionFeatureOperations: ...
    @property
    def Features(self) -> InflectionFeatureOperations: ...
    @property
    def GramCat(self) -> GramCatOperations: ...  # deprecated POSOperations subclass; Create() raises (#276)
    @property
    def PhonRules(self) -> PhonologicalRuleOperations: ...
    @property
    def PhonFeatures(self) -> PhonFeatureOperations: ...
    @property
    def Strata(self) -> StratumOperations: ...

    # Lexicon operations
    @property
    def LexEntry(self) -> LexEntryOperations: ...
    @property
    def Senses(self) -> LexSenseOperations: ...
    @property
    def MSA(self) -> MSAOperations: ...
    @property
    def Examples(self) -> ExampleOperations: ...
    @property
    def LexReferences(self) -> LexReferenceOperations: ...
    @property
    def ReversalIndexes(self) -> ReversalIndexOperations: ...
    @property
    def ReversalEntries(self) -> ReversalIndexEntryOperations: ...
    @property
    def SemanticDomains(self) -> SemanticDomainOperations: ...
    @property
    def Pronunciations(self) -> PronunciationOperations: ...
    @property
    def Variants(self) -> VariantOperations: ...
    @property
    def VirtualOrdering(self) -> VirtualOrderingOperations: ...
    @property
    def Etymology(self) -> EtymologyOperations: ...

    # Texts & Words operations
    @property
    def Texts(self) -> TextOperations: ...
    @property
    def Paragraphs(self) -> ParagraphOperations: ...
    @property
    def Segments(self) -> SegmentOperations: ...
    @property
    def Wordforms(self) -> WordformOperations: ...
    @property
    def WfiAnalyses(self) -> WfiAnalysisOperations: ...
    @property
    def WfiGlosses(self) -> WfiGlossOperations: ...
    @property
    def WfiMorphBundles(self) -> WfiMorphBundleOperations: ...
    @property
    def Media(self) -> MediaOperations: ...
    @property
    def Discourse(self) -> DiscourseOperations: ...
    @property
    def Filters(self) -> FilterOperations: ...

    # Notebook operations
    @property
    def Notes(self) -> NoteOperations: ...
    @property
    def Person(self) -> PersonOperations: ...
    @property
    def Location(self) -> LocationOperations: ...
    @property
    def Anthropology(self) -> AnthropologyOperations: ...
    @property
    def DataNotebook(self) -> DataNotebookOperations: ...

    # Lists operations
    @property
    def PossibilityLists(self) -> PossibilityListOperations: ...
    @property
    def LocalizedLists(self) -> LocalizedListsOperations: ...
    @property
    def Publications(self) -> PublicationOperations: ...
    @property
    def TranslationTypes(self) -> TranslationTypeOperations: ...
    @property
    def Overlays(self) -> OverlayOperations: ...
    @property
    def Confidence(self) -> ConfidenceOperations: ...
    @property
    def Agents(self) -> AgentOperations: ...

    # System operations
    @property
    def WritingSystems(self) -> WritingSystemOperations: ...
    @property
    def StStyles(self) -> StStyleOperations: ...
    @property
    def CustomFields(self) -> CustomFieldOperations: ...
    @property
    def ProjectSettings(self) -> ProjectSettingsOperations: ...
    @property
    def AnnotationDefs(self) -> AnnotationDefOperations: ...
    @property
    def Checks(self) -> CheckOperations: ...
    @property
    def ScrDrafts(self) -> ScrDraftOperations: ...
    @property
    def ScrBooks(self) -> ScrBookOperations: ...
    @property
    def ScrNotes(self) -> ScrNoteOperations: ...
    @property
    def ScrSections(self) -> ScrSectionOperations: ...
    @property
    def ScrTxtParas(self) -> ScrTxtParaOperations: ...
    @property
    def ScrAnnotations(self) -> ScrAnnotationsOperations: ...

    # Discourse / constituent chart operations
    @property
    def ConstCharts(self) -> ConstChartOperations: ...
    @property
    def ConstChartRows(self) -> ConstChartRowOperations: ...
    @property
    def ConstChartWordGroups(self) -> ConstChartWordGroupOperations: ...
    @property
    def ConstChartMovedText(self) -> ConstChartMovedTextOperations: ...
    @property
    def ConstChartMarkers(self) -> ConstChartMarkerOperations: ...
    @property
    def ConstChartCellTags(self) -> ConstChartCellTagOperations: ...
    @property
    def ConstChartClauseMarkers(self) -> ConstChartClauseMarkerOperations: ...

    # Parser operations (read-only)
    @property
    def Parser(self) -> ParserOperations: ...

    # Default writing systems (handles and tag/name tuples)
    @property
    def DefaultVernacularWs(self) -> int: ...
    @property
    def DefaultAnalysisWs(self) -> int: ...
    def GetDefaultVernacularWS(self) -> Tuple[str, str]: ...
    def GetDefaultAnalysisWS(self) -> Tuple[str, str]: ...
    def GetDefaultVernacularWSHandle(self) -> int: ...
    def GetDefaultAnalysisWSHandle(self) -> int: ...

    # Lifecycle methods
    def OpenProject(self, projectName: str, writeEnabled: bool = False) -> None: ...
    def CloseProject(self, save: bool = True) -> None: ...

    # Attach a facade to a project the HOST already opened. `donor` is
    # duck-typed -- under real FLExTools it is a flexlibs FLExProject, which
    # this package does not import and must not require -- so it is typed Any
    # rather than narrowed to a class that may not be installed.
    @classmethod
    def FromOpenProject(cls, donor: Any) -> "FLExProject": ...

    # Utility methods
    def GetFieldID(self, className: str, fieldName: str) -> Optional[int]: ...
    def Object(self, hvoOrGuid: Union[int, str]) -> Optional[Any]: ...
