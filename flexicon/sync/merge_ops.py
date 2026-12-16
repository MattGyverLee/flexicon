"""
MergeOperations - Safe execution of sync operations

This module provides safe Create/Update/Delete operations for syncing
FLEx objects between projects.

Author: FlexTools Development Team
Date: 2025-11-26
"""

import contextlib
import inspect
import logging
import uuid
from typing import Any, Callable, Dict, List, Optional, Tuple
from enum import Enum

# Same source-ws_id -> target-handle resolver that
# BaseOperations.ApplySyncableProperties uses (spec 250): exact match, then a
# case/separator-tolerant match, raising FP_ParameterError on ambiguity.
from ..code.BaseOperations import _resolve_ws_handle
from ..code.exceptions import FP_ParameterError, FP_RuntimeError
from ..code.lcm_casting import cast_to_concrete

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Per-type Create() strategies (issues #926/#932)
# ---------------------------------------------------------------------------
#
# Each supported Operations class gets an explicit recipe for its Create()
# signature. Every argument is a plain value read from the SOURCE project
# (strings, names) -- never a source-project LCM object, which belongs to a
# different cache and cannot be attached to the target.

OWNER_NONE = "none"  # Create() takes no owner
OWNER_REQUIRED = "required"  # owned object: Create(owner, ...)
OWNER_OPTIONAL = "optional"  # Create(..., parent=owner) for sub-items only


class TextField:
    """A multistring field that Create() takes as text (issue #939).

    getter/setter are the Operations method names (both take a
    writing-system handle); label names the field in messages and is the
    key under which create_object passes the chosen text to ``build``.
    """

    def __init__(self, getter: str, setter: str, label: str):
        self.getter = getter
        self.setter = setter
        self.label = label


class CreateStrategy:
    """How to call one Operations class's Create() from a source object."""

    def __init__(
        self,
        owner: str,
        build: Callable,
        owner_classes: Tuple[str, ...] = (),
        text_fields: Tuple[TextField, ...] = (),
    ):
        """
        Args:
            owner: OWNER_NONE, OWNER_REQUIRED or OWNER_OPTIONAL.
            build: ``build(source_ops, source_obj, parent_obj, texts=None)
                -> (args, kwargs)``. ``texts`` maps a TextField label to the
                text create_object chose for it; a label not in ``texts`` is
                read from the source's default writing system.
            owner_classes: LCM class names that can own this type. For an
                OWNER_OPTIONAL type, a source owner of another class (the
                owning CmPossibilityList of a top-level POS, say) means
                "no parent".
            text_fields: The multistring fields Create() takes as text, the
                primary one first. create_object reads each per writing
                system, chooses what Create() gets, then copies every
                alternative to its own writing system (#939).
        """
        self.owner = owner
        self.build = build
        self.owner_classes = owner_classes
        self.text_fields = text_fields


def _text_or_none(value: Any) -> Optional[str]:
    """Empty multistring reads come back as ''; Create() wants None for 'unset'."""
    return value if value else None


def _morph_type_name(source_ops: Any, source_obj: Any) -> Optional[str]:
    """
    Name of the source object's morph type, or None.

    LexEntry.Create takes a morph type *name*, and the name is what lets
    Allomorphs.Create resolve the target project's own IMoMorphType.
    """
    morph_type = source_ops.GetMorphType(source_obj)
    if morph_type is None:
        return None
    namer = getattr(source_ops, "GetMorphTypeName", None)
    if namer is None:
        # AllomorphOperations has no namer; the LexEntry one reads any
        # IMoMorphType (the objects are shared, issue #583).
        namer = source_ops.project.LexEntry.GetMorphTypeName
    return _text_or_none(namer(morph_type))


def _required(value: Any, field: str, ops: Any) -> Any:
    """
    Reject an empty required value before Create() does.

    Every Create() below refuses an empty name / gloss / form. The getters
    read the default writing system, so a source object whose text is only
    in another writing system comes back as ''. Fail with a message that
    says which object and field, rather than Create()'s generic one.
    """
    if not value or (isinstance(value, str) and not value.strip()):
        raise FP_ParameterError(
            f"source object has no {field} in the default writing system; "
            f"{type(ops).__name__}.Create() needs a non-empty {field}"
        )
    return value


def _text(texts: Optional[Dict[str, str]], label: str, read: Callable, ops: Any) -> str:
    """The text create_object chose for ``label``, else the source's
    default-writing-system value (which must be non-empty)."""
    if texts and label in texts:
        return texts[label]
    return _required(read(), label, ops)


def _build_entry(ops, obj, parent, texts=None):
    lexeme_form = _text(texts, "lexeme form", lambda: ops.GetLexemeForm(obj), ops)
    return (lexeme_form, _morph_type_name(ops, obj)), {}


def _build_sense(ops, obj, parent, texts=None):
    return (parent, _text(texts, "gloss", lambda: ops.GetGloss(obj), ops)), {}


def _build_example(ops, obj, parent, texts=None):
    return (parent, _text(texts, "example text", lambda: ops.GetExample(obj), ops)), {}


def _build_allomorph(ops, obj, parent, texts=None):
    form = _text(texts, "form", lambda: ops.GetForm(obj), ops)
    return (parent, form), {"morphType": _morph_type_name(ops, obj)}


def _build_pronunciation(ops, obj, parent, texts=None):
    return (parent, _text(texts, "form", lambda: ops.GetForm(obj), ops)), {}


def _build_etymology(ops, obj, parent, texts=None):
    # Form and Gloss are optional here and would go to the default writing
    # system; copy_properties writes them per writing system afterwards (#939).
    return (parent,), {"source": _text_or_none(ops.GetSource(obj))}


def _build_pos(ops, obj, parent, texts=None):
    name = _text(texts, "name", lambda: ops.GetName(obj), ops)
    abbreviation = _text(texts, "abbreviation", lambda: ops.GetAbbreviation(obj), ops)
    return (name, abbreviation), {"parent": parent}


def _build_semantic_domain(ops, obj, parent, texts=None):
    name = _text(texts, "name", lambda: ops.GetName(obj), ops)
    return (name, _required(ops.GetNumber(obj), "number", ops)), {"parent": parent}


def _build_name_only(ops, obj, parent, texts=None):
    return (_text(texts, "name", lambda: ops.GetName(obj), ops),), {}


_NAME = TextField("GetName", "SetName", "name")
_FORM = TextField("GetForm", "SetForm", "form")


# Keyed by the name of the Operations class that DEFINES Create(). Looked
# up along the target ops' MRO to the first class with its own Create, so a
# subclass that overrides Create (GramCatOperations over POSOperations) is
# never given its parent's recipe, and create_autospec() stand-ins resolve.
CREATE_STRATEGIES: Dict[str, CreateStrategy] = {
    "LexEntryOperations": CreateStrategy(
        OWNER_NONE, _build_entry, text_fields=(TextField("GetLexemeForm", "SetLexemeForm", "lexeme form"),)
    ),
    "LexSenseOperations": CreateStrategy(
        OWNER_REQUIRED, _build_sense, ("LexEntry", "LexSense"), (TextField("GetGloss", "SetGloss", "gloss"),)
    ),
    "ExampleOperations": CreateStrategy(
        OWNER_REQUIRED, _build_example, ("LexSense",), (TextField("GetExample", "SetExample", "example text"),)
    ),
    "AllomorphOperations": CreateStrategy(OWNER_REQUIRED, _build_allomorph, ("LexEntry",), (_FORM,)),
    "PronunciationOperations": CreateStrategy(OWNER_REQUIRED, _build_pronunciation, ("LexEntry",), (_FORM,)),
    "EtymologyOperations": CreateStrategy(OWNER_REQUIRED, _build_etymology, ("LexEntry",)),
    "POSOperations": CreateStrategy(
        OWNER_OPTIONAL,
        _build_pos,
        ("PartOfSpeech",),
        (_NAME, TextField("GetAbbreviation", "SetAbbreviation", "abbreviation")),
    ),
    "SemanticDomainOperations": CreateStrategy(OWNER_OPTIONAL, _build_semantic_domain, ("CmSemanticDomain",), (_NAME,)),
}

# Classes whose Create(name, ...) needs only the name: the shape the old
# GetName probe issued for them, kept so SyncEngine / SelectiveImport do not
# lose them. Each is an unowned top-level item for this purpose.
_NAME_ONLY_CREATE = (
    "EnvironmentOperations",
    "GramCatOperations",
    "NaturalClassOperations",
    "PhonologicalRuleOperations",
    "StratumOperations",
    "AgentOperations",
    "PossibilityItemOperations",
    "AnthropologyOperations",
    "LocationOperations",
    "PersonOperations",
    "TextOperations",
    "ConstChartOperations",
    "ConstChartMarkerOperations",
)
for _name in _NAME_ONLY_CREATE:
    CREATE_STRATEGIES[_name] = CreateStrategy(OWNER_NONE, _build_name_only, text_fields=(_NAME,))


def create_strategy_for(ops: Any) -> Optional[CreateStrategy]:
    """Return the CreateStrategy for an Operations instance, or None if unsupported."""
    for cls in type.mro(ops.__class__):
        if "Create" in cls.__dict__:
            return CREATE_STRATEGIES.get(cls.__name__)
    return None


# FLEx's display marker for an empty multistring alternative. Written into
# a created object's default slot when none of the source text can go there
# (#939): better a visible placeholder than another language's text.
PLACEHOLDER = "***"


class _CreatePlan:
    """What create_object passes to Create() for the text fields (#939)."""

    def __init__(self):
        self.texts: Dict[str, str] = {}  # TextField label -> text for Create()
        self.ws_kwargs: Dict[str, Any] = {}  # e.g. {"wsHandle": target handle}
        self.alternatives: Dict[str, Optional[Dict[str, str]]] = {}  # label -> {source ws_id: text}
        self.ws_lookup: Optional[Dict[str, Any]] = None  # target {ws_id: handle}
        self.unplaceable = False  # primary field has no text the target can hold


def _target_handle(
    ws_lookup: Dict[str, Any], src_ws_id: str, ws_map: Optional[Dict[str, str]], index_cache: Dict[str, Any]
) -> Any:
    """Target handle for a source writing-system Id, through ws_map if given
    (#941), the same way BaseOperations.ApplySyncableProperties resolves it."""
    tgt_ws_id = ws_map.get(src_ws_id, src_ws_id) if ws_map else src_ws_id
    return _resolve_ws_handle(ws_lookup, tgt_ws_id, _index_cache=index_cache)


def _guid_of(obj: Any) -> str:
    return str(getattr(obj, "Guid", "?"))


# GetSyncableProperties keys copy_properties never copies (#941). The
# target project numbers its own homographs; a source number would collide.
NOT_COPIED = frozenset({"HomographNumber"})

_MISSING = object()


def _same_value(source_value: Any, target_value: Any, ws_map: Optional[Dict[str, str]]) -> bool:
    """True if copying source_value would not change target_value.

    Both come from GetSyncableProperties. A multistring's keys are
    writing-system Ids, so with a ws_map the source keys are mapped first.
    """
    if target_value is _MISSING:
        return False
    if source_value == target_value:
        return True
    if ws_map and isinstance(source_value, dict) and isinstance(target_value, dict):
        return {ws_map.get(k, k): v for k, v in source_value.items()} == target_value
    return False


_ALLOMORPH_CLASSES = ("MoStemAllomorph", "MoAffixAllomorph", "MoAffixProcess")


def _morph_type_fits(target_obj: Any, morph_type: Any) -> bool:
    """False if morph_type would put a stem type on an affix allomorph or
    the reverse (the allomorph's LCM class is fixed by its morph type)."""
    class_name = getattr(target_obj, "ClassName", None)
    if class_name not in _ALLOMORPH_CLASSES:
        return True
    try:
        # Imports SIL.LCModel, so only on this (live) path.
        from ..code.Shared.morph_type_utils import is_stem_morph_type

        is_stem = is_stem_morph_type(morph_type)
    except Exception as e:
        logger.debug(f"Could not classify morph type: {e}")
        return True
    return is_stem == (class_name == "MoStemAllomorph")


def _owning_entry(obj: Any) -> Any:
    """The LexEntry that owns obj (or obj itself), or None."""
    for _ in range(50):  # owner chains are short; never loop forever
        if obj is None:
            return None
        if getattr(obj, "ClassName", None) == "LexEntry":
            return obj
        obj = getattr(obj, "Owner", None)
    return None


def _same_entry(msa: Any, target_obj: Any) -> bool:
    """True if msa is owned by the entry that owns target_obj."""
    msa_entry = _owning_entry(getattr(msa, "Owner", None))
    target_entry = _owning_entry(target_obj)
    return msa_entry is not None and target_entry is not None and str(msa_entry.Guid) == str(target_entry.Guid)


class MergeOperations:
    """
    Execute sync operations safely.

    This class handles the actual creation, updating, and deletion of FLEx
    objects during sync operations. All operations include validation and
    error handling.

    Usage:
        >>> merger = MergeOperations(target_project)
        >>> merger.create_object(
        ...     target_ops=target_project.Allomorphs,
        ...     source_obj=source_allomorph,
        ...     source_ops=source_project.Allomorphs,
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

        self._translation_guid_replacements: Dict[str, str] = {}
        self._last_update_translation_guid_replacements: Dict[str, str] = {}

        logger.info(f"MergeOperations initialized for {self._get_project_name()}")

    def GetLastUpdateTranslationGuidReplacements(self) -> Dict[str, str]:
        """
        Translation ``Guid`` remappings from the most recent
        ``ApplySyncableProperties`` invoked through this merger (#1019).

        Empty when the last ``update_object`` / ``_apply_syncable`` did not
        regenerate any translation identities.
        """
        return dict(self._last_update_translation_guid_replacements)

    def GetTranslationGuidReplacements(self) -> Dict[str, str]:
        """
        Cumulative translation-row ``Guid`` remappings from
        ``ExampleOperations.ApplySyncableProperties`` during property copies
        on this merger instance (#1012).

        Keys are payload ``Guid`` strings (lower-case when valid); values are
        the ``Guid`` strings LCM assigned. Empty when no create-row identities
        were regenerated.
        """
        return dict(self._translation_guid_replacements)

    @staticmethod
    def _translation_replacement_lookup_key(guid_value: Any) -> Optional[str]:
        if guid_value is None:
            return None
        text = str(guid_value)
        try:
            uuid.UUID(text)
        except (ValueError, AttributeError, TypeError):
            return text
        return text.lower()

    @staticmethod
    def remap_translation_guid_rows(
        rows: Optional[List[Any]], replacements: Dict[str, str]
    ) -> Optional[List[Any]]:
        """Rewrite ``TranslationsOC`` row ``Guid`` values using a remap dict."""
        if not rows or not replacements:
            return rows
        out = []
        for row in rows:
            if not isinstance(row, dict):
                out.append(row)
                continue
            guid = row.get("Guid")
            if guid is None:
                out.append(row)
                continue
            key = MergeOperations._translation_replacement_lookup_key(guid)
            new_guid = replacements.get(key) if key is not None else None
            if new_guid is None:
                out.append(row)
            else:
                out.append({**row, "Guid": new_guid})
        return out

    @staticmethod
    def remap_syncable_translation_guids(
        props: Dict[str, Any], replacements: Dict[str, str]
    ) -> Dict[str, Any]:
        """Shallow-copy ``props`` with ``TranslationsOC`` GUIDs remapped."""
        if not replacements or not isinstance(props, dict):
            return props
        if "TranslationsOC" not in props:
            return props
        return {
            **props,
            "TranslationsOC": MergeOperations.remap_translation_guid_rows(
                props.get("TranslationsOC"), replacements
            ),
        }

    def _record_translation_guid_replacements(self, target_ops: Any) -> Dict[str, str]:
        getter = getattr(target_ops, "GetLastTranslationGuidReplacements", None)
        if getter is None:
            self._last_update_translation_guid_replacements = {}
            return {}
        last = getter()
        if not isinstance(last, dict) or not last:
            self._last_update_translation_guid_replacements = {}
            return {}
        self._last_update_translation_guid_replacements = dict(last)
        self._translation_guid_replacements.update(last)
        # Consume per-instance ops state so a later read cannot return a
        # prior object's map (#1019).
        if hasattr(target_ops, "_last_translation_guid_replacements"):
            target_ops._last_translation_guid_replacements = {}
        return last

    def _get_project_name(self) -> str:
        """Get project name for logging."""
        if hasattr(self.target_project, "ProjectName"):
            return self.target_project.ProjectName()
        return "unknown"

    def create_object(
        self,
        target_ops: Any,
        source_obj: Any,
        source_ops: Any,
        parent_obj: Optional[Any] = None,
        needed_by_others: bool = False,
        *,
        ws_map: Optional[Dict[str, str]] = None,
        **create_kwargs,
    ) -> Any:
        """
        Create a new object in target project.

        The Create() call shape comes from CREATE_STRATEGIES, keyed by the
        target Operations class: LexEntry, Senses, Examples, Allomorphs,
        Pronunciations, Etymology, POS, SemanticDomains and Environments.
        Any other class is refused rather than called with guessed arguments.

        Writing systems (#939): the text Create() takes (lexeme form, gloss,
        form, name, ...) is read once per source writing system. Create() is
        given an alternative whose writing system the target has, with that
        writing system's TARGET handle when Create() accepts one; every
        other alternative is then copied to its own writing system. A
        Create() that takes no writing system puts its text in the target's
        default slot; if the source has no text for that slot, it gets
        FLEx's ``***`` placeholder instead of another language's text.

        When none of the source text has a writing system the target has:

        - not ``needed_by_others``: the object is not created. A WARNING is
          logged and None is returned; the caller skips it.
        - ``needed_by_others``: the object is created with ``***`` in the
          default slot (WARNING logged), so its dependents have something
          to attach to.

        Args:
            target_ops: Target operations instance (e.g., target_project.Allomorphs)
            source_obj: Source object to copy from
            source_ops: Source operations instance
            parent_obj: The TARGET owner. Required for owned types (senses,
                examples, allomorphs, pronunciations, etymologies); for POS
                and semantic domains, the parent category/domain, or None
                for a top-level item.
            needed_by_others: True if other objects being imported rely on
                this one (owned children with text the target can hold, or
                references to it). See above.
            ws_map: Optional {source ws_id: target ws_id} for every text
                copied (#941). Never passed to Create().
            **create_kwargs: Extra keyword arguments for Create(); they
                override the strategy's own keywords.

        Returns:
            Newly created object in target, or None if it was skipped
            because none of its text fits the target's writing systems

        Raises:
            FP_ParameterError: If the type is unsupported, or is owned and
                parent_obj is None
            FP_RuntimeError: If Create() put text in a writing system
                the source has no text for and it could not be replaced
            AttributeError: If Create method not available
            Any exception from Create() or the property copy propagates
            with its original type (#954); it is no longer wrapped in
            RuntimeError.

        Example:
            >>> # Create allomorph in target
            >>> new_allomorph = merger.create_object(
            ...     target_ops=target_project.Allomorphs,
            ...     source_obj=source_allomorph,
            ...     source_ops=source_project.Allomorphs,
            ...     parent_obj=target_entry
            ... )
        """
        if not hasattr(target_ops, "Create"):
            raise AttributeError(f"{target_ops.__class__.__name__} does not have Create() method")

        # Pick the Create() call shape from the operations class itself
        # (issues #926/#932). This replaces probing the source ops for
        # GetForm / GetLexemeForm / GetName, which sent etymologies down the
        # allomorph path, passed a source-project IMoMorphType object where
        # LexEntry.Create wants a name, and fell through to a no-argument
        # Create() for senses, examples, POS and semantic domains.
        strategy = create_strategy_for(target_ops)
        if strategy is None:
            raise FP_ParameterError(
                f"create_object does not support {target_ops.__class__.__name__}. "
                f"Supported: {', '.join(sorted(CREATE_STRATEGIES))}"
            )
        if strategy.owner == OWNER_REQUIRED and parent_obj is None:
            raise FP_ParameterError(
                f"{target_ops.__class__.__name__} objects are owned; pass the target owner as parent_obj"
            )

        try:
            plan = self._plan_create_texts(strategy, target_ops, source_obj, source_ops, create_kwargs, ws_map)
            if plan.unplaceable:
                label = strategy.text_fields[0].label
                if not needed_by_others:
                    logger.warning(
                        "Not creating %s %s: its %s has no text in any writing system the "
                        "target project has (source writing systems: %s), and nothing being "
                        "imported relies on it.",
                        target_ops.__class__.__name__,
                        _guid_of(source_obj),
                        label,
                        ", ".join(sorted(plan.alternatives[label])) or "none",
                    )
                    return None
                logger.warning(
                    "Creating %s %s with the %r placeholder as its %s: none of its text is in "
                    "a writing system the target project has, but other imported objects rely on it.",
                    target_ops.__class__.__name__,
                    _guid_of(source_obj),
                    PLACEHOLDER,
                    label,
                )

            args, kwargs = strategy.build(source_ops, source_obj, parent_obj, plan.texts)
            kwargs.update(plan.ws_kwargs)
            kwargs.update(create_kwargs)
            logger.debug(f"Creating via {target_ops.__class__.__name__}.Create{args!r} {kwargs!r}")
            created_obj = target_ops.Create(*args, **kwargs)

            self._place_create_texts(strategy, plan, created_obj, target_ops, ws_map)

            # Copy additional properties. If that fails, remove the new
            # object rather than leave it half-copied in the target (#941).
            try:
                self.copy_properties(source_obj, created_obj, source_ops, target_ops, ws_map=ws_map)
            except Exception:
                self._discard(target_ops, created_obj)
                raise

            logger.info(f"Created object: {str(created_obj.Guid)[:8]}...")
            return created_obj

        except Exception as e:
            # Logged, then re-raised with its own type (#954): callers tell a
            # data error (FP_RuntimeError, ValueError, an LCM exception) from
            # a programming error (TypeError, AttributeError, ...) by type.
            logger.error(f"Failed to create object: {e}")
            raise

    def update_object(
        self,
        target_obj: Any,
        source_obj: Any,
        source_ops: Any,
        target_ops: Any,
        fields: Optional[List[str]] = None,
        *,
        ws_map: Optional[Dict[str, str]] = None,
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
            ws_map: Optional {source ws_id: target ws_id}; see copy_properties.

        Returns:
            True if any changes were made

        Raises:
            Any exception from the copy, with its original type (#954).

        Example:
            >>> # Update allomorph form only
            >>> changed = merger.update_object(
            ...     target_obj=target_allomorph,
            ...     source_obj=source_allomorph,
            ...     source_ops=source_project.Allomorphs,
            ...     target_ops=target_project.Allomorphs,
            ...     fields=["form"]
            ... )
        """
        try:
            changed = False
            self._last_update_translation_guid_replacements = {}
            # Before CompareTo: a raw project.Object(guid) can be typed as a
            # base interface whose syncable fields all read as missing.
            source_obj = cast_to_concrete(source_obj)
            target_obj = cast_to_concrete(target_obj)

            # If specific fields requested, update only those
            if fields:
                for field in fields:
                    if self._update_field(target_obj, source_obj, source_ops, target_ops, field, ws_map):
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
                        changed = self.copy_properties(source_obj, target_obj, source_ops, target_ops, ws_map=ws_map)
                    else:
                        logger.debug("CompareTo: No differences detected")
                        changed = False
                else:
                    # Traditional approach: Update all common properties
                    changed = self.copy_properties(source_obj, target_obj, source_ops, target_ops, ws_map=ws_map)

            if changed:
                logger.info(f"Updated object: {str(target_obj.Guid)[:8]}...")
            else:
                logger.debug(f"No changes needed for: {str(target_obj.Guid)[:8]}...")

            return changed

        except Exception as e:
            logger.error(f"Failed to update object: {e}")
            raise  # with its own type (#954)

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
            AttributeError: If target_ops has no Delete() method
            Any exception from Delete(), with its original type (#954).

        Example:
            >>> # Delete allomorph
            >>> deleted = merger.delete_object(
            ...     target_ops=target_project.Allomorphs,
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
            raise  # with its own type (#954)

    def copy_properties(
        self,
        source_obj: Any,
        target_obj: Any,
        source_ops: Any,
        target_ops: Any,
        *,
        ws_map: Optional[Dict[str, str]] = None,
    ) -> bool:
        """
        Copy properties from source to target object.

        When the source ops implement GetSyncableProperties(), every
        syncable field is copied with the target ops'
        ApplySyncableProperties() (#941): multistrings, plain strings,
        bools and ints, and the reference fields each class's override
        resolves (sense type, publications, etymology languages, example
        translations, feature structures, ...). Only the keys whose source
        value differs from the target's are passed, so unchanged fields
        are not rewritten. Writes are made in one transaction.

        Not copied:

        - ``HomographNumber``: the target project numbers its own
          homographs; a source number would collide there.
        - A None or "" source value (an unset reference or single
          string). An empty source value never clears the target's:
          clearing an allomorph's morph type would break it.
        - A morph type that would turn a stem allomorph into an affix one
          or the reverse (WARNING): the LCM class is fixed at creation.

        Reference-atomic fields (``*RA``, a GUID string) that the override
        does not resolve are looked up by GUID in the target project
        afterwards (#952): an allomorph's ``MorphTypeRA`` (morph types
        have the same GUIDs in every project), a sense's ``StatusRA``,
        and so on. A GUID the target lacks, or an object of the wrong
        type, is skipped with a WARNING. An MSA is only assigned if it
        belongs to the target object's own entry.

        Multistring values arrive as {source ws_id: text}. Each alternative
        goes to the target writing system with the same Id, or with the Id
        ``ws_map`` maps it to (exact match first, then case/separator-
        tolerant). An alternative whose writing system the target lacks is
        skipped and logged at WARNING. Fields are overwritten, never merged
        (``fill_gaps=False``), and fields the override clears and rebuilds
        (publications, etymology languages, example translations) are
        replaced by the source's.

        If GetSyncableProperties() is not implemented, falls back to
        pattern matching of Get*/Set* methods. That fallback reads each
        field once per source writing system and writes it with the same
        per-writing-system rules (#939). A field whose getter takes no
        writing system is not copied (logged at WARNING), because a
        default-to-default copy can move text between languages.

        Args:
            source_obj: Source object to copy from
            target_obj: Target object to copy to
            source_ops: Source operations instance
            target_ops: Target operations instance
            ws_map: Optional {source ws_id: target ws_id}. Writing systems
                not in the map are matched by Id.

        Returns:
            True if any properties were changed

        Raises:
            FP_ParameterError: If a source writing-system Id matches two
                distinct target writing systems (ambiguous spelling), or an
                override refuses a value (e.g. an unresolvable feature).
            Any error from ApplySyncableProperties propagates; the copy is
            not retried by the fallback.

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

        # Raw LCM objects (SyncEngine passes project.Object(guid)) can come
        # typed as a base interface that hides the fields being copied.
        source_obj = cast_to_concrete(source_obj)
        target_obj = cast_to_concrete(target_obj)

        # Use GetSyncableProperties() if available (sync framework integration)
        if hasattr(source_ops, "GetSyncableProperties") and hasattr(target_ops, "ApplySyncableProperties"):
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
            # here on must NOT fall back: they propagate (#941).
            if isinstance(source_props, dict) and source_props:
                return self._apply_syncable(source_props, target_obj, target_ops, ws_map)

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

        ws_lookup = {}
        for getter, setter, prop_name in property_patterns:
            if hasattr(source_ops, getter) and hasattr(target_ops, setter):
                try:
                    # Every writing-system alternative, each to its own
                    # writing system (#939); never default-WS to default-WS.
                    if self._copy_field_all_ws(
                        source_obj, target_obj, source_ops, target_ops, getter, setter, prop_name, ws_lookup, ws_map
                    ):
                        changed = True
                except FP_ParameterError:
                    raise  # Ambiguous writing-system Id: never guess.
                except Exception as e:
                    # Non-critical - some properties may not apply to all objects
                    logger.debug(f"Could not copy {prop_name}: {e}")

        return changed

    # ------------------------------------------------------------------
    # ApplySyncableProperties path (#941, #952)
    # ------------------------------------------------------------------

    def _apply_syncable(
        self, source_props: Dict[str, Any], target_obj: Any, target_ops: Any, ws_map: Optional[Dict[str, str]]
    ) -> bool:
        """Copy source_props onto target_obj with target_ops.ApplySyncableProperties.

        See copy_properties. Returns True if the target's syncable
        properties differ afterwards.
        """
        before = self._read_target_props(target_ops, target_obj)

        props = {}
        for key, value in source_props.items():
            if key in NOT_COPIED or value is None or value == "":
                continue
            if before is not None and _same_value(value, before.get(key, _MISSING), ws_map):
                continue
            props[key] = value
        # A feature structure travels as a pair, X (its content) and XGuid.
        # The overrides read XGuid without X as "attach an EMPTY struct", so
        # never send one half of a pair alone.
        for key in list(props):
            partner = key[: -len("Guid")] if key.endswith("Guid") else f"{key}Guid"
            if partner in source_props and partner not in props and source_props[partner] is not None:
                props[partner] = source_props[partner]
        if not props:
            logger.debug("copy_properties: target already matches the source")
            return False

        references = {k: v for k, v in props.items() if k.endswith("RA") and isinstance(v, str) and v}

        with self._transaction(target_ops, "Copy syncable properties"):
            target_ops.ApplySyncableProperties(target_obj, props, ws_map=ws_map, fill_gaps=False)
            # ApplySyncableProperties leaves a GUID-string reference it has
            # no override for untouched (the base loop cannot assign a str
            # to an object property), so resolve what is still different.
            references_changed = self._copy_references(references, target_obj, target_ops)

        self._record_translation_guid_replacements(target_ops)

        logger.debug(f"copy_properties: applied {sorted(props)}")
        if before is None:
            return True
        after = self._read_target_props(target_ops, target_obj)
        if after is None:
            return True
        return after != before or references_changed

    @staticmethod
    def _read_target_props(target_ops: Any, target_obj: Any) -> Optional[Dict[str, Any]]:
        """The target's syncable properties, or None if they cannot be read."""
        getter = getattr(target_ops, "GetSyncableProperties", None)
        if getter is None:
            return None
        try:
            props = getter(target_obj)
        except Exception as e:
            logger.debug(f"Could not read the target's syncable properties: {e}")
            return None
        return props if isinstance(props, dict) else None

    @staticmethod
    def _discard(target_ops: Any, created_obj: Any) -> None:
        """Delete an object create_object made but could not finish."""
        if not hasattr(target_ops, "Delete"):
            return
        try:
            target_ops.Delete(created_obj)
            logger.warning(f"Deleted the partly created object {_guid_of(created_obj)[:8]}...")
        except Exception as e:
            logger.error(f"Could not delete the partly created object {_guid_of(created_obj)}: {e}")

    def _transaction(self, target_ops: Any, label: str):
        """One transaction around the copy (nested ones become part of it)."""
        factory = getattr(target_ops, "_TransactionCM", None)
        if factory is None:
            return contextlib.nullcontext()
        return factory(label)

    def _copy_references(self, references: Dict[str, str], target_obj: Any, target_ops: Any) -> bool:
        """Assign each {*RA key: source GUID} to the target object with that GUID
        in the target project (#952). Returns True if any was assigned."""
        project = getattr(target_ops, "project", None) or self.target_project
        changed = False
        for key, guid in references.items():
            if not hasattr(target_obj, key):
                continue
            current = getattr(target_obj, key, None)
            if current is not None and str(current.Guid).lower() == guid.lower():
                continue  # already right (or set by the class's own override)
            try:
                ref = cast_to_concrete(project.Object(guid))
            except Exception as e:
                logger.warning(
                    "copy_properties: not copying %s on %s: the target project has no object "
                    "with GUID %s (%s)",
                    key,
                    _guid_of(target_obj),
                    guid,
                    e,
                )
                continue
            if key == "MorphTypeRA" and not _morph_type_fits(target_obj, ref):
                logger.warning(
                    "copy_properties: not copying MorphTypeRA on %s: morph type %s is a %s type, but "
                    "the target is a %s; changing between stem and affix needs a new allomorph",
                    _guid_of(target_obj),
                    guid,
                    "stem" if target_obj.ClassName != "MoStemAllomorph" else "non-stem",
                    target_obj.ClassName,
                )
                continue
            if str(getattr(ref, "ClassName", "")).endswith("Msa") and not _same_entry(ref, target_obj):
                logger.warning(
                    "copy_properties: not copying %s on %s: MSA %s belongs to another entry in "
                    "the target project",
                    key,
                    _guid_of(target_obj),
                    guid,
                )
                continue
            try:
                setattr(target_obj, key, ref)
            except Exception as e:
                logger.warning(
                    "copy_properties: not copying %s on %s: target object %s (%s) cannot be "
                    "assigned there: %s",
                    key,
                    _guid_of(target_obj),
                    guid,
                    getattr(ref, "ClassName", "?"),
                    e,
                )
                continue
            changed = True
            logger.debug(f"Updated {key}: {guid}")
        return changed

    # ------------------------------------------------------------------
    # Per-writing-system helpers (#891, #939)
    # ------------------------------------------------------------------

    @staticmethod
    def _ws_parameter_name(func: Any) -> Optional[str]:
        """Name of func's explicit writing-system parameter, or None.

        Operations classes name it ``wsHandle`` (most) or ``ws``
        (EtymologyOperations). A bare ``**kwargs`` does not count: there is
        no evidence it would be honoured.
        """
        try:
            params = inspect.signature(func).parameters
        except (TypeError, ValueError):
            return None
        for name in ("wsHandle", "ws"):
            param = params.get(name)
            if param is not None and param.kind in (
                inspect.Parameter.POSITIONAL_OR_KEYWORD,
                inspect.Parameter.KEYWORD_ONLY,
            ):
                return name
        return None

    def _read_source_alternatives(self, source_ops: Any, source_obj: Any, getter_name: str) -> Optional[Dict[str, str]]:
        """Read a text field from the source as {source ws_id: text}.

        Calls the source getter once per writing system of the source
        project, with that writing system's (source) handle. Empty and
        null-marker values are left out.

        Returns:
            The dict (possibly empty), or None when the field cannot be read
            per writing system: the getter takes no writing-system argument,
            or the source ops expose no project whose writing systems can be
            listed. None means "unknown", never "copy the default".
        """
        getter = getattr(source_ops, getter_name, None)
        project = getattr(source_ops, "project", None)
        if getter is None or project is None:
            return None

        try:
            inspect.signature(getter).bind(source_obj, None)
        except TypeError:
            return None
        except ValueError:
            pass  # No introspectable signature; just call it.

        try:
            source_wss = list(project.WritingSystems.GetAll())
        except Exception as e:
            logger.debug(f"Could not list source writing systems: {e}")
            return None

        alternatives = {}
        for ws in source_wss:
            try:
                text = getter(source_obj, ws.Handle)
            except Exception as e:
                # One unreadable writing system must not drop the others.
                logger.warning(f"Could not read {getter_name}[{ws.Id}] from the source: {e}")
                continue
            if text and text != "***":
                alternatives[ws.Id] = text
        return alternatives

    def _copy_field_all_ws(
        self,
        source_obj: Any,
        target_obj: Any,
        source_ops: Any,
        target_ops: Any,
        getter_name: str,
        setter_name: str,
        prop_name: str,
        ws_lookup: Dict[str, Any],
        ws_map: Optional[Dict[str, str]] = None,
    ) -> bool:
        """Copy one Get*/Set* text field alternative by alternative.

        ws_lookup is the target {ws_id: handle} table; filled on first use
        and shared by the caller across fields.

        Returns:
            True if any alternative was written.
        """
        alternatives = self._read_source_alternatives(source_ops, source_obj, getter_name)
        if alternatives is None:
            # Copying getter() -> setter() here would move the source's
            # default-WS text into the target's default WS, which is a
            # different language when the projects' defaults differ (#939).
            logger.warning(
                "Not copying %s: %s.%s cannot be read per writing system, and a "
                "default-writing-system copy could put the text in the wrong language.",
                prop_name,
                type(source_ops).__name__,
                getter_name,
            )
            return False
        if not alternatives:
            return False
        if not ws_lookup:
            ws_lookup.update(self._target_ws_by_id(target_ops))
        return self._copy_multistring(
            prop_name, alternatives, target_obj, target_ops, getter_name, setter_name, ws_lookup, ws_map
        )

    def has_placeable_text(
        self, target_ops: Any, source_obj: Any, source_ops: Any, *, ws_map: Optional[Dict[str, str]] = None
    ) -> bool:
        """True if create_object would give this object real text.

        That is: its type has no create-time text field, the field cannot be
        read per writing system, or some source alternative of it is in a
        writing system the target project has. Importers use it to decide
        whether an owner is ``needed_by_others`` (#939).
        """
        strategy = create_strategy_for(target_ops)
        if strategy is None or not strategy.text_fields:
            return True
        alternatives = self._read_source_alternatives(source_ops, source_obj, strategy.text_fields[0].getter)
        if alternatives is None:
            return True
        return self._pick_seed(alternatives, None, self._target_ws_by_id(target_ops), ws_map) is not None

    def _plan_create_texts(
        self,
        strategy: "CreateStrategy",
        target_ops: Any,
        source_obj: Any,
        source_ops: Any,
        create_kwargs: Dict[str, Any],
        ws_map: Optional[Dict[str, str]] = None,
    ) -> "_CreatePlan":
        """Choose the text (and writing system) Create() gets for each of the
        strategy's text fields (#939). See create_object."""
        plan = _CreatePlan()
        fields = strategy.text_fields
        if not fields:
            return plan

        # Create()'s writing-system argument applies to all the text it
        # takes, so it can only place a single text field.
        ws_param = self._ws_parameter_name(target_ops.Create)
        if len(fields) != 1 or ws_param in create_kwargs:
            ws_param = None

        for index, field in enumerate(fields):
            alternatives = self._read_source_alternatives(source_ops, source_obj, field.getter)
            plan.alternatives[field.label] = alternatives
            if alternatives is None:
                logger.warning(
                    "%s.%s cannot be read per writing system; Create() gets the source's "
                    "default-writing-system %s, which goes to the target's default writing system.",
                    type(source_ops).__name__,
                    field.getter,
                    field.label,
                )
                continue  # build() reads the default-WS value itself

            if plan.ws_lookup is None:
                plan.ws_lookup = self._target_ws_by_id(target_ops)
            try:
                default_text = getattr(source_ops, field.getter)(source_obj)
            except Exception:
                default_text = None

            seed = self._pick_seed(alternatives, default_text, plan.ws_lookup, ws_map)
            if seed is None:
                plan.texts[field.label] = PLACEHOLDER
                if index == 0:
                    plan.unplaceable = True
                continue
            text, handle = seed
            plan.texts[field.label] = text
            if ws_param:
                plan.ws_kwargs[ws_param] = handle
        return plan

    def _place_create_texts(
        self,
        strategy: "CreateStrategy",
        plan: "_CreatePlan",
        created_obj: Any,
        target_ops: Any,
        ws_map: Optional[Dict[str, str]] = None,
    ) -> None:
        """After Create(): put the placeholder where Create() left another
        language's text, then copy every alternative to its own writing
        system (#939)."""
        for field in strategy.text_fields:
            alternatives = plan.alternatives.get(field.label)
            if not alternatives or not hasattr(target_ops, field.setter):
                continue
            created_text = plan.texts.get(field.label)
            if not plan.ws_kwargs and created_text and created_text != PLACEHOLDER:
                stuck = self._replace_misplaced_text(
                    created_obj, target_ops, field, created_text, alternatives, plan.ws_lookup, ws_map
                )
                if stuck:
                    if hasattr(target_ops, "Delete"):
                        target_ops.Delete(created_obj)
                    raise FP_RuntimeError(
                        f"Create() put {field.label} text {created_text!r} in target writing "
                        f"system(s) {', '.join(stuck)}, which the source has no text for, and it "
                        "could not be replaced with the placeholder; the new object was deleted"
                    )
            self._copy_multistring(
                field.label, alternatives, created_obj, target_ops, field.getter, field.setter, plan.ws_lookup, ws_map
            )

    @staticmethod
    def _pick_seed(
        alternatives: Dict[str, str],
        source_text: Optional[str],
        ws_lookup: Dict[str, Any],
        ws_map: Optional[Dict[str, str]] = None,
    ) -> Optional[tuple]:
        """First alternative whose writing system the target has, as
        (text, target handle). Prefers the source's default-WS text."""
        index_cache = {}
        ordered = sorted(alternatives.items(), key=lambda kv: kv[1] != source_text)
        for src_ws_id, text in ordered:
            handle = _target_handle(ws_lookup, src_ws_id, ws_map, index_cache)
            if handle is not None:
                return text, handle
        return None

    def _replace_misplaced_text(
        self,
        created_obj: Any,
        target_ops: Any,
        field: "TextField",
        created_text: str,
        alternatives: Dict[str, str],
        ws_lookup: Dict[str, Any],
        ws_map: Optional[Dict[str, str]] = None,
    ) -> List[str]:
        """Create() without a writing-system argument put ``created_text`` in
        the target's default slot. Where the source has no text for that
        writing system, write the placeholder instead. Slots the source does
        have text for are left for _copy_multistring to overwrite.

        Returns:
            Target writing-system Ids still holding misplaced text because
            the setter refused the placeholder.
        """
        getter = getattr(target_ops, field.getter, None)
        if getter is None or self._ws_parameter_name(getter) is None:
            return []
        index_cache = {}
        covered = {_target_handle(ws_lookup, ws_id, ws_map, index_cache) for ws_id in alternatives}
        stuck = []
        for tgt_ws_id, handle in ws_lookup.items():
            if handle in covered or getter(created_obj, handle) != created_text:
                continue
            try:
                getattr(target_ops, field.setter)(created_obj, PLACEHOLDER, handle)
                logger.warning(
                    "Created object's %s in writing system %r would have held source text %r "
                    "from another writing system; wrote the %r placeholder instead.",
                    field.label,
                    tgt_ws_id,
                    created_text,
                    PLACEHOLDER,
                )
            except Exception as e:
                logger.warning(
                    "Created object's %s in writing system %r holds source text %r from "
                    "another writing system and could not be replaced: %s",
                    field.label,
                    tgt_ws_id,
                    created_text,
                    e,
                )
                stuck.append(tgt_ws_id)
        return stuck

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
        ws_map: Optional[Dict[str, str]] = None,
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

            tgt_handle = _target_handle(target_ws_by_id, src_ws_id, ws_map, index_cache)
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
        self,
        target_obj: Any,
        source_obj: Any,
        source_ops: Any,
        target_ops: Any,
        field_name: str,
        ws_map: Optional[Dict[str, str]] = None,
    ) -> bool:
        """Update a single field, every writing-system alternative to its
        own writing system (#939). See copy_properties for the policy."""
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
            # Every writing-system alternative to its own writing system
            # (#939): a default-to-default copy moves text between
            # languages when the projects' default writing systems differ.
            return self._copy_field_all_ws(
                source_obj, target_obj, source_ops, target_ops, getter, setter, field_name, {}, ws_map
            )

        except FP_ParameterError:
            raise  # Ambiguous writing-system Id: never guess.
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
