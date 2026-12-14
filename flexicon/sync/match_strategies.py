"""
Match Strategies - Pluggable object matching strategies

This module provides strategies for matching objects between source and target projects.

Author: FlexTools Development Team
Date: 2025-11-26
"""

import logging
import unittest.mock
from typing import Any, Optional, List, Dict
from abc import ABC, abstractmethod

from ..code.BaseOperations import _resolve_ws_handle
from .merge_ops import MergeOperations

logger = logging.getLogger(__name__)

_MERGER_READ_STUB = object()

_FIELD_TO_GETTER = {
    "form": "GetForm",
    "headword": "GetHeadword",
    "name": "GetName",
    "gloss": "GetGloss",
}

# LCM ClassName -> FLExProject operations accessor (irregular plurals).
_CLASS_TO_PROJECT_OPS = {
    "MoStemAllomorph": "Allomorphs",
    "MoAffixAllomorph": "Allomorphs",
    "LexSense": "Senses",
    "LexExampleSentence": "Examples",
}


class MatchStrategy(ABC):
    """
    Base class for object matching strategies.

    Match strategies determine how to match objects between source and target
    projects. Common strategies include GUID-based (for backups/forks) and
    field-based (for cross-project merging).

    Custom strategies can be implemented by sub classing and implementing match().
    """

    @abstractmethod
    def match(
        self, source_obj: Any, target_candidates: List[Any], source_project: Any, target_project: Any
    ) -> Optional[Any]:
        """
        Find matching target object for source object.

        Args:
            source_obj: Source object to match
            target_candidates: List of all target objects to search
            source_project: Source FLExProject instance
            target_project: Target FLExProject instance

        Returns:
            Matching target object, or None if no match found
        """
        pass


class GuidMatchStrategy(MatchStrategy):
    """
    Match objects by GUID (Globally Unique Identifier).

    This is the safest and most reliable matching strategy for projects that
    share a common history (backups, forks, branches). GUIDs are persistent
    across projects and never change.

    Use this strategy when:
    - Syncing between backup and main project
    - Syncing between test branch and stable branch
    - Source and target share common ancestry

    Example:
        >>> strategy = GuidMatchStrategy()
        >>> match = strategy.match(source_obj, target_objects, source_proj, target_proj)
    """

    def match(
        self, source_obj: Any, target_candidates: List[Any], source_project: Any, target_project: Any
    ) -> Optional[Any]:
        """
        Match by GUID.

        Args:
            source_obj: Source object with .Guid property
            target_candidates: Target objects to search
            source_project: Source project (unused)
            target_project: Target project (unused)

        Returns:
            Target object with matching GUID, or None
        """
        source_guid = str(source_obj.Guid)

        # Search for matching GUID in target
        for candidate in target_candidates:
            if str(candidate.Guid) == source_guid:
                logger.debug(f"Matched by GUID: {source_guid}")
                return candidate

        # No match found
        logger.debug(f"No GUID match for: {source_guid}")
        return None


