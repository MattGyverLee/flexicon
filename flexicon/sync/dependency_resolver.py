"""
Dependency Resolver - Phase 3.2

Discovers and resolves object dependencies by analyzing FLEx object relationships.

Author: FlexTools Development Team
Date: 2025-11-27
"""

import logging
from typing import Any, List, Tuple, Optional, Set, Dict
from dataclasses import dataclass, field

from .dependency_graph import DependencyGraph, DependencyType
from ..code.exceptions import FP_ParameterError, FP_ReadOnlyError, FP_RuntimeError
from ..code.lcm_casting import cast_to_concrete

logger = logging.getLogger(__name__)


def _dotnet_exception_types() -> tuple:
    """(System.Exception,) when pythonnet is loaded, else ()."""
    try:
        import System  # pythonnet; absent in some offline environments
    except (ImportError, RuntimeError):
        return ()
    exc = getattr(System, "Exception", None)
    # A stubbed System module (mock mode) has no real exception class.
    if isinstance(exc, type) and issubclass(exc, BaseException):
        return (exc,)
    return ()


# Exceptions that mean "this object's DATA could not be imported" (issue
# #934): flexicon's own runtime errors (bad parameter, missing writing
# system, ...), ValueError from Operations-level validation, and exceptions
# raised inside the LCM (.NET System.Exception). The importer records these
# per object and carries on. Everything else -- TypeError, AttributeError,
# KeyError, NameError, ... -- is a programming error and propagates, so a bug
# like #892 cannot hide inside a SyncResult.
IMPORT_DATA_ERRORS = (FP_RuntimeError, ValueError) + _dotnet_exception_types()


def is_import_data_error(exc: BaseException) -> bool:
    """
    True if ``exc`` is an expected data error (IMPORT_DATA_ERRORS).

    MergeOperations raises errors with their original type (#954), so the
    exception is classified as it is: a TypeError inside create_object is a
    programming error. FP_ReadOnlyError is never a per-object data error --
    the whole import cannot proceed. A plain ``RuntimeError`` is not a data
    error either: merge_ops raises ``FP_RuntimeError`` for its own data
    conditions.
    """
    if isinstance(exc, FP_ReadOnlyError):
        return False
    return isinstance(exc, IMPORT_DATA_ERRORS)


# Graph types whose items can be owned by an item of the same class: a
# sub-category is owned by its parent part of speech, a sub-domain by its
# parent semantic domain. An imported item needs its owner chain (#953).
_SELF_OWNED_TYPES = {"PartOfSpeech": "PartOfSpeech", "CmSemanticDomain": "CmSemanticDomain"}

# Property-name suffixes the resolver knows how to read.
_SINGLE_SUFFIXES = ("OA", "RA")
_OWNING_SUFFIXES = ("OA", "OS", "OC")
_REFERENCE_SUFFIXES = ("RA", "RS", "RC")


def _check_property_paths(mapping: Dict[str, list], suffixes: tuple, name: str, allow_dotted: bool = False) -> None:
    """
    Refuse a map entry the resolver could not read.

    Before issue #933 a property with an unhandled suffix (RS / RC in the
    ownership map, a back-reference in the reference map) was silently
    skipped, so a wrong entry looked like an object with no dependencies.
    """
    for object_type, entries in mapping.items():
        for path, _ in entries:
            segments = path.split(".")
            if len(segments) > 1 and not allow_dotted:
                raise ValueError(f"{name}[{object_type!r}]: dotted path {path!r} not allowed")
            # Intermediate segments are single references; the last decides the edge kind.
            for segment in segments[:-1]:
                if not segment.endswith(_SINGLE_SUFFIXES):
                    raise ValueError(f"{name}[{object_type!r}]: {path!r}: {segment!r} must be an atomic property")
            if not segments[-1].endswith(suffixes):
                raise ValueError(f"{name}[{object_type!r}]: {path!r} must end in one of {suffixes}")


