#
#   CustomFieldOperations.py
#
#   Class: CustomFieldOperations
#          Custom field management operations for FieldWorks Language Explorer
#          projects via SIL Language and Culture Model (LCM) API.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2025
#

import System

# Import FLEx LCM types
from SIL.LCModel import (
    CmPossibilityTags,
    FieldDescription,
    LexEntryTags,
    LexSenseTags,
    LexExampleSentenceTags,
    MoFormTags,
    StTextTags,
)

from SIL.LCModel.Core.Cellar import (
    CellarPropertyType,
    CellarPropertyTypeFilter,
)

from SIL.LCModel.DomainServices import WritingSystemServices

from SIL.LCModel.Infrastructure import (
    IFwMetaDataCacheManaged,
    NonUndoableUnitOfWorkHelper,
)


# Import flexlibs exceptions
from ..FLExProject import (
    FP_ParameterError,
    FP_TransactionError,
)

# Import FLExLCM types
from .. import FLExLCM  # Fixed: was "from ." (wrong path)
from ..BaseOperations import BaseOperations, OperationsMethod
from ..Shared.string_utils import normalize_match_key

# The custom-field type matrix, in one place (issues #1274/#1275).
#
# Historically each verb covered a different subset of field types --
# shape enumeration knew no destination class, CreateField refused every
# type, GetValue knew no GenDate, ClearValue routed non-string types into
# a string-only helper -- so consumers fell back to raw LCM for whichever
# cell was missing. This table is the single source of truth every verb
# (CreateField, GetFieldShape, GetValue, SetValue, ClearValue) is checked
# against by tests/operations/test_issue1274_1275_custom_field_matrix_offline.py.
#
# The type set is exactly what FLEx's own Custom Fields dialog can create
# (FieldWorks AddCustomFieldDlg.SetFieldType): single-line text (String
# for a first-analysis/vernacular selector, MultiUnicode otherwise),
# multiparagraph text (OwningAtomic owning an StText), number (Integer),
# date (GenDate), and list references (ReferenceAtom/ReferenceCollection
# into a CmPossibility list). MultiString is the legacy spelling of the
# multi-WS text shape and stays accepted. There is no Boolean custom
# field in FLEx, so none is offered here.
#
# Row keys:
#   cellar       -- CellarPropertyType stored in the metadata cache
#   ws           -- "single" / "multi" writing-system selector family, or
#                   None when the type takes no selector
#   destination  -- default destination class id for object-valued types
#                   (None when the type is a plain value)
#   list_root    -- True when creation requires a possibility-list root
_CUSTOM_FIELD_TYPE_SPECS = {
    "String": {
        "cellar": CellarPropertyType.String,
        "ws": "single",
        "destination": None,
        "list_root": False,
    },
    "MultiString": {
        "cellar": CellarPropertyType.MultiString,
        "ws": "multi",
        "destination": None,
        "list_root": False,
    },
    "MultiUnicode": {
        "cellar": CellarPropertyType.MultiUnicode,
        "ws": "multi",
        "destination": None,
        "list_root": False,
    },
    "Integer": {
        "cellar": CellarPropertyType.Integer,
        "ws": None,
        "destination": None,
        "list_root": False,
    },
    "GenDate": {
        "cellar": CellarPropertyType.GenDate,
        "ws": None,
        "destination": None,
        "list_root": False,
    },
    "ReferenceAtom": {
        "cellar": CellarPropertyType.ReferenceAtom,
        "ws": None,
        "destination": CmPossibilityTags.kClassId,
        "list_root": True,
    },
    "ReferenceCollection": {
        "cellar": CellarPropertyType.ReferenceCollection,
        "ws": None,
        "destination": CmPossibilityTags.kClassId,
        "list_root": True,
    },
    "OwningAtomic": {
        "cellar": CellarPropertyType.OwningAtomic,
        "ws": None,
        "destination": StTextTags.kClassId,
        "list_root": False,
    },
}

# Spellings consumers reasonably reach for: the FLEx UI name for the
# multiparagraph shape, and the liblcm enum name for the atomic reference
# (flexicon's historical name drops the trailing "ic").
_CUSTOM_FIELD_TYPE_ALIASES = {
    "Multiparagraph": "OwningAtomic",
    "ReferenceAtomic": "ReferenceAtom",
}

# Writing-system selectors (WritingSystemServices kws* constants, negative
# so they cannot collide with a real WS handle). "analysis"/"vernacular"
# mean the first WS of that kind for String fields and all of them for
# multi-WS fields, matching the dialog's combo-box choices.
_WS_SELECTOR_NAMES = {
    "kwsAnal": WritingSystemServices.kwsAnal,
    "kwsVern": WritingSystemServices.kwsVern,
    "kwsAnals": WritingSystemServices.kwsAnals,
    "kwsVerns": WritingSystemServices.kwsVerns,
    "kwsAnalVerns": WritingSystemServices.kwsAnalVerns,
    "kwsVernAnals": WritingSystemServices.kwsVernAnals,
}
_WS_TYPE_SELECTORS = {
    ("single", "analysis"): WritingSystemServices.kwsAnal,
    ("single", "vernacular"): WritingSystemServices.kwsVern,
    ("multi", "analysis"): WritingSystemServices.kwsAnals,
    ("multi", "vernacular"): WritingSystemServices.kwsVerns,
    ("multi", "all"): WritingSystemServices.kwsAnalVerns,
}