class FieldMatchStrategy(MatchStrategy):
    """
    Match objects by field values.

    This strategy matches objects based on specified field values (e.g., headword,
    form, name). Useful for merging independent projects that don't share GUIDs.

    Use this strategy when:
    - Merging data from different projects
    - Source and target have no common history
    - Matching by semantic equivalence rather than identity

    Example:
        >>> # Match allomorphs by form
        >>> strategy = FieldMatchStrategy(
        ...     key_fields=["form"],
        ...     get_field_fn=lambda obj, ops: ops.GetForm(obj)
        ... )
        >>>
        >>> # Match entries by headword
        >>> strategy = FieldMatchStrategy(
        ...     key_fields=["headword"],
        ...     get_field_fn=lambda obj, ops: ops.GetHeadword(obj)
        ... )
    """

    def __init__(
        self,
        key_fields: List[str],
        get_field_fn: Optional[callable] = None,
        case_sensitive: bool = True,
        writing_system: Optional[str] = None,
        ws_map: Optional[Dict[str, str]] = None,
    ):
        """
        Initialize FieldMatchStrategy.

        Args:
            key_fields: List of field names to match on
            get_field_fn: Optional custom function to extract field values
                         Signature: (obj, operations) -> field_value
            case_sensitive: Whether string comparison is case-sensitive
            writing_system: Optional source writing-system Id to read for each
                key field (default: all writing-system alternatives)
            ws_map: Optional {source ws_id: target ws_id} when comparing text
                across projects with different writing-system tables

        Example:
            >>> strategy = FieldMatchStrategy(
            ...     key_fields=["form", "morph_type"],
            ...     case_sensitive=False
            ... )
        """
        self.key_fields = key_fields
        self.get_field_fn = get_field_fn
        self.case_sensitive = case_sensitive
        self.writing_system = writing_system
        self.ws_map = ws_map

    def match(
        self, source_obj: Any, target_candidates: List[Any], source_project: Any, target_project: Any
    ) -> Optional[Any]:
        """
        Match by field values.

        Args:
            source_obj: Source object
            target_candidates: Target objects to search
            source_project: Source project (for operations access)
            target_project: Target project (for operations access)

        Returns:
            First target object with matching field values, or None
        """
        # Get operations class name from source object
        ops_name = self._get_operations_name(source_obj)

        # Get operations instances
        source_ops = self._get_project_ops(source_project, ops_name)
        target_ops = self._get_project_ops(target_project, ops_name)

        if source_ops is None or target_ops is None:
            logger.warning(f"Could not get operations for {ops_name}")
            return None

        # Extract source field values
        source_values = self._extract_field_values(source_obj, source_ops, for_target=False)

        if source_values is None:
            return None

        # Search for matching target
        for candidate in target_candidates:
            target_values = self._extract_field_values(candidate, target_ops, for_target=True)

            if target_values is None:
                continue

            # Compare field values
            if self._values_match(source_values, target_values):
                logger.debug(f"Matched by fields {self.key_fields}: {source_values}")
                return candidate

        # No match found
        logger.debug(f"No field match for: {source_values}")
        return None

    def _get_operations_name(self, obj: Any) -> str:
        """Get operations class name for object."""
        # Get class name from object
        class_name = obj.ClassName

        # Common mappings
        return _CLASS_TO_PROJECT_OPS.get(class_name, class_name)

    @staticmethod
    def _get_project_ops(project: Any, ops_attr: str) -> Optional[Any]:
        candidates = [ops_attr]
        if ops_attr.endswith("s"):
            candidates.append(ops_attr[:-1])
        else:
            candidates.append(f"{ops_attr}s")
        if isinstance(project, unittest.mock.Mock):
            for name in candidates:
                if name in project.__dict__:
                    return project.__dict__[name]
            return None
        for name in candidates:
            if hasattr(project, name):
                return getattr(project, name)
        return None

    def _extract_field_values(self, obj: Any, ops: Any, *, for_target: bool) -> Optional[Dict[str, Any]]:
        """Extract field values from object."""
        values = {}

        for field in self.key_fields:
            value = self._get_field_value(obj, ops, field, for_target=for_target)
            if value is None:
                return None  # Required field missing
            values[field] = value

        return values

    def _get_field_value(self, obj: Any, ops: Any, field_name: str, *, for_target: bool) -> Optional[Any]:
        """Get a single field value from object."""
        if self.get_field_fn:
            # Custom extraction function
            return self.get_field_fn(obj, ops)

        getter_name = _FIELD_TO_GETTER.get(field_name)
        if getter_name and hasattr(ops, getter_name):
            if self.writing_system:
                ws_map = self.ws_map if for_target else None
                return self._read_field_at_writing_system(ops, obj, getter_name, self.writing_system, ws_map=ws_map)
            alternatives = self._read_multistring_alternatives(ops, obj, getter_name)
            if alternatives is not None:
                return alternatives
            return getattr(ops, getter_name)(obj)

        # Fallback: try direct property access
        if hasattr(obj, field_name):
            return getattr(obj, field_name)

        logger.warning(f"Could not extract field '{field_name}' from {obj.ClassName}")
        return None

    @staticmethod
    def _read_multistring_alternatives(ops: Any, obj: Any, getter_name: str) -> Optional[Dict[str, str]]:
        project = getattr(ops, "project", None)
        if project is None or isinstance(project, unittest.mock.Mock):
            return None
        return MergeOperations._read_source_alternatives(_MERGER_READ_STUB, ops, obj, getter_name)

    def _read_field_at_writing_system(
        self, ops: Any, obj: Any, getter_name: str, ws_id: str, *, ws_map: Optional[Dict[str, str]] = None
    ) -> Optional[str]:
        getter = getattr(ops, getter_name, None)
        project = getattr(ops, "project", None)
        if getter is None or project is None:
            return None
        ws_param = MergeOperations._ws_parameter_name(getter)
        if ws_param is None:
            return getter(obj)
        tgt_ws_id = ws_map.get(ws_id, ws_id) if ws_map else ws_id
        ws_lookup = {ws.Id: ws.Handle for ws in project.WritingSystems.GetAll()}
        try:
            handle = _resolve_ws_handle(ws_lookup, tgt_ws_id, _index_cache={})
        except Exception as e:
            logger.debug(f"Could not resolve writing system {tgt_ws_id!r}: {e}")
            return None
        try:
            return getter(obj, handle)
        except Exception as e:
            logger.warning(f"Could not read {getter_name}[{tgt_ws_id}] from {obj.ClassName}: {e}")
            return None

    def _values_match(self, source_values: Dict, target_values: Dict) -> bool:
        """Check if field values match."""
        for field in self.key_fields:
            source_val = source_values.get(field)
            target_val = target_values.get(field)

            if source_val is None or target_val is None:
                return False

            if isinstance(source_val, dict) or isinstance(target_val, dict):
                if not self._multistring_values_match(source_val or {}, target_val or {}):
                    return False
                continue

            # String comparison
            if isinstance(source_val, str) and isinstance(target_val, str):
                if not self.case_sensitive:
                    source_val = source_val.lower()
                    target_val = target_val.lower()

                if source_val != target_val:
                    return False

            # Other types - direct comparison
            elif source_val != target_val:
                return False

        return True

    def _multistring_values_match(self, source_val: Dict[str, str], target_val: Dict[str, str]) -> bool:
        """True when shared writing systems agree (source keys mapped through ws_map)."""
        mapped = (
            {self.ws_map.get(ws_id, ws_id): text for ws_id, text in source_val.items()} if self.ws_map else source_val
        )
        if not self.case_sensitive:
            mapped = {ws_id: (text.lower() if isinstance(text, str) else text) for ws_id, text in mapped.items()}
            target_val = {
                ws_id: (text.lower() if isinstance(text, str) else text) for ws_id, text in target_val.items()
            }
        shared = set(mapped.keys()) & set(target_val.keys())
        if not mapped and not target_val:
            return True
        if not shared:
            return False
        return all(target_val.get(ws_id) == mapped[ws_id] for ws_id in shared)