def _read_path(obj: Any, path: str) -> List[Any]:
    """
    The objects reached from ``obj`` along a dotted property path.

    Each object is cast to its concrete interface before it is read:
    collection items (``AlternateFormsOS`` -> ``IMoForm``) and atomic
    references (``MorphoSyntaxAnalysisRA`` -> ``IMoMorphSynAnalysis``) come
    back typed as a base interface, which hides the derived members the
    maps name (``PartOfSpeechRA``). A member that is still missing after
    the cast belongs to another subclass (a derivational MSA has no
    ``PartOfSpeechRA``) and is skipped. Null atomic values are skipped.
    """
    current = [obj]
    for segment in path.split("."):
        found = []
        for item in current:
            item = cast_to_concrete(item)
            if not hasattr(item, segment):
                logger.debug(f"{getattr(item, 'ClassName', type(item).__name__)} has no {segment}; skipped")
                continue
            value = getattr(item, segment)
            if value is None:
                continue
            if segment.endswith(_SINGLE_SUFFIXES):
                found.append(value)
            else:
                found.extend(value)  # LCM sequences / collections are iterable
        current = found
    return [cast_to_concrete(o) for o in current]


@dataclass
class DependencyConfig:
    """Configuration for dependency resolution."""

    # What to include
    include_owned: bool = True  # Import owned objects (children)
    resolve_references: bool = True  # Import referenced objects
    include_referring: bool = False  # Import objects that refer to this

    # Depth limits
    max_owned_depth: int = 10  # How deep to traverse ownership hierarchy
    max_reference_depth: int = 2  # How deep to follow references

    # Filtering
    owned_types: Optional[List[str]] = None  # Which owned types to include (None = all)
    reference_types: Optional[List[str]] = None  # Which reference types to follow

    # Behavior
    skip_existing: bool = True  # Skip objects that exist in target
    create_stub_parents: bool = False  # Create minimal parent objects if missing

    # Safety
    validate_all: bool = True  # Validate all objects before import
    allow_cycles: bool = False  # Allow circular dependencies


