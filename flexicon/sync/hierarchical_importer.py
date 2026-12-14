"""
Hierarchical Importer - Phase 3.3

Import FLEx objects with full dependency resolution and hierarchical cascade.

Author: FlexTools Development Team
Date: 2025-11-27
"""

import logging
from typing import Any, List, Optional, Callable
from datetime import datetime

from .dependency_graph import DependencyGraph, DependencyType, CircularDependencyError
from .dependency_resolver import DependencyResolver, DependencyConfig
from .validation import LinguisticValidator, ValidationError, ValidationResult
from .merge_ops import (
    OWNER_NONE,
    OWNER_OPTIONAL,
    OWNER_REQUIRED,
    MergeOperations,
    SyncChange,
    SyncError,
    create_strategy_for,
)
from .engine import SyncResult
from ..code.exceptions import FP_ParameterError
from ..code.lcm_casting import cast_to_concrete

logger = logging.getLogger(__name__)

# The dependency graph names objects by LCM class (DependencyResolver's
# ownership_map / reference_map); FLExProject names its Operations
# accessors differently. Types not listed here (MoMorphType, LexEntryRef)
# have no supported creation path and are refused per object.
LCM_TYPE_TO_ACCESSOR = {
    "LexEntry": "LexEntry",
    "LexSense": "Senses",
    "LexExampleSentence": "Examples",
    "MoForm": "Allomorphs",
    "Allomorph": "Allomorphs",
    "LexPronunciation": "Pronunciations",
    "LexEtymology": "Etymology",
    "PartOfSpeech": "POS",
    "CmSemanticDomain": "SemanticDomains",
    "PhEnvironment": "Environments",
}