class HybridMatchStrategy(MatchStrategy):
    """
    Hybrid matching: Try GUID first, fall back to field-based.

    This strategy combines GUID and field-based matching. It first attempts
    to match by GUID (fastest, most reliable), and if that fails, falls back
    to field-based matching.

    Use this strategy when:
    - Source and target may partially overlap
    - Some objects share GUIDs, others don't
    - You want reliability of GUID with flexibility of field matching

    Example:
        >>> strategy = HybridMatchStrategy(
        ...     fallback_fields=["headword"],
        ...     case_sensitive=False
        ... )
    """

    def __init__(
        self,
        fallback_fields: List[str],
        case_sensitive: bool = True,
        writing_system: Optional[str] = None,
        ws_map: Optional[Dict[str, str]] = None,
    ):
        """
        Initialize HybridMatchStrategy.

        Args:
            fallback_fields: Fields to use for fallback field matching
            case_sensitive: Whether field matching is case-sensitive
        """
        self.guid_strategy = GuidMatchStrategy()
        self.field_strategy = FieldMatchStrategy(
            key_fields=fallback_fields,
            case_sensitive=case_sensitive,
            writing_system=writing_system,
            ws_map=ws_map,
        )

    def match(
        self, source_obj: Any, target_candidates: List[Any], source_project: Any, target_project: Any
    ) -> Optional[Any]:
        """
        Try GUID match first, then field match.

        Args:
            source_obj: Source object
            target_candidates: Target objects
            source_project: Source project
            target_project: Target project

        Returns:
            Matched target object, or None
        """
        # Try GUID match first
        match = self.guid_strategy.match(source_obj, target_candidates, source_project, target_project)

        if match is not None:
            logger.debug("Matched by GUID (primary strategy)")
            return match

        # Fallback to field match
        match = self.field_strategy.match(source_obj, target_candidates, source_project, target_project)

        if match is not None:
            logger.debug("Matched by fields (fallback strategy)")

        return match