class DependencyResolver:
    """
    Analyzes FLEx objects and discovers all dependencies.

    Builds dependency graph by examining object ownership, references,
    and cross-references.
    """

    def __init__(self, source_project: Any, target_project: Any):
        """
        Initialize dependency resolver.

        Args:
            source_project: Source FlexProject
            target_project: Target FlexProject
        """
        self.source_project = source_project
        self.target_project = target_project

        # Cache for existence checks
        self._existence_cache: Dict[str, bool] = {}

        # Ownership edges followed for each graph type: (property, owned type).
        # Property names verified against the LCM interfaces (issue #933).
        # The owned type is the graph type of the child; the importer maps
        # it to a FLExProject accessor (LCM_TYPE_TO_ACCESSOR).
        #
        # Deliberately NOT followed, because the importer has no creation
        # path for them and every one would become a per-object error:
        #   ILexEntry.EntryRefsOS (ILexEntryRef: variant / complex-form links)
        #   ILexEntry.MorphoSyntaxAnalysesOC (IMoMorphSynAnalysis)
        #   ILexSense.PicturesOS (ICmPicture)
        #   ILexSense.ExtendedNoteOS (ILexExtendedNote)
        # The reference map below lists further edges that are not followed.
        self.ownership_map = {
            "LexEntry": [
                ("LexemeFormOA", "MoForm"),
                ("AlternateFormsOS", "MoForm"),
                ("PronunciationsOS", "LexPronunciation"),
                ("SensesOS", "LexSense"),
                ("EtymologyOS", "LexEtymology"),
            ],
            "LexSense": [
                ("ExamplesOS", "LexExampleSentence"),
                ("SensesOS", "LexSense"),  # Subsenses
            ],
        }

        # Reference edges: (property path, referenced type). A dotted path
        # reads through an intermediate object without adding it to the
        # graph. A sense's MorphoSyntaxAnalysisRA is an IMoMorphSynAnalysis
        # owned by the ENTRY, not a part of speech; the parts of speech are
        # reached through it. Which POS property exists depends on the MSA
        # class (stem / inflectional / unclassified / derivational), so a
        # missing member on the cast MSA is expected and skipped.
        #
        # ILexEntry.VariantFormEntryBackRefs used to be listed here: it is a
        # back-reference (the ILexEntryRef objects that point AT the entry),
        # not something the entry references, and its items are not
        # entries. Variant / complex-form links live on ILexEntryRef, which
        # is not imported (see above).
        msa_pos_paths = [
            ("MorphoSyntaxAnalysisRA.PartOfSpeechRA", "PartOfSpeech"),
            ("MorphoSyntaxAnalysisRA.FromPartOfSpeechRA", "PartOfSpeech"),
            ("MorphoSyntaxAnalysisRA.ToPartOfSpeechRA", "PartOfSpeech"),
        ]
        # Allomorphs: only the morph type is followed (shared GUIDs across
        # projects, so normally already in the target).
        #
        # ALSO NOT FOLLOWED: IMoStemAllomorph / IMoAffixAllomorph.PhoneEnvRC.
        # It used to be listed as an ownership edge under a name that does
        # not exist ("PhonEnvironmentsRC") and was never read. Following it
        # would import environments through EnvironmentOperations.Create(name),
        # which copies a name but not the string representation that defines
        # an environment, and the importer does not re-link references in the
        # target, so the allomorph would not point at it anyway.
        allomorph_refs = [("MorphTypeRA", "MoMorphType")]
        self.reference_map = {
            "LexSense": msa_pos_paths + [("SemanticDomainsRC", "CmSemanticDomain")],
            "MoForm": list(allomorph_refs),
            "Allomorph": list(allomorph_refs),
        }

        _check_property_paths(self.ownership_map, _OWNING_SUFFIXES, "ownership_map")
        _check_property_paths(self.reference_map, _REFERENCE_SUFFIXES, "reference_map", allow_dotted=True)

    def resolve_dependencies(
        self, obj: Any, object_type: str, config: Optional[DependencyConfig] = None
    ) -> DependencyGraph:
        """
        Build dependency graph for object and its dependencies.

        Args:
            obj: FLEx object to analyze
            object_type: Type of object
            config: Dependency resolution configuration

        Returns:
            DependencyGraph with all dependencies
        """
        if config is None:
            config = DependencyConfig()

        graph = DependencyGraph()
        visited: Set[str] = set()  # Prevent infinite recursion

        # Start recursive resolution
        self._resolve_recursive(
            obj=obj,
            object_type=object_type,
            graph=graph,
            config=config,
            visited=visited,
            current_owned_depth=0,
            current_ref_depth=0,
        )

        return graph

    def _resolve_recursive(
        self,
        obj: Any,
        object_type: str,
        graph: DependencyGraph,
        config: DependencyConfig,
        visited: Set[str],
        current_owned_depth: int,
        current_ref_depth: int,
    ):
        """
        Recursively resolve dependencies.

        Args:
            obj: Current object
            object_type: Type of object
            graph: Dependency graph being built
            config: Configuration
            visited: Set of visited GUIDs
            current_owned_depth: Current depth in ownership hierarchy
            current_ref_depth: Current depth in reference chain
        """
        # Get object GUID
        if not hasattr(obj, "Guid"):
            return

        guid = str(obj.Guid)

        # Check if already visited
        if guid in visited:
            return

        visited.add(guid)

        # Children arrive typed as a base interface; the importer and
        # merge_ops read derived members off the graph's objects.
        obj = cast_to_concrete(obj)

        # Add object to graph
        graph.add_object(guid, object_type, obj)

        # Check if exists in target
        if config.skip_existing and self._exists_in_target(guid):
            logger.debug(f"Object {guid} already exists in target, skipping dependencies")
            return

        # A sub-category / sub-domain is created under its owner, so the owner
        # must be in the target or imported first (#953). Followed whatever
        # the depth limits: without it the item cannot be created at all.
        self._resolve_owner_chain(obj, object_type, guid, graph, config, visited, current_owned_depth, current_ref_depth)

        # Resolve owned objects (children)
        if config.include_owned and current_owned_depth < config.max_owned_depth:
            owned_objects = self.get_owned_objects(obj, object_type)

            for owned_obj, owned_type in owned_objects:
                # Filter by type if specified
                if config.owned_types and owned_type not in config.owned_types:
                    continue

                owned_guid = str(owned_obj.Guid)

                # Add ownership dependency (child depends on parent)
                graph.add_dependency(owned_guid, guid, DependencyType.OWNERSHIP)

                # Recursively resolve owned object
                self._resolve_recursive(
                    obj=owned_obj,
                    object_type=owned_type,
                    graph=graph,
                    config=config,
                    visited=visited,
                    current_owned_depth=current_owned_depth + 1,
                    current_ref_depth=current_ref_depth,
                )

        # Resolve referenced objects
        if config.resolve_references and current_ref_depth < config.max_reference_depth:
            referenced_objects = self.get_referenced_objects(obj, object_type)

            for ref_obj, ref_type in referenced_objects:
                # Filter by type if specified
                if config.reference_types and ref_type not in config.reference_types:
                    continue

                ref_guid = str(ref_obj.Guid)

                # Add reference dependency (this object depends on referenced object)
                graph.add_dependency(guid, ref_guid, DependencyType.REFERENCE)

                # Check if referenced object exists in target
                if not self._exists_in_target(ref_guid):
                    # Not in the target: import it from the source. ref_obj
                    # was read (and cast) from the source object already;
                    # no second lookup by GUID is needed.
                    self._resolve_recursive(
                        obj=ref_obj,
                        object_type=ref_type,
                        graph=graph,
                        config=config,
                        visited=visited,
                        current_owned_depth=0,  # Reset owned depth for references
                        current_ref_depth=current_ref_depth + 1,
                    )
                else:
                    # Exists in target - just note the dependency
                    graph.add_object(ref_guid, ref_type, None)

    def _resolve_owner_chain(
        self,
        obj: Any,
        object_type: str,
        guid: str,
        graph: DependencyGraph,
        config: DependencyConfig,
        visited: Set[str],
        current_owned_depth: int,
        current_ref_depth: int,
    ):
        """Add the owner of a sub-POS / sub-domain as an OWNERSHIP dependency (#953).

        Only an owner of the same class is followed; a top-level item is
        owned by its possibility list, which is never imported. The owner is
        resolved like any other object: if it is already in the target it
        is added to the graph and goes no further.
        """
        owner_class = _SELF_OWNED_TYPES.get(object_type)
        if owner_class is None:
            return
        owner = getattr(obj, "Owner", None)
        if owner is None:
            return
        owner = cast_to_concrete(owner)  # Owner is typed ICmObject
        if getattr(owner, "ClassName", None) != owner_class or not hasattr(owner, "Guid"):
            return
        owner_guid = str(owner.Guid)
        if owner_guid not in graph:
            graph.add_object(owner_guid, object_type, owner)
        graph.add_dependency(guid, owner_guid, DependencyType.OWNERSHIP)
        self._resolve_recursive(
            obj=owner,
            object_type=object_type,
            graph=graph,
            config=config,
            visited=visited,
            current_owned_depth=current_owned_depth,
            current_ref_depth=current_ref_depth,
        )

    def get_owned_objects(self, obj: Any, object_type: str) -> List[Tuple[Any, str]]:
        """
        Get all objects owned by this object.

        Args:
            obj: FLEx object
            object_type: Type of object

        Returns:
            List of (owned_object, object_type) tuples. Each owned object is
            cast to its concrete interface.
        """
        owned = []
        for property_name, owned_type in self.ownership_map.get(object_type, []):
            for owned_obj in _read_path(obj, property_name):
                owned.append((owned_obj, owned_type))
        return owned

    def get_referenced_objects(self, obj: Any, object_type: str) -> List[Tuple[Any, str]]:
        """
        Get all objects referenced by this object.

        Args:
            obj: FLEx object
            object_type: Type of object

        Returns:
            List of (referenced_object, object_type) tuples. Each referenced
            object is cast to its concrete interface.
        """
        referenced = []
        for property_path, ref_type in self.reference_map.get(object_type, []):
            for ref_obj in _read_path(obj, property_path):
                referenced.append((ref_obj, ref_type))
        return referenced

    def _exists_in_target(self, guid: str) -> bool:
        """
        Check if object exists in target project.

        Args:
            guid: Object GUID

        Returns:
            True if exists, False otherwise
        """
        # Check cache first
        if guid in self._existence_cache:
            return self._existence_cache[guid]

        # Check target project
        # Object() raises FP_ParameterError for a GUID the project does not
        # have. Anything else is a bug and must not read as "not in target":
        # that would create a duplicate (issue #934).
        try:
            obj = self.target_project.Object(guid)
            exists = obj is not None
        except FP_ParameterError:
            exists = False

        # Cache result
        self._existence_cache[guid] = exists
        return exists

    def clear_cache(self):
        """Clear existence cache."""
        self._existence_cache.clear()
