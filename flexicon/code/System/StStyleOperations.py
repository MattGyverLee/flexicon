#
#   StStyleOperations.py
#
#   Class: StStyleOperations
#          Paragraph style (IStStyle) operations on LangProject.StylesOC.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import logging

from ..BaseOperations import BaseOperations, OperationsMethod
from ..FLExProject import FP_ParameterError

logger = logging.getLogger(__name__)

_SCALAR_SYNC_KEYS = (
    "Name",
    "ShortName",
    "Type",
    "Context",
    "Structure",
    "Function",
    "UserLevel",
    "IsPublishedTextStyle",
    "IsFootnoteStyle",
    "IsModified",
)


class StStyleOperations(BaseOperations):
    """
    Manage user-defined paragraph styles (``IStStyle`` on ``LangProject.StylesOC``).

    GramTrans and other transfer tools use **GetSyncableProperties** /
    **ApplySyncableProperties** for scalar fields and **CopyFromStyle** for
    a full in-process copy (including **Rules**) with optional GUID preservation.
    """

    def __init__(self, project):
        super().__init__(project)

    def _styles_oc(self):
        lp = self.project.lp
        if lp is None:
            return None
        return getattr(lp, "StylesOC", None)

    def _get_factory(self):
        try:
            from SIL.LCModel import IStStyleFactory
        except ImportError:
            return None
        try:
            return self.project.project.ServiceLocator.GetService(IStStyleFactory)
        except Exception as exc:
            logger.debug("IStStyleFactory lookup failed: %s", exc)
            return None

    @OperationsMethod
    def GetAll(self, user_created_only=False):
        """
        Iterate styles in ``LangProject.StylesOC``.

        Args:
            user_created_only: When True, omit built-in styles (``IsBuiltIn``).

        Returns:
            list: ``IStStyle`` instances.
        """
        oc = self._styles_oc()
        if oc is None:
            return []
        styles = list(oc)
        if not user_created_only:
            return styles
        return [s for s in styles if not getattr(s, "IsBuiltIn", False)]

    @OperationsMethod
    def FindByName(self, name):
        """
        Find a style by its ``Name`` string.

        Prefers ``ILangProject.FindStyle`` when present (issue #1045).

        Args:
            name: Style name (e.g. ``"Normal"``, ``"MyUserStyle"``).

        Returns:
            ``IStStyle`` or None.
        """
        if not name:
            return None
        lp = self.project.lp
        if lp is not None and hasattr(lp, "FindStyle"):
            try:
                found = lp.FindStyle(name)
                if found is not None:
                    return found
            except Exception as exc:
                logger.debug("FindStyle(%r) failed: %s", name, exc)
        target = str(name).strip()
        for style in self.GetAll():
            if getattr(style, "Name", None) == target:
                return style
        return None

    @staticmethod
    def _ra_guid(ra):
        if ra is None:
            return None
        try:
            return str(ra.Guid)
        except Exception:
            return None

    @OperationsMethod
    def GetSyncableProperties(self, item_or_hvo, include_stored_inactive=False):
        """
        Serialize syncable ``IStStyle`` fields for compare / transfer (#1045).

        ``Rules`` (``ITsTextProps``) are not flattened; use **CopyFromStyle** for
        a full in-process copy including formatting rules.
        """
        self._ValidateParam(item_or_hvo, "item_or_hvo")
        style = self._Resolve(item_or_hvo, "StStyle")
        props = {"Guid": str(style.Guid)}
        for key in _SCALAR_SYNC_KEYS:
            if hasattr(style, key):
                props[key] = getattr(style, key)
        props["IsBuiltIn"] = bool(getattr(style, "IsBuiltIn", False))
        props["BasedOnGuid"] = self._ra_guid(getattr(style, "BasedOnRA", None))
        props["NextGuid"] = self._ra_guid(getattr(style, "NextRA", None))
        return props

    def _resolve_style_ref(self, guid_str, field_label):
        if not guid_str:
            return None
        try:
            return self.project.Object(guid_str)
        except FP_ParameterError as exc:
            logger.warning(
                "StStyle ApplySyncableProperties: %s %r not in project (%s)",
                field_label,
                guid_str,
                exc,
            )
            return None

    @OperationsMethod
    def ApplySyncableProperties(self, item_or_hvo, props, ws_map=None, fill_gaps=False):
        """
        Apply a property dict from **GetSyncableProperties** (#1045).
        """
        self._ValidateParam(item_or_hvo, "item_or_hvo")
        if not isinstance(props, dict):
            raise FP_ParameterError(
                f"ApplySyncableProperties: props must be a dict, got {type(props).__name__}"
            )

        style = self._Resolve(item_or_hvo, "StStyle")
        based_on_guid = props.get("BasedOnGuid")
        next_guid = props.get("NextGuid")
        remaining = {
            k: v
            for k, v in props.items()
            if k
            not in (
                "Guid",
                "BasedOnGuid",
                "NextGuid",
                "IsBuiltIn",
            )
        }

        self._EnsureWriteEnabled()
        with self._TransactionCM("Apply StStyle syncable properties"):
            if based_on_guid is not None:
                ref = self._resolve_style_ref(based_on_guid, "BasedOnGuid")
                if ref is not None and hasattr(style, "BasedOnRA"):
                    style.BasedOnRA = ref
            if next_guid is not None:
                ref = self._resolve_style_ref(next_guid, "NextGuid")
                if ref is not None and hasattr(style, "NextRA"):
                    style.NextRA = ref

            for key in _SCALAR_SYNC_KEYS:
                if key not in remaining:
                    continue
                if not hasattr(style, key):
                    continue
                if key == "IsModified" and getattr(style, "IsBuiltIn", False):
                    continue
                setattr(style, key, remaining.pop(key))

            if remaining:
                super().ApplySyncableProperties(
                    style, remaining, ws_map=ws_map, fill_gaps=fill_gaps
                )

    @OperationsMethod
    def CopyFromStyle(self, source_style, name=None, guid=None):
        """
        Duplicate an ``IStStyle`` into this project with optional GUID (#1045).

        Uses ``clone_properties`` so **Rules** and other owned data copy with
        the style. The new object is appended to ``StylesOC``.

        Args:
            source_style: Source ``IStStyle`` (may belong to another open project).
            name: Optional new ``Name``; default keeps the cloned name.
            guid: Optional GUID to assign via ``_CreateWithGuid``.

        Returns:
            The new ``IStStyle``.

        Raises:
            FP_ParameterError: When ``IStStyleFactory`` is unavailable.
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(source_style, "source_style")
        source = self._Resolve(source_style, "StStyle")
        oc = self._styles_oc()
        if oc is None:
            raise FP_ParameterError("StylesOC not found on LangProject")

        factory = self._get_factory()
        if factory is None:
            raise FP_ParameterError(
                "Cannot create StStyle: IStStyleFactory is not available on "
                "this LCM build (issue #1045)."
            )

        from ..lcm_casting import clone_properties

        label = f"Copy style {getattr(source, 'Name', '')!r}"
        with self._TransactionCM(label):
            dest = self._CreateWithGuid(factory, guid, "IStStyle")
            clone_properties(source, dest, self.project)
            if name is not None and str(name).strip():
                dest.Name = str(name).strip()
            oc.Add(dest)
            return dest