class CustomFieldOperations(BaseOperations):
    """
    This class provides operations for managing custom fields in a
    FieldWorks project.

    Custom fields extend the FLEx data model by allowing users to add
    additional fields to various object classes (entries, senses, examples,
    etc.). These fields can store strings, integers, dates, or references
    to lists/objects.

    Field Types:
        - String: Single-line text (one writing system)
        - MultiString: Multi-line text (multiple writing systems)
        - MultiUnicode: Unicode text (multiple writing systems)
        - Integer: Whole number (e.g., frequency counts)
        - GenDate: Date with flexible precision
        - ReferenceAtom: Single-select from predefined list (dropdown menu)
        - ReferenceCollection: Multi-select from predefined list (checkboxes)
        - OwningAtomic: Multiparagraph text (owned StText)

    This class should be accessed via FLExProject.CustomFields property.

    Usage::

        from flexicon import FLExProject

        project = FLExProject()
        project.OpenProject("my project", writeEnabled=True)

        # Get all custom fields for entries
        entry_fields = project.CustomFields.GetAllFields("LexEntry")
        for field_id, label in entry_fields:
            print(f"Field: {label} (ID: {field_id})")

        # Create a new custom field
        field_id = project.CustomFields.CreateField(
            "LexEntry",
            "DialectVariant",
            "MultiString",
            "vernacular"
        )

        # Get and set field values
        entry = project.LexEntry.Find("run")
        project.CustomFields.SetValue(entry, "DialectVariant", "runnin'", "en")
        value = project.CustomFields.GetValue(entry, "DialectVariant", "en")
        print(value)  # "runnin'"

        project.CloseProject()
    """

    def __init__(self, project):
        """
        Initialize CustomFieldOperations with a FLExProject instance.

        Args:
            project: The FLExProject instance to operate on.
        """
        super().__init__(project)

    # --- Field Definition Management ---

    @OperationsMethod
    def GetAllFields(self, owner_class):
        """
        Get all custom fields for a given class.

        Args:
            owner_class (str): The class name (e.g., "LexEntry", "LexSense",
                "LexExampleSentence", "MoForm")

        Returns:
            list: List of tuples (field_id, label) for each custom field

        Raises:
            FP_NullParameterError: If owner_class is None
            FP_ParameterError: If owner_class is invalid

        Example:
            >>> # Get all entry-level custom fields
            >>> fields = project.CustomFields.GetAllFields("LexEntry")
            >>> for field_id, label in fields:
            ...     print(f"{label}: {field_id}")
            Etymology Source: 5002
            Dialect: 5003

            >>> # Get all sense-level custom fields
            >>> sense_fields = project.CustomFields.GetAllFields("LexSense")

        Notes:
            - Returns empty list if no custom fields are defined
            - Field IDs are unique across the project
            - Labels are the display names shown in FLEx UI
            - Only returns custom fields, not built-in fields
            - Common classes: LexEntry, LexSense, LexExampleSentence, MoForm

        See Also:
            FindField, CreateField, GetFieldName
        """
        self._ValidateParam(owner_class, "owner_class")

        if not owner_class or not owner_class.strip():
            raise FP_ParameterError("Owner class cannot be empty")

        # Get the class ID
        class_id = self._GetClassID(owner_class)

        # Get custom fields from metadata cache
        mdc = IFwMetaDataCacheManaged(self.project.project.MetaDataCacheAccessor)

        custom_fields = []
        for flid in mdc.GetFields(class_id, False, int(CellarPropertyTypeFilter.All)):
            if self.project.project.GetIsCustomField(flid):
                label = mdc.GetFieldLabel(flid)
                custom_fields.append((flid, label))

        return custom_fields

    @OperationsMethod
    def CreateField(
        self,
        owner_class,
        name,
        field_type,
        ws_type=None,
        destination_class=None,
        list_root=None,
        ws_selector=None,
        help_string="",
        **kwargs,
    ):
        """
        Create a new custom field (issue #1274).

        Every field type the FLEx Custom Fields dialog can create is
        supported, including the object-valued shapes that need a
        destination class: list-backed references and multiparagraph
        ``StText``. Pair with ``GetFieldShape`` to replicate a field from
        another project: read the shape there, pass it back here.

        Args:
            owner_class (str): The class name (e.g., "LexEntry", "LexSense",
                "LexExampleSentence", "MoForm")
            name (str): The field name/label (max 100 characters; LCM
                truncates longer names silently, so flexicon refuses them)
            field_type (str): One of "String", "MultiString",
                "MultiUnicode", "Integer", "GenDate", "ReferenceAtom"
                (alias "ReferenceAtomic"), "ReferenceCollection",
                "OwningAtomic" (alias "Multiparagraph")
            ws_type (str, optional): Writing-system family for text fields:
                "analysis", "vernacular", or "all" (multi-WS types only),
                or a selector name such as "kwsAnalVerns". Defaults to
                "analysis".
            destination_class (int or str, optional): Destination class id
                or class name for object-valued types. Defaults to
                CmPossibility for reference types and StText for
                OwningAtomic; pass the source project's
                ``destinationClassId``/``destinationClassName`` when
                replicating (e.g. a CmPossibility subclass).
            list_root (str or Guid or object, optional): Possibility-list
                root for reference types: a Guid string (as returned by
                ``GetFieldShape``'s ``listRootId``), a System.Guid, or a
                list object with a ``Guid`` attribute. Required for
                ReferenceAtom/ReferenceCollection, refused otherwise.
            ws_selector (int, optional): Exact LCM writing-system selector
                (``GetFieldShape``'s ``wsSelector``) for text fields.
                Wins over ``ws_type`` when both are given.
            help_string (str, optional): Help/description text shown in FLEx.

        Returns:
            int: The field ID (flid) of the newly created field

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled
            FP_NullParameterError: If required parameters are None
            FP_ParameterError: If parameters are invalid, a shape parameter
                does not apply to the field type, or the field exists
            FP_TransactionError: If called inside an open UnitOfWork (see
                "Transaction Safety" below)

        Example:
            >>> # Replicate a list-backed field from another project
            >>> shape = source.CustomFields.GetFieldShape(source_flid)
            >>> field_id = project.CustomFields.CreateField(
            ...     "LexSense", "Region", "ReferenceAtom",
            ...     destination_class=shape["destinationClassId"],
            ...     list_root=shape["listRootId"],
            ... )

            >>> # Multiparagraph (StText) field
            >>> notes_id = project.CustomFields.CreateField(
            ...     "LexEntry", "Field Notes", "Multiparagraph"
            ... )

        Transaction Safety:
            Schema creation follows FLEx's own dialog recipe
            (AddCustomFieldDlg.SaveCustomFieldsToDB): a liblcm
            ``FieldDescription`` whose ``UpdateCustomField()`` runs inside
            its own non-undoable unit of work. That sequence -- not raw
            ``IFwMetaDataCacheManaged.AddCustomField`` -- is what registers
            existing objects as modified so the new field persists instead
            of becoming a ghost field that corrupts the project on reopen
            (issue #21).

            A non-undoable task cannot nest inside an already-open task, so
            CreateField refuses with FP_TransactionError while any
            UnitOfWork is open: under ``undoable=False`` (the session-long
            envelope) always, and under ``undoable=True`` (the default)
            only inside an ``UndoableOperation``/``Transaction`` block.
            Call it between operations. See docs/CUSTOM_FIELDS.md.

        See Also:
            GetFieldShape, GetAllFields, FindField, DeleteField
        """
        self._EnsureWriteEnabled()

        # camelCase aliases, matching the issue/GetFieldShape vocabulary.
        if destination_class is None:
            destination_class = kwargs.pop("destinationClass", None)
        if list_root is None:
            list_root = kwargs.pop("listRoot", None)
        if ws_selector is None:
            ws_selector = kwargs.pop("wsSelector", None)
        if kwargs:
            raise FP_ParameterError(
                f"CreateField: unexpected argument(s): {', '.join(sorted(kwargs))}"
            )

        self._ValidateParam(owner_class, "owner_class")
        self._ValidateParam(name, "name")
        self._ValidateParam(field_type, "field_type")

        if not owner_class.strip() or not name.strip() or not field_type.strip():
            raise FP_ParameterError("Parameters cannot be empty")
        if len(name) > 100:
            raise FP_ParameterError(
                "Field name exceeds 100 characters; LCM would truncate it silently"
            )

        canonical_type = _CUSTOM_FIELD_TYPE_ALIASES.get(field_type, field_type)
        spec = _CUSTOM_FIELD_TYPE_SPECS.get(canonical_type)
        if spec is None:
            valid = sorted(_CUSTOM_FIELD_TYPE_SPECS) + sorted(_CUSTOM_FIELD_TYPE_ALIASES)
            raise FP_ParameterError(
                f"Invalid field type '{field_type}'. Valid types: {', '.join(valid)}"
            )

        # Shape parameters that do not apply to this type are refused, not
        # silently dropped: a dropped destination class or list root is
        # exactly how a replicated field ends up pointing at the wrong
        # class with no error anywhere (issue #1274).
        if destination_class is not None and spec["destination"] is None:
            raise FP_ParameterError(
                f"destination_class does not apply to {canonical_type} fields"
            )
        if list_root is not None and not spec["list_root"]:
            raise FP_ParameterError(
                f"list_root does not apply to {canonical_type} fields"
            )
        if spec["list_root"] and list_root is None:
            raise FP_ParameterError(
                f"{canonical_type} fields require list_root (the possibility "
                "list's Guid, e.g. GetFieldShape's listRootId from the "
                "source project)"
            )
        if (ws_type is not None or ws_selector is not None) and spec["ws"] is None:
            raise FP_ParameterError(
                f"ws_type/ws_selector do not apply to {canonical_type} fields"
            )

        if self.FindField(owner_class, name) is not None:
            raise FP_ParameterError(
                f"Custom field '{name}' already exists for {owner_class}"
            )

        class_id = self._GetClassID(owner_class)
        destination_id = self._ResolveDestinationClass(destination_class, spec)
        list_root_guid = self._ResolveListRoot(list_root)
        selector = self._ResolveWsSelector(canonical_type, spec, ws_type, ws_selector)

        # Refuse inside an open UnitOfWork. This is not because LCM rejects
        # schema mutation there (it does not -- AddCustomField never
        # consults the undo stack); it is because the safe recipe below
        # opens its own non-undoable task, and beginning a second task
        # while one is open makes liblcm roll back the open unit of work
        # before throwing. Refusing up front keeps the caller's work safe.
        action_handler = self.project.project.ActionHandlerAccessor
        if getattr(action_handler, "CurrentDepth", 0) > 0:
            raise FP_TransactionError(
                "CreateField cannot run inside an open UnitOfWork: schema "
                "creation runs FieldDescription.UpdateCustomField in its "
                "own non-undoable unit of work (the FLEx Custom Fields "
                "dialog recipe), and a second task cannot nest inside the "
                "open one. Under undoable=False the session envelope is "
                "always open; reopen with undoable=True (the default) and "
                "call CreateField between operations, not inside an "
                "UndoableOperation/Transaction block. "
                "Do NOT bypass this guard with raw "
                "IFwMetaDataCacheManaged.AddCustomField: it skips "
                "RegisterObjectAsModified, the field is created in memory "
                "only, and SetValue writes data referencing a ghost field "
                "that corrupts the project on next FLEx UI open (issue "
                "#21). See docs/CUSTOM_FIELDS.md."
            )

        # FieldDescription is liblcm's production schema path: for a new
        # field UpdateCustomField() calls AddCustomField, then
        # UpdateCustomField on the metadata cache, then registers every
        # existing owner instance as modified for value types -- the step
        # raw AddCustomField skips. flexicon supplies the non-undoable
        # unit of work the dialog supplies, nothing more.
        description = FieldDescription(self.project.project)
        description.Class = class_id
        description.Type = spec["cellar"]
        description.Name = name
        description.Userlabel = name
        # The HelpString/Userlabel setters dereference the value, so None
        # would crash inside LCM; always hand them a string.
        description.HelpString = help_string or ""
        description.DstCls = destination_id
        description.WsSelector = selector
        description.ListRootId = list_root_guid

        try:
            NonUndoableUnitOfWorkHelper.Do(
                action_handler,
                System.Action(description.UpdateCustomField),
            )
        except System.Exception as e:
            raise FP_TransactionError(
                f"CreateField failed for {owner_class}.{name} "
                f"({canonical_type}): {e}"
            ) from e
        finally:
            # FieldDescriptors() caches the schema rows process-wide; a
            # stale cache would hide the field just created (the dialog
            # clears it after every save for the same reason).
            FieldDescription.ClearDataAbout()

        if not description.Id:
            raise FP_TransactionError(
                f"CreateField did not install {owner_class}.{name} "
                f"({canonical_type}); no field id was assigned"
            )
        return description.Id

    def _ResolveDestinationClass(self, destination_class, spec):
        """Destination class id for CreateField (0 for value types)."""
        if spec["destination"] is None:
            return 0
        if destination_class is None:
            return spec["destination"]
        if isinstance(destination_class, bool):
            raise FP_ParameterError("destination_class must be a class id or name")
        if isinstance(destination_class, int):
            if destination_class <= 0:
                raise FP_ParameterError("destination_class id must be positive")
            return destination_class
        if isinstance(destination_class, str) and destination_class.strip():
            return self._GetClassID(destination_class.strip())
        raise FP_ParameterError("destination_class must be a class id or name")

    def _ResolveListRoot(self, list_root):
        """Possibility-list root Guid for CreateField (Empty when N/A)."""
        if list_root is None:
            return System.Guid.Empty
        guid = getattr(list_root, "Guid", list_root)
        if isinstance(guid, str):
            try:
                guid = System.Guid.Parse(guid)
            except (System.Exception, ValueError, TypeError) as e:
                raise FP_ParameterError(
                    f"list_root is not a valid Guid: {list_root!r}"
                ) from e
        if guid == System.Guid.Empty:
            raise FP_ParameterError("list_root cannot be the empty Guid")
        return guid

    def _ResolveWsSelector(self, canonical_type, spec, ws_type, ws_selector):
        """Writing-system selector for CreateField (0 for non-text types)."""
        if spec["ws"] is None:
            return 0
        if ws_selector is not None:
            if isinstance(ws_selector, bool) or not isinstance(ws_selector, int):
                raise FP_ParameterError("ws_selector must be an int selector")
            # A String field holds one WS alternative; a multi-WS selector
            # on it is a shape the FLEx dialog cannot represent (it would
            # have created MultiUnicode), so refuse rather than store a
            # selector no reader interprets the same way.
            multi_selectors = {
                WritingSystemServices.kwsAnals,
                WritingSystemServices.kwsVerns,
                WritingSystemServices.kwsAnalVerns,
                WritingSystemServices.kwsVernAnals,
            }
            if spec["ws"] == "single" and ws_selector in multi_selectors:
                raise FP_ParameterError(
                    f"ws_selector {ws_selector} selects multiple writing "
                    "systems; use MultiUnicode for that shape, not String"
                )
            if ws_selector == 0:
                raise FP_ParameterError("ws_selector cannot be 0 for a text field")
            return ws_selector
        if ws_type is None:
            ws_type = "analysis"
        if ws_type in _WS_SELECTOR_NAMES:
            return self._ResolveWsSelector(
                canonical_type, spec, None, _WS_SELECTOR_NAMES[ws_type]
            )
        selector = _WS_TYPE_SELECTORS.get((spec["ws"], ws_type))
        if selector is None:
            raise FP_ParameterError(
                f"Invalid ws_type '{ws_type}' for {canonical_type}. "
                "Valid: 'analysis', 'vernacular'"
                + (", 'all'" if spec["ws"] == "multi" else "")
                + ", or a selector name such as 'kwsAnal'"
            )
        return selector

    @OperationsMethod
    def DeleteField(self, field_id):
        """
        Delete a custom field from the project.

        Args:
            field_id (int): The field ID to delete

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled
            FP_NullParameterError: If field_id is None
            FP_ParameterError: If field_id is invalid or is not a custom field

        Example:
            >>> field_id = project.CustomFields.FindField("LexEntry", "OldField")
            >>> if field_id:
            ...     project.CustomFields.DeleteField(field_id)

        Warning:
            - This is a destructive operation
            - All data stored in this field will be lost
            - Cannot be undone
            - Field deletion affects all objects in the project
            - Use FLEx UI for safe field management

        Notes:
            - Only custom fields can be deleted (not built-in fields)
            - Field is removed from project schema
            - Data stored in field is permanently deleted
            - Recommended to use FLEx UI: Tools > Configure > Custom Fields

        See Also:
            CreateField, GetAllFields
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(field_id, "field_id")

        # Verify it's a custom field
        if not self.project.project.GetIsCustomField(field_id):
            raise FP_ParameterError("Field ID does not refer to a custom field")

        # Note: Actual deletion of custom fields through LCM API is complex
        # and should be done through FLEx UI for safety
        raise NotImplementedError(
            "Custom field deletion must be done through FLEx UI: " "Tools > Configure > Custom Fields"
        )

    @OperationsMethod
    def FindField(self, owner_class, name):
        """
        Find a custom field by owner class and name.

        Args:
            owner_class (str): The class name (e.g., "LexEntry", "LexSense")
            name (str): The field name/label to search for (case-sensitive)

        Returns:
            int or None: The field ID if found, None otherwise

        Raises:
            FP_NullParameterError: If owner_class or name is None
            FP_ParameterError: If owner_class is invalid

        Example:
            >>> # Find entry-level custom field
            >>> field_id = project.CustomFields.FindField("LexEntry", "Etymology Source")
            >>> if field_id:
            ...     print(f"Found field: {field_id}")
            ... else:
            ...     print("Field not found")

            >>> # Find sense-level custom field
            >>> domain_field = project.CustomFields.FindField("LexSense", "Semantic Domain Notes")

        Notes:
            - Search is case-sensitive
            - Returns None if field doesn't exist (doesn't raise exception)
            - Only searches custom fields, not built-in fields
            - Field name must match exactly (including spaces, punctuation)
            - Use GetAllFields() to see all available field names

        See Also:
            GetAllFields, GetFieldName
        """
        self._ValidateParam(owner_class, "owner_class")

        if not owner_class.strip() or not name.strip():
            return None

        # Get all custom fields and search by name. NFD-normalize both
        # sides: FLEx stores Unicode in NFD, Python source is typically
        # NFC; a user looking up "Etymologie Detaillee" with NFC e-acute
        # would silently miss against NFD-stored data. (issue #125)
        target = normalize_match_key(name, casefold=False)
        fields = self.GetAllFields(owner_class)
        for field_id, label in fields:
            if normalize_match_key(label, casefold=False) == target:
                return field_id

        return None

    @OperationsMethod
    def GetFieldType(self, field_id):
        """
        Get the data type of a custom field.

        Args:
            field_id (int): The field ID

        Returns:
            CellarPropertyType: The field type enumeration value

        Raises:
            FP_NullParameterError: If field_id is None
            FP_ParameterError: If field_id is invalid

        Example:
            >>> field_id = project.CustomFields.FindField("LexEntry", "Frequency")
            >>> field_type = project.CustomFields.GetFieldType(field_id)
            >>> if field_type == CellarPropertyType.Integer:
            ...     print("This is an integer field")

            >>> # Check if field is multi-string type
            >>> if project.CustomFields.IsMultiString(field_id):
            ...     print("This field supports multiple writing systems")

        Notes:
            - Returns CellarPropertyType enumeration value
            - Common types: String, MultiString, MultiUnicode, Integer,
              GenDate, ReferenceAtom, ReferenceCollection
            - Use IsMultiString(), IsListType() helper methods for checks
            - Field type cannot be changed after creation

        See Also:
            IsMultiString, IsListType, GetFieldName
        """
        self._ValidateParam(field_id, "field_id")

        mdc = IFwMetaDataCacheManaged(self.project.project.MetaDataCacheAccessor)

        try:
            field_type = CellarPropertyType(mdc.GetFieldType(field_id))
            return field_type
        except (AttributeError, KeyError, ValueError, System.Exception):
            raise FP_ParameterError("Invalid field ID")

    @OperationsMethod
    def GetFieldName(self, field_id):
        """
        Get the name/label of a custom field.

        Args:
            field_id (int): The field ID

        Returns:
            str: The field name/label

        Raises:
            FP_NullParameterError: If field_id is None
            FP_ParameterError: If field_id is invalid

        Example:
            >>> field_id = 5002
            >>> name = project.CustomFields.GetFieldName(field_id)
            >>> print(name)
            Etymology Source

        Notes:
            - Returns the display label shown in FLEx UI
            - Name is user-defined when field is created
            - Returns empty string if field has no label (rare)

        See Also:
            SetFieldName, FindField, GetAllFields
        """
        self._ValidateParam(field_id, "field_id")

        mdc = IFwMetaDataCacheManaged(self.project.project.MetaDataCacheAccessor)

        try:
            return mdc.GetFieldLabel(field_id) or ""
        except (AttributeError, KeyError, ValueError, System.Exception):
            raise FP_ParameterError("Invalid field ID")

    @OperationsMethod
    def GetFieldShape(self, field_id):
        """
        Return the full schema shape of a custom field (issue #1369 /
        umbrella #1274).

        Everything ``CreateField`` needs to replicate the field in another
        project, so consumers never need raw metadata-cache access.

        Args:
            field_id (int): The field ID (flid)

        Returns:
            dict: Keys ``fieldType`` (``CellarPropertyType``), ``name``,
            ``label``, ``helpString``, ``ownerClassId``, ``wsSelector``
            (LCM writing-system selector from ``GetFieldWs``; also under
            the historical ``writingSystem`` key), ``listRootId`` (the
            possibility-list root Guid as a string, empty when not a list
            field), ``destinationClassId``, and ``destinationClassName``
            (``0``/``""`` when not object-valued).

        Raises:
            FP_NullParameterError: If field_id is None
            FP_ParameterError: If field_id is invalid

        Example:
            >>> flid = project.CustomFields.FindField("LexSense", "Region")
            >>> if flid:
            ...     shape = project.CustomFields.GetFieldShape(flid)
            ...     print(shape["destinationClassName"], shape["listRootId"])

        See Also:
            CreateField, GetAllFields, GetFieldType, IsListType
        """
        self._ValidateParam(field_id, "field_id")

        mdc = IFwMetaDataCacheManaged(self.project.project.MetaDataCacheAccessor)

        try:
            field_type = CellarPropertyType(mdc.GetFieldType(field_id))
            ws_selector = int(mdc.GetFieldWs(field_id))
            # GetFieldListRoot returns a Guid (the list's identity), not a
            # class id -- the #1369 slice int()-converted it under the
            # name listRootClassId, which cannot survive a live Guid.
            list_root = mdc.GetFieldListRoot(field_id)
            destination_class_id = int(mdc.GetDstClsId(field_id))
            destination_class_name = mdc.GetDstClsName(field_id) or ""
            name = mdc.GetFieldName(field_id) or ""
            label = mdc.GetFieldLabel(field_id) or ""
            help_string = mdc.GetFieldHelp(field_id) or ""
            owner_class_id = int(mdc.GetOwnClsId(field_id))
        except (AttributeError, KeyError, ValueError, System.Exception):
            raise FP_ParameterError("Invalid field ID")

        list_root_id = "" if list_root == System.Guid.Empty else str(list_root)
        return {
            "fieldType": field_type,
            "name": name,
            "label": label,
            "helpString": help_string,
            "ownerClassId": owner_class_id,
            "wsSelector": ws_selector,
            "writingSystem": ws_selector,
            "listRootId": list_root_id,
            "destinationClassId": destination_class_id,
            "destinationClassName": destination_class_name,
        }

    @OperationsMethod
    def SetFieldName(self, field_id, name):
        """
        Set/rename the label of a custom field.

        Args:
            field_id (int): The field ID
            name (str): The new field name/label

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled
            FP_NullParameterError: If field_id or name is None
            FP_ParameterError: If field_id is invalid or name is empty

        Example:
            >>> field_id = project.CustomFields.FindField("LexEntry", "OldName")
            >>> if field_id:
            ...     project.CustomFields.SetFieldName(field_id, "NewName")

        Warning:
            - Renaming fields may affect exports and scripts
            - Other users/systems may reference fields by name
            - Consider backward compatibility before renaming
            - Recommended to use FLEx UI for field management

        Notes:
            - Changes the display label in FLEx UI
            - Does not affect field ID (which remains constant)
            - Does not affect stored data
            - Name change is immediate
            - Should be unique within the class (not enforced)

        See Also:
            GetFieldName, FindField
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(field_id, "field_id")

        if not name.strip():
            raise FP_ParameterError("Field name cannot be empty")

        # Verify field exists
        try:
            self.GetFieldName(field_id)
        except (AttributeError, KeyError, ValueError, System.Exception):
            raise FP_ParameterError("Invalid field ID")

        # Note: Renaming custom fields through LCM API is not commonly supported
        raise NotImplementedError(
            "Custom field renaming must be done through FLEx UI: " "Tools > Configure > Custom Fields"
        )

    # --- Field Values (Generic) ---

    @OperationsMethod
    def GetValue(self, obj, field_name, ws=None):
        """
        Get the value of a custom field for an object.

        Args:
            obj: The object (ILexEntry, ILexSense, etc.) or HVO
            field_name (str): The custom field name
            ws (str or int, optional): Writing system (tag or handle) for
                multi-string fields. If None, returns best analysis/vernacular.

        Returns:
            Value depends on field type:
            - String/MultiString: str
            - Integer: int
            - ReferenceAtom: str (short name of referenced item)
            - ReferenceCollection: list of str
            - GenDate: GenDate value
            - OwningAtomic multiparagraph (StText): list of str (issue #1371)

        Raises:
            FP_NullParameterError: If obj or field_name is None
            FP_ParameterError: If field not found or obj invalid

        Example:
            >>> entry = project.LexEntry.Find("run")
            >>> # Get string field value
            >>> etym = project.CustomFields.GetValue(entry, "Etymology Source")
            >>> print(etym)
            Latin currere

            >>> # Get multi-string field with specific WS
            >>> dialect = project.CustomFields.GetValue(entry, "Dialect", "en")
            >>> print(dialect)
            runnin'

            >>> # Get integer field
            >>> freq = project.CustomFields.GetValue(entry, "Frequency")
            >>> print(freq)
            42

            >>> # Get list field
            >>> regions = project.CustomFields.GetValue(sense, "Regions")
            >>> print(regions)
            ['North', 'East']

        Notes:
            - Returns empty string/0/[] if field is empty
            - For multi-string fields without ws specified, returns best alternative
            - For list fields (ReferenceCollection), returns list of short names
            - Field must exist for the object's class
            - Use GetFieldType() to determine expected return type

        See Also:
            SetValue, ClearValue, GetListValues
        """
        self._ValidateParam(obj, "obj")

        # Resolve object and get class name
        obj = self._Resolve(obj, "CmObject")
        class_name = obj.ClassName

        # Find the field
        field_id = self._FindFieldForObject(class_name, field_name)
        if field_id is None:
            raise FP_ParameterError(f"Custom field '{field_name}' not found for {class_name}")

        # Get the value using existing FLExProject method
        ws_handle = None
        if ws is not None:
            ws_handle = self._GetWSHandle(ws)

        return self.project.GetCustomFieldValue(obj, field_id, ws_handle)

    @OperationsMethod
    def SetValue(self, obj, field_name, value, ws=None):
        """
        Set the value of a custom field for an object.

        Args:
            obj: The object (ILexEntry, ILexSense, etc.) or HVO
            field_name (str): The custom field name
            value: The value to set (type depends on field type)
            ws (str or int, optional): Writing system (tag or handle) for
                multi-string fields. Defaults to default analysis WS.

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled
            FP_NullParameterError: If obj or field_name is None
            FP_ParameterError: If field not found, obj invalid, or value
                type doesn't match field type

        Example:
            >>> entry = project.LexEntry.Find("run")
            >>> # Set string field
            >>> project.CustomFields.SetValue(entry, "Etymology Source",
            ...                                "Latin currere")

            >>> # Set multi-string field with specific WS
            >>> project.CustomFields.SetValue(entry, "Dialect", "runnin'", "en")

            >>> # Set integer field
            >>> project.CustomFields.SetValue(entry, "Frequency", 42)

            >>> # Set a list field (single-select name, or list of names)
            >>> project.CustomFields.SetValue(sense, "Region", "North")
            >>> project.CustomFields.SetValue(sense, "Regions", ["North", "East"])

        Notes:
            - Every custom-field type is settable here (issue #1274/#1275
              matrix): String/MultiString/MultiUnicode take str, Integer
              takes int, GenDate takes a GenDate or "YYYY-MM-DD" string,
              ReferenceAtom takes a possibility name/object (None or ""
              clears), ReferenceCollection takes a list of names/objects
              (empty list clears), and OwningAtomic multiparagraph
              (StText) fields take a list of paragraph strings
              (issue #1375 / umbrella #1275)
            - For multi-string fields, ws parameter is required or uses default
            - Overwrites existing value

        See Also:
            GetValue, ClearValue, AddListValue, SetListFieldSingle
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(obj, "obj")

        # Resolve object and get class name
        obj = self._Resolve(obj, "CmObject")
        class_name = obj.ClassName

        # Find the field
        field_id = self._FindFieldForObject(class_name, field_name)
        if field_id is None:
            raise FP_ParameterError(f"Custom field '{field_name}' not found for {class_name}")

        # Determine field type and use appropriate setter
        field_type = self.GetFieldType(field_id)

        if field_type == CellarPropertyType.Integer:
            self._ValidateParam(value, "value")
            # bool is an int subclass; True silently becoming 1 in a
            # number field is never what the caller meant.
            if isinstance(value, bool) or not isinstance(value, int):
                raise FP_ParameterError("Value must be an integer")
            self.project.LexiconSetFieldInteger(obj, field_id, value)

        elif field_type == CellarPropertyType.GenDate:
            self.project.LexiconSetFieldGenDate(obj, field_id, value)

        elif field_type == CellarPropertyType.ReferenceAtom:
            if value is None or value == "":
                self.project.LexiconClearListFieldSingle(obj, field_id)
            else:
                self.project.LexiconSetListFieldSingle(obj, field_id, value)

        elif field_type == CellarPropertyType.ReferenceCollection:
            if not isinstance(value, (list, tuple)):
                raise FP_ParameterError(
                    "Value must be a list of possibility names/objects "
                    "for ReferenceCollection fields"
                )
            if value:
                self.project.LexiconSetListFieldMultiple(obj, field_id, list(value))
            else:
                self._ClearReferenceCollection(obj, field_id)

        elif field_type in FLExLCM.CellarAllStringTypes:
            # String or MultiString field
            if not isinstance(value, str):
                raise FP_ParameterError("Value must be a string")
            ws_handle = None
            if ws is not None:
                ws_handle = self._GetWSHandle(ws)
            self.project.LexiconSetFieldText(obj, field_id, value, ws_handle)

        elif field_type == CellarPropertyType.OwningAtomic:
            if not isinstance(value, list):
                raise FP_ParameterError(
                    "Value must be a list of strings for multiparagraph (StText) fields"
                )
            ws_handle = None
            if ws is not None:
                ws_handle = self._GetWSHandle(ws)
            self.project.LexiconSetFieldMultiparagraphStText(
                obj, field_id, value, ws_handle
            )

        else:
            raise FP_ParameterError(
                f"SetValue does not support field type {field_type}; "
                "supported types are String, MultiString, MultiUnicode, "
                "Integer, GenDate, ReferenceAtom, ReferenceCollection, "
                "and OwningAtomic (multiparagraph StText)."
            )

    @OperationsMethod
    def ClearValue(self, obj, field_name, ws=None):
        """
        Clear the value of a custom field for an object.

        Args:
            obj: The object (ILexEntry, ILexSense, etc.) or HVO
            field_name (str): The custom field name
            ws (str or int, optional): Writing system for multi-string fields.
                If None, clears all writing systems.

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled
            FP_NullParameterError: If obj or field_name is None
            FP_ParameterError: If field not found or obj invalid

        Example:
            >>> entry = project.LexEntry.Find("run")
            >>> # Clear a field value
            >>> project.CustomFields.ClearValue(entry, "Etymology Source")

            >>> # Clear specific writing system in multi-string field
            >>> project.CustomFields.ClearValue(entry, "Dialect", "en")

        Notes:
            - For multi-string fields without ws, clears all writing systems
            - For single-string fields, ws parameter is ignored
            - Sets field to empty/null value
            - For integer fields, sets to 0
            - For list fields, removes all references
            - For multiparagraph ``StText`` (OwningAtomic) fields, clears all
              paragraphs (issue #1385; same effect as ``SetValue(..., [])``)

        See Also:
            SetValue, GetValue
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(obj, "obj")

        # Resolve object and get class name
        obj = self._Resolve(obj, "CmObject")
        class_name = obj.ClassName

        # Find the field
        field_id = self._FindFieldForObject(class_name, field_name)
        if field_id is None:
            raise FP_ParameterError(f"Custom field '{field_name}' not found for {class_name}")

        # Get field type to determine how to clear
        mdc = IFwMetaDataCacheManaged(self.project.project.MetaDataCacheAccessor)
        field_type = CellarPropertyType(mdc.GetFieldType(field_id))

        # Every type clears through its own primitive. Routing the
        # non-string types into LexiconClearField (string-only) is what
        # made this method's documented Integer/list behaviour raise
        # instead (issue #1274/#1275 matrix).
        if field_type == CellarPropertyType.OwningAtomic:
            ws_handle = None
            if ws is not None:
                ws_handle = self._GetWSHandle(ws)
            self.project.LexiconSetFieldMultiparagraphStText(
                obj, field_id, [], ws_handle
            )
            return

        if field_type == CellarPropertyType.Integer:
            self.project.LexiconSetFieldInteger(obj, field_id, 0)
            return

        if field_type == CellarPropertyType.GenDate:
            self.project.LexiconSetFieldGenDate(obj, field_id, None)
            return

        if field_type == CellarPropertyType.ReferenceAtom:
            self.project.LexiconClearListFieldSingle(obj, field_id)
            return

        if field_type == CellarPropertyType.ReferenceCollection:
            self._ClearReferenceCollection(obj, field_id)
            return

        with self._TransactionCM(f"Clear custom field '{field_name}'"):
            # Handle multi-string fields with specific writing system
            if field_type in FLExLCM.CellarMultiStringTypes and ws is not None:
                # Clear only the specified writing system
                wsHandle = self.project.WSHandle(ws)
                mua = self.project.project.DomainDataByFlid.get_MultiStringProp(obj.Hvo, field_id)
                mua.set_String(wsHandle, None)
            else:
                # Clear all writing systems (or single-value field)
                self.project.LexiconClearField(obj, field_id)

    def _ClearReferenceCollection(self, obj, field_id):
        """Remove every reference from a ReferenceCollection field."""
        # LexiconClearField only accepts string types, so the empty-list
        # paths in SetListFieldMultiple/RemoveListValue used to raise on
        # exactly the call that was supposed to clear the field.
        ddbf = self.project.project.DomainDataByFlid
        with self._TransactionCM("Clear list custom field"):
            count = ddbf.get_VecSize(obj.Hvo, field_id)
            if count:
                ddbf.Replace(obj.Hvo, field_id, 0, count, [], 0)

    # --- List Field Operations ---

    @OperationsMethod
    def GetListValues(self, obj, field_name):
        """
        Get list values from a ReferenceCollection custom field.

        Args:
            obj: The object (ILexEntry, ILexSense, etc.) or HVO
            field_name (str): The custom field name (must be ReferenceCollection type)

        Returns:
            list: List of short names (str) of referenced items

        Raises:
            FP_NullParameterError: If obj or field_name is None
            FP_ParameterError: If field not found, obj invalid, or field
                is not a ReferenceCollection type

        Example:
            >>> sense = entry.SensesOS[0]
            >>> # Get list of regions
            >>> regions = project.CustomFields.GetListValues(sense, "Regions")
            >>> print(regions)
            ['North', 'East', 'West']

            >>> # Check if list is empty
            >>> if not project.CustomFields.GetListValues(entry, "Tags"):
            ...     print("No tags assigned")

        Notes:
            - Only works with ReferenceCollection fields (multi-select lists)
            - Returns empty list if no items are selected
            - Returns short names, not full possibility objects
            - For ReferenceAtom (single-select), use GetValue() instead
            - Order is preserved as stored in database

        See Also:
            AddListValue, RemoveListValue, GetValue
        """
        self._ValidateParam(obj, "obj")

        # Resolve object and get class name
        obj = self._Resolve(obj, "CmObject")
        class_name = obj.ClassName

        # Find the field
        field_id = self._FindFieldForObject(class_name, field_name)
        if field_id is None:
            raise FP_ParameterError(f"Custom field '{field_name}' not found for {class_name}")

        # Verify it's a ReferenceCollection field
        field_type = self.GetFieldType(field_id)
        if field_type != CellarPropertyType.ReferenceCollection:
            raise FP_ParameterError(f"Field '{field_name}' is not a ReferenceCollection type")

        # Get the values
        result = self.project.GetCustomFieldValue(obj, field_id, None)
        if isinstance(result, list):
            return result
        return []

    @OperationsMethod
    def AddListValue(self, obj, field_name, value):
        """
        Add a value to a ReferenceCollection custom field.

        Args:
            obj: The object (ILexEntry, ILexSense, etc.) or HVO
            field_name (str): The custom field name (must be ReferenceCollection type)
            value (str): The value to add (short name or full name of possibility)

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled
            FP_NullParameterError: If obj, field_name, or value is None
            FP_ParameterError: If field not found, obj invalid, field is not
                ReferenceCollection type, or value not found in possibility list

        Example:
            >>> sense = entry.SensesOS[0]
            >>> # Add a region
            >>> project.CustomFields.AddListValue(sense, "Regions", "North")

            >>> # Add multiple values
            >>> for region in ["East", "West"]:
            ...     project.CustomFields.AddListValue(sense, "Regions", region)

        Notes:
            - Only works with ReferenceCollection fields (multi-select lists)
            - Value must exist in the field's possibility list
            - If value already exists, it's not added again (no duplicates)
            - Value is case-sensitive
            - For single-select lists (ReferenceAtom), use SetValue() instead

        See Also:
            RemoveListValue, GetListValues, SetListFieldMultiple
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(obj, "obj")

        # Resolve object and get class name
        obj = self._Resolve(obj, "CmObject")
        class_name = obj.ClassName

        # Find the field
        field_id = self._FindFieldForObject(class_name, field_name)
        if field_id is None:
            raise FP_ParameterError(f"Custom field '{field_name}' not found for {class_name}")

        # Verify it's a ReferenceCollection field
        field_type = self.GetFieldType(field_id)
        if field_type != CellarPropertyType.ReferenceCollection:
            raise FP_ParameterError(f"Field '{field_name}' is not a ReferenceCollection type")

        # Get current values and add new one
        current_values = self.GetListValues(obj, field_name)
        if value not in current_values:
            current_values.append(value)
            # Set the updated list
            self.project.LexiconSetListFieldMultiple(obj, field_id, current_values)

    @OperationsMethod
    def RemoveListValue(self, obj, field_name, value):
        """
        Remove a value from a ReferenceCollection custom field.

        Args:
            obj: The object (ILexEntry, ILexSense, etc.) or HVO
            field_name (str): The custom field name (must be ReferenceCollection type)
            value (str): The value to remove (short name or full name of possibility)

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled
            FP_NullParameterError: If obj, field_name, or value is None
            FP_ParameterError: If field not found, obj invalid, or field is not
                ReferenceCollection type

        Example:
            >>> sense = entry.SensesOS[0]
            >>> # Remove a region
            >>> project.CustomFields.RemoveListValue(sense, "Regions", "North")

            >>> # Remove all values
            >>> for region in project.CustomFields.GetListValues(sense, "Regions"):
            ...     project.CustomFields.RemoveListValue(sense, "Regions", region)

        Notes:
            - Only works with ReferenceCollection fields (multi-select lists)
            - If value doesn't exist, operation succeeds silently (no error)
            - Value is case-sensitive
            - After removing all values, list is empty (not deleted)

        See Also:
            AddListValue, GetListValues, ClearValue
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(obj, "obj")

        # Resolve object and get class name
        obj = self._Resolve(obj, "CmObject")
        class_name = obj.ClassName

        # Find the field
        field_id = self._FindFieldForObject(class_name, field_name)
        if field_id is None:
            raise FP_ParameterError(f"Custom field '{field_name}' not found for {class_name}")

        # Verify it's a ReferenceCollection field
        field_type = self.GetFieldType(field_id)
        if field_type != CellarPropertyType.ReferenceCollection:
            raise FP_ParameterError(f"Field '{field_name}' is not a ReferenceCollection type")

        # Get current values and remove the specified one
        current_values = self.GetListValues(obj, field_name)
        if value in current_values:
            current_values.remove(value)
            # Set the updated list
            if current_values:
                self.project.LexiconSetListFieldMultiple(obj, field_id, current_values)
            else:
                # Clear the field if no values remain
                self._ClearReferenceCollection(obj, field_id)

    # --- Utility Methods ---

    @OperationsMethod
    def GetOwnerClass(self, field_id):
        """
        Get the owner class name for a custom field.

        Args:
            field_id (int): The field ID

        Returns:
            str: The class name (e.g., "LexEntry", "LexSense")

        Raises:
            FP_NullParameterError: If field_id is None
            FP_ParameterError: If field_id is invalid

        Example:
            >>> field_id = 5002
            >>> class_name = project.CustomFields.GetOwnerClass(field_id)
            >>> print(class_name)
            LexEntry

            >>> # Use to determine which objects can use this field
            >>> owner = project.CustomFields.GetOwnerClass(field_id)
            >>> if owner == "LexSense":
            ...     print("This field is for senses")

        Notes:
            - Returns the class that owns the field definition
            - Common classes: LexEntry, LexSense, LexExampleSentence, MoForm
            - Each field belongs to exactly one class
            - Class determines which objects can have this field

        See Also:
            GetAllFields, FindField
        """
        self._ValidateParam(field_id, "field_id")

        mdc = IFwMetaDataCacheManaged(self.project.project.MetaDataCacheAccessor)

        try:
            class_id = mdc.GetOwnClsId(field_id)
            return mdc.GetClassName(class_id)
        except (AttributeError, KeyError, ValueError, System.Exception):
            raise FP_ParameterError("Invalid field ID")

    @OperationsMethod
    def IsMultiString(self, field_id):
        """
        Check if a custom field is a multi-string type.

        Multi-string fields support multiple writing systems (e.g., entering
        the same field in English, French, Spanish).

        Args:
            field_id (int): The field ID

        Returns:
            bool: True if field is MultiString or MultiUnicode, False otherwise

        Raises:
            FP_NullParameterError: If field_id is None
            FP_ParameterError: If field_id is invalid

        Example:
            >>> field_id = project.CustomFields.FindField("LexEntry", "Dialect")
            >>> if project.CustomFields.IsMultiString(field_id):
            ...     # Need to specify writing system when getting/setting
            ...     value_en = project.CustomFields.GetValue(entry, "Dialect", "en")
            ...     value_fr = project.CustomFields.GetValue(entry, "Dialect", "fr")
            ... else:
            ...     # Single string, no WS needed
            ...     value = project.CustomFields.GetValue(entry, "Dialect")

        Notes:
            - MultiString and MultiUnicode both return True
            - Single String fields return False
            - Multi-string fields require WS parameter in GetValue/SetValue
            - Useful for determining API usage pattern

        See Also:
            IsListType, GetFieldType
        """
        self._ValidateParam(field_id, "field_id")

        field_type = self.GetFieldType(field_id)
        return field_type in FLExLCM.CellarMultiStringTypes

    @OperationsMethod
    def IsListType(self, field_id):
        """
        Check if a custom field is a list (reference) type.

        List fields reference possibility lists (e.g., selecting from
        predefined options like regions, tags, categories).

        Args:
            field_id (int): The field ID

        Returns:
            bool: True if field is ReferenceAtom or ReferenceCollection,
                False otherwise

        Raises:
            FP_NullParameterError: If field_id is None
            FP_ParameterError: If field_id is invalid

        Example:
            >>> field_id = project.CustomFields.FindField("LexSense", "Region")
            >>> if project.CustomFields.IsListType(field_id):
            ...     # Use list-specific methods
            ...     values = project.CustomFields.GetListValues(sense, "Region")
            ...     project.CustomFields.AddListValue(sense, "Region", "North")
            ... else:
            ...     # Use regular GetValue/SetValue
            ...     value = project.CustomFields.GetValue(sense, "Region")

            >>> # Check if multi-select list
            >>> field_type = project.CustomFields.GetFieldType(field_id)
            >>> if field_type == CellarPropertyType.ReferenceCollection:
            ...     print("Multi-select list")
            ... elif field_type == CellarPropertyType.ReferenceAtom:
            ...     print("Single-select list")

        Notes:
            - ReferenceAtom = single-select list (radio buttons)
            - ReferenceCollection = multi-select list (checkboxes)
            - Both return True for this method
            - List fields reference possibility lists defined in project
            - Use GetListValues/AddListValue for ReferenceCollection
            - Use GetValue/SetValue for ReferenceAtom

        See Also:
            IsMultiString, GetFieldType, GetListValues, AddListValue
        """
        self._ValidateParam(field_id, "field_id")

        field_type = self.GetFieldType(field_id)
        return field_type in (CellarPropertyType.ReferenceAtom, CellarPropertyType.ReferenceCollection)

    @OperationsMethod
    def IsStringType(self, field_id):
        """
        Check if a custom field is a string type.

        String fields store text data (single or multiple writing systems).

        Args:
            field_id (int): The field ID

        Returns:
            bool: True if field is String, MultiString, or MultiUnicode,
                False otherwise

        Raises:
            FP_NullParameterError: If field_id is None
            FP_ParameterError: If field_id is invalid

        Example:
            >>> field_id = project.CustomFields.FindField("LexEntry", "Etymology")
            >>> if project.CustomFields.IsStringType(field_id):
            ...     # Can use GetValue/SetValue with string
            ...     value = project.CustomFields.GetValue(entry, "Etymology")
            ...     project.CustomFields.SetValue(entry, "Etymology", "New value")
            ... else:
            ...     # Use type-specific methods (Integer, List, etc.)
            ...     pass

            >>> # Determine if it's single vs multi-string
            >>> if project.CustomFields.IsStringType(field_id):
            ...     if project.CustomFields.IsMultiString(field_id):
            ...         print("Multi-string field (multiple writing systems)")
            ...     else:
            ...         print("Single string field")

        Notes:
            - Returns True for String, MultiString, and MultiUnicode types
            - Returns False for Integer, GenDate, Reference types
            - String types can use GetValue/SetValue with str values
            - Use IsMultiString() to distinguish single vs multi-string
            - Useful for type checking before operations

        See Also:
            IsMultiString, IsListType, GetFieldType
        """
        self._ValidateParam(field_id, "field_id")

        field_type = self.GetFieldType(field_id)
        return field_type in FLExLCM.CellarAllStringTypes

    @OperationsMethod
    def ClearField(self, obj, field_name, ws=None):
        """
        Clear a custom field value for an object.

        This is an alias for ClearValue() provided for FlexTools compatibility.

        Args:
            obj: The object (ILexEntry, ILexSense, etc.) or HVO
            field_name (str): The custom field name
            ws (str or int, optional): Writing system for multi-string fields.
                If None, clears all writing systems.

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled
            FP_NullParameterError: If obj or field_name is None
            FP_ParameterError: If field not found or obj invalid

        Example:
            >>> entry = project.LexEntry.Find("run")
            >>> # Clear a field (FlexTools-style API)
            >>> project.CustomFields.ClearField(entry, "Etymology Source")

            >>> # This is equivalent to:
            >>> project.CustomFields.ClearValue(entry, "Etymology Source")

        Notes:
            - This is a convenience alias for ClearValue()
            - Provided for compatibility with FlexTools scripts
            - Both methods do exactly the same thing
            - For multi-string fields without ws, clears all writing systems
            - For integer fields, sets to 0
            - For list fields, removes all references

        See Also:
            ClearValue, SetValue, GetValue
        """
        return self.ClearValue(obj, field_name, ws)

    @OperationsMethod
    def SetListFieldSingle(self, obj, field_name, value):
        """
        Set the value of a ReferenceAtom (single-select list) custom field.

        Args:
            obj: The object (ILexEntry, ILexSense, etc.) or HVO
            field_name (str): The custom field name (must be ReferenceAtom type)
            value (str): The value to set (short name or full name of possibility)

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled
            FP_NullParameterError: If obj, field_name, or value is None
            FP_ParameterError: If field not found, obj invalid, field is not
                ReferenceAtom type, or value not found in possibility list

        Example:
            >>> sense = entry.SensesOS[0]
            >>> # Set a single-select field
            >>> project.CustomFields.SetListFieldSingle(sense, "Primary Region", "North")

            >>> # Change the value
            >>> project.CustomFields.SetListFieldSingle(sense, "Primary Region", "South")

        Notes:
            - Only works with ReferenceAtom fields (single-select lists)
            - Overwrites any existing value
            - Value must exist in the field's possibility list
            - Value is case-sensitive
            - For multi-select lists, use AddListValue/RemoveListValue

        See Also:
            SetListFieldMultiple, AddListValue, GetValue
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(obj, "obj")

        # Resolve object and get class name
        obj = self._Resolve(obj, "CmObject")
        class_name = obj.ClassName

        # Find the field
        field_id = self._FindFieldForObject(class_name, field_name)
        if field_id is None:
            raise FP_ParameterError(f"Custom field '{field_name}' not found for {class_name}")

        # Verify it's a ReferenceAtom field
        field_type = self.GetFieldType(field_id)
        if field_type != CellarPropertyType.ReferenceAtom:
            raise FP_ParameterError(f"Field '{field_name}' is not a ReferenceAtom type")

        # Set the value
        self.project.LexiconSetListFieldSingle(obj, field_id, value)

    @OperationsMethod
    def SetListFieldMultiple(self, obj, field_name, values):
        """
        Set the values of a ReferenceCollection (multi-select list) custom field.

        Args:
            obj: The object (ILexEntry, ILexSense, etc.) or HVO
            field_name (str): The custom field name (must be ReferenceCollection type)
            values (list): List of values to set (short names or full names)

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled
            FP_NullParameterError: If obj, field_name, or values is None
            FP_ParameterError: If field not found, obj invalid, field is not
                ReferenceCollection type, or any value not found in possibility list

        Example:
            >>> sense = entry.SensesOS[0]
            >>> # Set multiple regions
            >>> project.CustomFields.SetListFieldMultiple(sense, "Regions",
            ...                                           ["North", "East", "West"])

            >>> # Clear all values by setting empty list
            >>> project.CustomFields.SetListFieldMultiple(sense, "Regions", [])

            >>> # Replace existing values
            >>> project.CustomFields.SetListFieldMultiple(sense, "Regions", ["South"])

        Notes:
            - Only works with ReferenceCollection fields (multi-select lists)
            - Replaces all existing values
            - Values must exist in the field's possibility list
            - Values are case-sensitive
            - Empty list clears the field
            - For adding/removing individual values, use AddListValue/RemoveListValue

        See Also:
            SetListFieldSingle, AddListValue, RemoveListValue, GetListValues
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(obj, "obj")

        # Resolve object and get class name
        obj = self._Resolve(obj, "CmObject")
        class_name = obj.ClassName

        # Find the field
        field_id = self._FindFieldForObject(class_name, field_name)
        if field_id is None:
            raise FP_ParameterError(f"Custom field '{field_name}' not found for {class_name}")

        # Verify it's a ReferenceCollection field
        field_type = self.GetFieldType(field_id)
        if field_type != CellarPropertyType.ReferenceCollection:
            raise FP_ParameterError(f"Field '{field_name}' is not a ReferenceCollection type")

        # Set the values
        if not values:
            # Clear the field if empty list
            self._ClearReferenceCollection(obj, field_id)
        else:
            self.project.LexiconSetListFieldMultiple(obj, field_id, values)

    # --- Private Helper Methods ---

    def _FindFieldForObject(self, class_name, field_name):
        """Find a custom field on class_name or an LCM superclass (#987).

        Value methods pass the object's concrete ClassName (e.g.
        MoStemAllomorph); fields declared on MoForm must still match.
        """
        if not field_name or not str(field_name).strip():
            return None

        target = normalize_match_key(field_name, casefold=False)
        try:
            class_id = self._GetClassID(class_name)
        except FP_ParameterError:
            return None

        mdc = IFwMetaDataCacheManaged(self.project.project.MetaDataCacheAccessor)
        seen = set()
        while class_id is not None and class_id not in seen:
            seen.add(class_id)
            for flid in mdc.GetFields(class_id, False, int(CellarPropertyTypeFilter.All)):
                if self.project.project.GetIsCustomField(flid):
                    label = mdc.GetFieldLabel(flid)
                    if normalize_match_key(label, casefold=False) == target:
                        return flid
            try:
                base_id = mdc.GetBaseClsId(class_id)
            except (AttributeError, KeyError, ValueError, System.Exception):
                base_id = None
            if base_id is None or base_id == class_id:
                break
            class_id = base_id

        return None

    def _GetClassID(self, class_name):
        """
        Get the class ID for a class name.

        Args:
            class_name (str): The class name

        Returns:
            int: The class ID

        Raises:
            FP_ParameterError: If class name is invalid
        """
        # Map common class names to their kClassId constants
        class_map = {
            "LexEntry": LexEntryTags.kClassId,
            "LexSense": LexSenseTags.kClassId,
            "LexExampleSentence": LexExampleSentenceTags.kClassId,
            "MoForm": MoFormTags.kClassId,
        }

        if class_name in class_map:
            return class_map[class_name]

        # Try to get from metadata cache
        mdc = IFwMetaDataCacheManaged(self.project.project.MetaDataCacheAccessor)
        try:
            return mdc.GetClassId(class_name)
        except (AttributeError, KeyError, ValueError, System.Exception):
            raise FP_ParameterError(f"Invalid class name: {class_name}")

    def _GetHvo(self, obj):
        """
        Get HVO from object or HVO.

        Args:
            obj: Object or HVO (int)

        Returns:
            int: The HVO
        """
        if isinstance(obj, int):
            return obj
        try:
            return obj.Hvo
        except AttributeError:
            raise FP_ParameterError("Invalid object - must have Hvo attribute")

    def _GetWSHandle(self, ws):
        """
        Get writing system handle from tag or handle.

        Args:
            ws: Writing system tag (str) or handle (int)

        Returns:
            int: The writing system handle
        """
        if isinstance(ws, str):
            handle = self.project.WSHandle(ws)
            if not handle:
                raise FP_ParameterError(f"Invalid writing system: {ws}")
            return handle
        return ws

    @OperationsMethod
    def Duplicate(self, item_or_hvo, insert_after=True, deep=False):
        """
        Duplicate operation is not applicable for custom fields.

        Custom fields are metadata definitions at the project schema level and
        cannot be duplicated like data objects.

        Args:
            insert_after (bool): Accepted for API uniformity across Operations classes. Ignored -- this method always raises.
            deep (bool): Accepted for API uniformity across Operations classes. Ignored -- this method always raises.

        Raises:
            NotImplementedError: Always raised - custom fields cannot be duplicated.

        Notes:
            - Use CreateField() to create a new custom field with similar properties
            - Custom fields are unique schema elements
            - Field duplication would require schema modification

        See Also:
            CreateField, DeleteField
        """
        raise NotImplementedError("Custom fields cannot be duplicated. Use CreateField() to create a new field.")

    # ========== SYNC INTEGRATION METHODS ==========

    @OperationsMethod
    def GetSyncableProperties(self, item, include_stored_inactive=False):
        """
        Get syncable properties - NOT IMPLEMENTED for custom fields.

        Custom fields are project schema definitions that cannot be safely synced
        between projects due to their structural nature.

        Raises:
            NotImplementedError: Custom fields are not syncable
        """
        raise NotImplementedError(
            "Custom fields cannot be synced between projects. "
            "Custom fields are schema definitions unique to each project."
        )

    @OperationsMethod
    def CompareTo(self, item1, item2, ops1=None, ops2=None):
        """
        Compare custom fields - NOT IMPLEMENTED.

        Custom fields are project schema definitions that cannot be safely synced
        between projects due to their structural nature.

        Raises:
            NotImplementedError: Custom fields are not syncable
        """
        raise NotImplementedError(
            "Custom fields cannot be compared for sync. " "Custom fields are schema definitions unique to each project."
        )
