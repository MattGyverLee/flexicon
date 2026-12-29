#
#   VariantOperations.py
#
#   Class: VariantOperations
#          Variant form operations for FieldWorks Language Explorer
#          projects via SIL Language and Culture Model (LCM) API.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2025
#

# Import BaseOperations parent class
from ..BaseOperations import BaseOperations, OperationsMethod, wrap_enumerable

# Import FLEx LCM types
from SIL.LCModel import (
    ILexEntryRefFactory,
)
from SIL.LCModel.Core.KernelInterfaces import ITsString
from SIL.LCModel.Core.Text import TsStringUtils

# Import flexlibs exceptions
from ..FLExProject import (
    FP_ParameterError,
)

# Import string utilities
from ..Shared.string_utils import normalize_match_key, normalize_text
from ..Shared.object_resolution import concrete


class VariantOperations(BaseOperations):
    """
    This class provides operations for managing variant forms in a FieldWorks project.

    Variant forms represent alternative forms of lexical entries, including:
    - Spelling variants (e.g., "color" vs. "colour")
    - Dialectal variants (e.g., regional pronunciations)
    - Irregularly inflected forms (e.g., "went" as past tense of "go")
    - Free variants (e.g., "among" vs. "amongst")

    Variants are linked through ILexEntryRef objects which can connect entries
    as variants of each other or as components of complex forms.

    This class should be accessed via FLExProject.Variants property.

    Keys popped before ``ApplySyncableProperties`` on entry types (issue #880):
    ``InflFeats`` / ``InflFeatsGuid`` (C4 feature struct) and ``slots_rc``.

    Usage::

        from flexicon import FLExProject

        project = FLExProject()
        project.OpenProject("my project", writeEnabled=True)

        # Get all variant types
        for vtype in project.Variants.GetAllTypes():
            name = project.Variants.GetTypeName(vtype)
            print(f"Variant type: {name}")

        # Find a specific variant type
        spelling_type = project.Variants.FindType("Spelling Variant")

        # Create a variant
        entry = project.LexEntry.Find("color")
        variant = project.Variants.Create(entry, "colour", spelling_type)

        # Get all variants for an entry
        for var in project.Variants.GetAll(entry):
            form = project.Variants.GetForm(var)
            vtype = project.Variants.GetType(var)
            print(f"Variant: {form} ({vtype})")

        # For irregularly inflected forms
        go_entry = project.LexEntry.Find("go")
        went_entry = project.LexEntry.Find("went")
        irregular_type = project.Variants.FindType("Irregularly Inflected Form")

        # Create variant with component
        variant_ref = project.Variants.Create(went_entry, "went", irregular_type)
        project.Variants.AddComponentLexeme(variant_ref, go_entry)

        project.CloseProject()
    """

    __TYPE_SYNC_INFLTYPE_KEYS = (
        "InflFeats",
        "InflFeatsGuid",
        "slots_rc",
    )

    # ILexEntryRef reference-sequence keys handled outside the base multistring
    # loop (issue #884 / #826).
    __ENTRY_REF_SYNC_RS_KEYS = (
        "show_complex_forms_in_rs",
        "variant_entry_types_rs",
        "component_lexemes_rs",
        "complex_entry_types_rs",
        "primary_lexemes_rs",
    )

    __ENTRY_REF_RS_ATTR_BY_KEY = {
        "show_complex_forms_in_rs": "ShowComplexFormsInRS",
        "variant_entry_types_rs": "VariantEntryTypesRS",
        "component_lexemes_rs": "ComponentLexemesRS",
        "complex_entry_types_rs": "ComplexEntryTypesRS",
        "primary_lexemes_rs": "PrimaryLexemesRS",
    }

    def __init__(self, project):
        """
        Initialize VariantOperations with a FLExProject instance.

        Args:
            project: The FLExProject instance to operate on.
        """
        super().__init__(project)

    def _GetSequence(self, parent):
        """
        Specify which sequence to reorder for variants.

        A LexEntryRef with RefType=0 is owned by the variant entry via
        EntryRefsOS (that is where Create appends to). The previous
        implementation pointed at ``VariantEntryBackRefsOS`` -- a virtual
        property that does not exist on ILexEntry (the analogous
        back-reference is the read-only ``VariantEntryRefs`` virtual list
        on the COMPONENT entry, not the variant entry, and it is not
        reorderable). MoveUp/MoveDown must operate on the owning sequence.
        """
        return parent.EntryRefsOS

    # --- Variant Type Management ---

    @wrap_enumerable
    @OperationsMethod
    def GetAllTypes(self):
        """
        Get all variant entry types defined in the project.

        Variant types define the nature of the relationship between entries,
        such as spelling variants, dialectal variants, irregularly inflected
        forms, etc.

        Returns:
            EnumerableWrapper[ILexEntryType]: Each variant type defined in the project.

        Example:
            >>> for vtype in project.Variants.GetAllTypes():
            ...     name = project.Variants.GetTypeName(vtype)
            ...     desc = project.Variants.GetTypeDescription(vtype)
            ...     print(f"{name}: {desc}")
            Spelling Variant: A variant spelling of the same word
            Dialectal Variant: A form used in a particular dialect
            Irregularly Inflected Form: An irregular inflection of a lexeme

        Notes:
            - Returns both built-in and custom variant types
            - Types are hierarchical - may include subtypes
            - Empty if no variant types are defined (unusual)
            - Types control how variants are displayed and linked

        See Also:
            FindType, GetTypeName, GetTypeDescription
        """
        if self.project.lp.LexDbOA.VariantEntryTypesOA is None:
            return

        # VariantEntryTypesOA.PossibilitiesOS is declared over
        # ICmPossibility but really holds LexEntryType (and
        # LexEntryInflType) items, so ILexEntryType surface -- ReverseAbbr
        # and friends -- is unreachable and isinstance(t, ILexEntryType)
        # is False without a cast (issue #270).
        for vtype in self.project.lp.LexDbOA.VariantEntryTypesOA.PossibilitiesOS:
            yield concrete(vtype)
            # Also yield any subtypes
            if vtype.SubPossibilitiesOS.Count > 0:
                for subtype in vtype.SubPossibilitiesOS:
                    yield concrete(subtype)

    @OperationsMethod
    def FindType(self, name):
        """
        Find a variant type by name.

        Args:
            name (str): The name of the variant type to find (case-insensitive).
                Common types: "Spelling Variant", "Dialectal Variant",
                "Irregularly Inflected Form", "Free Variant", etc.

        Returns:
            ILexEntryType or None: The variant type if found, None otherwise.

        Raises:
            FP_NullParameterError: If name is None.

        Example:
            >>> spelling_type = project.Variants.FindType("Spelling Variant")
            >>> if spelling_type:
            ...     print(f"Found: {project.Variants.GetTypeName(spelling_type)}")
            Found: Spelling Variant

            >>> # Case-insensitive search
            >>> dialectal = project.Variants.FindType("dialectal variant")
            >>> irregular = project.Variants.FindType("Irregularly Inflected Form")

        Notes:
            - Search is case-insensitive
            - Returns first match found
            - Searches both types and subtypes
            - Returns None if not found (doesn't raise exception)
            - Common built-in types:
              - Spelling Variant
              - Dialectal Variant
              - Free Variant
              - Irregularly Inflected Form

        See Also:
            GetAllTypes, GetTypeName
        """
        self._ValidateParam(name, "name")

        if not name or not name.strip():
            return None

        target = normalize_match_key(name, casefold=True)
        wsHandle = self.project.project.DefaultAnalWs

        for vtype in self.GetAllTypes():
            type_name = ITsString(vtype.Name.get_String(wsHandle)).Text
            if type_name and normalize_match_key(type_name, casefold=True) == target:
                return vtype

        return None

    @OperationsMethod
    def GetTypeName(self, variant_type, wsHandle=None):
        """
        Get the name of a variant type.

        Args:
            variant_type: The ILexEntryType object.
            wsHandle: Optional writing system handle. Defaults to analysis WS.

        Returns:
            str: The variant type name (empty string if not set).

        Raises:
            FP_NullParameterError: If variant_type is None.

        Example:
            >>> for vtype in project.Variants.GetAllTypes():
            ...     name = project.Variants.GetTypeName(vtype)
            ...     print(f"Type: {name}")
            Type: Spelling Variant
            Type: Dialectal Variant
            Type: Irregularly Inflected Form

            >>> # Get in specific writing system
            >>> name_fr = project.Variants.GetTypeName(vtype, project.WSHandle('fr'))

        Notes:
            - Returns empty string if name not set in specified writing system
            - Variant types are typically defined in analysis writing systems
            - Type names are localizable (can differ per writing system)

        See Also:
            GetTypeDescription, FindType
        """
        self._ValidateParam(variant_type, "variant_type")

        wsHandle = self.__WSHandleAnalysis(wsHandle)

        name = ITsString(variant_type.Name.get_String(wsHandle)).Text
        return name or ""

    @OperationsMethod
    def SetTypeName(self, variant_type, name, wsHandle=None):
        """
        Set the name of a variant type.

        Args:
            variant_type: The ILexEntryType object or its HVO.
            name (str): The new variant type name. Empty string is
                allowed (clears the name), matching
                ``LexReferenceOperations.SetTypeName``.
            wsHandle: Optional writing system handle. Defaults to
                analysis WS.

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled.
            FP_NullParameterError: If variant_type or name is None.

        Example:
            >>> spelling_type = project.Variants.FindType("Spelling Varient")
            >>> if spelling_type:
            ...     project.Variants.SetTypeName(
            ...         spelling_type, "Spelling Variant")
            ...     print(project.Variants.GetTypeName(spelling_type))
            Spelling Variant

        Notes:
            - Writes the ``Name`` multistring ``GetTypeName`` reads;
              changing it does not affect existing variant references
            - Can be set independently in multiple writing systems

        See Also:
            GetTypeName, SetTypeDescription, FindType
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(variant_type, "variant_type")
        self._ValidateParam(name, "name")

        entry_type = self._Resolve(variant_type, "LexEntryType")
        wsHandle = self.__WSHandleAnalysis(wsHandle)

        mkstr = TsStringUtils.MakeString(name, wsHandle)

        with self._TransactionCM(f"Set variant type name '{name}'"):
            entry_type.Name.set_String(wsHandle, mkstr)

    @OperationsMethod
    def GetTypeDescription(self, variant_type, wsHandle=None):
        """
        Get the description of a variant type.

        Args:
            variant_type: The ILexEntryType object.
            wsHandle: Optional writing system handle. Defaults to analysis WS.

        Returns:
            str: The variant type description (empty string if not set).

        Raises:
            FP_NullParameterError: If variant_type is None.

        Example:
            >>> spelling_type = project.Variants.FindType("Spelling Variant")
            >>> if spelling_type:
            ...     desc = project.Variants.GetTypeDescription(spelling_type)
            ...     print(desc)
            A variant spelling of the same word

        Notes:
            - Returns empty string if description not set
            - Description is a MultiString field (can vary by writing system)
            - Not all variant types have descriptions
            - Useful for documenting custom variant types

        See Also:
            GetTypeName, FindType
        """
        self._ValidateParam(variant_type, "variant_type")

        wsHandle = self.__WSHandleAnalysis(wsHandle)

        desc = ITsString(variant_type.Description.get_String(wsHandle)).Text
        return desc or ""

    @OperationsMethod
    def SetTypeDescription(self, variant_type, description, wsHandle=None):
        """
        Set the description of a variant type.

        Args:
            variant_type: The ILexEntryType object or its HVO.
            description (str): The new variant type description. Empty
                string is allowed (clears the description).
            wsHandle: Optional writing system handle. Defaults to
                analysis WS.

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled.
            FP_NullParameterError: If variant_type or description is None.

        Example:
            >>> spelling_type = project.Variants.FindType("Spelling Variant")
            >>> if spelling_type:
            ...     project.Variants.SetTypeDescription(
            ...         spelling_type,
            ...         "A variant spelling of the same word")
            ...     print(project.Variants.GetTypeDescription(spelling_type))
            A variant spelling of the same word

        Notes:
            - Writes the ``Description`` multistring
              ``GetTypeDescription`` reads
            - Can be set independently in multiple writing systems

        See Also:
            GetTypeDescription, SetTypeName, FindType
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(variant_type, "variant_type")
        self._ValidateParam(description, "description")

        entry_type = self._Resolve(variant_type, "LexEntryType")
        wsHandle = self.__WSHandleAnalysis(wsHandle)

        mkstr = TsStringUtils.MakeString(description, wsHandle)

        with self._TransactionCM("Set variant type description"):
            entry_type.Description.set_String(wsHandle, mkstr)

    # --- Variant Management ---

    @wrap_enumerable
    @OperationsMethod
    def GetAll(self, entry_or_hvo=None):
        """
        Get all variant references for a lexical entry, or all variants in the entire project.

        This returns the entry references that define this entry as a variant
        of other entries, or other entries as variants of this one.

        Args:
            entry_or_hvo: The ILexEntry object or HVO. If None, iterates all variant
                         references in the entire project.

        Returns:
            EnumerableWrapper[ILexEntryRef]: Each variant reference associated with the entry (or project).

        Example:
            >>> # Get variant references for specific entry
            >>> entry = project.LexEntry.Find("colour")
            >>> for variant_ref in project.Variants.GetAll(entry):
            ...     vtype = project.Variants.GetType(variant_ref)
            ...     type_name = project.Variants.GetTypeName(vtype)
            ...     print(f"Variant type: {type_name}")
            Variant type: Spelling Variant

            >>> # Get ALL variant references in entire project
            >>> for variant_ref in project.Variants.GetAll():
            ...     form = project.Variants.GetForm(variant_ref)
            ...     print(f"Variant form: {form}")

        Notes:
            - When entry_or_hvo is provided:
              - Returns empty generator if entry has no variants
              - Each ILexEntryRef represents one variant relationship
              - For complex entries, may return multiple references
              - Variant references are bidirectional in some cases
            - When entry_or_hvo is None:
              - Iterates ALL entries in the project
              - For each entry, yields all variant-type references
              - Useful for project-wide variant operations

        See Also:
            Create, GetVariantCount, GetType
        """
        if entry_or_hvo is None:
            # Iterate ALL variant references in entire project
            for entry in self.project.lexDB.Entries:
                for entry_ref in entry.EntryRefsOS:
                    # Check if this is a variant type reference
                    if entry_ref.RefType == 0:  # Variant type
                        yield entry_ref
        else:
            # Iterate variant references for specific entry
            entry = self._Resolve(entry_or_hvo, "LexEntry")

            for entry_ref in entry.EntryRefsOS:
                # Check if this is a variant type reference
                if entry_ref.RefType == 0:  # Variant type
                    yield entry_ref

    @OperationsMethod
    def Create(self, entry_or_hvo, variant_form, variant_type, wsHandle=None):
        """
        Create a variant relationship for an entry.

        This creates an ILexEntryRef object that defines the entry as a variant
        of another form. The variant_form can be set as the lexeme form of the
        entry itself, or you can create a separate entry for the variant.

        Args:
            entry_or_hvo: The ILexEntry object or HVO (the variant entry).
            variant_form (str): The variant form text (for display/reference).
            variant_type: The ILexEntryType object defining the variant type.
            wsHandle: Optional writing system handle. Defaults to vernacular WS.

        Returns:
            ILexEntryRef: The newly created variant reference object.

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled.
            FP_NullParameterError: If entry_or_hvo, variant_form, or variant_type is None.
            FP_ParameterError: If variant_form is empty.

        Example:
            >>> # Create spelling variant
            >>> colour_entry = project.LexEntry.Find("colour")
            >>> if not colour_entry:
            ...     colour_entry = project.LexEntry.Create("colour")
            >>> spelling_type = project.Variants.FindType("Spelling Variant")
            >>> variant = project.Variants.Create(colour_entry, "colour", spelling_type)

            >>> # Create irregularly inflected form
            >>> went_entry = project.LexEntry.Find("went")
            >>> irregular_type = project.Variants.FindType("Irregularly Inflected Form")
            >>> variant_ref = project.Variants.Create(went_entry, "went", irregular_type)
            >>> # Then add the base form as a component
            >>> go_entry = project.LexEntry.Find("go")
            >>> project.Variants.AddComponentLexeme(variant_ref, go_entry)

        Notes:
            - Creates an ILexEntryRef with RefType = 0 (Variant)
            - The variant_type determines how the variant is classified
            - For irregularly inflected forms, add ComponentLexemes afterward
            - The variant_form is typically the same as the entry's lexeme form
            - Multiple variant references can exist for one entry

        See Also:
            Delete, GetType, SetType, AddComponentLexeme
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(entry_or_hvo, "entry_or_hvo")
        self._ValidateParam(variant_form, "variant_form")
        self._ValidateParam(variant_type, "variant_type")

        if not variant_form or not variant_form.strip():
            raise FP_ParameterError("Variant form cannot be empty")

        entry = self._Resolve(entry_or_hvo, "LexEntry")
        wsHandle = self.__WSHandle(wsHandle)

        # Create the entry reference, then attach it to the owning entry
        # BEFORE touching any of its reference-sequence properties.
        # LexEntryRef.VariantEntryTypesRS returns null until the ref is
        # owned, so accessing it before EntryRefsOS.Add raises a
        # System.NullReferenceException from native LCM (#165).
        with self._TransactionCM("Create variant"):
            factory = self.project.project.ServiceLocator.GetService(ILexEntryRefFactory)
            entry_ref = factory.Create()
            entry.EntryRefsOS.Add(entry_ref)

            # Set as variant type (RefType = 0) and add the variant type
            entry_ref.RefType = 0
            entry_ref.VariantEntryTypesRS.Add(variant_type)

            # The variant form itself is typically the entry's lexeme form.
            # We don't set a separate form on the ILexEntryRef; instead make
            # sure the entry's lexeme form matches the requested variant_form.
            if entry.LexemeFormOA:
                current_form = ITsString(entry.LexemeFormOA.Form.get_String(wsHandle)).Text
                if not current_form or current_form != variant_form:
                    mkstr = TsStringUtils.MakeString(variant_form, wsHandle)
                    entry.LexemeFormOA.Form.set_String(wsHandle, mkstr)

            return entry_ref

    @OperationsMethod
    def Delete(self, variant_or_hvo):
        """
        Delete a variant reference.

        This removes the variant relationship but does not delete the entry itself.

        Args:
            variant_or_hvo: The ILexEntryRef object or HVO to delete.

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled.
            FP_NullParameterError: If variant_or_hvo is None.
            FP_ParameterError: If the reference is not in its owning entry's
                EntryRefsOS (before 4.14.0 this was a silent no-op).

        Example:
            >>> entry = project.LexEntry.Find("colour")
            >>> for variant in project.Variants.GetAll(entry):
            ...     # Delete the variant reference
            ...     project.Variants.Delete(variant)

        Warning:
            - Deletes the variant relationship, not the entry
            - To delete the variant entry itself, use project.LexEntry.Delete()
            - Deletion is permanent and cannot be undone
            - Component lexeme links are also removed

        Notes:
            - Removes the ILexEntryRef from the entry's EntryRefsOS collection
            - The owning entry remains unchanged
            - Any component lexemes are automatically dereferenced

        See Also:
            Create, GetAll
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(variant_or_hvo, "variant_or_hvo")

        variant = self._Resolve(variant_or_hvo, "LexEntryRef")

        # Get the owning entry. variant.Owner is typed as ICmObject and
        # does not expose EntryRefsOS; cast to ILexEntry so the typed
        # collection is reachable (the previous hasattr check silently
        # no-opped).
        owner = self._GetTypedOwner(variant)
        if owner is None:
            raise FP_ParameterError("Variant ref has no owning entry")

        # EntryRefsOS membership by HVO (issue #768). The collection can yield
        # bare interface views while callers pass cast handles from
        # Object(hvo); Remove on the wrong proxy can leave the variant
        # reference linked. A reference that is not in EntryRefsOS raises,
        # like every other owning-sequence Delete (collection-membership
        # decision 6; it used to be a silent no-op).
        members = self._Members(owner, "EntryRefsOS")
        member_to_remove = members.require(variant)

        with self._TransactionCM("Delete variant reference"):
            members.remove(member_to_remove)

    @OperationsMethod
    def Duplicate(self, item_or_hvo, insert_after=True, deep=False):
        """
        Duplicate a variant reference, creating a new copy with a new GUID.

        Args:
            item_or_hvo: The ILexEntryRef object or HVO to duplicate.
            insert_after (bool): If True (default), insert after the source variant.
                                If False, insert at end of parent's entry refs list.
            deep (bool): Accepted for API uniformity across Operations classes. Variant has no owned objects, so this parameter is ignored.

        Returns:
            ILexEntryRef: The newly created duplicate variant reference with a new GUID.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If item_or_hvo is None.

        Example:
            >>> entry = project.LexEntry.Find("colour")
            >>> variants = list(project.Variants.GetAll(entry))
            >>> if variants:
            ...     # Duplicate the variant reference
            ...     dup = project.Variants.Duplicate(variants[0])
            ...     print(f"Original: {variants[0].Guid}")
            ...     print(f"Duplicate: {dup.Guid}")
            ...     vtype = project.Variants.GetType(dup)
            ...     print(f"Type: {project.Variants.GetTypeName(vtype)}")
            Original: 12345678-1234-1234-1234-123456789abc
            Duplicate: 87654321-4321-4321-4321-cba987654321
            Type: Spelling Variant

        Notes:
            - Factory.Create() automatically generates a new GUID
            - insert_after=True preserves the original variant's position/priority
            - Simple properties copied: RefType, HideMinorEntry
            - Reference Sequence (RS) properties copied: VariantEntryTypesRS,
              ComponentLexemesRS, ShowComplexFormsInRS
            - The duplicate shares the same form as the source (both owned by same entry)
            - Variants have no owned objects, so deep parameter has no effect
            - LiftResidue is not copied (import-specific data)

        See Also:
            Create, Delete, GetType
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(item_or_hvo, "item_or_hvo")

        # Get source variant and parent. source.Owner is typed as
        # ICmObject; cast to ILexEntry so EntryRefsOS is reachable.
        # Without this cast the previous `hasattr(parent, "EntryRefsOS")`
        # silently returned False and the duplicate was orphaned.
        source = self._Resolve(item_or_hvo, "LexEntryRef")
        parent = self._GetTypedOwner(source)
        if parent is None:
            raise FP_ParameterError("Variant ref has no owning entry")

        # Create new variant reference using factory (auto-generates new GUID)
        with self._TransactionCM("Duplicate variant"):
            factory = self.project.project.ServiceLocator.GetService(ILexEntryRefFactory)
            duplicate = factory.Create()

            # Determine insertion position
            if insert_after:
                # Index by HVO (issue #597). EntryRefsOS can yield bare interface
                # views whose Python identity differs from source.
                self._Members(parent, "EntryRefsOS").insert_after(source, duplicate)
            else:
                # Insert at end
                parent.EntryRefsOS.Add(duplicate)

            # Copy simple properties
            duplicate.RefType = source.RefType

            if hasattr(source, "HideMinorEntry"):
                duplicate.HideMinorEntry = source.HideMinorEntry

            # Copy Reference Sequence (RS) properties
            # Copy variant entry types
            for vtype in source.VariantEntryTypesRS:
                duplicate.VariantEntryTypesRS.Add(vtype)

            # Copy component lexemes (for irregularly inflected forms)
            for component in source.ComponentLexemesRS:
                duplicate.ComponentLexemesRS.Add(component)

            for shown_in in source.ShowComplexFormsInRS:
                duplicate.ShowComplexFormsInRS.Add(shown_in)

            # Copy complex entry types (if applicable)
            if hasattr(source, "ComplexEntryTypesRS"):
                for ctype in source.ComplexEntryTypesRS:
                    duplicate.ComplexEntryTypesRS.Add(ctype)

            # Copy primary lexemes (if applicable)
            if hasattr(source, "PrimaryLexemesRS"):
                for plex in source.PrimaryLexemesRS:
                    duplicate.PrimaryLexemesRS.Add(plex)

            return duplicate

    # ========== SYNC INTEGRATION METHODS ==========

    @OperationsMethod
    def GetSyncableProperties(self, item, include_stored_inactive=False):
        """
        Get all syncable properties of a variant reference for comparison.

        Args:
            item: The ILexEntryRef object.

        Returns:
            dict: Dictionary mapping property names to their values.
        """
        props = {}

        # Atomic properties
        # RefType - type of reference (0 = Variant, 1 = Complex Form)
        if hasattr(item, "RefType"):
            props["RefType"] = item.RefType

        # HideMinorEntry - whether to hide minor entry
        if hasattr(item, "HideMinorEntry"):
            props["HideMinorEntry"] = item.HideMinorEntry

        # Reference sequences on ILexEntryRef (issue #884 / #826). Ordered GUID
        # lists mirror LexReferenceOperations.targets_rs and existing
        # show_complex_forms_in_rs emission.
        props["show_complex_forms_in_rs"] = [
            str(t.Guid) for t in item.ShowComplexFormsInRS
        ]
        props["variant_entry_types_rs"] = [
            str(t.Guid) for t in item.VariantEntryTypesRS
        ]
        props["component_lexemes_rs"] = [
            str(c.Guid) for c in item.ComponentLexemesRS
        ]
        if hasattr(item, "ComplexEntryTypesRS"):
            props["complex_entry_types_rs"] = [
                str(t.Guid) for t in item.ComplexEntryTypesRS
            ]
        else:
            props["complex_entry_types_rs"] = []
        if hasattr(item, "PrimaryLexemesRS"):
            props["primary_lexemes_rs"] = [
                str(p.Guid) for p in item.PrimaryLexemesRS
            ]
        else:
            props["primary_lexemes_rs"] = []

        # LexemeForm on the owning entry (issue #886 / #826). ILexEntryRef does
        # not store surface form; sync consumers need the same WS-keyed dict as
        # LexEntryOperations.GetSyncableProperties.
        variant = self._Resolve(item, "LexEntryRef")
        owner = self._GetTypedOwner(variant)
        form_dict = {}
        if owner is not None and owner.LexemeFormOA:
            for ws_def in self._WritingSystemsForSyncExport(include_stored_inactive):
                text = normalize_text(
                    ITsString(
                        owner.LexemeFormOA.Form.get_String(ws_def.Handle)
                    ).Text
                )
                if text:
                    form_dict[ws_def.Id] = text
        props["LexemeForm"] = form_dict

        # CitationForm on the owning entry (issue #888 / #826). Same IMultiString
        # shape as LexEntryOperations.GetSyncableProperties.
        citation_dict = {}
        if owner is not None and hasattr(owner, "CitationForm"):
            for ws_def in self._WritingSystemsForSyncExport(include_stored_inactive):
                text = normalize_text(
                    ITsString(
                        owner.CitationForm.get_String(ws_def.Handle)
                    ).Text
                )
                if text:
                    citation_dict[ws_def.Id] = text
        props["CitationForm"] = citation_dict

        # Comment / Bibliography on the owning entry (issue #1029 / #826). Same
        # IMultiString shape as LexEntryOperations.GetSyncableProperties.
        comment_dict = {}
        if owner is not None and hasattr(owner, "Comment"):
            for ws_def in self.project.WritingSystems.GetAll():
                text = normalize_text(
                    ITsString(
                        owner.Comment.get_String(ws_def.Handle)
                    ).Text
                )
                if text:
                    comment_dict[ws_def.Id] = text
        props["Comment"] = comment_dict

        bibliography_dict = {}
        if owner is not None and hasattr(owner, "Bibliography"):
            for ws_def in self.project.WritingSystems.GetAll():
                text = normalize_text(
                    ITsString(
                        owner.Bibliography.get_String(ws_def.Handle)
                    ).Text
                )
                if text:
                    bibliography_dict[ws_def.Id] = text
        props["Bibliography"] = bibliography_dict

        # LiteralMeaning on the owning entry (issue #1031 / #826). Same
        # IMultiString shape as LexEntryOperations.GetSyncableProperties.
        literal_dict = {}
        if owner is not None and hasattr(owner, "LiteralMeaning"):
            for ws_def in self.project.WritingSystems.GetAll():
                text = normalize_text(
                    ITsString(
                        owner.LiteralMeaning.get_String(ws_def.Handle)
                    ).Text
                )
                if text:
                    literal_dict[ws_def.Id] = text
        props["LiteralMeaning"] = literal_dict

        # SummaryDefinition on the owning entry (issue #1033 / #826). Same
        # IMultiString shape as LexEntryOperations.GetSyncableProperties.
        summary_dict = {}
        if owner is not None and hasattr(owner, "SummaryDefinition"):
            for ws_def in self.project.WritingSystems.GetAll():
                text = normalize_text(
                    ITsString(
                        owner.SummaryDefinition.get_String(ws_def.Handle)
                    ).Text
                )
                if text:
                    summary_dict[ws_def.Id] = text
        props["SummaryDefinition"] = summary_dict

        # Restrictions on the owning entry (issue #1035 / #826). Same IMultiString
        # shape as LexEntryOperations.GetSyncableProperties.
        restrictions_dict = {}
        if owner is not None and hasattr(owner, "Restrictions"):
            for ws_def in self.project.WritingSystems.GetAll():
                text = normalize_text(
                    ITsString(
                        owner.Restrictions.get_String(ws_def.Handle)
                    ).Text
                )
                if text:
                    restrictions_dict[ws_def.Id] = text
        props["Restrictions"] = restrictions_dict

        # HomographNumber on the owning entry (issue #1037 / #826). Scalar int
        # matching LexEntryOperations.GetSyncableProperties.
        if owner is not None and hasattr(owner, "HomographNumber"):
            props["HomographNumber"] = owner.HomographNumber

        # DoNotPublishInRC / DoNotShowMainEntryInRC on the owning entry (issue
        # #1039 / #826). Owning-entry publication RC sync (issue #1039).
        # Frozensets of publication GUIDs, same shape as
        # LexEntryOperations.GetSyncableProperties.
        if owner is not None and hasattr(owner, "DoNotPublishInRC"):
            props["DoNotPublishInRC"] = frozenset(
                str(pub.Guid) for pub in owner.DoNotPublishInRC
            )
        else:
            props["DoNotPublishInRC"] = frozenset()
        if owner is not None and hasattr(owner, "DoNotShowMainEntryInRC"):
            props["DoNotShowMainEntryInRC"] = frozenset(
                str(pub.Guid) for pub in owner.DoNotShowMainEntryInRC
            )
        else:
            props["DoNotShowMainEntryInRC"] = frozenset()

        # ImportResidue on the owning entry (issue #1041 / #826). ITsString as
        # {ws_id: text}, same shape as LexEntryOperations.GetSyncableProperties.
        if owner is not None and hasattr(owner, "ImportResidue"):
            props["ImportResidue"] = self._ReadTsStringByWs(owner.ImportResidue)
        else:
            props["ImportResidue"] = {}

        return props

    @OperationsMethod
    def ApplySyncableProperties(self, item, props, ws_map=None, fill_gaps=False):
        """
        Apply syncable properties onto an ILexEntryRef.

        Handles reference-sequence fields (issue #884), owning-entry **LexemeForm**
        (issue #886), **CitationForm** (issue #888), **Comment** / **Bibliography**
        (issue #1029), **LiteralMeaning** (issue #1031), **SummaryDefinition**
        (issue #1033), **Restrictions** (issue #1035), **HomographNumber**
        (issue #1037), **DoNotPublishInRC** / **DoNotShowMainEntryInRC**
        (issue #1039), **ImportResidue** (issue #1041), and delegates other
        scalar fields to BaseOperations.
        """
        import logging as _logging
        import System as _System

        _log = _logging.getLogger(__name__)

        if not isinstance(props, dict):
            raise FP_ParameterError(
                f"ApplySyncableProperties: props must be a dict, got "
                f"{type(props).__name__}"
            )

        variant = self._Resolve(item, "LexEntryRef")
        lexeme_form = props.get("LexemeForm")
        citation_form = props.get("CitationForm")
        comment = props.get("Comment")
        bibliography = props.get("Bibliography")
        literal_meaning = props.get("LiteralMeaning")
        summary_definition = props.get("SummaryDefinition")
        restrictions = props.get("Restrictions")
        homograph_number = (
            props["HomographNumber"] if "HomographNumber" in props else None
        )
        homograph_in_props = "HomographNumber" in props
        donot_publish_in_props = "DoNotPublishInRC" in props
        donot_show_in_props = "DoNotShowMainEntryInRC" in props
        import_residue_in_props = "ImportResidue" in props
        rs_props = {
            k: props[k] for k in self.__ENTRY_REF_SYNC_RS_KEYS if k in props
        }
        remaining_props = {
            k: v
            for k, v in props.items()
            if k not in self.__ENTRY_REF_SYNC_RS_KEYS
            and k
            not in (
                "LexemeForm",
                "CitationForm",
                "Comment",
                "Bibliography",
                "LiteralMeaning",
                "SummaryDefinition",
                "Restrictions",
                "HomographNumber",
                "DoNotPublishInRC",
                "DoNotShowMainEntryInRC",
                "ImportResidue",
            )
        }

        with self._TransactionCM("Apply variant reference properties"):
            super().ApplySyncableProperties(
                variant, remaining_props, ws_map=ws_map, fill_gaps=fill_gaps
            )
            for key, guid_list in rs_props.items():
                rs_attr = self.__ENTRY_REF_RS_ATTR_BY_KEY[key]
                self.__ApplyEntryRefReferenceSequence(
                    variant, rs_attr, guid_list, _log, _System
                )
            owner_entry_props = {}
            if lexeme_form is not None:
                owner_entry_props["LexemeForm"] = lexeme_form
            if citation_form is not None:
                owner_entry_props["CitationForm"] = citation_form
            if comment is not None:
                owner_entry_props["Comment"] = comment
            if bibliography is not None:
                owner_entry_props["Bibliography"] = bibliography
            if literal_meaning is not None:
                owner_entry_props["LiteralMeaning"] = literal_meaning
            if summary_definition is not None:
                owner_entry_props["SummaryDefinition"] = summary_definition
            if restrictions is not None:
                owner_entry_props["Restrictions"] = restrictions
            if homograph_in_props:
                owner_entry_props["HomographNumber"] = homograph_number
            if donot_publish_in_props:
                owner_entry_props["DoNotPublishInRC"] = props["DoNotPublishInRC"]
            if donot_show_in_props:
                owner_entry_props["DoNotShowMainEntryInRC"] = props[
                    "DoNotShowMainEntryInRC"
                ]
            if import_residue_in_props:
                owner_entry_props["ImportResidue"] = props["ImportResidue"]
            if owner_entry_props:
                owner = self._GetTypedOwner(variant)
                if owner is not None:
                    self.project.LexEntry.ApplySyncableProperties(
                        owner,
                        owner_entry_props,
                        ws_map=ws_map,
                        fill_gaps=fill_gaps,
                    )

    @OperationsMethod
    def GetTypeSyncableProperties(self, entry_type_or_hvo):
        """
        Get syncable properties for a variant/complex entry type (ILexEntryType).

        For plain ``LexEntryType`` objects, emits **Name**, **Abbreviation**,
        **Description**, and **ReverseAbbr** as ``{ws_id: text}`` multistring
        dicts (issue #882 / #826).

        For ``LexEntryInflType`` objects, emits interlinear gloss bracket fields
        ``GlossPrepend`` and ``GlossAppend`` as ``{ws_id: text}`` multistring
        dicts (issue #878 / #826), ``InflFeats`` / ``InflFeatsGuid`` from
        ``InflFeatsOA`` (issue #880), and ordered ``slots_rc`` GUIDs from
        ``SlotsRC`` (issue #880).

        Args:
            entry_type_or_hvo: ``ILexEntryType`` object, wrapper, or HVO.

        Returns:
            dict: Syncable property names mapped to values.
        """
        entry_type = self._Resolve(entry_type_or_hvo, "LexEntryType")
        props = {}
        class_name = getattr(entry_type, "ClassName", None)
        all_ws = {
            ws.Id: ws.Handle for ws in self.project.WritingSystems.GetAll()
        }

        if class_name == "LexEntryType":
            # Plain variant/complex entry types (issue #882 / #826).
            for prop_name in ("Name", "Abbreviation", "Description", "ReverseAbbr"):
                ws_values = {}
                if hasattr(entry_type, prop_name):
                    prop_obj = getattr(entry_type, prop_name)
                    if prop_obj is not None:
                        for ws_id, ws_handle in all_ws.items():
                            text = ITsString(prop_obj.get_String(ws_handle)).Text
                            if text:
                                ws_values[ws_id] = text
                if ws_values:
                    props[prop_name] = ws_values
            return props

        if class_name != "LexEntryInflType":
            return props

        # GlossPrepend / GlossAppend on irregular inflection types only
        # (issue #878 / #826).
        for prop_name in ("GlossPrepend", "GlossAppend"):
            ws_values = {}
            if hasattr(entry_type, prop_name):
                prop_obj = getattr(entry_type, prop_name)
                if prop_obj is not None:
                    for ws_id, ws_handle in all_ws.items():
                        text = ITsString(prop_obj.get_String(ws_handle)).Text
                        if text:
                            ws_values[ws_id] = text
            if ws_values:
                props[prop_name] = ws_values

        # InflFeatsOA + SlotsRC (issue #880 / #826). LexEntryInflType is
        # deliberately excluded from FEATURE_STRUC_OWNER_TABLE; read the
        # concrete interface directly.
        infl_type = concrete(entry_type)
        struct = infl_type.InflFeatsOA
        if struct is not None:
            props["InflFeats"] = self._GetFeatureStruc(struct)
            props["InflFeatsGuid"] = str(struct.Guid)

        slots_rc = infl_type.SlotsRC
        if slots_rc is not None and slots_rc.Count > 0:
            props["slots_rc"] = [str(slot.Guid) for slot in slots_rc]

        return props

    @OperationsMethod
    def ApplyTypeSyncableProperties(
        self, entry_type_or_hvo, props, ws_map=None, fill_gaps=False
    ):
        """Apply syncable entry-type properties from GetTypeSyncableProperties."""
        if not isinstance(props, dict):
            raise FP_ParameterError(
                f"ApplyTypeSyncableProperties: props must be a dict, got "
                f"{type(props).__name__}"
            )

        entry_type = self._Resolve(entry_type_or_hvo, "LexEntryType")
        class_name = getattr(entry_type, "ClassName", None)

        if class_name != "LexEntryInflType":
            super().ApplySyncableProperties(
                entry_type, props, ws_map, fill_gaps=fill_gaps
            )

        infl_type = concrete(entry_type)
        base_props = {
            k: v
            for k, v in props.items()
            if k not in self.__TYPE_SYNC_INFLTYPE_KEYS
        }

        if "InflFeats" in props or "InflFeatsGuid" in props:
            self._EnsureWriteEnabled()
            self.__ApplyInflTypeInflFeats(infl_type, props)

        if "slots_rc" in props:
            self._EnsureWriteEnabled()
            self.__ApplyInflTypeSlotsRC(infl_type, props["slots_rc"])

        super().ApplySyncableProperties(
            entry_type, base_props, ws_map, fill_gaps=fill_gaps
        )

    @OperationsMethod
    def CompareTo(self, item1, item2, ops1=None, ops2=None):
        """
        Compare two variant references and return their differences.

        Args:
            item1: The first ILexEntryRef object.
            item2: The second ILexEntryRef object.
            ops1: Optional VariantOperations instance for item1.
            ops2: Optional VariantOperations instance for item2.

        Returns:
            tuple: (is_different, differences_dict)
        """
        ops1 = ops1 or self
        ops2 = ops2 or self

        props1 = ops1.GetSyncableProperties(item1)
        props2 = ops2.GetSyncableProperties(item2)

        differences = {}
        all_keys = set(props1.keys()) | set(props2.keys())
        for key in all_keys:
            val1 = props1.get(key)
            val2 = props2.get(key)
            if val1 != val2:
                differences[key] = (val1, val2)

        is_different = len(differences) > 0
        return is_different, differences

    @OperationsMethod
    def GetForm(self, variant_or_hvo, wsHandle=None):
        """
        Get the form of a variant.

        This returns the lexeme form of the entry that owns this variant reference.

        Args:
            variant_or_hvo: The ILexEntryRef object or HVO.
            wsHandle: Optional writing system handle. Defaults to vernacular WS.

        Returns:
            str: The variant form text (empty string if not set).

        Raises:
            FP_NullParameterError: If variant_or_hvo is None.

        Example:
            >>> entry = project.LexEntry.Find("colour")
            >>> for variant in project.Variants.GetAll(entry):
            ...     form = project.Variants.GetForm(variant)
            ...     print(f"Variant form: {form}")
            Variant form: colour

        Notes:
            - Returns the owning entry's lexeme form
            - Returns empty string if entry has no lexeme form
            - ILexEntryRef doesn't store form directly - it's on the entry
            - For component lexemes, use GetComponentLexemes()

        See Also:
            SetForm, GetOwningEntry
        """
        self._ValidateParam(variant_or_hvo, "variant_or_hvo")

        variant = self._Resolve(variant_or_hvo, "LexEntryRef")
        wsHandle = self.__WSHandle(wsHandle)

        # variant.Owner is typed as ICmObject in LCM. pythonnet only surfaces
        # attributes from the static type, so hasattr(owner, "LexemeFormOA")
        # is always False without an explicit downcast. Cast to ILexEntry
        # so LexemeFormOA becomes accessible.
        owner = concrete(variant.Owner)

        if owner.LexemeFormOA:
            form = ITsString(owner.LexemeFormOA.Form.get_String(wsHandle)).Text
            return form or ""

        return ""

    @OperationsMethod
    def SetForm(self, variant_or_hvo, text, wsHandle=None):
        """
        Set the form of a variant.

        This sets the lexeme form of the entry that owns this variant reference.

        Args:
            variant_or_hvo: The ILexEntryRef object or HVO.
            text (str): The new variant form text.
            wsHandle: Optional writing system handle. Defaults to vernacular WS.

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled.
            FP_NullParameterError: If variant_or_hvo or text is None.
            FP_ParameterError: If text is empty or entry has no lexeme form.

        Example:
            >>> entry = project.LexEntry.Find("colour")
            >>> for variant in project.Variants.GetAll(entry):
            ...     project.Variants.SetForm(variant, "coulour")  # Fix typo
            ...     print(project.Variants.GetForm(variant))
            coulour

        Notes:
            - Sets the owning entry's lexeme form
            - Entry must have a lexeme form object
            - Changes the headword of the variant entry
            - Affects how the entry appears in the lexicon

        See Also:
            GetForm, GetOwningEntry
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(variant_or_hvo, "variant_or_hvo")
        self._ValidateParam(text, "text")

        if not text or not text.strip():
            raise FP_ParameterError("Variant form cannot be empty")

        variant = self._Resolve(variant_or_hvo, "LexEntryRef")
        wsHandle = self.__WSHandle(wsHandle)

        # Cast variant.Owner from ICmObject to ILexEntry so LexemeFormOA
        # is reachable (see GetForm rationale).
        owner = concrete(variant.Owner)

        if not owner.LexemeFormOA:
            raise FP_ParameterError("Entry has no lexeme form object")

        mkstr = TsStringUtils.MakeString(text, wsHandle)

        with self._TransactionCM("Set variant form"):
            owner.LexemeFormOA.Form.set_String(wsHandle, mkstr)

    @OperationsMethod
    def GetType(self, variant_or_hvo):
        """
        Get the variant type of a variant reference.

        Args:
            variant_or_hvo: The ILexEntryRef object or HVO.

        Returns:
            ILexEntryType or None: The variant type, or None if not set.

        Raises:
            FP_NullParameterError: If variant_or_hvo is None.

        Example:
            >>> entry = project.LexEntry.Find("colour")
            >>> for variant in project.Variants.GetAll(entry):
            ...     vtype = project.Variants.GetType(variant)
            ...     if vtype:
            ...         name = project.Variants.GetTypeName(vtype)
            ...         print(f"Variant type: {name}")
            Variant type: Spelling Variant

        Notes:
            - Returns None if no variant type is set (unusual)
            - A variant reference can have multiple types, this returns the first
            - Use VariantEntryTypesRS collection for all types
            - Variant type determines how the variant is classified

        See Also:
            SetType, GetTypeName, GetAllTypes
        """
        self._ValidateParam(variant_or_hvo, "variant_or_hvo")

        variant = self._Resolve(variant_or_hvo, "LexEntryRef")

        if variant.VariantEntryTypesRS.Count > 0:
            return variant.VariantEntryTypesRS[0]

        return None

    @OperationsMethod
    def SetType(self, variant_or_hvo, variant_type):
        """
        Set the variant type of a variant reference.

        This replaces all existing variant types with the specified type.

        Args:
            variant_or_hvo: The ILexEntryRef object or HVO.
            variant_type: The ILexEntryType object to set.

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled.
            FP_NullParameterError: If variant_or_hvo or variant_type is None.

        Example:
            >>> entry = project.LexEntry.Find("colour")
            >>> for variant in project.Variants.GetAll(entry):
            ...     dialectal_type = project.Variants.FindType("Dialectal Variant")
            ...     if dialectal_type:
            ...         project.Variants.SetType(variant, dialectal_type)
            ...         vtype = project.Variants.GetType(variant)
            ...         print(project.Variants.GetTypeName(vtype))
            Dialectal Variant

        Notes:
            - Clears all existing variant types
            - Sets the new type as the only type
            - To add additional types, use VariantEntryTypesRS.Add()
            - Changing type affects how variant is displayed and processed

        See Also:
            GetType, FindType, GetAllTypes
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(variant_or_hvo, "variant_or_hvo")
        self._ValidateParam(variant_type, "variant_type")

        variant = self._Resolve(variant_or_hvo, "LexEntryRef")

        with self._TransactionCM("Set variant type"):
            # Clear existing types
            variant.VariantEntryTypesRS.Clear()

            # Add the new type
            variant.VariantEntryTypesRS.Add(variant_type)

    @OperationsMethod
    def GetHideMinorEntry(self, variant_or_hvo):
        """
        Get the hide-minor-entry flag of a variant reference.

        Args:
            variant_or_hvo: The ILexEntryRef object or HVO.

        Returns:
            int: The ``ILexEntryRef.HideMinorEntry`` value (0 shows
            the minor entry).

        Raises:
            FP_NullParameterError: If variant_or_hvo is None.

        Example:
            >>> entry = project.LexEntry.Find("colour")
            >>> for variant in project.Variants.GetAll(entry):
            ...     print(project.Variants.GetHideMinorEntry(variant))
            0

        Notes:
            - The flag lives on the entry reference itself, not on
              the owning entry -- the same field ``Duplicate`` copies
              and ``GetSyncableProperties`` exports

        See Also:
            SetHideMinorEntry, GetType, Duplicate
        """
        self._ValidateParam(variant_or_hvo, "variant_or_hvo")

        variant = self._Resolve(variant_or_hvo, "LexEntryRef")

        return int(variant.HideMinorEntry)

    @OperationsMethod
    def SetHideMinorEntry(self, variant_or_hvo, hide_minor_entry):
        """
        Set the hide-minor-entry flag of a variant reference.

        Args:
            variant_or_hvo: The ILexEntryRef object or HVO.
            hide_minor_entry (int): The new ``HideMinorEntry`` value
                (0 shows the minor entry). Must be a non-negative int.

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled.
            FP_NullParameterError: If variant_or_hvo or
                hide_minor_entry is None.
            FP_ParameterError: If hide_minor_entry is not a
                non-negative int.

        Example:
            >>> entry = project.LexEntry.Find("colour")
            >>> for variant in project.Variants.GetAll(entry):
            ...     project.Variants.SetHideMinorEntry(variant, 0)
            ...     print(project.Variants.GetHideMinorEntry(variant))
            0

        Notes:
            - Writes ``ILexEntryRef.HideMinorEntry`` on the reference
              itself, not on the owning entry

        See Also:
            GetHideMinorEntry, GetType, Duplicate
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(variant_or_hvo, "variant_or_hvo")
        self._ValidateParam(hide_minor_entry, "hide_minor_entry")

        if isinstance(hide_minor_entry, bool) or not isinstance(
            hide_minor_entry, int
        ):
            raise FP_ParameterError("hide_minor_entry must be an int")
        if hide_minor_entry < 0:
            raise FP_ParameterError("hide_minor_entry cannot be negative")

        variant = self._Resolve(variant_or_hvo, "LexEntryRef")

        with self._TransactionCM("Set variant hide-minor-entry flag"):
            variant.HideMinorEntry = hide_minor_entry

    # --- Component Management (for irregularly inflected forms) ---

    @OperationsMethod
    def GetComponentLexemes(self, variant_or_hvo):
        """
        Get the component lexemes of a variant.

        Component lexemes are the base entries that make up an irregularly
        inflected form. For example, "went" has "go" as a component.

        Args:
            variant_or_hvo: The ILexEntryRef object or HVO.

        Returns:
            list: List of ILexEntry objects that are components (empty list if none).

        Raises:
            FP_NullParameterError: If variant_or_hvo is None.

        Example:
            >>> # "went" is irregular past tense of "go"
            >>> went_entry = project.LexEntry.Find("went")
            >>> for variant in project.Variants.GetAll(went_entry):
            ...     components = project.Variants.GetComponentLexemes(variant)
            ...     for comp in components:
            ...         headword = project.LexEntry.GetHeadword(comp)
            ...         print(f"Component: {headword}")
            Component: go

            >>> # "worse" might have components "bad" or "ill"
            >>> worse_entry = project.LexEntry.Find("worse")
            >>> for variant in project.Variants.GetAll(worse_entry):
            ...     for comp in project.Variants.GetComponentLexemes(variant):
            ...         print(project.LexEntry.GetHeadword(comp))
            bad

        Notes:
            - Returns empty list if no components
            - Primarily used for "Irregularly Inflected Form" variant type
            - Can have multiple components (rare but possible)
            - Components are ILexEntry objects (not ILexEntryRef)
            - Access via ComponentLexemesRS collection

        See Also:
            AddComponentLexeme, RemoveComponentLexeme, Create
        """
        self._ValidateParam(variant_or_hvo, "variant_or_hvo")

        variant = self._Resolve(variant_or_hvo, "LexEntryRef")

        # ComponentLexemesRS is declared over ICmObject (it can hold
        # entries or senses), so uncast elements expose no ILexEntry
        # property and fail isinstance(ILexEntry). Cast each one so the
        # documented ILexEntry contract actually holds (issue #270).
        return self._GetTypedElements(variant.ComponentLexemesRS)

    @OperationsMethod
    def AddComponentLexeme(self, variant_or_hvo, entry_or_hvo):
        """
        Add a component lexeme to a variant.

        This creates a link from an irregularly inflected form to its base entry.
        For example, linking "went" to "go".

        Args:
            variant_or_hvo: The ILexEntryRef object or HVO.
            entry_or_hvo: The ILexEntry object or HVO to add as a component.

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled.
            FP_NullParameterError: If variant_or_hvo or entry_or_hvo is None.

        Example:
            >>> # Create "went" as irregular past of "go"
            >>> went_entry = project.LexEntry.Find("went")
            >>> go_entry = project.LexEntry.Find("go")
            >>>
            >>> irregular_type = project.Variants.FindType("Irregularly Inflected Form")
            >>> variant_ref = project.Variants.Create(went_entry, "went", irregular_type)
            >>>
            >>> # Add "go" as the component
            >>> project.Variants.AddComponentLexeme(variant_ref, go_entry)
            >>>
            >>> # Verify
            >>> components = project.Variants.GetComponentLexemes(variant_ref)
            >>> for comp in components:
            ...     print(project.LexEntry.GetHeadword(comp))
            go

        Notes:
            - Typically used with "Irregularly Inflected Form" variant type
            - Creates a reference from the variant to the base form
            - Multiple components can be added (e.g., for suppletion)
            - The component entry must already exist
            - Adds to ComponentLexemesRS collection

        See Also:
            GetComponentLexemes, RemoveComponentLexeme, Create
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(variant_or_hvo, "variant_or_hvo")
        self._ValidateParam(entry_or_hvo, "entry_or_hvo")

        variant = self._Resolve(variant_or_hvo, "LexEntryRef")
        # A component lexeme is an entry or a sense (variant of a sense).
        entry = self._Resolve(entry_or_hvo, ("LexEntry", "LexSense"))

        # issue #738: ComponentLexemesRS iteration can yield bare interface
        # views; compare Hvo rather than Python ``in`` / identity on Add.
        target_hvo = int(entry.Hvo)
        if self._Members(variant, "ComponentLexemesRS").contains(target_hvo):
            return

        with self._TransactionCM("Add component lexeme"):
            variant.ComponentLexemesRS.Add(entry)

    @OperationsMethod
    def RemoveComponentLexeme(self, variant_or_hvo, entry_or_hvo):
        """
        Remove a component lexeme from a variant.

        Args:
            variant_or_hvo: The ILexEntryRef object or HVO.
            entry_or_hvo: The ILexEntry object or HVO to remove.

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled.
            FP_NullParameterError: If variant_or_hvo or entry_or_hvo is None.

        Example:
            >>> went_entry = project.LexEntry.Find("went")
            >>> go_entry = project.LexEntry.Find("go")
            >>>
            >>> for variant in project.Variants.GetAll(went_entry):
            ...     # Remove "go" as component
            ...     project.Variants.RemoveComponentLexeme(variant, go_entry)
            ...
            ...     # Verify removal
            ...     components = project.Variants.GetComponentLexemes(variant)
            ...     print(f"Remaining components: {len(components)}")
            Remaining components: 0

        Notes:
            - If entry not in component list, this is a no-op (no error)
            - Removes from ComponentLexemesRS collection
            - Doesn't delete the component entry itself
            - Doesn't affect the variant reference (only the component link)

        See Also:
            GetComponentLexemes, AddComponentLexeme
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(variant_or_hvo, "variant_or_hvo")
        self._ValidateParam(entry_or_hvo, "entry_or_hvo")

        variant = self._Resolve(variant_or_hvo, "LexEntryRef")
        # A component lexeme is an entry or a sense (variant of a sense).
        entry = self._Resolve(entry_or_hvo, ("LexEntry", "LexSense"))

        # issue #738: locate the RS member by Hvo, then Remove that reference.
        target_hvo = int(entry.Hvo)
        members = self._Members(variant, "ComponentLexemesRS")
        member_to_remove = members.get(target_hvo)

        if member_to_remove is not None:
            with self._TransactionCM("Remove component lexeme"):
                members.remove(member_to_remove)

    # --- Utilities ---

    @OperationsMethod
    def GetOwningEntry(self, variant_or_hvo):
        """
        Get the entry that owns a variant reference.

        Args:
            variant_or_hvo: The ILexEntryRef object or HVO.

        Returns:
            ILexEntry: The entry that owns this variant reference.

        Raises:
            FP_NullParameterError: If variant_or_hvo is None.

        Example:
            >>> # Find all variants in the lexicon and their owners
            >>> for entry in project.LexEntry.GetAll():
            ...     for variant in project.Variants.GetAll(entry):
            ...         owner = project.Variants.GetOwningEntry(variant)
            ...         owner_hw = project.LexEntry.GetHeadword(owner)
            ...         var_form = project.Variants.GetForm(variant)
            ...         vtype = project.Variants.GetType(variant)
            ...         type_name = project.Variants.GetTypeName(vtype) if vtype else "?"
            ...         print(f"{owner_hw} -> {var_form} ({type_name})")
            color -> colour (Spelling Variant)
            go -> went (Irregularly Inflected Form)

        Notes:
            - Returns the ILexEntry that contains this variant reference
            - The owner is the variant entry (e.g., "colour")
            - For irregularly inflected forms, owner is the irregular form
            - Use GetComponentLexemes() to get the base form(s)

        See Also:
            GetAll, GetComponentLexemes
        """
        self._ValidateParam(variant_or_hvo, "variant_or_hvo")

        variant = self._Resolve(variant_or_hvo, "LexEntryRef")

        # Cast to declared return type ILexEntry. Raw variant.Owner is typed
        # as ICmObject in LCM; pythonnet only surfaces ILexEntry properties
        # (e.g. LexemeFormOA) after the explicit interface cast.
        return concrete(variant.Owner)

    @OperationsMethod
    def GetVariantCount(self, entry_or_hvo):
        """
        Get the count of variant references for an entry.

        Args:
            entry_or_hvo: The ILexEntry object or HVO.

        Returns:
            int: The number of variant references (0 if none).

        Raises:
            FP_NullParameterError: If entry_or_hvo is None.

        Example:
            >>> entry = project.LexEntry.Find("colour")
            >>> count = project.Variants.GetVariantCount(entry)
            >>> print(f"Entry has {count} variant reference(s)")
            Entry has 1 variant reference(s)

            >>> # Check if entry has any variants
            >>> if project.Variants.GetVariantCount(entry) > 0:
            ...     print("This entry has variants")

        Notes:
            - Returns 0 if entry has no variant references
            - Only counts variant-type references (RefType = 0)
            - More efficient than len(list(GetAll(entry)))
            - An entry can have multiple variant references of different types

        See Also:
            GetAll, Create
        """
        self._ValidateParam(entry_or_hvo, "entry_or_hvo")

        entry = self._Resolve(entry_or_hvo, "LexEntry")

        count = 0
        for entry_ref in entry.EntryRefsOS:
            if entry_ref.RefType == 0:  # Variant type
                count += 1

        return count

    # --- Private Helper Methods ---

    def __ApplyInflTypeInflFeats(self, infl_type, props):
        """Apply InflFeats/InflFeatsGuid onto LexEntryInflType.InflFeatsOA."""
        if "InflFeats" in props or "InflFeatsGuid" in props:
            spec = props.get("InflFeats") or {}
            struct_guid = props.get("InflFeatsGuid")
            self._ApplyFeatureStruc(
                infl_type,
                "InflFeatsOA",
                spec,
                struct_guid=struct_guid,
                on_unresolved="raise",
            )

    def __ApplyEntryRefReferenceSequence(
        self, variant, rs_attr, guid_list, log, system_guid
    ):
        """Replace an ILexEntryRef reference sequence from ordered GUID strings."""
        if not hasattr(variant, rs_attr):
            return

        rs = getattr(variant, rs_attr)
        incoming = [str(g) for g in (guid_list or [])]
        try:
            current = [str(member.Guid) for member in rs]
        except Exception:
            current = []

        if current == incoming:
            return

        resolved = []
        for guid_str in incoming:
            try:
                resolved.append(self._Resolve(guid_str, "CmObject"))
            except Exception as exc:
                log.warning(
                    "[WARN] ApplySyncableProperties: %s GUID %s not found in "
                    "target project -- skipped (%s)",
                    rs_attr,
                    guid_str,
                    exc,
                )

        self._EnsureWriteEnabled()
        # Own bracket so the helper is safe on its own; it joins the caller's
        # ApplySyncableProperties bracket when nested (decision D5).
        with self._TransactionCM(f"Apply {rs_attr}"):
            rs.Clear()
            for obj in resolved:
                rs.Add(obj)

    def __ApplyInflTypeSlotsRC(self, infl_type, slot_guids):
        """Replace SlotsRC on LexEntryInflType from ordered slot GUIDs."""
        resolved = []
        for guid in slot_guids or []:
            obj = self._ResolveFsByGuid(guid, kind="inflection affix slot")
            if obj is None:
                raise FP_ParameterError(
                    "ApplyTypeSyncableProperties: slots_rc references "
                    f"inflection affix slot GUID {guid!r} that does not "
                    "exist in this project -- sync affix slots first."
                )
            try:
                resolved.append(self._Resolve(obj, "MoInflAffixSlot"))
            except Exception as exc:
                raise FP_ParameterError(
                    "ApplyTypeSyncableProperties: slots_rc GUID "
                    f"{guid!r} is not an inflection affix slot: {exc}"
                ) from exc

        with self._TransactionCM("Apply LexEntryInflType slots_rc"):
            infl_type.SlotsRC.Clear()
            for slot in resolved:
                infl_type.SlotsRC.Add(slot)

    def __WSHandle(self, wsHandle):
        """
        Get writing system handle, defaulting to vernacular WS.

        Args:
            wsHandle: Optional writing system handle.

        Returns:
            int: The writing system handle.
        """
        if wsHandle is None:
            return self.project.project.DefaultVernWs
        return self.project._FLExProject__WSHandle(wsHandle, self.project.project.DefaultVernWs)

    def __WSHandleAnalysis(self, wsHandle):
        """
        Get writing system handle, defaulting to analysis WS.

        Args:
            wsHandle: Optional writing system handle.

        Returns:
            int: The writing system handle.
        """
        if wsHandle is None:
            return self.project.project.DefaultAnalWs
        return self.project._FLExProject__WSHandle(wsHandle, self.project.project.DefaultAnalWs)
