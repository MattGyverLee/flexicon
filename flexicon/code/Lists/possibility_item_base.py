#
#   possibility_item_base.py
#
#   Class: PossibilityItemOperations
#          Base class for operations on specialized possibility list items
#          (Publications, Confidence Levels, Translation Types, Agents, Overlays)
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2025
#

# Import FLEx LCM types
from SIL.LCModel import ICmPossibilityFactory
from SIL.LCModel.Core.KernelInterfaces import ITsString
from SIL.LCModel.Core.Text import TsStringUtils

# Import flexlibs exceptions
from ..FLExProject import FP_ParameterError
from ..BaseOperations import BaseOperations, OperationsMethod, wrap_enumerable
from ..Shared.string_utils import normalize_match_key, best_analysis_text
from ..Shared.ws_text import read_text, name_matches


# What the subclasses' items are: CmPossibility (Confidence, Publication,
# TranslationType), plus CmAgent (AgentOperations) and CmOverlay
# (OverlayOperations), which are not possibilities. Per-subclass item
# classes belong to the possibility-item hierarchy work (candidate #5).
_ITEM_CLASSES = ("CmPossibility", "CmAgent", "CmOverlay")

class PossibilityItemOperations(BaseOperations):
    """
    Base class for operations on specialized possibility list items.

    Provides unified CRUD operations for possibility-based items like Publications,
    Confidence Levels, Translation Types, Agents, and Overlays. Each subclass
    specializes the base class by:

    1. Accessing the appropriate list object (e.g., ConfidenceLevelsOA)
    2. Specifying the item class name (e.g., 'Confidence', 'Publication')
    3. Providing domain-specific methods (e.g., GetPageWidth, IsVisible)

    Shared Operations (inherited by all subclasses):
    - GetAll() - Get all items (basic implementation, may be overridden)
    - Create() - Create new item with validation
    - Delete() - Delete item from list
    - Duplicate() - Clone item with new GUID
    - Find() - Find item by name
    - Exists() - Check if item exists by name
    - GetName() / SetName() - Get/set item name
    - GetDescription() / SetDescription() - Get/set item description
    - GetAbbreviation() / SetAbbreviation() - Get/set item abbreviation
    - GetSyncableProperties() - Return dict of syncable properties
    - CompareTo() - Compare two items
    - GetGuid() - Get GUID

    Subclasses must implement:
    - __init__() - Call super().__init__(project)
    - _GetSequence() - Return parent.SubPossibilitiesOS (for reordering)
    - _get_item_class_name() - Return item class name string
    - _get_list_object() - Return the list container object

    Example subclass structure::

        class ConfidenceOperations(PossibilityItemOperations):
            def _get_item_class_name(self):
                return "Confidence"

            def _get_list_object(self):
                return self.project.lp.ConfidenceLevelsOA

            # Domain-specific methods
            def GetAnalysesWithConfidence(self, level):
                ...
    """

    def _GetSequence(self, parent):
        """Specify which sequence to reorder for item sub-possibilities.

        Returns:
            The SubPossibilitiesOS sequence for reordering operations.
        """
        return parent.SubPossibilitiesOS

    def _get_item_class_name(self):
        """Get the item class name for error messages and type checking.

        Must be overridden by subclass.

        Returns:
            str: Item class name (e.g., 'Confidence', 'Publication')
        """
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement _get_item_class_name()"
        )

    def _get_list_object(self):
        """Get the list container object for this item type.

        Must be overridden by subclass to return the appropriate list object
        (e.g., self.project.lp.ConfidenceLevelsOA).

        Returns:
            The ICmPossibilityList object containing items
        """
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement _get_list_object()"
        )

    # ========== SHARED HELPER METHODS ==========

    def __WSHandle(self, wsHandle):
        """Resolve writing system handle to default if None.

        Args:
            wsHandle: Writing system handle or None.

        Returns:
            int: Resolved writing system handle.
        """
        if wsHandle is None:
            return self.project.project.DefaultAnalWs
        return wsHandle

    # ========== CORE CRUD OPERATIONS ==========

    @wrap_enumerable
    @OperationsMethod
    def GetAll(self):
        """Get all items in the list.

        Returns:
            list[ICmPossibility]: All items in the list.

        Notes:
            - Returns flat list of all items
            - Returns empty list if no items exist
            - Subclasses may override for specialized behavior
        """
        list_obj = self._get_list_object()
        if not list_obj:
            return []
        # PossibilitiesOS is declared over ICmPossibility. Subclasses of
        # this base wrap arbitrary FLEx lists, so an element's real class
        # may be any ICmPossibility subtype; cast so subtype-only surface
        # is reachable and isinstance works (issue #270).
        return self._GetTypedElements(list_obj.PossibilitiesOS)

    @OperationsMethod
    def Create(self, name, wsHandle=None):
        """Create a new item.

        Args:
            name (str): The name of the new item.
            wsHandle: Optional writing system handle. The name is written to
                this one alternative: the default analysis WS when omitted.

        Returns:
            ICmPossibility: The newly created item object.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If name is None.
            FP_ParameterError: If name is empty or list doesn't exist.

        Notes:
            - Uses parameterless ``ICmPossibilityFactory.Create()`` (issue #341).
              Do not call raw factory overloads with ``(Guid, ICmPossibilityList)``.
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(name, "name")

        if not name or not name.strip():
            raise FP_ParameterError(f"{self._get_item_class_name()} name cannot be empty")

        # Get the list object
        list_obj = self._get_list_object()
        if not list_obj:
            raise FP_ParameterError(
                f"{self._get_item_class_name()} list not found in project"
            )

        wsHandle = self.__WSHandle(wsHandle)

        # Create the new item using the factory
        factory = self.project.project.ServiceLocator.GetService(ICmPossibilityFactory)

        with self._TransactionCM(f"Create {self._get_item_class_name()} {name!r}"):
            new_item = factory.Create()

            # Add to list (must be done before setting properties)
            list_obj.PossibilitiesOS.Add(new_item)

            # Set name
            mkstr = TsStringUtils.MakeString(name, wsHandle)
            new_item.Name.set_String(wsHandle, mkstr)

            return new_item

    @OperationsMethod
    def Delete(self, item_or_hvo):
        """Delete an item from the list.

        Args:
            item_or_hvo: Either an ICmPossibility object or its HVO.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If item_or_hvo is None.
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(item_or_hvo, "item_or_hvo")

        item = self._Resolve(item_or_hvo, _ITEM_CLASSES)

        # Remove from list. Membership by HVO (issue #750).
        # PossibilitiesOS can yield bare interface views while callers pass cast
        # handles from Object(hvo); Python ``in`` then false-negates and Delete
        # is a silent no-op.
        list_obj = self._get_list_object()
        if list_obj and hasattr(list_obj, "PossibilitiesOS"):
            members = self._Members(list_obj, "PossibilitiesOS")
            member_to_remove = members.get(item)
            if member_to_remove is not None:
                with self._TransactionCM(f"Delete {self._get_item_class_name()}"):
                    members.remove(member_to_remove)

    @OperationsMethod
    def Duplicate(self, item_or_hvo, insert_after=True, deep=False):
        """Duplicate an item, creating a new copy with a new GUID.

        Args:
            item_or_hvo: Either an ICmPossibility object or its HVO to duplicate.
            insert_after (bool): If True (default), insert after the source item.
                                If False, insert at end of list.
            deep (bool): Accepted for API uniformity across Operations classes. CmPossibility has no owned objects, so this parameter is ignored.

        Returns:
            ICmPossibility: The newly created duplicate item with a new GUID.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If item_or_hvo is None.
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(item_or_hvo, "item_or_hvo")

        # Get source item
        source = self._Resolve(item_or_hvo, _ITEM_CLASSES)

        # Get the list object
        list_obj = self._get_list_object()
        if not list_obj:
            raise FP_ParameterError(
                f"{self._get_item_class_name()} list not found in project"
            )

        # Create new item using factory (auto-generates new GUID)
        factory = self.project.project.ServiceLocator.GetService(ICmPossibilityFactory)

        with self._TransactionCM(f"Duplicate {self._get_item_class_name()}"):
            duplicate = factory.Create()

            # ADD TO PARENT FIRST before copying properties (CRITICAL)
            if insert_after:
                # Index by HVO (issue #668). PossibilitiesOS can yield bare
                # interface views whose Python identity differs from source.
                self._Members(list_obj, "PossibilitiesOS").insert_after(source, duplicate)
            else:
                # Insert at end
                list_obj.PossibilitiesOS.Add(duplicate)

            # Copy MultiString properties using CopyAlternatives
            duplicate.Name.CopyAlternatives(source.Name)
            duplicate.Description.CopyAlternatives(source.Description)
            duplicate.Abbreviation.CopyAlternatives(source.Abbreviation)

            return duplicate

    @OperationsMethod
    def Find(self, name, wsHandle=None):
        """Find an item by name (case-insensitive).

        With no ``wsHandle`` the name is matched against the best analysis
        alternative and every current analysis writing system (issue #624);
        with an explicit ``wsHandle`` only that alternative is compared.

        Args:
            name (str): The name to search for.
            wsHandle: Optional writing system handle restricting the match.

        Returns:
            ICmPossibility: The matching item, or None if not found.
        """
        self._ValidateParam(name, "name")

        if not name or not name.strip():
            return None

        target = normalize_match_key(name, casefold=True).strip()
        explicit_ws = None if wsHandle is None else self.__WSHandle(wsHandle)

        for item in self.GetAll():
            if name_matches(item.Name, target, self.project.lp, explicit_ws):
                return item

        return None

    @OperationsMethod
    def Exists(self, name):
        """Check if an item exists by name.

        Args:
            name (str): The name to check for.

        Returns:
            bool: True if an item with that name exists.
        """
        self._ValidateParam(name, "name")
        return self.Find(name) is not None

    @OperationsMethod
    def GetName(self, item_or_hvo, wsHandle=None):
        """Get the name of an item in specified writing system.

        Args:
            item_or_hvo: Either an ICmPossibility object or its HVO.
            wsHandle: Optional writing system handle. When omitted, the best
                analysis alternative is returned (issue #624); an explicit
                handle is honoured exactly.

        Returns:
            str: The item name, or empty string if not set.
        """
        self._ValidateParam(item_or_hvo, "item_or_hvo")

        item = self._Resolve(item_or_hvo, _ITEM_CLASSES)
        return read_text(item.Name, wsHandle)

    @OperationsMethod
    def SetName(self, item_or_hvo, name, wsHandle=None):
        """Set the name of an item in specified writing system.

        Args:
            item_or_hvo: Either an ICmPossibility object or its HVO.
            name (str): The new name.
            wsHandle: Optional writing system handle. Writes target one
                explicit alternative: the default analysis WS when omitted.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If item_or_hvo or name is None.
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(item_or_hvo, "item_or_hvo")
        self._ValidateParam(name, "name")

        item = self._Resolve(item_or_hvo, _ITEM_CLASSES)
        wsHandle = self.__WSHandle(wsHandle)

        with self._TransactionCM(f"Set {self._get_item_class_name()} name {name!r}"):
            mkstr = TsStringUtils.MakeString(name or "", wsHandle)
            item.Name.set_String(wsHandle, mkstr)

    @OperationsMethod
    def GetDescription(self, item_or_hvo, wsHandle=None):
        """Get the description of an item in specified writing system.

        Args:
            item_or_hvo: Either an ICmPossibility object or its HVO.
            wsHandle: Optional writing system handle. When omitted, the best
                analysis alternative is returned (issue #624); an explicit
                handle is honoured exactly.

        Returns:
            str: The item description, or empty string if not set.
        """
        self._ValidateParam(item_or_hvo, "item_or_hvo")

        item = self._Resolve(item_or_hvo, _ITEM_CLASSES)
        return read_text(item.Description, wsHandle)

    @OperationsMethod
    def SetDescription(self, item_or_hvo, description, wsHandle=None):
        """Set the description of an item in specified writing system.

        Args:
            item_or_hvo: Either an ICmPossibility object or its HVO.
            description (str): The new description.
            wsHandle: Optional writing system handle. Writes target one
                explicit alternative: the default analysis WS when omitted.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If item_or_hvo is None.
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(item_or_hvo, "item_or_hvo")

        item = self._Resolve(item_or_hvo, _ITEM_CLASSES)
        wsHandle = self.__WSHandle(wsHandle)

        with self._TransactionCM(f"Set {self._get_item_class_name()} description"):
            mkstr = TsStringUtils.MakeString(description or "", wsHandle)
            item.Description.set_String(wsHandle, mkstr)


    @OperationsMethod
    def GetAbbreviation(self, item_or_hvo, wsHandle=None):
        """Get the abbreviation of an item in specified writing system.

        Args:
            item_or_hvo: Either an ICmPossibility object or its HVO.
            wsHandle: Optional writing system handle. When omitted, the best
                analysis alternative is returned (issue #624); an explicit
                handle is honoured exactly.

        Returns:
            str: The item abbreviation, or empty string if not set.

        Example:
            >>> item = project.Publications.Find("Dictionary")
            >>> if item:
            ...     print(project.Publications.GetAbbreviation(item))

        Notes:
            - Inherited by every PossibilityItemOperations subclass
              (Publications, Confidence, TranslationTypes, Agents,
              Overlays); TranslationTypeOperations overrides it with
              the same contract
        """
        self._ValidateParam(item_or_hvo, "item_or_hvo")

        item = self._Resolve(item_or_hvo, _ITEM_CLASSES)
        return read_text(item.Abbreviation, wsHandle)

    @OperationsMethod
    def SetAbbreviation(self, item_or_hvo, abbreviation, wsHandle=None):
        """Set the abbreviation of an item in specified writing system.

        Args:
            item_or_hvo: Either an ICmPossibility object or its HVO.
            abbreviation (str): The new abbreviation. Must be non-empty.
            wsHandle: Optional writing system handle. Writes target one
                explicit alternative: the default analysis WS when omitted.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If item_or_hvo or abbreviation is None.
            FP_ParameterError: If abbreviation is empty.

        Example:
            >>> item = project.Publications.Find("Dictionary")
            >>> if item:
            ...     project.Publications.SetAbbreviation(item, "Dict")
            ...     print(project.Publications.GetAbbreviation(item))
            Dict
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(item_or_hvo, "item_or_hvo")
        self._ValidateParam(abbreviation, "abbreviation")

        if not abbreviation or not abbreviation.strip():
            raise FP_ParameterError("Abbreviation cannot be empty")

        item = self._Resolve(item_or_hvo, _ITEM_CLASSES)
        wsHandle = self.__WSHandle(wsHandle)

        with self._TransactionCM(
            f"Set {self._get_item_class_name()} abbreviation {abbreviation!r}"
        ):
            mkstr = TsStringUtils.MakeString(abbreviation, wsHandle)
            item.Abbreviation.set_String(wsHandle, mkstr)

    @OperationsMethod
    def GetGuid(self, item_or_hvo):
        """Get the GUID of an item.

        Args:
            item_or_hvo: Either an ICmPossibility object or its HVO.

        Returns:
            str: The item GUID.
        """
        self._ValidateParam(item_or_hvo, "item_or_hvo")

        item = self._Resolve(item_or_hvo, _ITEM_CLASSES)
        return str(item.Guid)

    @OperationsMethod
    def CompareTo(self, item1_or_hvo, item2_or_hvo):
        """Compare two items by name.

        Args:
            item1_or_hvo: First item or HVO.
            item2_or_hvo: Second item or HVO.

        Returns:
            int: -1 if item1 < item2, 0 if equal, 1 if item1 > item2 (by name)
        """
        self._ValidateParam(item1_or_hvo, "item1_or_hvo")
        self._ValidateParam(item2_or_hvo, "item2_or_hvo")

        item1 = self._Resolve(item1_or_hvo, _ITEM_CLASSES)
        item2 = self._Resolve(item2_or_hvo, _ITEM_CLASSES)

        name1 = best_analysis_text(item1.Name)
        name2 = best_analysis_text(item2.Name)

        if name1 < name2:
            return -1
        elif name1 > name2:
            return 1
        return 0

    # ========== SYNC INTEGRATION METHODS ==========

    @OperationsMethod
    def GetSyncableProperties(self, item_or_hvo, include_stored_inactive=False):
        """Get syncable properties for cross-project synchronization.

        Returns basic syncable properties common to all possibility items.
        Subclasses may override to add domain-specific properties.

        Args:
            item_or_hvo: Either an ICmPossibility object or its HVO.

        Returns:
            dict: Dictionary of syncable properties
                - Name (dict of WS -> text)
                - Description (dict of WS -> text)
                - Abbreviation (dict of WS -> text)
                - Guid
        """
        self._ValidateParam(item_or_hvo, "item_or_hvo")

        item = self._Resolve(item_or_hvo, _ITEM_CLASSES)

        props = {}
        props["Guid"] = str(item.Guid)

        # Collect all writing system alternatives for Name
        name_alts = {}
        for ws in self._WritingSystemsForSyncExport(include_stored_inactive):
            wsHandle = ws.Handle
            name_str = item.Name.get_String(wsHandle)
            if name_str:
                name_alts[str(wsHandle)] = ITsString(name_str).Text or ""

        if name_alts:
            props["Name"] = name_alts

        # Collect all writing system alternatives for Description
        desc_alts = {}
        for ws in self._WritingSystemsForSyncExport(include_stored_inactive):
            wsHandle = ws.Handle
            desc_str = item.Description.get_String(wsHandle)
            if desc_str:
                desc_alts[str(wsHandle)] = ITsString(desc_str).Text or ""

        if desc_alts:
            props["Description"] = desc_alts

        # Abbreviation alternatives, keyed like Name/Description above
        # (WS handle as string -- the established shape for this class;
        # see the sync-completeness fence allowlist notes).
        abbr_alts = {}
        for ws in self._WritingSystemsForSyncExport(include_stored_inactive):
            wsHandle = ws.Handle
            abbr_str = item.Abbreviation.get_String(wsHandle)
            if abbr_str:
                abbr_alts[str(wsHandle)] = ITsString(abbr_str).Text or ""

        if abbr_alts:
            props["Abbreviation"] = abbr_alts

        return props