class HierarchicalImporter:
    """
    Import FLEx objects with dependency resolution.

    Automatically discovers and imports all required dependencies,
    including owned objects (senses, examples) and referenced objects
    (POS, semantic domains).
    """

    def __init__(self, source_project: Any, target_project: Any):
        """
        Initialize hierarchical importer.

        Args:
            source_project: Source FlexProject
            target_project: Target FlexProject (must be writeEnabled)
        """
        self.source_project = source_project
        self.target_project = target_project

        # Check write access
        if hasattr(target_project, "writeEnabled") and not target_project.writeEnabled:
            raise RuntimeError("Target project must be opened with writeEnabled=True for import operations")

        # Initialize components
        self.resolver = DependencyResolver(source_project, target_project)
        self.validator = LinguisticValidator(target_project)
        self.merger = MergeOperations(target_project)

    def import_with_dependencies(
        self,
        object_type: str,
        guids: List[str],
        config: Optional[DependencyConfig] = None,
        validate_references: bool = True,
        progress_callback: Optional[Callable[[str], None]] = None,
        dry_run: bool = False,
    ) -> SyncResult:
        """
        Import objects with full dependency trees.

        Discovers all dependencies (owned objects, referenced objects)
        and imports them in correct order.

        Args:
            object_type: Type of root objects to import
            guids: List of GUIDs to import
            config: Dependency resolution configuration
            validate_references: Validate all objects before import
            progress_callback: Optional callback for progress updates
            dry_run: If True, preview without actually importing

        Returns:
            SyncResult with import details

        Raises:
            CircularDependencyError: If circular dependency detected
            ValidationError: If validation fails with critical issues
        """
        result = SyncResult(object_type)

        if config is None:
            config = DependencyConfig()

        try:
            if progress_callback:
                progress_callback(f"Resolving dependencies for {len(guids)} {object_type} object(s)...")

            # Build dependency graph
            graph = DependencyGraph()

            for guid in guids:
                # Get object from source
                obj = self._lookup(self.source_project, guid)
                if obj is None:
                    logger.warning(f"Object {guid} not found in source project")
                    result.add_error(
                        SyncError(
                            operation="resolve",
                            object_guid=guid,
                            error_message=f"{object_type} not found in source project",
                        )
                    )
                    continue

                # Resolve dependencies
                obj_graph = self.resolver.resolve_dependencies(obj, object_type, config)

                # Merge into main graph
                self._merge_graphs(graph, obj_graph)

            if progress_callback:
                progress_callback(f"Dependency graph: {len(graph)} objects")
            logger.info(graph.summary())

            # Detect cycles
            cycles = graph.detect_cycles()
            if cycles and not config.allow_cycles:
                raise CircularDependencyError(cycles[0])

            # Get import order
            try:
                import_order = graph.get_import_order()
            except CircularDependencyError:
                # Try to break cycles at weak links (cross-references)
                if config.allow_cycles:
                    import_order = self._break_cycles_and_sort(graph)
                else:
                    raise

            if progress_callback:
                progress_callback(f"Import order determined: {len(import_order)} objects")

            # Validate all objects
            if validate_references and config.validate_all:
                validation_issues = self._validate_all(graph, import_order, progress_callback)

                if validation_issues and not dry_run:
                    # Consolidate validation results
                    consolidated = ValidationResult()
                    for validation in validation_issues:
                        for issue in validation.issues:
                            consolidated.add_issue(issue)

                    raise ValidationError(consolidated)

            # Import objects in order
            imported_count = self._import_objects(
                graph=graph,
                import_order=import_order,
                result=result,
                progress_callback=progress_callback,
                dry_run=dry_run,
            )

            if progress_callback:
                if dry_run:
                    progress_callback(f"Dry run complete: Would import {imported_count} objects")
                else:
                    progress_callback(f"Import complete: {imported_count} objects created")

        except ValidationError:
            # Re-raise validation errors
            raise
        except CircularDependencyError:
            # Re-raise circular dependency errors
            raise
        except Exception as e:
            logger.error(f"Import failed: {e}")
            result.add_error(SyncError(operation="import", object_guid=None, error_message=str(e)))

        return result

    def import_related(
        self,
        object_type: str,
        guid: str,
        include_referring_objects: Optional[List[str]] = None,
        validate_references: bool = True,
        progress_callback: Optional[Callable[[str], None]] = None,
        dry_run: bool = False,
    ) -> SyncResult:
        """
        Import object and all objects that refer to it.

        Useful for importing a semantic domain with all entries that use it,
        or a POS with all senses that reference it.

        Args:
            object_type: Type of object to import
            guid: GUID of object
            include_referring_objects: List of object types to import if they refer to this
            validate_references: Validate all objects
            progress_callback: Optional callback for progress updates
            dry_run: If True, preview without importing

        Returns:
            SyncResult with import details
        """
        result = SyncResult(object_type)

        try:
            if progress_callback:
                progress_callback(f"Finding objects that reference {guid}...")

            # Get the main object
            obj = self._lookup(self.source_project, guid)

            if obj is None:
                result.add_error(
                    SyncError(
                        operation="resolve",
                        object_guid=guid,
                        error_message=f"{object_type} not found in source project",
                    )
                )
                return result

            # Start with importing the main object
            config = DependencyConfig(include_owned=False, resolve_references=True)
            graph = self.resolver.resolve_dependencies(obj, object_type, config)

            # Find objects that reference this one
            if include_referring_objects:
                for ref_type in include_referring_objects:
                    referring_objs = self._find_referring_objects(guid, ref_type)

                    if progress_callback:
                        progress_callback(f"Found {len(referring_objs)} {ref_type} objects")

                    for ref_obj in referring_objs:
                        ref_guid = str(ref_obj.Guid)

                        # Resolve dependencies for referring object
                        ref_config = DependencyConfig(include_owned=True, resolve_references=True)
                        ref_graph = self.resolver.resolve_dependencies(ref_obj, ref_type, ref_config)

                        # Merge graphs
                        self._merge_graphs(graph, ref_graph)

            if progress_callback:
                progress_callback(f"Dependency graph: {len(graph)} objects")

            # Get import order
            import_order = graph.get_import_order()

            # Validate all objects (same policy as import_with_dependencies)
            if validate_references:
                validation_issues = self._validate_all(graph, import_order, progress_callback)
                if validation_issues and not dry_run:
                    consolidated = ValidationResult()
                    for validation in validation_issues:
                        for issue in validation.issues:
                            consolidated.add_issue(issue)
                    raise ValidationError(consolidated)

            # Import objects
            imported_count = self._import_objects(
                graph=graph,
                import_order=import_order,
                result=result,
                progress_callback=progress_callback,
                dry_run=dry_run,
            )

            if progress_callback:
                if dry_run:
                    progress_callback(f"Dry run: Would import {imported_count} objects")
                else:
                    progress_callback(f"Imported {imported_count} objects")

        except ValidationError:
            raise
        except Exception as e:
            logger.error(f"Import failed: {e}")
            result.add_error(SyncError(operation="import", object_guid=None, error_message=str(e)))

        return result

    def _import_objects(
        self,
        graph: DependencyGraph,
        import_order: List[tuple],
        result: SyncResult,
        progress_callback: Optional[Callable[[str], None]],
        dry_run: bool,
    ) -> int:
        """
        Import objects in dependency order.

        Owned objects are created through their owner (issues #926/#932).
        A created object gets a new GUID in the target, so ``target_by_guid``
        maps each source GUID to its target object: what this run created,
        plus what already existed in the target under the same GUID. An
        owned object's target owner is looked up there; if the owner is not
        available (its own import failed, say) the object is reported as an
        error rather than created without an owner.
        """
        imported_count = 0
        total = len(import_order)
        target_by_guid = {}
        # Entries whose senses are imported too. LexEntry.Create adds a blank
        # sense by default; for these it would be an extra sense on the copy.
        owners_of_senses = {
            dep_guid
            for n in graph.nodes.values()
            if n.object_type in ("LexSense", "Senses")
            for dep_guid, dep_type in n.dependency_types.items()
            if dep_type == DependencyType.OWNERSHIP
        }

        needed_cache = {}
        skipped = set()  # source GUIDs create_object chose not to create (#939)

        for idx, (guid, obj_type) in enumerate(import_order):
            # Check if already exists
            existing = self._lookup_in_target(guid)
            if existing is not None:
                logger.debug(f"Object {guid} already exists, skipping")
                target_by_guid[guid] = existing
                continue

            # Get object
            node = graph.nodes.get(guid)
            if node is None or node.obj is None:
                # Object not available (might be a reference that exists in target)
                continue

            # Progress update
            if progress_callback and (idx % 10 == 0 or idx == total - 1):
                progress_callback(f"Processing {idx + 1}/{total}: {obj_type}")

            if dry_run:
                # Just count
                result.skip()
                imported_count += 1
                continue

            try:
                target_ops = self._get_operations(self.target_project, obj_type)
                source_ops = self._get_operations(self.source_project, obj_type)
                strategy = create_strategy_for(target_ops)
                if strategy is None:
                    raise FP_ParameterError(f"Importing {obj_type} objects is not supported")

                source_owner = self._source_owner(graph, node, strategy)
                parent_obj = None
                if source_owner is not None:
                    owner_guid = str(source_owner.Guid)
                    parent_obj = target_by_guid.get(owner_guid) or self._lookup_in_target(owner_guid)
                    if parent_obj is None and owner_guid in skipped:
                        # Owner deliberately not created (#939): none of its
                        # text fits the target and no imported child has
                        # text that does -- this one included.
                        logger.warning(f"Not creating {obj_type} {guid}: its owner {owner_guid} was skipped")
                        skipped.add(guid)
                        result.skip()
                        continue
                    if parent_obj is None:
                        raise FP_ParameterError(
                            f"Owner {owner_guid} of {obj_type} {guid} is not in the target "
                            "(not imported, or its import failed); not creating it without its owner"
                        )
                elif strategy.owner == OWNER_REQUIRED:
                    raise FP_ParameterError(f"{obj_type} {guid} has no owner in the source")

                # LexEntry.Create builds the entry's lexeme form itself; the
                # source lexeme form (also in the graph, as an owned MoForm)
                # maps onto it instead of becoming a second allomorph.
                if self._is_lexeme_form(node.obj, source_owner):
                    lexeme_form = getattr(parent_obj, "LexemeFormOA", None)
                    if lexeme_form is not None:
                        self.merger.copy_properties(node.obj, lexeme_form, source_ops, target_ops)
                        target_by_guid[guid] = lexeme_form
                        result.add_change(SyncChange(operation="create", object_type=obj_type, object_guid=guid))
                        imported_count += 1
                        continue

                create_kwargs = {}
                if guid in owners_of_senses and obj_type == "LexEntry":
                    create_kwargs["create_blank_sense"] = False

                created_obj = self.merger.create_object(
                    target_ops=target_ops,
                    source_obj=node.obj,
                    source_ops=source_ops,
                    parent_obj=parent_obj,
                    needed_by_others=self._needed_by_others(graph, guid, needed_cache),
                    **create_kwargs,
                )

                if created_obj:
                    target_by_guid[guid] = created_obj
                    result.add_change(SyncChange(operation="create", object_type=obj_type, object_guid=guid))
                    imported_count += 1
                else:
                    # None: none of its text fits the target's writing
                    # systems and nothing relies on it (#939). Logged at
                    # WARNING by create_object; not an error.
                    skipped.add(guid)
                    result.skip()

            except Exception as e:
                logger.error(f"Failed to import {guid}: {e}")
                result.add_error(SyncError(operation="create", object_guid=guid, error_message=str(e)))

        return imported_count

    def _needed_by_others(self, graph: DependencyGraph, guid: str, cache: dict) -> bool:
        """
        True if other objects being imported rely on ``guid`` (#939).

        That is: another imported object references it, or it owns an
        imported child that will get real text in the target (or is itself
        needed). create_object then keeps the object, with the ``***``
        placeholder, even when none of its own text fits the target's
        writing systems; otherwise it is skipped.
        """
        if guid in cache:
            return cache[guid]
        cache[guid] = False  # guard against cycles
        needed = False
        for dep_guid in graph.nodes[guid].dependents:
            dep = graph.nodes.get(dep_guid)
            if dep is None or dep.obj is None:
                continue
            if dep.dependency_types.get(guid) != DependencyType.OWNERSHIP:
                needed = True  # referenced by something being imported
                break
            if self._has_placeable_text(dep) or self._needed_by_others(graph, dep_guid, cache):
                needed = True
                break
        cache[guid] = needed
        return needed

    def _has_placeable_text(self, node: Any) -> bool:
        """Whether create_object would give ``node`` real text in the target."""
        try:
            target_ops = self._get_operations(self.target_project, node.object_type)
            source_ops = self._get_operations(self.source_project, node.object_type)
            return self.merger.has_placeable_text(target_ops, node.obj, source_ops)
        except Exception as e:
            # Cannot tell: keep the owner rather than strand the child.
            logger.debug(f"Could not check text of {node.guid}: {e}")
            return True

    @staticmethod
    def _source_owner(graph: DependencyGraph, node: Any, strategy: Any) -> Optional[Any]:
        """
        The source object that owns ``node``, or None if it should be created unowned.

        The OWNERSHIP edge in the dependency graph is authoritative. Without
        one (a sense imported as a root object, or by ``import_related``),
        fall back to the LCM ``Owner``. For types that are only sometimes
        owned (POS, semantic domains), an ``Owner`` of another class -- the
        owning possibility list of a top-level item -- means no parent.
        """
        for dep_guid, dep_type in node.dependency_types.items():
            if dep_type == DependencyType.OWNERSHIP:
                owner_node = graph.nodes.get(dep_guid)
                if owner_node is not None and owner_node.obj is not None:
                    return owner_node.obj

        if strategy.owner == OWNER_NONE:
            return None
        owner = getattr(node.obj, "Owner", None)
        if owner is None:
            return None
        owner = cast_to_concrete(owner)  # Owner is typed ICmObject
        if strategy.owner == OWNER_OPTIONAL and getattr(owner, "ClassName", None) not in strategy.owner_classes:
            return None
        return owner

    @staticmethod
    def _is_lexeme_form(source_obj: Any, source_owner: Optional[Any]) -> bool:
        """True if ``source_obj`` is its owning entry's LexemeFormOA."""
        lexeme_form = getattr(source_owner, "LexemeFormOA", None) if source_owner is not None else None
        if lexeme_form is None or not hasattr(lexeme_form, "Guid"):
            return False
        return str(lexeme_form.Guid) == str(source_obj.Guid)

    def _validate_all(
        self, graph: DependencyGraph, import_order: List[tuple], progress_callback: Optional[Callable[[str], None]]
    ) -> List[ValidationResult]:
        """Validate all objects in import order."""
        validation_issues = []

        for idx, (guid, obj_type) in enumerate(import_order):
            node = graph.nodes.get(guid)
            if node is None or node.obj is None:
                continue

            # Validate
            validation = self.validator.validate_before_create(node.obj, self.source_project, obj_type)

            if validation.has_critical:
                validation_issues.append(validation)
                logger.warning(f"Validation failed for {guid}:")
                logger.warning(validation.detailed_report())

        if validation_issues and progress_callback:
            progress_callback(f"Validation found {len(validation_issues)} objects with critical issues")

        return validation_issues

    def _merge_graphs(self, target: DependencyGraph, source: DependencyGraph):
        """Merge source graph into target graph."""
        # Add all nodes
        for guid, node in source.nodes.items():
            if guid not in target:
                target.add_object(guid, node.object_type, node.obj)

        # Add all dependencies
        for guid, node in source.nodes.items():
            for dep_guid in node.dependencies:
                dep_type = node.dependency_types[dep_guid]
                target.add_dependency(guid, dep_guid, dep_type)

    def _break_cycles_and_sort(self, graph: DependencyGraph) -> List[tuple]:
        """Break cycles at weakest links and return topological sort."""
        from .dependency_graph import DependencyType

        # Find all cycles
        cycles = graph.detect_cycles()

        while cycles:
            # Break the first cycle at a CROSS_REFERENCE link (weakest)
            cycle = cycles[0]

            # Find a cross-reference link to break
            broken = False
            for i in range(len(cycle) - 1):
                from_guid = cycle[i]
                to_guid = cycle[i + 1]

                if from_guid in graph.nodes:
                    node = graph.nodes[from_guid]
                    if to_guid in node.dependency_types:
                        dep_type = node.dependency_types[to_guid]
                        if dep_type == DependencyType.CROSS_REFERENCE:
                            # Break this link
                            graph.remove_dependency(from_guid, to_guid)
                            logger.info(f"Broke cycle at {from_guid} -> {to_guid}")
                            broken = True
                            break

            if not broken:
                # No cross-reference found, break at any REFERENCE
                for i in range(len(cycle) - 1):
                    from_guid = cycle[i]
                    to_guid = cycle[i + 1]

                    if from_guid in graph.nodes:
                        node = graph.nodes[from_guid]
                        if to_guid in node.dependency_types:
                            dep_type = node.dependency_types[to_guid]
                            if dep_type == DependencyType.REFERENCE:
                                graph.remove_dependency(from_guid, to_guid)
                                logger.info(f"Broke cycle at {from_guid} -> {to_guid}")
                                broken = True
                                break

            if not broken:
                # Last resort: break first link
                graph.remove_dependency(cycle[0], cycle[1])
                logger.warning(f"Broke cycle at ownership link {cycle[0]} -> {cycle[1]}")

            # Re-detect cycles
            cycles = graph.detect_cycles()

        # Now get topological sort
        return graph.get_import_order()

    def _find_referring_objects(self, guid: str, object_type: str) -> List[Any]:
        """Find all objects of given type that reference the specified object."""
        referring = []

        try:
            ops = self._get_operations(self.source_project, object_type)
            all_objects = ops.GetAll()

            for obj in all_objects:
                # Check if this object references the target GUID
                if self._object_references(obj, guid, object_type):
                    referring.append(obj)

        except Exception as e:
            logger.error(f"Error finding referring objects: {e}")

        return referring

    def _object_references(self, obj: Any, target_guid: str, object_type: str) -> bool:
        """Check if object references target GUID."""
        # Get all referenced objects
        referenced = self.resolver.get_referenced_objects(obj, object_type)

        for ref_obj, ref_type in referenced:
            ref_guid = str(ref_obj.Guid)
            if ref_guid == target_guid:
                return True

        return False

    def _get_operations(self, project: Any, object_type: str) -> Any:
        """
        Get operations class for object type.

        ``object_type`` may be an LCM class name from the dependency graph
        (``LexSense``) or a FLExProject accessor name (``Senses``).
        """
        accessor = LCM_TYPE_TO_ACCESSOR.get(object_type, object_type)
        if not hasattr(project, accessor):
            raise AttributeError(f"Project does not have operations for {object_type}")
        return getattr(project, accessor)

    @staticmethod
    def _lookup(project: Any, guid: str) -> Optional[Any]:
        """
        Resolve a GUID to an object, or None if the project does not have it.

        FLExProject.Object() raises FP_ParameterError for an unknown GUID
        rather than returning None (verified live), so both outcomes are
        mapped to None here.

        Object() returns a bare ICmObject (verified live), on which
        DependencyResolver's hasattr(obj, "SensesOS") is False: the owned
        tree was never discovered and an entry imported without its senses,
        reporting no error. The result is cast to its concrete interface.
        """
        try:
            obj = project.Object(guid)
        except FP_ParameterError:
            return None
        return cast_to_concrete(obj) if obj is not None else None

    def _lookup_in_target(self, guid: str) -> Optional[Any]:
        """The target object with this GUID, or None."""
        try:
            return self._lookup(self.target_project, guid)
        except Exception:
            return None

    def _exists_in_target(self, guid: str) -> bool:
        """Check if object exists in target project."""
        return self._lookup_in_target(guid) is not None
