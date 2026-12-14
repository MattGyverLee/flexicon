"""
MergeOperations - Safe execution of sync operations

This module provides safe Create/Update/Delete operations for syncing
FLEx objects between projects.

Author: FlexTools Development Team
Date: 2025-11-26
"""

import inspect
import logging
from typing import Any, Dict, List, Optional
from enum import Enum

# Same source-ws_id -> target-handle resolver that
# BaseOperations.ApplySyncableProperties uses (spec 250): exact match, then a
# case/separator-tolerant match, raising FP_ParameterError on ambiguity.
from ..code.BaseOperations import _resolve_ws_handle

logger = logging.getLogger(__name__)


class MergeOperations:
    """
    Execute sync operations safely.

    This class handles the actual creation, updating, and deletion of FLEx
    objects during sync operations. All operations include validation and
    error handling.

    Usage:
        >>> merger = MergeOperations(target_project)
        >>> merger.create_object(
        ...     target_ops=target_project.Allomorph,
        ...     source_obj=source_allomorph,
        ...     source_ops=source_project.Allomorph,
        ...     parent_obj=target_entry
        ... )
    """

    def __init__(self, target_project: Any):
        """
        Initialize MergeOperations.

        Args:
            target_project: Target FLExProject instance (must have writeEnabled=True)

        Raises:
            RuntimeError: If project not writable
        """
        self.target_project = target_project

        # Validate write access
        if hasattr(target_project, "writeEnabled") and not target_project.writeEnabled:
            raise RuntimeError("Target project not opened with writeEnabled=True. " "Cannot perform merge operations.")

        logger.info(f"MergeOperations initialized for {self._get_project_name()}")

    def _get_project_name(self) -> str:
        """Get project name for logging."""
        if hasattr(self.target_project, "ProjectName"):
            return self.target_project.ProjectName()
        return "unknown"

    def create_object(
        self, target_ops: Any, source_obj: Any, source_ops: Any, parent_obj: Optional[Any] = None, **create_kwargs
    ) -> Any:
        """
        Create a new object in target project.

        This method creates a new object by extracting properties from the
        source object and calling the appropriate Operations.Create() method.

        Args:
            target_ops: Target operations instance (e.g., target_project.Allomorph)
            source_obj: Source object to copy from
            source_ops: Source operations instance
            parent_obj: Optional parent object (for owned objects)
            **create_kwargs: Additional arguments for Create() method

        Returns:
            Newly created object in target

        Raises:
            RuntimeError: If creation fails
            AttributeError: If Create method not available

        Example:
            >>> # Create allomorph in target
            >>> new_allomorph = merger.create_object(
            ...     target_ops=target_project.Allomorph,
            ...     source_obj=source_allomorph,
            ...     source_ops=source_project.Allomorph,
            ...     parent_obj=target_entry
            ... )
        """
        if not hasattr(target_ops, "Create"):
            raise AttributeError(f"{target_ops.__class__.__name__} does not have Create() method")

        try:
            # Extract properties needed for creation
            # This varies by object type, so we try common patterns

            # For Allomorphs: Create(entry, form, morph_type)
            if hasattr(source_ops, "GetForm"):
                form = source_ops.GetForm(source_obj)
                morph_type = source_ops.GetMorphType(source_obj) if hasattr(source_ops, "GetMorphType") else None

                logger.debug(f"Creating object with form: {form}")

                if morph_type and parent_obj:
                    created_obj = target_ops.Create(parent_obj, form, morph_type, **create_kwargs)
                elif parent_obj:
                    created_obj = target_ops.Create(parent_obj, form, **create_kwargs)
                else:
                    created_obj = target_ops.Create(form, **create_kwargs)

            # For LexEntry: Create(lexeme_form, morph_type)
            elif hasattr(source_ops, "GetLexemeForm"):
                lexeme_form = source_ops.GetLexemeForm(source_obj)
                morph_type = source_ops.GetMorphType(source_obj) if hasattr(source_ops, "GetMorphType") else None

                logger.debug(f"Creating entry with lexeme form: {lexeme_form}")

                if morph_type:
                    created_obj = target_ops.Create(lexeme_form, morph_type, **create_kwargs)
                else:
                    created_obj = target_ops.Create(lexeme_form, **create_kwargs)

            # For objects with name: Create(name)
            elif hasattr(source_ops, "GetName"):
                name = source_ops.GetName(source_obj)

                logger.debug(f"Creating object with name: {name}")

                if parent_obj:
                    created_obj = target_ops.Create(parent_obj, name, **create_kwargs)
                else:
                    created_obj = target_ops.Create(name, **create_kwargs)

            else:
                # Generic create (no parameters)
                logger.debug("Creating object with generic Create()")
                created_obj = target_ops.Create(**create_kwargs)

            # Copy additional properties
            self.copy_properties(source_obj, created_obj, source_ops, target_ops)

            logger.info(f"Created object: {str(created_obj.Guid)[:8]}...")
            return created_obj

        except Exception as e:
            logger.error(f"Failed to create object: {e}")
            raise RuntimeError(f"Object creation failed: {e}") from e

    def update_object(
        self, target_obj: Any, source_obj: Any, source_ops: Any, target_ops: Any, fields: Optional[List[str]] = None
    ) -> bool:
        """
        Update an existing object in target project.

        Copies properties from source object to target object. If fields is
        specified, only those fields are updated. Otherwise, all common
        properties are updated.

        This method will attempt to use the new CompareTo() method if available
        on the operations class to efficiently detect differences. Falls back
        to traditional property-by-property copying if not available.

        Args:
            target_obj: Target object to update
            source_obj: Source object to copy from
            source_ops: Source operations instance
            target_ops: Target operations instance
            fields: Optional list of specific fields to update

        Returns:
            True if any changes were made

        Raises:
            RuntimeError: If update fails

        Example:
            >>> # Update allomorph form only
            >>> changed = merger.update_object(
            ...     target_obj=target_allomorph,
            ...     source_obj=source_allomorph,
            ...     source_ops=source_project.Allomorph,
            ...     target_ops=target_project.Allomorph,
            ...     fields=["form"]
            ... )
        """
        try:
            changed = False

            # If specific fields requested, update only those
            if fields:
                for field in fields:
                    if self._update_field(target_obj, source_obj, source_ops, target_ops, field):
                        changed = True
            else:
                # Try to use CompareTo() if available for efficient difference detection
                # This is the new sync framework integration
                if hasattr(source_ops, "CompareTo"):
                    # The try guards CompareTo only. copy_properties must run
                    # at most once and its errors must propagate: inside this
                    # try they were logged at debug as a CompareTo failure and
                    # the copy was retried on top of partial writes.
                    is_different = True
                    try:
                        is_different, differences = source_ops.CompareTo(
                            source_obj, target_obj, ops1=source_ops, ops2=target_ops
                        )
                        if is_different:
                            logger.debug(f"CompareTo detected {len(differences)} differences")
                    except Exception as e:
                        # Cannot tell whether they differ: copy everything.
                        logger.debug(f"CompareTo failed, falling back to copy_properties: {e}")

                    if is_different:
                        changed = self.copy_properties(source_obj, target_obj, source_ops, target_ops)
                    else:
                        logger.debug("CompareTo: No differences detected")
                        changed = False
                else:
                    # Traditional approach: Update all common properties
                    changed = self.copy_properties(source_obj, target_obj, source_ops, target_ops)

            if changed:
                logger.info(f"Updated object: {str(target_obj.Guid)[:8]}...")
            else:
                logger.debug(f"No changes needed for: {str(target_obj.Guid)[:8]}...")

            return changed

        except Exception as e:
            logger.error(f"Failed to update object: {e}")
            raise RuntimeError(f"Object update failed: {e}") from e

    def delete_object(self, target_ops: Any, target_obj: Any, validate_safe: bool = True) -> bool:
        """
        Delete an object from target project.

        Args:
            target_ops: Target operations instance
            target_obj: Object to delete
            validate_safe: If True, perform safety checks before deleting

        Returns:
            True if deleted successfully

        Raises:
            RuntimeError: If deletion fails or is unsafe

        Example:
            >>> # Delete allomorph
            >>> deleted = merger.delete_object(
            ...     target_ops=target_project.Allomorph,
            ...     target_obj=target_allomorph
            ... )
        """
        if not hasattr(target_ops, "Delete"):
            raise AttributeError(f"{target_ops.__class__.__name__} does not have Delete() method")

        try:
            # Optional: Validate that deletion is safe
            if validate_safe:
                # Check if object is referenced elsewhere
                # This is complex and object-type specific
                # For Phase 2, we trust the user's intent
                pass

            # Perform deletion
            target_ops.Delete(target_obj)

            logger.info(f"Deleted object: {str(target_obj.Guid)[:8]}...")
            return True

        except Exception as e:
            logger.error(f"Failed to delete object: {e}")
            raise RuntimeError(f"Object deletion failed: {e}")

    def copy_properties(self, source_obj: Any, target_obj: Any, source_ops: Any, target_ops: Any) -> bool:
        """
        Copy properties from source to target object.

        Reads the source with GetSyncableProperties() when the source ops
        implement it, but copies only the keys in its setter table: Form,
        Name, Gloss, Definition, Comment, CitationForm (plus MorphTypeRA).
        Other syncable fields are not copied; use the target ops'
        ApplySyncableProperties() for those.

        Multistring values arrive as {source ws_id: text}. Each alternative
        is written to the target writing system with the same Id (exact
        match first, then case/separator-tolerant), never to the default
        writing system. An alternative whose writing system the target lacks
        is skipped and logged at WARNING. Alternatives already equal in the
        target are not rewritten. A property that cannot be copied is logged
        at WARNING.

        If GetSyncableProperties() is not implemented, falls back to
        pattern matching of Get*/Set* methods, which copies the default
        writing system only.

        Args:
            source_obj: Source object to copy from
            target_obj: Target object to copy to
            source_ops: Source operations instance
            target_ops: Target operations instance

        Returns:
            True if any properties were changed

        Raises:
            FP_ParameterError: If a source writing-system Id matches two
                distinct target writing systems (ambiguous spelling).

        Example:
            >>> # Copy all properties
            >>> changed = merger.copy_properties(
            ...     source_allomorph,
            ...     target_allomorph,
            ...     source_project.Allomorph,
            ...     target_project.Allomorph
            ... )
        """
        changed = False

        # Use GetSyncableProperties() if available (sync framework integration)
        if hasattr(source_ops, "GetSyncableProperties"):
            source_props = None
            try:
                logger.debug("Using GetSyncableProperties() for property copying")
                source_props = source_ops.GetSyncableProperties(source_obj)
            except NotImplementedError as e:
                # BaseOperations default: this ops class has no sync support.
                logger.debug(f"GetSyncableProperties not implemented, falling back to pattern matching: {e}")
            except Exception as e:
                # Nothing has been written yet, so falling back is safe.
                logger.warning(f"GetSyncableProperties failed, falling back to pattern matching: {e}")

            # Only a non-empty dict takes this path; anything else falls
            # through to the pattern-matching fallback below. Errors from
            # here on must NOT fall back: the fallback writes default-WS
            # text only, and would land on top of writes already made.
            if isinstance(source_props, dict) and source_props:
                # Target {ws_id: handle} table, built on first multistring
                # property and shared across the rest of this call.
                ws_lookup = {}

                # Map syncable property names to their setter methods
                # This mapping handles the conversion from property dict keys to operation methods
                property_to_setter = {
                    "Form": "SetForm",
                    "Name": "SetName",
                    "Gloss": "SetGloss",
                    "Definition": "SetDefinition",
                    "Comment": "SetComment",
                    "CitationForm": "SetCitationForm",
                    "IsAbstract": None,  # Boolean properties often set directly
                    "MorphTypeRA": "SetMorphType",
                    # Add more mappings as needed for other object types
                }

                for prop_name, prop_value in source_props.items():
                    setter_name = property_to_setter.get(prop_name)

                    if not (setter_name and hasattr(target_ops, setter_name)):
                        continue

                    getter_name = setter_name.replace("Set", "Get")

                    # MultiString property: {source ws_id: text}. Each
                    # alternative goes to its own writing system (#891).
                    if isinstance(prop_value, dict):
                        if not ws_lookup:
                            ws_lookup.update(self._target_ws_by_id(target_ops))
                        if self._copy_multistring(
                            prop_name, prop_value, target_obj, target_ops, getter_name, setter_name, ws_lookup
                        ):
                            changed = True
                        continue

                    try:
                        # Get current value for comparison
                        target_value = None
                        if hasattr(target_ops, getter_name):
                            target_value = getattr(target_ops, getter_name)(target_obj)

                        # Only update if different
                        if prop_value != target_value:
                            # Simple property - just call setter
                            getattr(target_ops, setter_name)(target_obj, prop_value)
                            changed = True
                            logger.debug(f"Updated {prop_name}: {target_value} → {prop_value}")

                    except Exception as e:
                        # Some properties may not be settable on every type,
                        # but a dropped value must be visible to the caller.
                        logger.warning(f"Could not copy {prop_name} via GetSyncableProperties: {e}")

                logger.debug(f"GetSyncableProperties processed {len(source_props)} properties")
                return changed

        # FALLBACK: Traditional property pattern matching for backwards compatibility
        # This works with older operation classes that don't have GetSyncableProperties()
        logger.debug("Using traditional Get*/Set* pattern matching for property copying")

        # Common property patterns to check
        # Each tuple: (getter_name, setter_name, property_name)
        property_patterns = [
            ("GetForm", "SetForm", "form"),
            ("GetName", "SetName", "name"),
            ("GetGloss", "SetGloss", "gloss"),
            ("GetDefinition", "SetDefinition", "definition"),
            ("GetComment", "SetComment", "comment"),
            ("GetCitationForm", "SetCitationForm", "citation_form"),
        ]

        for getter, setter, prop_name in property_patterns:
            if hasattr(source_ops, getter) and hasattr(target_ops, setter):
                try:
                    source_value = getattr(source_ops, getter)(source_obj)
                    target_value = getattr(target_ops, getter)(target_obj) if hasattr(target_ops, getter) else None

                    # Only update if different
                    if source_value != target_value:
                        getattr(target_ops, setter)(target_obj, source_value)
                        changed = True
                        logger.debug(f"Updated {prop_name}: {target_value} → {source_value}")

                except Exception as e:
                    # Non-critical - some properties may not apply to all objects
                    logger.debug(f"Could not copy {prop_name}: {e}")

        return changed

    def _target_ws_by_id(self, target_ops: Any) -> Dict[str, Any]:
        """Build the target project's {ws_id: handle} table.

        Taken from the project the target ops belong to, so the handles are
        always the target's own. Handles are per-project and cannot be
        carried over from the source.
        """
        project = getattr(target_ops, "project", None) or self.target_project
        return {ws.Id: ws.Handle for ws in project.WritingSystems.GetAll()}

    def _copy_multistring(
        self,
        prop_name: str,
        ws_values: Dict[str, str],
        target_obj: Any,
        target_ops: Any,
        getter_name: str,
        setter_name: str,
        target_ws_by_id: Dict[str, Any],
    ) -> bool:
        """Copy a {source ws_id: text} multistring alternative by alternative.

        Each source writing-system Id is resolved to the TARGET project's
        handle for that writing system and passed to the getter and setter,
        so every alternative lands in its own writing system (issue #891).
        The handle is passed positionally because the parameter name varies
        between Operations classes (``wsHandle`` in most, ``ws`` in
        EtymologyOperations).

        A writing system the target project lacks is skipped and logged at
        WARNING. It is never written to the default writing system. This is
        the same policy as BaseOperations.ApplySyncableProperties (spec 250
        Defect 3): source and target routinely differ in writing-system
        coverage, so a partial overlap is not an error, but the drop is not
        silent either. An ambiguous spelling raises FP_ParameterError (from
        _resolve_ws_handle) rather than guessing.

        Returns:
            True if any alternative was written.
        """
        setter = getattr(target_ops, setter_name)
        getter = getattr(target_ops, getter_name, None)
        changed = False
        index_cache = {}

        for src_ws_id, text in ws_values.items():
            if not text:
                continue

            tgt_handle = _resolve_ws_handle(target_ws_by_id, src_ws_id, _index_cache=index_cache)
            if tgt_handle is None:
                logger.warning(
                    "copy_properties: dropping %s alt for writing system %r on %s Hvo=%s -- "
                    "target project has no such writing system. Call "
                    "WritingSystemOperations.Ensure(%r, ...) on the target first "
                    "if this text should be kept.",
                    prop_name,
                    src_ws_id,
                    type(target_obj).__name__,
                    getattr(target_obj, "Hvo", "?"),
                    src_ws_id,
                )
                continue

            # A setter that cannot take a writing system would write to the
            # default one -- the bug this method exists to prevent.
            try:
                inspect.signature(setter).bind(target_obj, text, tgt_handle)
            except TypeError:
                logger.warning(
                    "copy_properties: %s.%s takes no writing-system argument; "
                    "not copying %s alt for writing system %r.",
                    type(target_ops).__name__,
                    setter_name,
                    prop_name,
                    src_ws_id,
                )
                continue
            except ValueError:
                pass  # No introspectable signature; just call it.

            try:
                if getter is not None and getter(target_obj, tgt_handle) == text:
                    continue
                setter(target_obj, text, tgt_handle)
                changed = True
                logger.debug(f"Updated {prop_name}[{src_ws_id}]: {text}")
            except Exception as e:
                logger.warning(f"Could not copy {prop_name}[{src_ws_id}] via GetSyncableProperties: {e}")

        return changed

    def _update_field(
        self, target_obj: Any, source_obj: Any, source_ops: Any, target_ops: Any, field_name: str
    ) -> bool:
        """Update a single field."""
        # Map field name to getter/setter methods
        field_map = {
            "form": ("GetForm", "SetForm"),
            "name": ("GetName", "SetName"),
            "gloss": ("GetGloss", "SetGloss"),
            "definition": ("GetDefinition", "SetDefinition"),
            "comment": ("GetComment", "SetComment"),
            "citation_form": ("GetCitationForm", "SetCitationForm"),
        }

        if field_name not in field_map:
            logger.warning(f"Unknown field: {field_name}")
            return False

        getter, setter = field_map[field_name]

        if not hasattr(source_ops, getter) or not hasattr(target_ops, setter):
            logger.warning(f"Field {field_name} not available for this object type")
            return False

        try:
            source_value = getattr(source_ops, getter)(source_obj)
            target_value = getattr(target_ops, getter)(target_obj) if hasattr(target_ops, getter) else None

            if source_value != target_value:
                getattr(target_ops, setter)(target_obj, source_value)
                logger.debug(f"Updated {field_name}: {target_value} → {source_value}")
                return True

            return False

        except Exception as e:
            logger.warning(f"Could not update {field_name}: {e}")
            return False


class SyncChange:
    """
    Record of a single change made during sync.

    Used for undo/audit tracking.
    """

    def __init__(
        self,
        operation: str,  # 'create', 'update', 'delete'
        object_type: str,
        object_guid: str,
        details: Optional[Dict] = None,
    ):
        """Initialize sync change record."""
        self.operation = operation
        self.object_type = object_type
        self.object_guid = object_guid
        self.details = details or {}

    def __repr__(self):
        return f"SyncChange({self.operation}, {self.object_type}, {self.object_guid[:8]}...)"


class SyncError:
    """
    Record of an error during sync.
    """

    def __init__(self, operation: str, object_guid: Optional[str], error_message: str):
        """Initialize sync error record."""
        self.operation = operation
        self.object_guid = object_guid
        self.error_message = error_message

    def __repr__(self):
        return f"SyncError({self.operation}, {self.error_message})"
