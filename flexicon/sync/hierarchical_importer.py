"""
Hierarchical Importer - Phase 3.3

Import FLEx objects with full dependency resolution and hierarchical cascade.

Author: FlexTools Development Team
Date: 2025-11-27
"""

import inspect
import logging
from dataclasses import replace
from typing import Any, Dict, List, Optional, Callable, TYPE_CHECKING

if TYPE_CHECKING:
    from .engine import SyncEngine

from .dependency_graph import DependencyGraph, DependencyType, CircularDependencyError
from .dependency_resolver import DependencyResolver, DependencyConfig, is_import_data_error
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
from .engine import SyncEngine, SyncResult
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

# Source MSA class -> the MSAOperations method that makes the same kind of
# MSA on the target sense (#953). MoDerivAffMsa is handled separately (it
# names a From and a To part of speech).
_MSA_CREATORS = {
    "MoStemMsa": "CreateStem",
    "MoInflAffMsa": "CreateInflAff",
    "MoUnclassifiedAffixMsa": "CreateUnclassifiedAffix",
}
_MSA_POS_PROPS = ("PartOfSpeechRA", "FromPartOfSpeechRA", "ToPartOfSpeechRA")


class HierarchicalImporter:
    """
    Import FLEx objects with dependency resolution.

    Automatically discovers and imports all required dependencies,
    including owned objects (senses, examples) and referenced objects
    (POS, semantic domains).
    """

    def __init__(self, source_project: Any, target_project: Any, sync_engine: Optional["SyncEngine"] = None):
        """
        Initialize hierarchical importer.

        Args:
            source_project: Source FlexProject
            target_project: Target FlexProject (must be writeEnabled)
            sync_engine: :class:`~flexicon.sync.engine.SyncEngine` whose
                cumulative ``translation_guid_replacements`` map is updated
                after each import (#1046 / #1051). When omitted, a dedicated
                engine for this source/target pair is created; use
                ``importer.sync_engine`` for a later ``compare()`` on the
                same projects. Pass an existing engine to share remap state
                across import and sync steps.
        """
        self.source_project = source_project
        self.target_project = target_project
        self._sync_engine_owned = sync_engine is None
        self.sync_engine = (
            SyncEngine(source_project, target_project) if self._sync_engine_owned else sync_engine
        )

        # Check write access
        if hasattr(target_project, "writeEnabled") and not target_project.writeEnabled:
            raise RuntimeError("Target project must be opened with writeEnabled=True for import operations")

        # Initialize components
        self.resolver = DependencyResolver(source_project, target_project)
        self.validator = LinguisticValidator(target_project)
        self.merger = MergeOperations(target_project)

    def _finalize_translation_guid_replacements(self, result: SyncResult) -> Dict[str, str]:
        """Surface merger remaps on ``result`` and on ``sync_engine`` when set (#1046)."""
        run_replacements = self.merger.GetTranslationGuidReplacements()
        if not isinstance(run_replacements, dict):
            run_replacements = {}
        if run_replacements:
            self.sync_engine.translation_guid_replacements.update(run_replacements)
        result.translation_guid_replacements = dict(run_replacements)
        return result.translation_guid_replacements

    def import_with_dependencies(
        self,
        object_type: str,
        guids: List[str],
        config: Optional[DependencyConfig] = None,
        validate_references: bool = True,
        progress_callback: Optional[Callable[[str], None]] = None,
        dry_run: bool = False,
        ws_map: Optional[Dict[str, str]] = None,
    ) -> SyncResult:
        """
        Import objects with full dependency trees.

        Discovers all dependencies (owned objects, referenced objects)
        and imports them in correct order.

        Usage::

            importer = HierarchicalImporter(source_project, target_project)
            result = importer.import_with_dependencies("LexEntry", [str(entry.Guid)])

        Args:
            object_type: Type of root objects to import
            guids: List of GUIDs to import
            config: Dependency resolution configuration
            validate_references: Validate all objects before import
            progress_callback: Optional callback for progress updates
            dry_run: If True, preview without actually importing. Objects a
                real run would create are counted in
                ``result.num_would_create``.
            ws_map: Optional {source ws_id: target ws_id}; writing systems
                not in the map are matched by Id (#929).

        Returns:
            SyncResult with import details. Data errors (an object the
            target refuses, an unsupported type, an owner that is missing)
            are recorded per object in ``result.errors``.

        Raises:
            CircularDependencyError: If circular dependency detected
            ValidationError: If validation fails with critical issues
            Any programming error (TypeError, AttributeError, ...): these
                propagate instead of being recorded as import errors (#934).
        """
        result = SyncResult(object_type)

        if config is None:
            config = DependencyConfig()

        # "Is it in the target?" answers from an earlier run are stale: that
        # run may have created the object since (#973).
        self.resolver.clear_cache()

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

            import_order = self._plan_import(graph, config, validate_references, progress_callback, dry_run)

            # Import objects in order
            imported_count = self._import_objects(
                graph=graph,
                import_order=import_order,
                result=result,
                progress_callback=progress_callback,
                dry_run=dry_run,
                ws_map=ws_map,
            )

            if progress_callback:
                if dry_run:
                    progress_callback(f"Dry run complete: Would import {imported_count} objects")
                else:
                    progress_callback(f"Import complete: {imported_count} objects created")

        except Exception as e:
            # A data error outside any one object (reading the source while
            # resolving, say) is recorded. Programming errors propagate (#934).
            if not is_import_data_error(e):
                raise
            logger.error(f"Import failed: {e}")
            result.add_error(SyncError(operation="import", object_guid=None, error_message=str(e)))

        self._finalize_translation_guid_replacements(result)
        return result

    def import_related(
        self,
        object_type: str,
        guid: str,
        include_referring_objects: Optional[List[str]] = None,
        validate_references: bool = True,
        progress_callback: Optional[Callable[[str], None]] = None,
        dry_run: bool = False,
        config: Optional[DependencyConfig] = None,
        ws_map: Optional[Dict[str, str]] = None,
    ) -> SyncResult:
        """
        Import object and all objects that refer to it.

        Useful for importing a semantic domain with all entries that use it,
        or a POS with all senses that reference it.

        Usage::

            importer = HierarchicalImporter(source_project, target_project)
            result = importer.import_related(
                "CmSemanticDomain", str(domain.Guid), include_referring_objects=["LexSense"]
            )

        Args:
            object_type: Type of object to import
            guid: GUID of object
            include_referring_objects: List of object types to import if they refer to this
            validate_references: Validate all objects
            progress_callback: Optional callback for progress updates
            dry_run: If True, preview without importing
            config: Dependency resolution configuration for the referring
                objects (default: owned and referenced objects included).
                Its ``allow_cycles`` and ``validate_all`` apply to the whole
                import, as in ``import_with_dependencies``. The main object
                is always resolved without its owned objects.
            ws_map: Optional {source ws_id: target ws_id}; see
                ``import_with_dependencies``.

        Returns:
            SyncResult with import details
        """
        result = SyncResult(object_type)

        if config is None:
            config = DependencyConfig(include_owned=True, resolve_references=True)

        self.resolver.clear_cache()  # see import_with_dependencies (#973)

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
            main_config = replace(config, include_owned=False, resolve_references=True)
            graph = self.resolver.resolve_dependencies(obj, object_type, main_config)

            # Find objects that reference this one
            if include_referring_objects:
                for ref_type in include_referring_objects:
                    referring_objs = self._find_referring_objects(guid, ref_type)

                    if progress_callback:
                        progress_callback(f"Found {len(referring_objs)} {ref_type} objects")

                    for ref_obj in referring_objs:
                        ref_graph = self.resolver.resolve_dependencies(ref_obj, ref_type, config)
                        self._merge_graphs(graph, ref_graph)

            import_order = self._plan_import(graph, config, validate_references, progress_callback, dry_run)

            # Import objects
            imported_count = self._import_objects(
                graph=graph,
                import_order=import_order,
                result=result,
                progress_callback=progress_callback,
                dry_run=dry_run,
                ws_map=ws_map,
            )

            if progress_callback:
                if dry_run:
                    progress_callback(f"Dry run: Would import {imported_count} objects")
                else:
                    progress_callback(f"Imported {imported_count} objects")

        except Exception as e:
            if not is_import_data_error(e):
                raise
            logger.error(f"Import failed: {e}")
            result.add_error(SyncError(operation="import", object_guid=None, error_message=str(e)))

        self._finalize_translation_guid_replacements(result)
        return result

    def _plan_import(
        self,
        graph: DependencyGraph,
        config: DependencyConfig,
        validate_references: bool,
        progress_callback: Optional[Callable[[str], None]],
        dry_run: bool,
    ) -> List[tuple]:
        """
        Order the graph for import and validate it.

        Shared by import_with_dependencies and import_related, so both
        honour ``config.allow_cycles`` and ``config.validate_all`` (#927).

        Raises:
            CircularDependencyError: a cycle and ``config.allow_cycles`` is False
            ValidationError: critical validation issues (not raised on a dry run)
        """
        if progress_callback:
            progress_callback(f"Dependency graph: {len(graph)} objects")
        logger.info(graph.summary())

        cycles = graph.detect_cycles()
        if cycles and not config.allow_cycles:
            raise CircularDependencyError(cycles[0])
        import_order = self._break_cycles_and_sort(graph) if cycles else graph.get_import_order()

        if progress_callback:
            progress_callback(f"Import order determined: {len(import_order)} objects")

        if validate_references and config.validate_all:
            validation_issues = self._validate_all(graph, import_order, progress_callback)
            if validation_issues and not dry_run:
                consolidated = ValidationResult()
                for validation in validation_issues:
                    for issue in validation.issues:
                        consolidated.add_issue(issue)
                raise ValidationError(consolidated)

        return import_order

    def _import_objects(
        self,
        graph: DependencyGraph,
        import_order: List[tuple],
        result: SyncResult,
        progress_callback: Optional[Callable[[str], None]],
        dry_run: bool,
        ws_map: Optional[Dict[str, str]] = None,
    ) -> int:
        """
        Import objects in dependency order.

        Owned objects are created through their owner (issues #926/#932).
        Entries, senses, examples, parts of speech and semantic domains are
        created with their SOURCE GUID (#973), so a later run finds them in
        the target and does not create them again. Types whose LCM factory
        types whose Operations ``Create`` does not take ``guid`` mint a new
        one; ``target_by_guid`` maps each source GUID to its target
        object: what this run created, plus what already existed in the
        target under the same GUID. An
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
        created_senses = []  # (source GUID, source sense, target sense), for _link_senses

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

            try:
                target_ops = self._get_operations(self.target_project, obj_type)
                source_ops = self._get_operations(self.source_project, obj_type)
                strategy = create_strategy_for(target_ops)
                if strategy is None:
                    raise FP_ParameterError(f"Importing {obj_type} objects is not supported")

                if dry_run:
                    # Counted as "would create", not "skipped" (#934). An
                    # upper bound: owner and writing-system checks happen
                    # only on a real run.
                    result.would_create()
                    imported_count += 1
                    continue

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
                        self.merger.begin_per_object_translation_guid_capture(target_ops)
                        self.merger.copy_properties(
                            node.obj, lexeme_form, source_ops, target_ops, ws_map=ws_map
                        )
                        target_by_guid[guid] = lexeme_form
                        result.add_change(
                            SyncChange(
                                operation="create",
                                object_type=obj_type,
                                object_guid=guid,
                                details=self.merger.details_for_last_translation_guid_replacements(),
                            )
                        )
                        imported_count += 1
                        continue

                create_kwargs = {}
                if guid in owners_of_senses and obj_type == "LexEntry":
                    create_kwargs["create_blank_sense"] = False
                keep_guid = self._create_takes_guid(target_ops)
                if keep_guid:
                    create_kwargs["guid"] = guid  # #973

                created_obj = self.merger.create_object(
                    target_ops=target_ops,
                    source_obj=node.obj,
                    source_ops=source_ops,
                    parent_obj=parent_obj,
                    needed_by_others=self._needed_by_others(graph, guid, needed_cache),
                    ws_map=ws_map,
                    **create_kwargs,
                )

                if created_obj:
                    if keep_guid and str(created_obj.Guid).lower() != guid.lower():
                        logger.warning(
                            f"{obj_type} {guid} was created under a new GUID {created_obj.Guid}: "
                            "a later import run will not find it and will create it again"
                        )
                    target_by_guid[guid] = created_obj
                    result.add_change(
                        SyncChange(
                            operation="create",
                            object_type=obj_type,
                            object_guid=guid,
                            details=self.merger.details_for_last_translation_guid_replacements(),
                        )
                    )
                    imported_count += 1
                    if obj_type in ("LexSense", "Senses"):
                        created_senses.append((guid, node.obj, created_obj))
                else:
                    # None: none of its text fits the target's writing
                    # systems and nothing relies on it (#939). Logged at
                    # WARNING by create_object; not an error.
                    skipped.add(guid)
                    result.skip()

            except Exception as e:
                # This object's data could not be imported: record it and
                # carry on with the rest. Programming errors propagate (#934).
                if not is_import_data_error(e):
                    raise
                logger.error(f"Failed to import {guid}: {e}")
                result.add_error(SyncError(operation="create", object_guid=guid, error_message=str(e)))

        if created_senses:
            self._link_senses(created_senses, target_by_guid, result)

        return imported_count

    # ------------------------------------------------------------------
    # Re-linking references (#953)
    # ------------------------------------------------------------------

    def _link_senses(self, created_senses: List[tuple], target_by_guid: dict, result: SyncResult) -> None:
        """
        Point each sense this run created at its part of speech and semantic domains (#953).

        Runs after every object is created, so a reference imported later
        in the order (or across a broken cycle) is there. Each source
        reference is mapped to the target object made from it this run
        (``target_by_guid``) or, failing that, to the target object with the
        same GUID (shared lists such as the standard semantic domains, or an
        object an earlier run created with its source GUID, #973). A reference found in neither is
        left unset and logged at WARNING: with ``resolve_references=False``
        it was never imported.

        Grammatical info: a sense's part of speech lives on its MSA, which
        the ENTRY owns. The first imported sense that uses a source MSA gets
        a new MSA of the same class on its target entry, naming the mapped
        part(s) of speech; later senses that shared that source MSA share
        the new one too. Only the part of speech is carried over, not
        inflection class, slots or features. The MSA is not reported as a
        change of its own.

        A failure to link one sense is recorded as a "link" error for it;
        the sense itself stays imported.
        """
        senses_ops = self._get_operations(self.target_project, "LexSense")
        msa_by_source = {}  # source MSA GUID -> target MSA
        for guid, source_sense, target_sense in created_senses:
            try:
                self._link_grammatical_info(source_sense, target_sense, senses_ops, target_by_guid, msa_by_source)
                self._link_semantic_domains(source_sense, target_sense, senses_ops, target_by_guid)
            except Exception as e:
                if not is_import_data_error(e):
                    raise
                logger.error(f"Failed to link the references of sense {guid}: {e}")
                result.add_error(SyncError(operation="link", object_guid=guid, error_message=str(e)))

    def _target_for(self, source_ref: Any, target_by_guid: dict) -> Optional[Any]:
        """The target object for a source reference: made from it this run, or with its GUID."""
        guid = str(source_ref.Guid)
        found = target_by_guid.get(guid)
        return found if found is not None else self._lookup_in_target(guid)

    def _link_grammatical_info(
        self, source_sense: Any, target_sense: Any, senses_ops: Any, target_by_guid: dict, msa_by_source: dict
    ) -> None:
        source_msa = getattr(source_sense, "MorphoSyntaxAnalysisRA", None)
        if source_msa is None:
            return
        msa_guid = str(source_msa.Guid)
        if msa_guid in msa_by_source:
            senses_ops.SetGrammaticalInfo(target_sense, msa_by_source[msa_guid])
            return

        source_msa = cast_to_concrete(source_msa)  # typed IMoMorphSynAnalysis
        msa_class = getattr(source_msa, "ClassName", None)
        pos = {}
        for prop in _MSA_POS_PROPS:
            source_pos = getattr(source_msa, prop, None)
            if source_pos is None:
                continue
            target_pos = self._target_for(source_pos, target_by_guid)
            if target_pos is None:
                logger.warning(
                    f"Not setting the grammatical info of sense {source_sense.Guid}: its part of speech "
                    f"{source_pos.Guid} is not in the target and was not imported"
                )
                return
            pos[prop] = target_pos

        msa_ops = self.target_project.MSA
        if msa_class == "MoDerivAffMsa":
            if "FromPartOfSpeechRA" not in pos:
                logger.warning(
                    f"Not setting the grammatical info of sense {source_sense.Guid}: its derivational "
                    "MSA has no From part of speech, which the target MSA needs"
                )
                return
            target_msa = msa_ops.CreateDerivAff(
                target_sense, pos["FromPartOfSpeechRA"], to_pos=pos.get("ToPartOfSpeechRA")
            )
        elif msa_class in _MSA_CREATORS:
            target_msa = getattr(msa_ops, _MSA_CREATORS[msa_class])(target_sense, pos.get("PartOfSpeechRA"))
        else:
            logger.warning(
                f"Not setting the grammatical info of sense {source_sense.Guid}: "
                f"importing a {msa_class} is not supported"
            )
            return
        msa_by_source[msa_guid] = target_msa

    def _link_semantic_domains(self, source_sense: Any, target_sense: Any, senses_ops: Any, target_by_guid: dict) -> None:
        for source_domain in getattr(source_sense, "SemanticDomainsRC", None) or []:
            target_domain = self._target_for(source_domain, target_by_guid)
            if target_domain is None:
                logger.warning(
                    f"Not adding semantic domain {source_domain.Guid} to sense {source_sense.Guid}: "
                    "it is not in the target and was not imported"
                )
                continue
            senses_ops.AddSemanticDomain(target_sense, target_domain)  # skips one already there

    @staticmethod
    def _create_takes_guid(target_ops: Any) -> bool:
        """
        Whether ``target_ops.Create`` takes a ``guid`` keyword (#973).

        Read from the class that defines Create, as create_strategy_for
        does, so a subclass that overrides Create without ``guid``
        (GramCatOperations over POSOperations) is not given one.
        """
        func = None
        for cls in type.mro(target_ops.__class__):
            if "Create" in cls.__dict__:
                func = cls.__dict__["Create"]
                break
        while hasattr(func, "func"):  # @OperationsMethod descriptor
            func = func.func
        if func is None:
            return False
        try:
            params = inspect.signature(func).parameters
        except (TypeError, ValueError):
            return False
        param = params.get("guid")
        return param is not None and param.kind in (
            inspect.Parameter.POSITIONAL_OR_KEYWORD,
            inspect.Parameter.KEYWORD_ONLY,
        )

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
            if not is_import_data_error(e):
                raise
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
        """
        Validate all objects in import order.

        The validator is told what this run imports (#962): a reference to,
        or owner among, those objects is satisfied. Only objects the
        importer can create count; a MoMorphType node, say, has no import
        path, so a reference to one must already be in the target.
        """
        validation_issues = []
        importing = {
            g for g, n in graph.nodes.items() if n.obj is not None and n.object_type in LCM_TYPE_TO_ACCESSOR
        }

        for idx, (guid, obj_type) in enumerate(import_order):
            node = graph.nodes.get(guid)
            if node is None or node.obj is None:
                continue

            # Validate
            validation = self.validator.validate_before_create(
                node.obj, self.source_project, obj_type, importing_guids=importing
            )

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
        """
        Break cycles at their weakest links and return a topological sort.

        Each cycle loses one edge, chosen in order of preference: a
        CROSS_REFERENCE, then a REFERENCE, then (last resort) the first edge.
        """
        cycles = graph.detect_cycles()

        while cycles:
            edges = self._cycle_edges(cycles[0])
            edge = None
            for weakest in (DependencyType.CROSS_REFERENCE, DependencyType.REFERENCE):
                edge = next((e for e in edges if self._edge_type(graph, *e) == weakest), None)
                if edge is not None:
                    break
            if edge is None:
                edge = edges[0]
                logger.warning(f"Broke cycle at ownership link {edge[0]} -> {edge[1]}")
            else:
                logger.info(f"Broke cycle at {edge[0]} -> {edge[1]}")
            graph.remove_dependency(*edge)

            cycles = graph.detect_cycles()

        return graph.get_import_order()

    @staticmethod
    def _cycle_edges(cycle: List[str]) -> List[tuple]:
        """
        The edges of a cycle as (from_guid, to_guid) pairs.

        detect_cycles() returns a closed path ([a, b, a]); an open one
        ([a, b]) is closed here so the edge back to the start is not
        missed (#927).
        """
        path = list(cycle)
        if len(path) > 1 and path[0] != path[-1]:
            path.append(path[0])
        return list(zip(path, path[1:]))

    @staticmethod
    def _edge_type(graph: DependencyGraph, from_guid: str, to_guid: str) -> Optional[DependencyType]:
        node = graph.nodes.get(from_guid)
        return node.dependency_types.get(to_guid) if node is not None else None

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
            if not is_import_data_error(e):
                raise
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
            # A data condition (a type with no import path, e.g. a custom
            # MoMorphType), not a bug: FP_ParameterError is recorded per
            # object, where AttributeError would now propagate (#934).
            raise FP_ParameterError(f"Project does not have operations for {object_type}")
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
        """
        The target object with this GUID, or None.

        Only "no such GUID" (handled in _lookup) means None. Any other
        failure propagates: read as "not in target" it would create a
        duplicate (#934).
        """
        return self._lookup(self.target_project, guid)

    def _exists_in_target(self, guid: str) -> bool:
        """Check if object exists in target project."""
        return self._lookup_in_target(guid) is not None
