#
#   InflectionFeatureOperations.py
#
#   Class: InflectionFeatureOperations
#          Inflection class and feature operations for FieldWorks Language
#          Explorer projects via SIL Language and Culture Model (LCM) API.
#
#          Manages inflection classes (IMoInflClass, owned by parts of
#          speech and nested via SubclassesOC), exception features
#          (ICmPossibility items in MorphologicalDataOA.ProdRestrictOA)
#          and the morphosyntactic feature system (MsFeatureSystemOA), which
#          owns IFsClosedFeature definitions and their IFsSymFeatVal value
#          children. The MGA EticGlossList.xml catalog is the canonical
#          source for the standard set of inflection (morphosyntactic)
#          features and their values; ImportCatalog / CreateFromCatalog /
#          FixGuidsAgainstCatalog populate the project from it.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2025-2026
#

import logging

import logging

# Import BaseOperations parent class
from ..Shared.arg_checks import is_non_lcm_value
from ..Shared.collection_membership import Members
from ..BaseOperations import BaseOperations, OperationsMethod

# Import FLEx LCM types
from SIL.LCModel import (
    IMoInflClassFactory,
    ICmPossibilityFactory,
    ICmPossibilityListFactory,
    IFsFeatStrucFactory,
    IFsFeatDefn,  # Fixed: was IFsFeatureDefn
    IFsComplexFeature,
    IFsComplexFeatureFactory,
    IFsClosedFeature,
    IFsClosedFeatureFactory,
    IFsSymFeatVal,
    IFsSymFeatValFactory,
    IFsFeatStrucType,
    IFsFeatStrucTypeFactory,
    IMoInflClass,
    ICmPossibility,
)  # noqa: F401 -- offline test monkeypatch seam
from SIL.LCModel.Core.KernelInterfaces import ITsString
from SIL.LCModel.Core.Text import TsStringUtils

# .NET Guid for value-child creation (mixin handles the parent feature)
import System

# Import flexlibs exceptions
from ..FLExProject import (
    FP_ParameterError,
)

# Import LCM casting utilities for pythonnet interface casting
from ..Shared.object_resolution import concrete

# Import string utilities
from ..Shared.string_utils import best_analysis_text, normalize_match_key, normalize_text

# Catalog (eticGlossList) parsing helpers
from ..Shared.catalog import parse_etic_gloss_list
from ..Shared.catalog_backed import CatalogBackedMixin

logger = logging.getLogger(__name__)

logger = logging.getLogger(__name__)


# Canonical relative subdir for the MGA inflection-feature catalog under
# FWCodeDir. Kept as module constants so verification / tests can reference
# them.
INFL_FEATS_CATALOG_FILENAME = "EticGlossList.xml"
INFL_FEATS_CATALOG_SUBDIR = "Language Explorer/MGA/GlossLists"

# Optional prefix the wrapper accepts on CatalogSourceId values. Bare ids
# ("fDeg", "vPositive") are what FieldWorks itself writes (the catalog
# shares the eticGlossList shape with PhonFeats); "INFL:" is accepted as
# a user-facing convenience and is stripped before lookup.
CATALOG_PREFIX = "INFL"


class InflectionFeatureOperations(BaseOperations, CatalogBackedMixin):
    """
    This class provides operations for managing inflection classes, feature
    structures, and features in a FieldWorks project.

    Inflection classes group lexical items that inflect similarly (e.g., Latin
    noun declensions, Spanish verb conjugations). Feature structures and features
    represent grammatical properties like person, number, gender, tense, aspect,
    mood, etc.

    Usage::

        from flexicon import FLExProject, InflectionFeatureOperations

        project = FLExProject()
        project.OpenProject("my project", writeEnabled=True)

        inflOps = InflectionFeatureOperations(project)

        # Get all inflection classes
        for ic in inflOps.InflectionClassGetAll():
            name = inflOps.InflectionClassGetName(ic)
            print(f"Inflection Class: {name}")

        # Create a new inflection class
        noun = project.POS.Find("Noun")
        first_decl = inflOps.InflectionClassCreate("First Declension", pos=noun)

        # Work with features
        for feature in inflOps.FeatureGetAll():
            print(f"Feature: {feature}")

        project.CloseProject()
    """

    # --- CatalogBackedMixin configuration ------------------------------
    # The MGA inflection-feature catalog ships with FW under
    # Language Explorer/MGA/GlossLists/EticGlossList.xml and is parsed by
    # parse_etic_gloss_list (shared with PhonFeats since both catalogs use
    # the eticGlossList shape). FW writes BARE entry ids (no "INFL:"
    # prefix) to CatalogSourceId; the mixin honours that with
    # CATALOG_PREFIX_WRITE = None. Features are flat (each top-level
    # feature entry owns IFsSymFeatVal value children handled by
    # _handle_entry_children), so the recursive-entries flag is off.
    # The catalog also contains type="fsType"/"complex" items; the
    # parser silently skips them, so Phase 6a only imports closed
    # (symbolic) features. Complex-feature import is deferred.
    CATALOG_FILE = INFL_FEATS_CATALOG_FILENAME
    CATALOG_SUBDIR = INFL_FEATS_CATALOG_SUBDIR
    CATALOG_PARSER = staticmethod(parse_etic_gloss_list)
    CATALOG_PREFIX_WRITE = None
    DOMAIN_LABEL = "inflection feature"
    _supports_recursive_entries = False

    def __init__(self, project):
        """
        Initialize InflectionFeatureOperations with a FLExProject instance.

        Args:
            project: The FLExProject instance to operate on.
        """
        super().__init__(project)

    def _GetSequence(self, parent):
        """
        Specify which sequence to reorder for inflection features.
        For InflectionFeature, we reorder parent.FeaturesOA.PossibilitiesOS
        """
        return parent.FeaturesOA.PossibilitiesOS

    # ========================================================================
    # INFLECTION CLASS OPERATIONS
    # ========================================================================

    @OperationsMethod
    def InflectionClassGetAll(self):
        """
        Get all inflection classes in the project.

        Inflection classes (IMoInflClass) are owned by parts of speech
        (``IPartOfSpeech.InflectionClassesOC``) and nest through
        ``IMoInflClass.SubclassesOC``. This walks every POS (including
        sub-categories) and every class subclass, depth-first, parents
        before children. It delegates to
        ``POSOperations.GetInflectionClasses(recursive=True)``.

        Yields:
            IMoInflClass: Each inflection class object in the project.

        Example:
            >>> inflOps = InflectionFeatureOperations(project)
            >>> for ic in inflOps.InflectionClassGetAll():
            ...     name = inflOps.InflectionClassGetName(ic)
            ...     print(f"Class: {name}")
            Class: First Declension
            Class: Second Declension

        Notes:
            - Classes are read from each POS, never from
              MorphologicalDataOA.ProdRestrictOA (that list holds
              exception features; see ExceptionFeatureGetAll)
            - Returns empty if no classes are defined

        See Also:
            InflectionClassCreate, InflectionClassGetName,
            ExceptionFeatureGetAll
        """
        pos_ops = self.project.POS
        for pos in pos_ops.GetAll(recursive=True):
            for ic in pos_ops.GetInflectionClasses(pos, recursive=True):
                yield concrete(ic)

    @OperationsMethod
    def InflectionClassCreate(self, name, pos=None, parent=None):
        """
        Create a new inflection class under a part of speech or under a
        parent inflection class.

        Args:
            name (str): The name of the inflection class (e.g., "First Declension").
            pos: The IPartOfSpeech object or HVO that will own the class
                (added to ``pos.InflectionClassesOC``).
            parent: An existing IMoInflClass object or HVO; the new class
                becomes its subclass (added to ``parent.SubclassesOC``).
                When both are given, ``parent`` wins and ``pos`` is ignored;
                a warning naming both is logged if the parent is not owned
                by that ``pos``.

        At least one of ``pos`` or ``parent`` is required.

        Returns:
            IMoInflClass: The newly created inflection class object.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If name is None.
            FP_ParameterError: If name is empty, neither pos nor parent was
                given, or a sibling class with this name already exists.

        Example:
            >>> inflOps = InflectionFeatureOperations(project)
            >>> noun = project.POS.Find("Noun")
            >>> first_decl = inflOps.InflectionClassCreate("First Declension", pos=noun)
            >>> sub = inflOps.InflectionClassCreate("Irregular", parent=first_decl)

        Notes:
            - Inflection classes are never stored in ProdRestrictOA
            - The name is set in the default analysis writing system
            - Name uniqueness is checked among the siblings only

        See Also:
            InflectionClassDelete, InflectionClassGetAll, InflectionClassSetName
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(name, "name")

        if not name or not name.strip():
            raise FP_ParameterError("Name cannot be empty")

        if pos is None and parent is None:
            raise FP_ParameterError(
                "An inflection class must be owned by a part of speech or a "
                "parent inflection class: pass pos=<POS> (a part of speech) "
                "or parent=<class> (an existing inflection class). "
                "(Inflection classes are not stored in the exception "
                "features list.)"
            )

        if parent is not None:
            parent_ic = self._Resolve(parent, "MoInflClass")
            if pos is not None:
                # Rule 6: warn, don't block. parent wins.
                given_pos = self._Resolve(pos, "PartOfSpeech")
                owner = getattr(parent_ic, "Owner", None)
                while owner is not None and getattr(owner, "ClassName", None) != "PartOfSpeech":
                    owner = getattr(owner, "Owner", None)
                if owner is None or not (
                    owner is given_pos or owner.Hvo == given_pos.Hvo
                ):
                    logger.warning(
                        "InflectionClassCreate: both pos=%s and parent=%s "
                        "were given but the parent class is not owned by "
                        "that part of speech; parent wins and pos is "
                        "ignored.",
                        getattr(given_pos, "Hvo", pos),
                        getattr(parent_ic, "Hvo", parent),
                    )
            siblings = parent_ic.SubclassesOC
        else:
            siblings = self._Resolve(pos, "PartOfSpeech").InflectionClassesOC

        target = normalize_match_key(name, casefold=True)
        for existing_ic in siblings:
            existing_name = self.InflectionClassGetName(existing_ic)
            if existing_name and normalize_match_key(existing_name, casefold=True) == target:
                raise FP_ParameterError(f"Inflection class '{name}' already exists here")

        wsHandle = self.project.project.DefaultAnalWs
        factory = self.project.project.ServiceLocator.GetService(IMoInflClassFactory)

        with self._TransactionCM(f"Create inflection class '{name}'"):
            new_ic = factory.Create()

            # Add to the owner first (must precede setting properties)
            siblings.Add(new_ic)
            logger.debug("Created inflection class '%s'", name)

            new_ic.Name.set_String(wsHandle, TsStringUtils.MakeString(name, wsHandle))

            return new_ic

    @OperationsMethod
    def InflectionClassDelete(self, ic_or_hvo):
        """
        Delete an inflection class from its real owner (the POS's
        ``InflectionClassesOC`` or the parent class's ``SubclassesOC``).

        Args:
            ic_or_hvo: The IMoInflClass object or HVO to delete.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If ic_or_hvo is None.
            FP_ParameterError: If the class has no recognised owner.

        Example:
            >>> inflOps = InflectionFeatureOperations(project)
            >>> for ic in inflOps.InflectionClassGetAll():
            ...     if inflOps.InflectionClassGetName(ic) == "Obsolete":
            ...         inflOps.InflectionClassDelete(ic)
            ...         break

        Warning:
            - Deleting a class also deletes its subclasses
            - Entries using this class should be updated first
            - Deletion is permanent

        See Also:
            InflectionClassCreate, InflectionClassGetAll
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(ic_or_hvo, "ic_or_hvo")

        ic = self._Resolve(ic_or_hvo, "MoInflClass")

        owner = ic.Owner
        owning = None
        if owner is not None:
            owner = concrete(owner)
            if getattr(owner, "ClassName", None) == "MoInflClass":
                owning = getattr(owner, "SubclassesOC", None)
            else:
                owning = getattr(owner, "InflectionClassesOC", None)
        if owning is None:
            raise FP_ParameterError("Inflection class has no owning part of speech or class")

        # Membership by HVO (issue #840). SubclassesOC / InflectionClassesOC
        # can yield bare interface views while callers pass cast handles from
        # Object(hvo); Remove with the wrong proxy is a silent no-op on live LCM.
        members = Members(owning, kind="OC")
        member_to_remove = members.get(ic)
        if member_to_remove is None:
            raise FP_ParameterError(
                "Inflection class is not a member of its owning sequence"
            )

        with self._TransactionCM("Delete inflection class"):
            members.remove(member_to_remove)

    @OperationsMethod
    def InflectionClassGetName(self, ic_or_hvo, wsHandle=None):
        """
        Get the name of an inflection class.

        Args:
            ic_or_hvo: The IMoInflClass object or HVO.
            wsHandle: Optional writing system handle. Defaults to analysis WS.

        Returns:
            str: The inflection class name, or empty string if not set.

        Raises:
            FP_NullParameterError: If ic_or_hvo is None.

        Example:
            >>> inflOps = InflectionFeatureOperations(project)
            >>> for ic in inflOps.InflectionClassGetAll():
            ...     name = inflOps.InflectionClassGetName(ic)
            ...     print(f"Inflection Class: {name}")
            Inflection Class: First Declension
            Inflection Class: Second Declension

        See Also:
            InflectionClassSetName, InflectionClassGetAll
        """
        self._ValidateParam(ic_or_hvo, "ic_or_hvo")

        ic = self._Resolve(ic_or_hvo, "MoInflClass")
        wsHandle = self.__WSHandle(wsHandle)

        name = ITsString(ic.Name.get_String(wsHandle)).Text
        return name or ""

    @OperationsMethod
    def InflectionClassSetName(self, ic_or_hvo, name, wsHandle=None):
        """
        Set the name of an inflection class.

        Args:
            ic_or_hvo: The IMoInflClass object or HVO.
            name (str): The new name.
            wsHandle: Optional writing system handle. Defaults to analysis WS.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If ic_or_hvo or name is None.
            FP_ParameterError: If name is empty.

        Example:
            >>> inflOps = InflectionFeatureOperations(project)
            >>> ic = inflOps.InflectionClassCreate("1st Decl", pos=noun)
            >>> inflOps.InflectionClassSetName(ic, "First Declension")
            >>> print(inflOps.InflectionClassGetName(ic))
            First Declension

        See Also:
            InflectionClassGetName, InflectionClassCreate
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(ic_or_hvo, "ic_or_hvo")
        self._ValidateParam(name, "name")

        if not name or not name.strip():
            raise FP_ParameterError("Name cannot be empty")

        ic = self._Resolve(ic_or_hvo, "MoInflClass")
        wsHandle = self.__WSHandle(wsHandle)

        mkstr = TsStringUtils.MakeString(name, wsHandle)

        with self._TransactionCM(f"Set inflection class name '{name}'"):
            ic.Name.set_String(wsHandle, mkstr)

    @OperationsMethod
    def InflectionClassGetAbbreviation(self, ic_or_hvo, wsHandle=None):
        """
        Get the abbreviation of an inflection class.

        Args:
            ic_or_hvo: The IMoInflClass object or HVO.
            wsHandle: Optional writing system handle. Defaults to analysis WS.

        Returns:
            str: The inflection class abbreviation, or empty string if not
            set. Never ``"***"``.

        Raises:
            FP_NullParameterError: If ic_or_hvo is None.

        Example:
            >>> inflOps = InflectionFeatureOperations(project)
            >>> for ic in inflOps.InflectionClassGetAll():
            ...     abbr = inflOps.InflectionClassGetAbbreviation(ic)
            ...     print(f"Inflection Class: {abbr}")
            Inflection Class: 1st Decl

        See Also:
            InflectionClassSetAbbreviation, InflectionClassGetName,
            InflectionClassGetAll
        """
        self._ValidateParam(ic_or_hvo, "ic_or_hvo")

        ic = self._Resolve(ic_or_hvo, "MoInflClass")
        wsHandle = self.__WSHandle(wsHandle)

        abbr_ms = getattr(ic, "Abbreviation", None)
        if abbr_ms is None:
            return ""
        abbr = ITsString(abbr_ms.get_String(wsHandle)).Text
        return self._NormalizeMultiString(abbr) or ""

    @OperationsMethod
    def InflectionClassSetAbbreviation(self, ic_or_hvo, abbr, wsHandle=None):
        """
        Set the abbreviation of an inflection class.

        Args:
            ic_or_hvo: The IMoInflClass object or HVO.
            abbr (str): The new abbreviation.
            wsHandle: Optional writing system handle. Defaults to analysis WS.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If ic_or_hvo or abbr is None.
            FP_ParameterError: If abbr is empty.

        Example:
            >>> inflOps = InflectionFeatureOperations(project)
            >>> ic = inflOps.InflectionClassCreate("1st Decl", pos=noun)
            >>> inflOps.InflectionClassSetAbbreviation(ic, "1D")
            >>> print(inflOps.InflectionClassGetAbbreviation(ic))
            1D

        See Also:
            InflectionClassGetAbbreviation, InflectionClassGetName
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(ic_or_hvo, "ic_or_hvo")
        self._ValidateParam(abbr, "abbr")

        if not abbr or not abbr.strip():
            raise FP_ParameterError("Abbreviation cannot be empty")

        ic = self._Resolve(ic_or_hvo, "MoInflClass")
        wsHandle = self.__WSHandle(wsHandle)

        mkstr = TsStringUtils.MakeString(abbr, wsHandle)

        with self._TransactionCM(f"Set inflection class abbreviation '{abbr}'"):
            ic.Abbreviation.set_String(wsHandle, mkstr)


    @OperationsMethod
    def InflectionClassSetDescription(self, ic_or_hvo, description, wsHandle=None):
        """
        Set the description of an inflection class.

        Args:
            ic_or_hvo: The IMoInflClass object or HVO.
            description (str): The new description. Empty string is
                allowed (clears the description).
            wsHandle: Optional writing system handle. Defaults to
                analysis WS.

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled.
            FP_NullParameterError: If ic_or_hvo or description is None.

        Example:
            >>> noun = project.POS.Find("Noun")
            >>> ic = project.InflectionFeatures.InflectionClassCreate(
            ...     "Declension 1", pos=noun)
            >>> project.InflectionFeatures.InflectionClassSetDescription(
            ...     ic, "First declension nouns")

        Notes:
            - ``Description`` is a MultiString on IMoInflClass, the
              same field ``GetSyncableProperties`` exports

        See Also:
            InflectionClassSetName, InflectionClassSetAbbreviation
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(ic_or_hvo, "ic_or_hvo")
        self._ValidateParam(description, "description")

        ic = self._Resolve(ic_or_hvo, "MoInflClass")
        wsHandle = self.__WSHandle(wsHandle)

        mkstr = TsStringUtils.MakeString(description, wsHandle)

        with self._TransactionCM("Set inflection class description"):
            ic.Description.set_String(wsHandle, mkstr)

    # ========================================================================
    # FEATURE STRUCTURE OPERATIONS
    # ========================================================================

    @OperationsMethod
    def FeatureStructureGetAll(self):
        """
        Get all feature structures in the project.

        Yields nothing in the current implementation.

        ``IFsFeatStruc`` objects are not stored in a central
        project-level collection; they are owned by various LCM
        objects (morphemes, MSAs, allomorphs, entries, etc.) and
        attached as ``FeatureStructureRA`` or in domain-specific
        owning collections. Walking them requires iterating each
        owning surface in turn, not enumerating ``MsFeatureSystemOA``.

        The previous implementation guarded the inner loop with
        ``hasattr(feature, "FeaturesOS")`` against IFsFeatDefn variants
        that do not expose that property; the check was always False
        at runtime and the body was always-empty. Removed in (#140).

        Yields:
            IFsFeatStruc: Empty generator (placeholder for a future
            cross-surface walk implementation).

        See Also:
            FeatureStructureCreate, FeatureGetAll
        """
        # Empty generator: see docstring. Returning empty rather than
        # raising preserves the historic "calls succeed and yield []"
        # contract for any caller that loops over the result.
        return
        yield  # pragma: no cover -- makes this a generator

    @OperationsMethod
    def FeatureStructureCreate(self):
        """
        Create a new feature structure.

        Returns:
            IFsFeatStruc: The newly created feature structure object.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.

        Example:
            >>> inflOps = InflectionFeatureOperations(project)
            >>> fs = inflOps.FeatureStructureCreate()
            >>> print(f"Created feature structure: {fs.Hvo}")

        Notes:
            - Feature structures organize related grammatical features
            - After creation, features must be added separately
            - Structures can represent complex feature combinations
            - Used to specify morphosyntactic properties
            - The structure is created as an empty container

        See Also:
            FeatureStructureDelete, FeatureGetAll
        """
        self._EnsureWriteEnabled()

        # Create the new feature structure using the factory
        factory = self.project.project.ServiceLocator.GetService(IFsFeatStrucFactory)

        with self._TransactionCM("Create feature structure"):
            new_fs = factory.Create()

            return new_fs

    @OperationsMethod
    def FeatureStructureDelete(self, fs_or_hvo):
        """
        Delete a feature structure.

        Args:
            fs_or_hvo: The IFsFeatStruc object or HVO to delete.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If fs_or_hvo is None.

        Example:
            >>> inflOps = InflectionFeatureOperations(project)
            >>> fs = inflOps.FeatureStructureCreate()
            >>> inflOps.FeatureStructureDelete(fs)

        Warning:
            - Cannot delete if referenced by entries, morphemes, or rules
            - Check dependencies before deletion
            - Deletion is permanent and cannot be undone

        See Also:
            FeatureStructureCreate, FeatureStructureGetAll
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(fs_or_hvo, "fs_or_hvo")

        # Resolve to feature structure object
        fs = self._Resolve(fs_or_hvo, "FsFeatStruc")

        # Feature structures are held in the parent's FeaturesOA slot
        # (e.g. IPosFeatures.FeaturesOA, IFsComplexFeature.FeaturesOA).
        # pythonnet narrows fs.Owner to the base ICmObject interface,
        # which does NOT expose FeaturesOA -- so the prior hasattr(owner,
        # "FeaturesOA") was always False and Delete silently did nothing.
        # Route through _GetTypedOwner to recover the concrete interface
        # before checking the slot. (issue #133, same class as #98/#116)
        parent = self._GetTypedOwner(fs)
        if parent is not None and hasattr(parent, "FeaturesOA"):
            slot_fs = parent.FeaturesOA
            # Slot match by HVO (issue #846). FeaturesOA can hold a different
            # pythonnet wrapper than the caller's fs handle; identity compare
            # false-negates and Delete silently does nothing on live LCM.
            if slot_fs is not None and int(slot_fs.Hvo) == int(fs.Hvo):
                with self._TransactionCM("Delete feature structure"):
                    parent.FeaturesOA = None

    # ========================================================================
    # FEATURE OPERATIONS
    # ========================================================================

    @OperationsMethod
    def FeatureGetAll(self):
        """
        Get all feature definitions in the project.

        Yields:
            IFsFeatureDefn: Each feature definition object in the project.

        Example:
            >>> inflOps = InflectionFeatureOperations(project)
            >>> for feature in inflOps.FeatureGetAll():
            ...     print(f"Feature: {feature}")

        Notes:
            - Feature definitions describe grammatical categories
            - Each feature has a name and set of possible values
            - Examples: person (1st/2nd/3rd), number (sg/pl), tense, aspect, mood
            - Used to build feature structures for morphosyntactic analysis
            - Returns empty if no feature system defined

        See Also:
            FeatureCreate, FeatureGetValues
        """
        feature_system = self.project.lp.MsFeatureSystemOA
        if feature_system:
            for feature in feature_system.FeaturesOC:
                yield feature

    @OperationsMethod
    def Find(self, name, wsHandle=None):
        """
        Find an inflection feature by name.

        Args:
            name (str): The name to search for. Compared via NFD-normalised
                        casefold match against each feature's Name in the
                        chosen WS.
            wsHandle: Optional writing system handle. Defaults to analysis WS.

        Returns:
            IFsFeatDefn or None: First match, or None.

        Notes:
            - Mirrors PhonFeatureOperations.Find. Searches both closed and
              complex features in MsFeatureSystemOA.FeaturesOC.
            - Does NOT search value names; values are looked up via
              ``FeatureGetValues(feature)``.
        """
        self._ValidateParam(name, "name")
        target = normalize_match_key(name, casefold=True)
        if not target:
            return None
        wsHandle = self.__WSHandle(wsHandle)

        feature_system = self.project.lp.MsFeatureSystemOA
        if feature_system is None:
            return None

        for raw in feature_system.FeaturesOC:
            feat = IFsFeatDefn(raw)
            feat_name = ITsString(feat.Name.get_String(wsHandle)).Text
            if feat_name and normalize_match_key(feat_name, casefold=True) == target:
                return feat
        return None

    @OperationsMethod
    def Exists(self, name, wsHandle=None):
        """
        Check whether an inflection feature with the given name exists.

        Args:
            name (str): Name to look up.
            wsHandle: Optional writing system handle. Defaults to analysis WS.

        Returns:
            bool: True if the feature exists, False otherwise.
        """
        self._ValidateParam(name, "name")
        return self.Find(name, wsHandle=wsHandle) is not None

    @OperationsMethod
    def TypeFind(self, name, wsHandle=None):
        """
        Find an inflection feature-struct type by name.

        IFsFeatStrucType objects live in ``MsFeatureSystemOA.TypesOC``
        and group related IFsClosedFeatures into FsFeatStruc shapes
        (e.g. "tCommonAgr" for Bantu agreement features). Used by
        catalog-aligned advanced workflows where multiple closed
        features share a structural type.

        Args:
            name (str): The type's name. Compared via NFD-normalised
                casefold match against each type's Name in the chosen WS.
            wsHandle: Optional writing system handle. Defaults to
                analysis WS.

        Returns:
            IFsFeatStrucType or None: First match, or None when no
            type with that name exists or when the feature system is
            not initialised.
        """
        self._ValidateParam(name, "name")
        target = normalize_match_key(name, casefold=True)
        if not target:
            return None
        wsHandle = self.__WSHandle(wsHandle)

        feature_system = self.project.lp.MsFeatureSystemOA
        if feature_system is None:
            return None

        for raw in feature_system.TypesOC:
            type_obj = IFsFeatStrucType(raw)
            type_name = ITsString(type_obj.Name.get_String(wsHandle)).Text
            if type_name and normalize_match_key(type_name, casefold=True) == target:
                return type_obj
        return None

    @OperationsMethod
    def TypeCreate(self, name, abbreviation):
        """
        Create a new IFsFeatStrucType under ``MsFeatureSystemOA.TypesOC``.

        Use this to introduce a structural grouping for inflection
        features that will share a FsFeatStruc shape -- for example,
        Bantu's "tCommonAgr" type, which groups person, number, and
        noun-class features.

        The new type is attached to ``MsFeatureSystemOA.TypesOC``
        BEFORE its Name and Abbreviation multistrings are written
        (Phase 2 ownership rule), so the property setters never hit
        an orphan LCM object.

        A fresh random GUID is generated. To create a catalog-aligned
        type with a canonical GUID, use the bulk ImportCatalog path
        instead -- the EticGlossList parser handles fsType entries
        as part of the full feature-system import.

        Args:
            name (str): The type's display name (analysis WS),
                e.g. "tCommonAgr". Cannot be empty.
            abbreviation (str): Short label written to the analysis-WS
                Abbreviation alternative. Cannot be empty.

        Returns:
            IFsFeatStrucType: The newly created type.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If name or abbreviation is None.
            FP_ParameterError: If name or abbreviation is empty, if a
                type with the same name already exists, or if
                MsFeatureSystemOA is not initialised on the project.

        Example:
            >>> infl = project.InflectionFeatures
            >>> agr_type = infl.TypeCreate("tCommonAgr", "Agr")
            >>> assert infl.TypeFind("tCommonAgr") is not None
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(name, "name")
        self._ValidateParam(abbreviation, "abbreviation")

        if not name or not name.strip():
            raise FP_ParameterError("Type name cannot be empty")
        if not abbreviation or not abbreviation.strip():
            raise FP_ParameterError("Type abbreviation cannot be empty")

        existing = self.TypeFind(name)
        if existing is not None:
            raise FP_ParameterError(
                f"Inflection feature-struct type '{name}' already exists"
            )

        feature_system = self.project.lp.MsFeatureSystemOA
        if feature_system is None:
            raise FP_ParameterError(
                "Project has no MsFeatureSystemOA; cannot create "
                "feature-struct type. Open the project in FieldWorks "
                "once to initialise the feature system."
            )

        # The interface IFsFeatStrucTypeFactory declares a 2-arg
        # Create(Guid, IFsFeatureSystem) overload, but the concrete
        # SIL.LCModel.DomainImpl.FsFeatStrucTypeFactory only exposes
        # Create() and Create(Guid) -- the 2-arg form is an interface
        # default/extension that pythonnet's overload resolver
        # cannot bind. Path B is therefore the only viable path:
        # create the type with an explicit GUID, then attach to
        # MsFeatureSystemOA.TypesOC BEFORE the multistring writes so
        # the Phase 2 ownership rule still holds.
        factory = self.project.project.ServiceLocator.GetService(
            IFsFeatStrucTypeFactory
        )
        new_guid = System.Guid.NewGuid()

        with self._TransactionCM(f"Create feature-struct type '{name}'"):
            new_type = factory.Create(new_guid)
            feature_system.TypesOC.Add(new_type)

            ws_handle = self.__WSHandle(None)
            new_type.Name.set_String(
                ws_handle, TsStringUtils.MakeString(name, ws_handle)
            )
            new_type.Abbreviation.set_String(
                ws_handle, TsStringUtils.MakeString(abbreviation, ws_handle)
            )

            return new_type

    @OperationsMethod
    def Create(self, name, abbreviation, type="closed", catalogSourceId=None, force=False):
        """
        Create a new inflection feature (IFsClosedFeature or IFsComplexFeature).

        Mirrors PhonFeatureOperations.Create so the API surface is symmetric
        across the two feature systems. The legacy FeatureCreate(name, type)
        method is preserved as a back-compat shim.

        Args:
            name (str): Feature name (e.g. "person", "number").
            abbreviation (str): Short abbreviation (e.g. "pers", "num").
            type (str): "closed" (default) for IFsClosedFeature, "complex"
                for IFsComplexFeature.
            catalogSourceId (str, optional): Optional catalog id. If it starts
                with the ``INFL:`` prefix (case-insensitive), the feature is
                created from the MGA EticGlossList.xml catalog (canonical
                GUID + localized strings + value children). When the
                canonical feature already exists in the project,
                ``CreateFromCatalog`` is idempotent by GUID and returns the
                existing object; the user-supplied name/abbreviation are
                only overlaid when the analysis-WS slots are empty (a
                fresh import). When the canonical labels already match
                the user's args, the call is a no-op. When they conflict
                (e.g. the FLEx UI user localized the labels), the call
                refuses with FP_ParameterError -- pass ``force=True`` to
                overlay anyway. Otherwise the value is written verbatim
                to ``CatalogSourceId``.
            force (bool): If True, overlay name/abbreviation onto a
                pre-existing canonical feature even when the labels
                conflict. Default False (refuse). (issue #138)

        Returns:
            IFsFeatDefn: The newly created feature.

        Raises:
            FP_ReadOnlyError, FP_NullParameterError, FP_ParameterError:
                Per BaseOperations validation rules. FP_ParameterError is
                also raised when the catalog returns an existing feature
                with canonical labels that conflict with the user's args
                and ``force=False``.
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(name, "name")
        self._ValidateParam(abbreviation, "abbreviation")

        if not name or not name.strip():
            raise FP_ParameterError("Name cannot be empty")
        if not abbreviation or not abbreviation.strip():
            raise FP_ParameterError("Abbreviation cannot be empty")

        # Catalog-driven creation: defer to CreateFromCatalog (inherited from
        # CatalogBackedMixin) for the canonical GUID + values, then overlay
        # ONLY if the canonical labels are empty or force=True. Otherwise
        # the canonical labels (possibly set by the FLEx UI user or a prior
        # programmatic call) would be silently overwritten. (issue #138)
        if catalogSourceId and catalogSourceId.upper().startswith(CATALOG_PREFIX + ":"):
            wsHandle = self.project.project.DefaultAnalWs
            with self._TransactionCM(f"Create inflection feature '{name}'"):
                new_feat = self.CreateFromCatalog(catalogSourceId)
                self.__OverlayCanonicalLabels(
                    new_feat, name, abbreviation, wsHandle, force, catalogSourceId
                )
                return new_feat

        # Uniqueness by name.
        if self.Exists(name):
            raise FP_ParameterError(f"Inflection feature '{name}' already exists")

        wsHandle = self.project.project.DefaultAnalWs

        feature_system = self.project.lp.MsFeatureSystemOA
        if feature_system is None:
            raise FP_ParameterError(
                "Project has no MsFeatureSystemOA; cannot create "
                "inflection features."
            )

        # Phase 2 ownership-ordering rule: attach to the owning collection
        # FIRST, then mutate properties.
        type_normalized = (type or "closed").strip().lower()

        with self._TransactionCM(f"Create inflection feature '{name}'"):
            if type_normalized == "complex":
                factory = self.project.project.ServiceLocator.GetService(
                    IFsComplexFeatureFactory
                )
                new_feat = factory.Create()
                feature_system.FeaturesOC.Add(new_feat)
                new_feat = IFsComplexFeature(new_feat)
            else:
                factory = self.project.project.ServiceLocator.GetService(
                    IFsClosedFeatureFactory
                )
                new_feat = factory.Create()
                feature_system.FeaturesOC.Add(new_feat)
                new_feat = IFsClosedFeature(new_feat)

            # Set name + abbreviation in default analysis WS.
            mkstr_name = TsStringUtils.MakeString(name, wsHandle)
            new_feat.Name.set_String(wsHandle, mkstr_name)
            mkstr_abbr = TsStringUtils.MakeString(abbreviation, wsHandle)
            new_feat.Abbreviation.set_String(wsHandle, mkstr_abbr)

            # Verbatim CatalogSourceId for non-INFL: prefixes (and bare ids).
            if catalogSourceId:
                new_feat.CatalogSourceId = catalogSourceId

            return new_feat

    @OperationsMethod
    def FeatureGetName(self, feature_or_hvo, wsHandle=None):
        """
        Get the name of an inflection feature.

        Args:
            feature_or_hvo: The IFsFeatDefn object (closed or complex
                feature) or HVO.
            wsHandle: Optional writing system handle. Defaults to
                analysis WS.

        Returns:
            str: The feature name, or empty string if not set.

        Raises:
            FP_NullParameterError: If feature_or_hvo is None.

        Example:
            >>> person = project.InflectionFeatures.Find("person")
            >>> if person:
            ...     print(project.InflectionFeatures.FeatureGetName(person))
            person

        See Also:
            FeatureSetName, Find, Create
        """
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")

        feature = self._Resolve(feature_or_hvo, "FsFeatDefn")
        wsHandle = self.__WSHandle(wsHandle)

        name = ITsString(feature.Name.get_String(wsHandle)).Text
        return name or ""

    @OperationsMethod
    def FeatureSetName(self, feature_or_hvo, name, wsHandle=None):
        """
        Set the name of an inflection feature.

        Args:
            feature_or_hvo: The IFsFeatDefn object (closed or complex
                feature) or HVO.
            name (str): The new feature name.
            wsHandle: Optional writing system handle. Defaults to
                analysis WS.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write
                enabled.
            FP_NullParameterError: If feature_or_hvo or name is None.
            FP_ParameterError: If name is empty.

        Example:
            >>> person = project.InflectionFeatures.Find("persn")
            >>> if person:
            ...     project.InflectionFeatures.FeatureSetName(person, "person")
            ...     print(project.InflectionFeatures.FeatureGetName(person))
            person

        Notes:
            - Writes the ``Name`` multistring ``Create`` writes, the
              feature-level counterpart of ``InflectionClassSetName``

        See Also:
            FeatureGetName, FeatureSetAbbreviation, Create
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(feature_or_hvo, "feature_or_hvo")
        self._ValidateParam(name, "name")

        if not name or not name.strip():
            raise FP_ParameterError("Name cannot be empty")

        feature = self._Resolve(feature_or_hvo, "FsFeatDefn")
        wsHandle = self.__WSHandle(wsHandle)

        mkstr = TsStringUtils.MakeString(name, wsHandle)

        with self._TransactionCM(f"Set inflection feature name '{name}'"):
            feature.Name.set_String(wsHandle, mkstr)

    @OperationsMethod
    def FeatureGetAbbreviation(self, feature_or_hvo, wsHandle=None):
        """
        Get the abbreviation of an inflection feature.

        Args:
            feature_or_hvo: The IFsFeatDefn object (closed or complex
                feature) or HVO.
            wsHandle: Optional writing system handle. Defaults to
                analysis WS.

        Returns:
            str: The feature abbreviation, or empty string if not set.
            Never ``"***"``.

        Raises:
            FP_NullParameterError: If feature_or_hvo is None.

        Example:
            >>> person = project.InflectionFeatures.Find("person")
            >>> if person:
            ...     print(
            ...         project.InflectionFeatures.FeatureGetAbbreviation(person))
            pers

        See Also:
            FeatureSetAbbreviation, FeatureGetName, Create
        """
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")

        feature = self._Resolve(feature_or_hvo, "FsFeatDefn")
        wsHandle = self.__WSHandle(wsHandle)

        abbr_ms = getattr(feature, "Abbreviation", None)
        if abbr_ms is None:
            return ""
        abbr = ITsString(abbr_ms.get_String(wsHandle)).Text
        return self._NormalizeMultiString(abbr) or ""

    @OperationsMethod
    def FeatureSetAbbreviation(self, feature_or_hvo, abbr, wsHandle=None):
        """
        Set the abbreviation of an inflection feature.

        Args:
            feature_or_hvo: The IFsFeatDefn object (closed or complex
                feature) or HVO.
            abbr (str): The new feature abbreviation.
            wsHandle: Optional writing system handle. Defaults to
                analysis WS.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write
                enabled.
            FP_NullParameterError: If feature_or_hvo or abbr is None.
            FP_ParameterError: If abbr is empty.

        Example:
            >>> person = project.InflectionFeatures.Find("person")
            >>> if person:
            ...     project.InflectionFeatures.FeatureSetAbbreviation(
            ...         person, "pers")
            ...     print(
            ...         project.InflectionFeatures.FeatureGetAbbreviation(person))
            pers

        Notes:
            - Writes the ``Abbreviation`` multistring ``Create``
              writes, the feature-level counterpart of
              ``InflectionClassSetAbbreviation``

        See Also:
            FeatureGetAbbreviation, FeatureSetName, Create
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(feature_or_hvo, "feature_or_hvo")
        self._ValidateParam(abbr, "abbr")

        if not abbr or not abbr.strip():
            raise FP_ParameterError("Abbreviation cannot be empty")

        feature = self._Resolve(feature_or_hvo, "FsFeatDefn")
        wsHandle = self.__WSHandle(wsHandle)

        mkstr = TsStringUtils.MakeString(abbr, wsHandle)

        with self._TransactionCM(
            f"Set inflection feature abbreviation '{abbr}'"
        ):
            feature.Abbreviation.set_String(wsHandle, mkstr)

    @OperationsMethod
    def GetCatalogSourceId(self, feature_or_hvo):
        """
        Get the catalog source ID of an inflection feature.

        Args:
            feature_or_hvo: The IFsFeatDefn object (closed or complex
                feature) or HVO.

        Returns:
            str: The catalog source ID, or empty string if not set.

        Raises:
            FP_NullParameterError: If feature_or_hvo is None.

        Example:
            >>> person = project.InflectionFeatures.Find("person")
            >>> if person:
            ...     print(
            ...         project.InflectionFeatures.GetCatalogSourceId(person))

        See Also:
            SetCatalogSourceId, Create
        """
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")

        feature = self._Resolve(feature_or_hvo, "FsFeatDefn")

        return feature.CatalogSourceId or ""

    @OperationsMethod
    def SetCatalogSourceId(self, feature_or_hvo, catalogSourceId):
        """
        Set the catalog source ID of an inflection feature.

        The value is written verbatim, like the non-``INFL:`` path in
        ``Create``; empty string is allowed (clears the catalog
        linkage).

        Args:
            feature_or_hvo: The IFsFeatDefn object (closed or complex
                feature) or HVO.
            catalogSourceId (str): The new catalog source ID.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write
                enabled.
            FP_NullParameterError: If feature_or_hvo or catalogSourceId
                is None.

        Example:
            >>> person = project.InflectionFeatures.Find("person")
            >>> if person:
            ...     project.InflectionFeatures.SetCatalogSourceId(
            ...         person, "fPerson")
            ...     print(
            ...         project.InflectionFeatures.GetCatalogSourceId(person))
            fPerson

        Notes:
            - ``CatalogSourceId`` is a plain String, the same field
              ``Create`` assigns on both closed and complex features

        See Also:
            GetCatalogSourceId, Create
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(feature_or_hvo, "feature_or_hvo")
        self._ValidateParam(catalogSourceId, "catalogSourceId")

        feature = self._Resolve(feature_or_hvo, "FsFeatDefn")

        with self._TransactionCM("Set inflection feature catalog source ID"):
            feature.CatalogSourceId = catalogSourceId

    @OperationsMethod
    def CreateValue(self, feature_or_hvo, name, abbreviation, value_marker=None):
        """
        Create a new symbolic value (IFsSymFeatVal) under a closed inflection
        feature.

        Args:
            feature_or_hvo: The IFsClosedFeature or HVO that owns the value.
            name (str): Value name (e.g. "first", "second", "third" for person).
            abbreviation (str): Short abbreviation (e.g. "1", "2", "3").
            value_marker (str, optional): Currently informational only -- the
                abbreviation itself carries the marker.

        Returns:
            IFsSymFeatVal: The newly created value.

        Notes:
            - Applies the Phase 2 ownership-ordering rule: factory.Create()
              -> feature.ValuesOC.Add() -> set Name + Abbreviation.
            - Mirrors PhonFeatureOperations.CreateValue.
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")
        self._ValidateParam(name, "name")
        self._ValidateParam(abbreviation, "abbreviation")

        if not name or not name.strip():
            raise FP_ParameterError("Name cannot be empty")
        if not abbreviation or not str(abbreviation).strip():
            raise FP_ParameterError("Abbreviation cannot be empty")

        feature = self._Resolve(feature_or_hvo, "FsClosedFeature")
        # Cast to IFsClosedFeature so ValuesOC is accessible. IFsComplexFeature
        # has no ValuesOC -- value creation only makes sense on closed features.
        # Only invalid-owner cast failures are mapped to FP_ParameterError
        # (issue #850); do not swallow unrelated exceptions with bare
        # ``except Exception``.
        try:
            feature = IFsClosedFeature(feature)
        except (AttributeError, System.InvalidCastException):
            raise FP_ParameterError(
                "CreateValue requires an IFsClosedFeature; complex features "
                "do not have a ValuesOC collection."
            )
        wsHandle = self.project.project.DefaultAnalWs

        factory = self.project.project.ServiceLocator.GetService(
            IFsSymFeatValFactory
        )

        with self._TransactionCM(f"Create feature value '{name}'"):
            new_val = factory.Create()
            # Ownership-first: attach to feature.ValuesOC before mutating strings.
            feature.ValuesOC.Add(new_val)
            new_val = IFsSymFeatVal(new_val)

            mkstr_name = TsStringUtils.MakeString(name, wsHandle)
            new_val.Name.set_String(wsHandle, mkstr_name)
            mkstr_abbr = TsStringUtils.MakeString(abbreviation, wsHandle)
            new_val.Abbreviation.set_String(wsHandle, mkstr_abbr)

            _ = value_marker  # reserved for future strict-mode check
            return new_val

    @OperationsMethod
    def DeleteValue(self, value_or_hvo):
        """
        Delete an inflection feature value (IFsSymFeatVal).

        Removes the value from its owning closed feature's ``ValuesOC``
        inside a unit of work. Use this to delete inflection / morphosyntactic
        symbolic values; do not route through ``PhonFeatures.DeleteValue``,
        which is phonological-only.

        Args:
            value_or_hvo: The ``IFsSymFeatVal`` object or HVO to delete.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If ``value_or_hvo`` is None.
            FP_ParameterError: If the value has no owner, the owner is not a
                closed feature, the value is not in ``ValuesOC``, or
                ``ReferringObjects`` is non-empty (feature structures on MSAs
                reference values via ``FsClosedValue``).

        Example:
            >>> infl = project.InflectionFeatures
            >>> vals = infl.FeatureGetValues(person_feat)
            >>> infl.DeleteValue(vals[-1])

        See Also:
            CreateValue, FeatureGetValues, PhonFeatureOperations.DeleteValue
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(value_or_hvo, "value_or_hvo")

        val = self._Resolve(value_or_hvo, "FsSymFeatVal")

        owner = val.Owner
        if owner is None:
            raise FP_ParameterError(
                "Cannot delete inflection feature value: value has no Owner"
            )

        # ValuesOC is declared on IFsClosedFeature; cast so pythonnet
        # surfaces the typed collection accessor (issue #992).
        try:
            feat = IFsClosedFeature(owner)
        except (AttributeError, System.InvalidCastException) as exc:
            raise FP_ParameterError(
                "Cannot delete inflection feature value: owner is not an "
                "IFsClosedFeature"
            ) from exc

        refs = getattr(val, "ReferringObjects", None)
        if refs is not None and refs.Count > 0:
            raise FP_ParameterError(
                "Cannot delete inflection feature value while ReferringObjects "
                "is non-empty"
            )

        # Membership by HVO (issue #848). Same proxy gap as phonology
        # DeleteValue (#816).
        target_hvo = int(val.Hvo)
        members = self._Members(feat, "ValuesOC")
        member_to_remove = members.get(target_hvo)
        if member_to_remove is None:
            raise FP_ParameterError(
                "Value is not a member of ValuesOC"
            )
        with self._TransactionCM("Delete inflection feature value"):
            members.remove(member_to_remove)

    @OperationsMethod
    def CreateClosedFeatureWithValues(
        self, name, abbreviation, values, catalogSourceId=None
    ):
        """
        One-shot convenience: create a closed feature plus its symbolic
        values in a single call.

        Wraps Create(...) and CreateValue(...) so the very common pattern
        of "define a gender feature with masculine/feminine/neuter values"
        doesn't require interleaving wrapper calls.

        Args:
            name (str): Feature name (e.g. "gender").
            abbreviation (str): Feature abbreviation (e.g. "gen").
            values (sequence): Iterable of ``(value_name, value_abbreviation)``
                tuples. Order is preserved.
            catalogSourceId (str, optional): Optional catalog id forwarded
                to Create(). When the "INFL:" prefix is used, value
                children are populated from the catalog and these
                ``values`` overlay/append to them.

        Returns:
            tuple[IFsClosedFeature, list[IFsSymFeatVal]]: The new feature
            and the list of newly created value objects (in the order
            they were declared in ``values``).

        Raises:
            FP_ParameterError: If values is not iterable or contains
                malformed tuples.

        Example:
            >>> feature, vals = project.Features.CreateClosedFeatureWithValues(
            ...     name="gender", abbreviation="gen",
            ...     values=[("masculine", "m"), ("feminine", "f"), ("neuter", "n")],
            ... )
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(values, "values")

        # Validate the value tuples up front so a malformed list doesn't
        # leave a half-populated feature behind.
        normalized = []
        for i, pair in enumerate(values):
            if not isinstance(pair, (list, tuple)) or len(pair) != 2:
                raise FP_ParameterError(
                    f"values[{i}] must be a (name, abbreviation) tuple"
                )
            vname, vabbr = pair
            if not vname or not str(vname).strip():
                raise FP_ParameterError(f"values[{i}] name cannot be empty")
            if not vabbr or not str(vabbr).strip():
                raise FP_ParameterError(
                    f"values[{i}] abbreviation cannot be empty"
                )
            normalized.append((str(vname), str(vabbr)))

        with self._TransactionCM(f"Create closed feature '{name}' with values"):
            feature = self.Create(
                name=name,
                abbreviation=abbreviation,
                type="closed",
                catalogSourceId=catalogSourceId,
            )
            # Roll the feature back if any CreateValue fails mid-loop, so a
            # downstream LCM exception (WS issue, GUID collision, etc.)
            # doesn't leave a partially-populated feature behind. Up-front
            # tuple-shape validation above already covers the cheap-fail
            # cases; this guards the LCM-call slice. (issue #127)
            created_values = []
            try:
                for vname, vabbr in normalized:
                    created_values.append(self.CreateValue(feature, vname, vabbr))
            except Exception:
                try:
                    self.FeatureDelete(feature)
                except Exception:
                    # Best-effort rollback; if FeatureDelete also fails
                    # (read-only transaction, weird LCM state), let the
                    # original exception propagate -- it carries the real
                    # failure.
                    pass
                raise

            return feature, created_values

    @OperationsMethod
    def MakeFeatStruc(self, specs, owner=None, slot=None):
        """
        Build an IFsFeatStruc populated from user-facing specs.

        Thin call-through to ``BaseOperations._MakeFeatStruc`` (spec
        ``feature-structure-sync-gap``, contract C3; closes issue #256).
        The two previously byte-identical-except-for-the-owner-check
        bodies here and in ``PhonFeatureOperations.MakeFeatStruc`` are
        now ONE generalized implementation, resolved via T2's
        ``ClassName``-driven ``_ResolveFeatureStrucOwner`` instead of the
        ``hasattr(owner, "FeaturesOA")`` gate that made #256 unreachable
        by construction for every owner except ``IPhNCFeatures``/
        ``IPhPhoneme``. See ``BaseOperations._MakeFeatStruc`` for the
        full contract (both accepted ``specs`` shapes, ``slot=``
        disambiguation, per-operand resolution, and the Raises list).

        Args:
            specs: Recursive dict (canonical) OR a flat list of
                ``(feature, value)`` tuples (legacy, supported
                indefinitely). See ``BaseOperations._MakeFeatStruc``.
            owner: LCM object that owns the struct via its C1-resolved
                owning property (``MsFeaturesOA`` for MSAs,
                ``InflFeatsOA``, ``FromMsFeaturesOA``/``ToMsFeaturesOA``,
                ``DefaultFeaturesOA``/``InherFeatValOA`` for POS, etc.).
                **Required** -- ``owner=None`` always raises (issue #28).
                Inflection-feature structs typically attach to MSAs,
                inflection templates, POS, or syntactic contexts.
            slot: Disambiguates an owner with more than one
                feature-structure-owning property (``MoDerivAffMsa``:
                ``"From"``/``"To"``; ``PartOfSpeech``: ``"Default"``/
                ``"InherFeatVal"``). Ignored for single-property owners.

        Returns:
            IFsFeatStruc: The populated feature structure, attached to
            ``owner``'s C1-resolved owning property.

        Raises:
            FP_ParameterError: If ``owner`` is None, if a spec entry
                is malformed, or if ``owner``'s ``ClassName`` is not a
                recognized/unambiguous feature-structure owner (see
                ``BaseOperations._ResolveFeatureStrucOwner``).
        """
        return self._MakeFeatStruc(specs, owner=owner, slot=slot)

    @OperationsMethod
    def DescribeFeatStruc(self, fs_or_spec, slot=None):
        """
        Render a feature structure as a short human-readable string
        (READ-ONLY, display only).

        The MSA feature getters (``project.MSA.GetFeatures`` and the
        per-class ``GetStemFeatures`` / ``GetInflAffFeatures`` /
        ``GetDerivFromFeatures`` / ``GetDerivToFeatures``, issue #544)
        return GUID-keyed specs so they round-trip safely through
        ``MakeFeatStruc``. This method turns such a spec -- or a live
        ``IFsFeatStruc`` -- into abbreviated bracket notation, e.g.
        ``"[nc: 1/2; num: sg]"``, with complex values nested:
        ``"[agr: [pers: 3; num: pl]]"``.

        Args:
            fs_or_spec: Any of:

                - a spec dict as returned by the #544 getters
                  (``{featGuid: valGuid | {...}}``); keys/values may also
                  be HVOs, LCM objects or wrappers, as ``MakeFeatStruc``
                  accepts;
                - the C4 sync dict produced for ``GetSyncableProperties``
                  (``{"TypeGuid": ..., "specs": {...}}``);
                - an ``IFsFeatStruc`` (object, HVO or wrapper);
                - an object that owns a feature structure (an MSA, a POS,
                  a natural class, ...), read via its owning property;
                - ``None``.
            slot: Only for an owner with two feature-structure properties
                (``MoDerivAffMsa``: ``"From"``/``"To"``; ``PartOfSpeech``:
                ``"Default"``/``"InherFeatVal"``). Ignored otherwise.

        Returns:
            str: ``""`` for ``None`` (or an owner whose feature structure
            is null); ``"[]"`` for an empty structure; otherwise
            ``"[feat: val; ...]"``. Each feature and value is labelled by
            its analysis abbreviation, falling back to its name, falling
            back to the raw key when neither is set or the GUID/HVO no
            longer resolves.

        Raises:
            FP_ParameterError: If ``fs_or_spec`` is not one of the shapes
                above, or is an owner whose ``ClassName`` does not own a
                feature structure (or needs ``slot=`` and none was given).

        Example:
            >>> spec = project.MSA.GetFeatures(sense)
            >>> print(project.InflectionFeatures.DescribeFeatStruc(spec))
            [nc: 1/2; num: sg]
            >>> project.InflectionFeatures.DescribeFeatStruc(deriv_msa,
            ...                                              slot="To")
            '[gen: f]'

        Notes:
            - Display only. Abbreviations can be renamed or collide, so the
              result is NOT valid ``MakeFeatStruc`` input -- keep the GUID
              spec for round-trips.
            - Features appear in the spec's own order (for an
              ``IFsFeatStruc``, the ``FeatureSpecsOC`` order LCM returns).
            - A complex feature literally named ``specs`` keeps its
              label and nesting; only the C4 envelope (``TypeGuid``
              plus ``specs``) is unwrapped.
            - Like ``_GetFeatureStruc``, only closed and complex values are
              shown; disjunctions and malformed specs are skipped.

        See Also:
            MakeFeatStruc, MSAOperations.GetFeatures
        """
        if fs_or_spec is None:
            return ""

        if isinstance(fs_or_spec, dict):
            spec = fs_or_spec
        else:
            # Pre-check wrong-type scalars here so the method-specific
            # message wins over _GetObject's generic one (issue #618).
            if is_non_lcm_value(fs_or_spec):
                raise FP_ParameterError(
                    f"DescribeFeatStruc: expected a spec dict, an "
                    f"IFsFeatStruc or a feature-structure owner; got "
                    f"{type(fs_or_spec).__name__}."
                )
            obj = self._Resolve(fs_or_spec, "CmObject")
            if not hasattr(obj, "ClassName"):
                raise FP_ParameterError(
                    f"DescribeFeatStruc: expected a spec dict, an "
                    f"IFsFeatStruc or a feature-structure owner; got "
                    f"{type(fs_or_spec).__name__}."
                )
            if obj.ClassName == "FsFeatStruc":
                struct = obj
            else:
                concrete_owner, prop_name = self._ResolveFeatureStrucOwner(
                    obj, slot=slot
                )
                struct = getattr(concrete_owner, prop_name)
            spec = self._GetFeatureStruc(struct)
            if spec is None:
                return ""

        return self.__DescribeSpecLevel(spec)

    # Keys of the C4 sync envelope: ``_GetFeatureStruc`` emits exactly
    # ``{"TypeGuid", "specs"}`` at the top level, plus ``"Guid"`` on
    # nested levels. A bare feature spec is a mapping of feature
    # operands to values, and a complex feature may itself be named
    # ``"specs"`` -- so the ``"specs"`` member alone cannot mark the
    # envelope.
    _C4_ENVELOPE_KEYS = frozenset({"TypeGuid", "Guid", "specs"})

    def __IsC4Envelope(self, spec):
        """
        True when ``spec`` is the C4 sync envelope (contract C4), not a
        bare feature spec that happens to hold a complex feature named
        ``"specs"``. The envelope must carry the ``TypeGuid`` metadata
        field and contain no other (feature-operand) keys; ``specs``
        must hold the wrapped pairs mapping.
        """
        return (
            isinstance(spec.get("specs"), dict)
            and "TypeGuid" in spec
            and all(key in self._C4_ENVELOPE_KEYS for key in spec)
        )

    def __DescribeSpecLevel(self, spec):
        """
        Render one level of a feature-structure spec as ``"[f: v; ...]"``,
        recursing into nested (complex-value) levels.
        """
        # The C4 sync shape wraps each level's pairs in a "specs" key
        # (alongside the TypeGuid/Guid metadata); the getter shape is the
        # bare pairs. Unwrap only a real envelope -- a bare complex
        # feature named "specs" keeps its label and nesting.
        if self.__IsC4Envelope(spec):
            spec = spec["specs"]

        parts = []
        for feat_key, value in spec.items():
            if isinstance(value, dict):
                rendered = self.__DescribeSpecLevel(value)
            else:
                rendered = self.__FeatStrucLabel(value)
            parts.append(f"{self.__FeatStrucLabel(feat_key)}: {rendered}")
        return "[" + "; ".join(parts) + "]"

    # ClassNames whose Abbreviation/Name are read through IFsFeatDefn.
    _FEAT_DEFN_CLASSES = ("FsClosedFeature", "FsComplexFeature")

    def __FeatStrucLabel(self, key):
        """
        Display label for one feature or value key: analysis abbreviation,
        then name, then the raw key. Never raises -- a stale GUID/HVO or an
        unexpected object shows as the raw key rather than hiding the pair.
        """
        if isinstance(key, str):
            if not self._IsWellFormedGuidString(key):
                # A plain feature/value name (a MakeFeatStruc name operand).
                return key
            try:
                obj = self.project.Object(key)
            except FP_ParameterError:
                return key
        elif isinstance(key, int) and not isinstance(key, bool):
            try:
                obj = self.project.Object(key)
            except FP_ParameterError:
                return str(key)
        else:
            obj = self.__Unwrap(key)

        class_name = getattr(obj, "ClassName", None)
        if class_name == "FsSymFeatVal":
            typed = IFsSymFeatVal(obj)
        elif class_name in self._FEAT_DEFN_CLASSES:
            typed = IFsFeatDefn(obj)
        else:
            return str(key)

        return (
            best_analysis_text(typed.Abbreviation)
            or best_analysis_text(typed.Name)
            or str(key)
        )

    @OperationsMethod
    def FeatureCreate(self, name, type):
        """
        Create a new feature definition.

        Args:
            name (str): The name of the feature (e.g., "person", "number", "tense").
            type (str): The type of feature (e.g., "complex" for structured features).

        Returns:
            IFsFeatureDefn: The newly created feature definition object.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If name or type is None.
            FP_ParameterError: If name or type is empty, or if a feature with
                this name already exists.

        Example:
            >>> inflOps = InflectionFeatureOperations(project)
            >>> person = inflOps.FeatureCreate("person", "complex")
            >>> number = inflOps.FeatureCreate("number", "complex")
            >>> tense = inflOps.FeatureCreate("tense", "complex")

        Notes:
            - Features define grammatical categories
            - Values must be added separately after creation
            - Features can be shared across multiple parts of speech
            - The 'complex' type is used for features with multiple values
            - Feature is created in the default analysis writing system

        See Also:
            FeatureDelete, FeatureGetAll, FeatureGetValues
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(name, "name")
        self._ValidateParam(type, "type")

        if not name or not name.strip():
            raise FP_ParameterError("Name cannot be empty")
        if not type or not type.strip():
            raise FP_ParameterError("Type cannot be empty")

        # Check if feature already exists
        wsHandle = self.project.project.DefaultAnalWs
        target = normalize_match_key(name, casefold=True)
        for existing_feature in self.FeatureGetAll():
            existing_name = ITsString(existing_feature.Name.get_String(wsHandle)).Text
            if existing_name and normalize_match_key(existing_name, casefold=True) == target:
                raise FP_ParameterError(f"Feature '{name}' already exists")

        # Create the new feature using the factory
        # Using complex feature factory as it's the most common type
        factory = self.project.project.ServiceLocator.GetService(IFsComplexFeatureFactory)

        with self._TransactionCM(f"Create feature '{name}'"):
            new_feature = factory.Create()

            # Add to the feature system (must be done before setting properties)
            feature_system = self.project.lp.MsFeatureSystemOA
            if feature_system:
                feature_system.FeaturesOC.Add(new_feature)

            # Set name
            mkstr_name = TsStringUtils.MakeString(name, wsHandle)
            new_feature.Name.set_String(wsHandle, mkstr_name)

            return new_feature

    @OperationsMethod
    def FeatureDelete(self, feature_or_hvo):
        """
        Delete a feature definition.

        Args:
            feature_or_hvo: The IFsFeatureDefn object or HVO to delete.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If feature_or_hvo is None.

        Example:
            >>> inflOps = InflectionFeatureOperations(project)
            >>> # Find and delete a test feature
            >>> for feature in inflOps.FeatureGetAll():
            ...     ws = project.GetDefaultAnalysisWSHandle()
            ...     name = ITsString(feature.Name.get_String(ws)).Text
            ...     if name == "test_feature":
            ...         inflOps.FeatureDelete(feature)
            ...         break

        Warning:
            - Cannot delete if used in feature structures
            - Cannot delete if referenced by entries or morphemes
            - Check dependencies before deletion
            - Deletion is permanent and cannot be undone

        See Also:
            FeatureCreate, FeatureGetAll
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(feature_or_hvo, "feature_or_hvo")

        # Resolve to feature object
        feature = self._Resolve(feature_or_hvo, "FsFeatDefn")

        # Remove from the feature system
        feature_system = self.project.lp.MsFeatureSystemOA
        if feature_system:
            # Membership by HVO (issue #820). FeaturesOC can yield bare
            # interface views while callers pass cast handles from Object(hvo);
            # Remove with the wrong proxy is a silent no-op on live LCM.
            target_hvo = int(feature.Hvo)
            members = self._Members(feature_system, "FeaturesOC")
            member_to_remove = members.get(target_hvo)
            if member_to_remove is None:
                raise FP_ParameterError(
                    "Feature is not a member of FeaturesOC"
                )
            with self._TransactionCM("Delete inflection feature"):
                members.remove(member_to_remove)

    @OperationsMethod
    def FeatureGetValues(self, feature_or_hvo):
        """
        Get all possible values for a feature.

        Args:
            feature_or_hvo: The IFsFeatureDefn object or HVO.

        Returns:
            list: List of feature value objects (empty list if none).

        Raises:
            FP_NullParameterError: If feature_or_hvo is None.

        Example:
            >>> inflOps = InflectionFeatureOperations(project)
            >>> person = inflOps.FeatureCreate("person", "complex")
            >>> # After adding values 1st, 2nd, 3rd...
            >>> values = inflOps.FeatureGetValues(person)
            >>> print(f"Person has {len(values)} values")

        Notes:
            - Returns symbolic values (named choices)
            - Empty list if no values defined yet
            - Values represent the possible settings for this feature
            - Example: person feature has values [1st, 2nd, 3rd]
            - Example: number feature has values [singular, plural]
            - The type and structure of values depends on the feature type

        See Also:
            FeatureCreate, FeatureGetAll
        """
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")

        feature = self._Resolve(feature_or_hvo, "FsClosedFeature")

        # Cast to IFsClosedFeature so ValuesOC is accessible. Only closed
        # inflection features own ValuesOC; wrong handles must not reach
        # the collection reader with opaque LCM errors (issue #868).
        try:
            feature = IFsClosedFeature(feature)
        except (AttributeError, System.InvalidCastException):
            raise FP_ParameterError(
                "FeatureGetValues requires an IFsClosedFeature; complex "
                "features do not have a ValuesOC collection."
            )
        return list(feature.ValuesOC)

    @OperationsMethod
    def GetFeatures(self, feature_system_or_hvo):
        """
        Get all features in the feature system (READ-ONLY).

        Args:
            feature_system_or_hvo: The feature system object or HVO.

        Returns:
            list: List of feature definition objects (IFsFeatDefn).

        Raises:
            FP_NullParameterError: If feature_system_or_hvo is None.

        Example:
            >>> inflOps = InflectionFeatureOperations(project)
            >>> # Get the feature system
            >>> feature_system = project.lp.MsFeatureSystemOA
            >>> if feature_system:
            ...     features = inflOps.GetFeatures(feature_system)
            ...     print(f"Feature system has {len(features)} features")
            ...     for feature in features:
            ...         wsHandle = project.GetDefaultAnalysisWSHandle()
            ...         name = ITsString(feature.Name.get_String(wsHandle)).Text
            ...         print(f"  - {name}")
            Feature system has 3 features
              - person
              - number
              - tense

        Notes:
            - READ-ONLY property - returns the collection
            - Access via feature_system.FeaturesOC (IFsFeatureSystem owns
              feature definitions as an owning collection, not sequence)
            - Returns empty list if no features defined
            - Features represent grammatical categories
            - Each feature can have multiple values

        See Also:
            GetFeatureConstraints, FeatureGetAll, FeatureCreate
        """
        self._ValidateParam(feature_system_or_hvo, "feature_system_or_hvo")

        feature_system = self._Resolve(feature_system_or_hvo, "FsFeatureSystem")

        # Return features collection if it exists
        if hasattr(feature_system, "FeaturesOC"):
            return list(feature_system.FeaturesOC)

        return []

    @OperationsMethod
    def GetFeatureConstraints(self, feature_system_or_hvo):
        """
        Get all feature constraints in the feature system (READ-ONLY).

        Args:
            feature_system_or_hvo: The feature system object or HVO.

        Returns:
            list: List of feature constraint objects.

        Raises:
            FP_NullParameterError: If feature_system_or_hvo is None.

        Example:
            >>> inflOps = InflectionFeatureOperations(project)
            >>> # Get the feature system
            >>> feature_system = project.lp.MsFeatureSystemOA
            >>> if feature_system:
            ...     constraints = inflOps.GetFeatureConstraints(feature_system)
            ...     print(f"Feature system has {len(constraints)} constraints")
            ...     for constraint in constraints:
            ...         print(f"  - Constraint HVO: {constraint.Hvo}")

        Notes:
            - READ-ONLY property - returns the collection
            - Access via feature_system.FeatureConstraints
            - Returns empty list if no constraints defined
            - Constraints restrict valid feature combinations
            - Used for modeling co-occurrence restrictions
            - Example: agreement constraints between features

        See Also:
            GetFeatures, FeatureGetAll
        """
        self._ValidateParam(feature_system_or_hvo, "feature_system_or_hvo")

        feature_system = self._Resolve(feature_system_or_hvo, "FsFeatureSystem")

        # Return feature constraints collection if it exists
        if hasattr(feature_system, "FeatureConstraintsOC"):
            return list(feature_system.FeatureConstraintsOC)

        return []

    @OperationsMethod
    def GetTypes(self, feature_system_or_hvo):
        """
        Get the feature types collection from a feature system (READ-ONLY).

        This is a getter-only method that returns the collection of feature types
        defined in the morphosyntactic feature system. Feature types categorize
        features into groups (e.g., inflectional features, agreement features).

        Args:
            feature_system_or_hvo: The IFsFeatureSystem object or HVO, or None to
                use the project's default feature system.

        Returns:
            list: List of feature type objects (IFsFeatDefn) from the TypesOC
                collection, or empty list if none defined.

        Raises:
            FP_NullParameterError: If feature_system_or_hvo is explicitly None
                and no default feature system exists.

        Example:
            >>> inflOps = InflectionFeatureOperations(project)
            >>> # Get types from default feature system
            >>> types = inflOps.GetTypes(None)
            >>> for ftype in types:
            ...     print(f"Feature type: {ftype}")

            >>> # Get types from specific feature system
            >>> fs = project.lp.MsFeatureSystemOA
            >>> types = inflOps.GetTypes(fs)
            >>> print(f"Found {len(types)} feature types")

            >>> # Iterate and display type names
            >>> for ftype in types:
            ...     ws = project.GetDefaultAnalysisWSHandle()
            ...     name = ITsString(ftype.Name.get_String(ws)).Text
            ...     print(f"Type: {name}")

        Notes:
            - This is a READ-ONLY property (no setter provided)
            - Returns the TypesOC collection from the feature system
            - TypesOC contains feature type definitions
            - Returns empty list if feature system has no types
            - Feature types organize and categorize features
            - If feature_system_or_hvo is None, uses MsFeatureSystemOA
            - Common feature types include inflectional, derivational, agreement

        See Also:
            FeatureGetAll, FeatureCreate, FeatureStructureGetAll
        """
        # Get the feature system
        if feature_system_or_hvo is None:
            feature_system = self.project.lp.MsFeatureSystemOA
            self._ValidateParam(feature_system, "feature_system")
        else:
            feature_system = self._Resolve(feature_system_or_hvo, "FsFeatureSystem")

        # Return the types collection if it exists
        if hasattr(feature_system, "TypesOC"):
            return list(feature_system.TypesOC)

        return []

    # ========================================================================
    # PART OF SPEECH INFLECTABLE FEATURES (issue #577)
    # ========================================================================

    @OperationsMethod
    def GetInflectableFeatures(self, pos_or_hvo):
        """
        Get the inflectable features declared for a part of speech (READ-ONLY).

        Args:
            pos_or_hvo: The IPartOfSpeech object or HVO.

        Returns:
            list: The feature definition objects from the POS's
            ``InflectableFeatsRC`` collection, each cast to its concrete
            interface (``IFsClosedFeature`` or ``IFsComplexFeature``) so
            callers can read ``.Name``/``.Abbreviation`` directly without
            ``ClassName`` probing. Empty list when the POS declares no
            inflectable features (or the collection is absent on this
            object).

        Raises:
            FP_NullParameterError: If pos_or_hvo is None.

        Example:
            >>> infl = project.InflectionFeatures
            >>> verb = project.POS.Find("Verb")
            >>> [infl.GetFeatureType(f) for f in infl.GetInflectableFeatures(verb)]
            ['closed', 'closed', 'complex']

        Notes:
            - READ-ONLY; reads ``IPartOfSpeech.InflectableFeatsRC``.
            - A POS declares the morphosyntactic features its word forms
              inflect for (verbs inflect for person and number; nouns for
              number and gender) -- ``InflectableFeatsRC`` is the
              LCM-side reference collection holding that declaration.
            - Each element is cast through the same ``IFsClosedFeature(raw)``
              / ``IFsComplexFeature(raw)`` idiom PhonFeatureOperations uses
              on read, so closed and complex features are both returned in
              usable form. A future feature-defn subtype is returned via
              ``IFsFeatDefn``; ``GetFeatureType`` reports its raw
              ``ClassName`` for any such subtype.

        See Also:
            GetFeatureType, FeatureGetAll, Find
        """
        self._ValidateParam(pos_or_hvo, "pos_or_hvo")

        pos = self._Resolve(pos_or_hvo, "PartOfSpeech")

        feats = getattr(pos, "InflectableFeatsRC", None)
        if feats is None:
            return []

        return [self.__CastFeatureDefn(raw) for raw in feats]

    @OperationsMethod
    def GetFeatureType(self, feature_or_hvo):
        """
        Return the concrete type of an inflection feature as a short string.

        Args:
            feature_or_hvo: The IFsFeatDefn object or HVO.

        Returns:
            str: ``"closed"`` for IFsClosedFeature (symbolic values, e.g.
            person 1st/2nd/3rd), ``"complex"`` for IFsComplexFeature
            (structured sub-features), or the LCM ClassName as a
            defensive fallback for unknown feature-defn subtypes.

        Raises:
            FP_NullParameterError: If feature_or_hvo is None.

        Example:
            >>> infl = project.InflectionFeatures
            >>> [infl.GetFeatureType(f) for f in infl.FeatureGetAll()]
            ['closed', 'closed', 'complex']

        Notes:
            - Discriminates on ``IFsFeatDefn.ClassName``:
              ``"FsClosedFeature"`` -> ``"closed"``,
              ``"FsComplexFeature"`` -> ``"complex"``.
            - Mirrors the ``NaturalClassOperations.GetType`` convention of
              short type strings with a raw-``ClassName`` fallback for
              future subtypes.
            - Use this to decide which mutators are valid for a given
              feature: ``CreateValue``/``FeatureGetValues`` require a
              closed feature.

        See Also:
            GetInflectableFeatures, CreateValue, FeatureGetValues
        """
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")

        feature = self._Resolve(feature_or_hvo, "FsFeatDefn")

        # Discriminate on ClassName, mirroring
        # NaturalClassOperations.GetType's defensive fallback.
        class_name = getattr(feature, "ClassName", None)
        if class_name == "FsClosedFeature":
            return "closed"
        if class_name == "FsComplexFeature":
            return "complex"
        return class_name

    @OperationsMethod
    def AddInflectableFeature(self, pos_or_hvo, feature_or_hvo):
        """
        Attach a morphosyntactic feature to a POS inflectable-features list.

        Writes ``IPartOfSpeech.InflectableFeatsRC`` so catalog-imported
        features (``CreateFromCatalog`` / ``INFL:<id>``) become usable in
        ``MakeFeatStruc`` for that part of speech.

        Args:
            pos_or_hvo: The ``IPartOfSpeech`` object or HVO.
            feature_or_hvo: The ``IFsFeatDefn`` object or HVO to attach.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If either parameter is None.
            FP_ParameterError: If the POS has no ``InflectableFeatsRC``.

        Example:
            >>> infl = project.InflectionFeatures
            >>> verb = project.POS.Find("Verb")
            >>> tense = infl.CreateFromCatalog("INFL:fTense")
            >>> infl.AddInflectableFeature(verb, tense)

        Notes:
            - Idempotent: adding a feature already present is a no-op.
            - Membership test stays outside the transaction (issue #993).

        See Also:
            RemoveInflectableFeature, GetInflectableFeatures, MakeFeatStruc
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(pos_or_hvo, "pos_or_hvo")
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")

        pos = self._Resolve(pos_or_hvo, "PartOfSpeech")
        feature = self._Resolve(feature_or_hvo, "FsFeatDefn")

        rc = getattr(pos, "InflectableFeatsRC", None)
        if rc is None:
            raise FP_ParameterError(
                "Part of speech has no InflectableFeatsRC collection"
            )

        members = Members(rc, kind="RC", name="InflectableFeatsRC")
        if not members.contains(feature):
            with self._TransactionCM("Add inflectable feature to POS"):
                members.add(feature)

    @OperationsMethod
    def RemoveInflectableFeature(self, pos_or_hvo, feature_or_hvo):
        """
        Remove a feature from a POS inflectable-features list.

        Args:
            pos_or_hvo: The ``IPartOfSpeech`` object or HVO.
            feature_or_hvo: The ``IFsFeatDefn`` object or HVO to detach.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If either parameter is None.
            FP_ParameterError: If the POS has no ``InflectableFeatsRC``.

        Example:
            >>> infl = project.InflectionFeatures
            >>> verb = project.POS.Find("Verb")
            >>> infl.RemoveInflectableFeature(verb, tense_feat)

        Notes:
            - Removing a feature not present is a no-op (reference collection).

        See Also:
            AddInflectableFeature, GetInflectableFeatures
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(pos_or_hvo, "pos_or_hvo")
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")

        pos = self._Resolve(pos_or_hvo, "PartOfSpeech")
        feature = self._Resolve(feature_or_hvo, "FsFeatDefn")

        rc = getattr(pos, "InflectableFeatsRC", None)
        if rc is None:
            raise FP_ParameterError(
                "Part of speech has no InflectableFeatsRC collection"
            )

        members = Members(rc, kind="RC", name="InflectableFeatsRC")
        with self._TransactionCM("Remove inflectable feature from POS"):
            members.remove(feature)

    @OperationsMethod
    def TypeGetFeatures(self, type_or_hvo):
        """
        List feature definitions grouped under a feature-structure type.

        Reads ``IFsFeatStrucType.FeaturesRS`` and casts each element like
        ``GetInflectableFeatures`` so callers can discriminate closed vs
        complex features without ``ClassName`` probing.

        Args:
            type_or_hvo: The ``IFsFeatStrucType`` object or HVO.

        Returns:
            list: Cast feature definitions, or empty when ``FeaturesRS`` is
            absent or empty.

        Raises:
            FP_NullParameterError: If ``type_or_hvo`` is None.

        Example:
            >>> infl = project.InflectionFeatures
            >>> agr = infl.TypeFind("tSubjAgr")
            >>> infl.TypeGetFeatures(agr)

        See Also:
            TypeAddFeature, TypeRemoveFeature, TypeFind, TypeCreate
        """
        self._ValidateParam(type_or_hvo, "type_or_hvo")

        ftype = self._Resolve(type_or_hvo, "FsFeatStrucType")
        features_rs = getattr(ftype, "FeaturesRS", None)
        if features_rs is None:
            return []

        return [self.__CastFeatureDefn(raw) for raw in features_rs]

    @OperationsMethod
    def TypeAddFeature(self, type_or_hvo, feature_or_hvo):
        """
        Add a feature definition to a feature-structure type.

        Writes ``IFsFeatStrucType.FeaturesRS`` (for example, attach ``person``
        and noun-class features to a ``Subject agreement`` type).

        Args:
            type_or_hvo: The ``IFsFeatStrucType`` object or HVO.
            feature_or_hvo: The ``IFsFeatDefn`` object or HVO to add.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If either parameter is None.
            FP_ParameterError: If the type has no ``FeaturesRS``.

        Example:
            >>> infl = project.InflectionFeatures
            >>> agr_type = infl.TypeFind("tSubjAgr")
            >>> person = infl.Find("person")
            >>> infl.TypeAddFeature(agr_type, person)

        Notes:
            - Idempotent: does not append a duplicate when already present.

        See Also:
            TypeRemoveFeature, TypeGetFeatures, TypeCreate
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(type_or_hvo, "type_or_hvo")
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")

        ftype = self._Resolve(type_or_hvo, "FsFeatStrucType")
        feature = self._Resolve(feature_or_hvo, "FsFeatDefn")

        rs = getattr(ftype, "FeaturesRS", None)
        if rs is None:
            raise FP_ParameterError(
                "Feature-structure type has no FeaturesRS collection"
            )

        members = Members(rs, kind="RS", name="FeaturesRS")
        if not members.contains(feature):
            with self._TransactionCM("Add feature to inflection struct type"):
                members.add(feature)

    @OperationsMethod
    def TypeRemoveFeature(self, type_or_hvo, feature_or_hvo):
        """
        Remove a feature definition from a feature-structure type.

        Args:
            type_or_hvo: The ``IFsFeatStrucType`` object or HVO.
            feature_or_hvo: The ``IFsFeatDefn`` object or HVO to remove.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If either parameter is None.
            FP_ParameterError: If the type has no ``FeaturesRS``.

        Example:
            >>> infl = project.InflectionFeatures
            >>> infl.TypeRemoveFeature(agr_type, person_feat)

        Notes:
            - Removing a feature not present is a no-op.

        See Also:
            TypeAddFeature, TypeGetFeatures
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(type_or_hvo, "type_or_hvo")
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")

        ftype = self._Resolve(type_or_hvo, "FsFeatStrucType")
        feature = self._Resolve(feature_or_hvo, "FsFeatDefn")

        rs = getattr(ftype, "FeaturesRS", None)
        if rs is None:
            raise FP_ParameterError(
                "Feature-structure type has no FeaturesRS collection"
            )

        members = Members(rs, kind="RS", name="FeaturesRS")
        with self._TransactionCM("Remove feature from inflection struct type"):
            members.remove(feature)

    # ========================================================================
    # CATALOG (eticGlossList) IMPORT METHODS
    # ========================================================================
    #
    # The public API (ImportCatalog / CreateFromCatalog /
    # FixGuidsAgainstCatalog) and the catalog-walking helpers live on
    # CatalogBackedMixin (extracted in Phase 5c). The hooks below tell
    # the mixin how to talk to the InflFeats-specific LCM types
    # (IFsClosedFeature + its IFsSymFeatVal value children) under
    # MsFeatureSystemOA.
    #
    # Phase 2 ownership-ordering lesson applies: the mixin attaches via
    # the 2-arg factory overload (feature placed into FeaturesOC at
    # creation) THEN sets the multistring properties; never sets
    # properties on a free-floating feature.
    #
    # Phase 6a MVP scope: closed features only (type="feature" + nested
    # type="value"). The catalog also has type="fsType" and type="complex"
    # items; parse_etic_gloss_list silently skips them at parse time, so
    # they never reach these hooks. fsType/complex import is deferred.

    # --- CatalogBackedMixin hooks --------------------------------------

    def _get_root_list(self):
        """Return the top-level owner (MsFeatureSystemOA)."""
        return self.project.lp.MsFeatureSystemOA

    def _get_factory(self):
        """Resolve the IFsClosedFeature factory for the mixin's Path B."""
        return self.project.project.ServiceLocator.GetService(
            IFsClosedFeatureFactory
        )

    def _factory_create_attached(self, guid, parent_obj):
        """
        Path A: try the 2-arg factory overload. For inflection features,
        parent_obj is always None (features are flat, owned directly by
        MsFeatureSystemOA.FeaturesOC), so we always pass the feature
        system as the second arg.

        Pythonnet may not expose the 2-arg overload on the interface
        variable; returning None lets the mixin fall back to Path B.
        """
        factory = self._get_factory()
        feature_system = self._get_root_list()
        try:
            # Reached from inside the mixin's "Create ... from catalog"
            # bracket (catalog_backed.py), so this joins that transaction
            # rather than opening its own (nesting-aware per B1). Stated
            # anyway so the site is grep-auditable per D5.
            with self._TransactionCM("Create inflection feature from catalog"):
                return factory.Create(guid, feature_system)
        except Exception:
            return None

    def _path_b_attach(self, new_obj, parent_obj):
        """
        Path B fallback: attach a free-floating feature to
        MsFeatureSystemOA.FeaturesOC. parent_obj is ignored (always None
        for top-level features).
        """
        # Joins the mixin's catalog bracket per B1.
        with self._TransactionCM("Attach inflection feature from catalog"):
            self._get_root_list().FeaturesOC.Add(new_obj)

    def _cast_to_domain(self, raw):
        """Return the IFsClosedFeature view of a raw LCM feature object."""
        return IFsClosedFeature(raw)

    def _set_localized(self, obj, term, abbrev, def_, missing_ws_seen, warnings):
        """Per-WS multistring writes for Name/Abbreviation/Description."""
        self._set_multistring(obj.Name, term, missing_ws_seen, warnings)
        self._set_multistring(obj.Abbreviation, abbrev, missing_ws_seen, warnings)
        if hasattr(obj, "Description"):
            self._set_multistring(obj.Description, def_, missing_ws_seen, warnings)

    def _walk_existing(self):
        """
        Yield each IFsClosedFeature in MsFeatureSystemOA. Features are
        flat (no hierarchy among themselves), so this is a single-level
        walk. Value children are NOT included here -- value idempotency
        is checked per-feature in _handle_entry_children.

        FeaturesOC may also contain IFsComplexFeature items (FW's stock
        projects ship complex morphosyntactic features pre-installed).
        Those are not catalog candidates here, so we filter by
        ClassName and yield only the closed features.
        """
        feature_system = self.project.lp.MsFeatureSystemOA
        if feature_system is None:
            return
        for raw in feature_system.FeaturesOC:
            if raw.ClassName == "FsClosedFeature":
                yield IFsClosedFeature(raw)
            # else: complex/other feature types live alongside but
            # aren't part of this catalog domain; skip silently.

    def _handle_entry_children(self, entry, created_feature, missing_ws_seen, warnings, result):
        """
        Create IFsSymFeatVal items for each value child of `entry` under
        `created_feature.ValuesOC`. Idempotency is checked per-feature
        against the existing value GUIDs on the feature.

        ``result`` is a CatalogImportResult when called from
        ImportCatalog, or None when called from CreateFromCatalog /
        FixGuidsAgainstCatalog (we still create missing values; we just
        don't accumulate counts).
        """
        # Cast to IFsClosedFeature before ValuesOC idempotency scan. Only closed
        # inflection features own ValuesOC; wrong handles must not reach the
        # collection read with opaque LCM errors (issue #862; cf.
        # _CreateValueFromEntry #858 / phonology #856).
        try:
            created_feature = IFsClosedFeature(
                self.__Unwrap(created_feature)
            )
        except (AttributeError, System.InvalidCastException):
            raise FP_ParameterError(
                "_handle_entry_children requires an IFsClosedFeature parent; "
                "complex features do not have a ValuesOC collection."
            )

        existing_value_guids = {
            str(v.Guid).lower() for v in created_feature.ValuesOC
        }
        for value_entry in entry.children:
            v_guid = value_entry.guid.lower() if value_entry.guid else ""
            if v_guid and v_guid in existing_value_guids:
                if result is not None:
                    result.skipped_count += 1
                continue
            self._CreateValueFromEntry(
                value_entry, created_feature, missing_ws_seen, warnings
            )
            if result is not None:
                result.created_count += 1
                if v_guid:
                    result.created_guids.append(v_guid)
            if v_guid:
                # Track within this pass so a duplicate entry (e.g.
                # badly-formed catalog) won't re-create.
                existing_value_guids.add(v_guid)

    # --- Value-child creation ------------------------------------------
    #
    # The mixin handles feature-level creation. Value (IFsSymFeatVal)
    # creation stays local because IFsSymFeatVal doesn't fit the same
    # _create_from_entry contract (no CatalogSourceId field; different
    # parent shape). Mirrors the PhonFeats implementation.

    def _CreateValueFromEntry(
        self, value_entry, parent_feature, missing_ws_seen, warnings
    ):
        """
        Internal: instantiate one IFsSymFeatVal under `parent_feature`
        from a value-typed CatalogEntry. Applies the canonical GUID and
        per-WS strings.

        Applies the Phase 2 ownership-ordering rule: attach first (via
        the 2-arg factory overload, or fall back to Create+Add), then
        mutate properties.
        """
        # Cast to IFsClosedFeature before ValuesOC / factory paths. Only closed
        # inflection features own ValuesOC; wrong handles must not reach Add
        # with opaque LCM errors (issue #858; cf. CreateValue #850 / phon #856).
        try:
            parent_feature = IFsClosedFeature(self.__Unwrap(parent_feature))
        except (AttributeError, System.InvalidCastException):
            raise FP_ParameterError(
                "_CreateValueFromEntry requires an IFsClosedFeature parent; "
                "complex features do not have a ValuesOC collection."
            )

        factory = self.project.project.ServiceLocator.GetService(
            IFsSymFeatValFactory
        )
        # Parsed outside the transaction: a malformed catalog GUID must raise
        # before any undo task is opened (mirrors the mixin's own ordering).
        try:
            guid = System.Guid(value_entry.guid)
        except (System.FormatException, System.ArgumentNullException) as e:
            raise FP_ParameterError(
                f"Malformed catalog GUID '{value_entry.guid}' for feature "
                f"value '{value_entry.id}'; the shipped catalog data is "
                f"invalid."
            ) from e

        # Create-and-populate is one unit: a Path-B create whose Add or
        # subsequent per-WS writes fail must not leave a half-built value.
        # Joins the mixin's catalog bracket when called through it (B1).
        with self._TransactionCM(f"Create feature value '{value_entry.id}' from catalog"):
            new_val = None
            # Path A: 2-arg factory overload if pythonnet exposes it.
            try:
                new_val = factory.Create(guid, parent_feature)
            except Exception:
                new_val = None

            if new_val is None:
                # Path B: implementation-side Create(Guid) followed by Add().
                concrete_factory = concrete(factory)
                try:
                    new_val = concrete_factory.Create(guid)
                except Exception as e:
                    # No safe fallback: parameterless Create() would generate
                    # a random GUID. Match the mixin's Path-A+B-failure
                    # discipline (Phase 5a).
                    raise FP_ParameterError(
                        f"Could not create feature value '{value_entry.id}' "
                        f"with canonical GUID {value_entry.guid} via either "
                        f"Create(Guid, parent) or Create(Guid) factory "
                        f"overloads."
                    ) from e
                parent_feature.ValuesOC.Add(new_val)

            new_val = IFsSymFeatVal(new_val)

            # Per-WS strings (abbreviation is the short value marker; term is
            # the value name).
            self._set_multistring(
                new_val.Name, value_entry.term, missing_ws_seen, warnings
            )
            self._set_multistring(
                new_val.Abbreviation, value_entry.abbrev, missing_ws_seen, warnings
            )
            if hasattr(new_val, "Description"):
                self._set_multistring(
                    new_val.Description, value_entry.def_, missing_ws_seen, warnings
                )

        # IFsSymFeatVal does not have a CatalogSourceId field in stock
        # LCM, so we don't try to set one. Value-level catalog provenance
        # is recoverable indirectly via the parent feature's
        # CatalogSourceId and the value's canonical GUID.

        return new_val

    # ========================================================================
    # EXCEPTION FEATURE OPERATIONS (MorphologicalDataOA.ProdRestrictOA)
    # ========================================================================

    @OperationsMethod
    def ExceptionFeatureGetAll(self):
        """
        Get all exception features ("production restrictions").

        Exception features are ICmPossibility items in the
        ``MorphologicalDataOA.ProdRestrictOA`` list. They are not inflection
        classes.

        Yields:
            ICmPossibility: Each top-level exception feature. Nothing is
            yielded if the list does not exist.

        Example:
            >>> for ef in project.InflectionFeatures.ExceptionFeatureGetAll():
            ...     print(ef.Name.BestAnalysisAlternative.Text)

        See Also:
            ExceptionFeatureCreate, ExceptionFeatureFind
        """
        morph_data = self.project.lp.MorphologicalDataOA
        if morph_data is None or morph_data.ProdRestrictOA is None:
            return
        for item in morph_data.ProdRestrictOA.PossibilitiesOS:
            yield concrete(item)

    @OperationsMethod
    def ExceptionFeatureFind(self, name, wsHandle=None):
        """
        Find an exception feature by name (case-insensitive).

        Args:
            name (str): The feature name.
            wsHandle: Optional writing system handle. Defaults to analysis WS.

        Returns:
            ICmPossibility or None: The match, or None if not found.

        Raises:
            FP_NullParameterError: If name is None.

        See Also:
            ExceptionFeatureGetAll, ExceptionFeatureCreate
        """
        self._ValidateParam(name, "name")
        ws = self.__WSHandle(wsHandle)
        target = normalize_match_key(name, casefold=True)
        for ef in self.ExceptionFeatureGetAll():
            text = normalize_text(ITsString(ef.Name.get_String(ws)).Text)
            if text and normalize_match_key(text, casefold=True) == target:
                return ef
        return None

    @OperationsMethod
    def ExceptionFeatureCreate(self, name, abbreviation=None):
        """
        Create an exception feature in ``MorphologicalDataOA.ProdRestrictOA``.

        If the project has no production-restrictions list yet, it is
        created first.

        Args:
            name (str): The feature name.
            abbreviation (str, optional): Abbreviation; defaults to ``name``.

        Returns:
            ICmPossibility: The new exception feature.

        Raises:
            FP_ReadOnlyError: If the project is not write enabled.
            FP_NullParameterError: If name is None.
            FP_ParameterError: If name is empty, the project has no
                morphological data, or the feature already exists.

        Example:
            >>> ef = project.InflectionFeatures.ExceptionFeatureCreate("Irregular", "irr")

        See Also:
            ExceptionFeatureGetAll, ExceptionFeatureFind
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(name, "name")
        if not name or not name.strip():
            raise FP_ParameterError("Name cannot be empty")

        morph_data = self.project.lp.MorphologicalDataOA
        if morph_data is None:
            raise FP_ParameterError("Project has no morphological data defined")

        if self.ExceptionFeatureFind(name) is not None:
            raise FP_ParameterError(f"Exception feature '{name}' already exists")

        ws = self.project.project.DefaultAnalWs
        sl = self.project.project.ServiceLocator
        factory = sl.GetService(ICmPossibilityFactory)

        with self._TransactionCM(f"Create exception feature '{name}'"):
            if morph_data.ProdRestrictOA is None:
                morph_data.ProdRestrictOA = sl.GetService(ICmPossibilityListFactory).Create()
            new_ef = factory.Create()
            morph_data.ProdRestrictOA.PossibilitiesOS.Add(new_ef)
            new_ef.Name.set_String(ws, TsStringUtils.MakeString(name, ws))
            abbr = abbreviation if abbreviation else name
            new_ef.Abbreviation.set_String(ws, TsStringUtils.MakeString(abbr, ws))
            return new_ef

    # ========================================================================
    # PRIVATE HELPER METHODS
    # ========================================================================

    def __CastFeatureDefn(self, raw):
        """
        Cast a feature-definition object to its concrete interface.

        Discriminates on ``ClassName`` and returns the concrete interface
        view -- ``IFsClosedFeature`` for ``"FsClosedFeature"``,
        ``IFsComplexFeature`` for ``"FsComplexFeature"`` -- following the
        same ``IFsClosedFeature(raw)`` interface-call idiom that
        PhonFeatureOperations uses on read. Any future feature-defn
        subtype falls back to the base ``IFsFeatDefn`` view, so
        ``.Name``/``.Abbreviation`` stay reachable without caller-side
        ``ClassName`` probing.
        """
        class_name = getattr(raw, "ClassName", None)
        if class_name == "FsClosedFeature":
            return IFsClosedFeature(raw)
        if class_name == "FsComplexFeature":
            return IFsComplexFeature(raw)
        return IFsFeatDefn(raw)

    # ========== SYNC INTEGRATION METHODS ==========

    @OperationsMethod
    def GetSyncableProperties(self, item, include_stored_inactive=False):
        """
        Get dictionary of syncable properties for cross-project synchronization.

        This method works with inflection classes (IMoInflClass). For features and
        feature structures, use separate sync methods if needed.

        Args:
            item: The IMoInflClass (inflection class) object.

        Returns:
            dict: Dictionary mapping property names to their values.
                Keys are property names, values are the property values.

        Example:
            >>> inflOps = InflectionFeatureOperations(project)
            >>> ic = list(inflOps.InflectionClassGetAll())[0]
            >>> props = inflOps.GetSyncableProperties(ic)
            >>> print(props.keys())
            dict_keys(['Name', 'Abbreviation', 'Description'])

        Notes:
            - Returns all MultiString properties (all writing systems)
            - This implementation focuses on inflection classes
            - Does not include GUID or HVO
        """
        ic = self._Resolve(item, "MoInflClass")

        # Get all writing systems for MultiString properties
        # Fix: ILgWritingSystemFactory does not expose a .WritingSystems
        # property; enumerate via the wrapper's WritingSystemOperations.GetAll(),
        # which returns CoreWritingSystemDefinition objects with .Id / .Handle.
        all_ws = {ws.Id: ws.Handle for ws in self._WritingSystemsForSyncExport(include_stored_inactive)}

        props = {}

        # MultiString properties
        for prop_name in ["Name", "Abbreviation", "Description"]:
            if hasattr(ic, prop_name):
                prop_obj = getattr(ic, prop_name)
                ws_values = {}
                for ws_id, ws_handle in all_ws.items():
                    text = ITsString(prop_obj.get_String(ws_handle)).Text
                    if text:  # Only include non-empty values
                        ws_values[ws_id] = text
                if ws_values:  # Only include property if it has values
                    props[prop_name] = ws_values

        return props

    @OperationsMethod
    def ApplySyncableProperties(self, item, props, ws_map=None, fill_gaps=False):
        """Apply syncable properties (from GetSyncableProperties) onto an item.

        Inherited from BaseOperations; declared on the concrete class so static
        API indexers see it. The base implementation handles every property
        shape this class's GetSyncableProperties emits.
        """
        return super().ApplySyncableProperties(item, props, ws_map, fill_gaps=fill_gaps)

    @OperationsMethod
    def CompareTo(self, item1, item2, ops1=None, ops2=None):
        """
        Compare two inflection classes and return detailed differences.

        Args:
            item1: First inflection class to compare (from source project).
            item2: Second inflection class to compare (from target project).
            ops1: Optional InflectionFeatureOperations instance for item1's project.
                 Defaults to self.
            ops2: Optional InflectionFeatureOperations instance for item2's project.
                 Defaults to self.

        Returns:
            tuple: (is_different, differences) where:
                - is_different (bool): True if items differ
                - differences (dict): Maps property names to (value1, value2) tuples

        Example:
            >>> ic1 = project1_inflOps.InflectionClassFind("First Declension")
            >>> ic2 = project2_inflOps.InflectionClassFind("First Declension")
            >>> is_diff, diffs = project1_inflOps.CompareTo(
            ...     ic1, ic2,
            ...     ops1=project1_inflOps,
            ...     ops2=project2_inflOps
            ... )
            >>> if is_diff:
            ...     for prop, (val1, val2) in diffs.items():
            ...         print(f"{prop}: {val1} -> {val2}")

        Notes:
            - Compares all MultiString properties across all writing systems
            - Returns empty dict if items are identical
            - Handles cross-project comparison via ops1/ops2
        """
        if ops1 is None:
            ops1 = self
        if ops2 is None:
            ops2 = self

        # Get syncable properties from both items
        props1 = ops1.GetSyncableProperties(item1)
        props2 = ops2.GetSyncableProperties(item2)

        is_different = False
        differences = {}

        # Compare each property
        all_keys = set(props1.keys()) | set(props2.keys())
        for key in all_keys:
            val1 = props1.get(key)
            val2 = props2.get(key)

            # For MultiString properties, compare the dictionaries
            if val1 != val2:
                is_different = True
                differences[key] = (val1, val2)

        return (is_different, differences)

    # ========================================================================
    # PRIVATE HELPER METHODS
    # ========================================================================

    def __OverlayCanonicalLabels(self, feat, name, abbreviation, wsHandle, force, catalogSourceId):
        """
        Overlay user-supplied name + abbreviation onto a feature returned
        by CreateFromCatalog -- but only when it is safe to do so.

        CreateFromCatalog is idempotent by canonical GUID: if the feature
        already exists in the project (a prior import or a FLEx UI user
        having created it), the existing object is returned. Blindly
        writing user-supplied name/abbreviation onto it would silently
        clobber whatever canonical labels were already there.

        Policy:
        - Slots empty -> overlay (newly imported feature, no conflict).
        - Slots match args -> idempotent no-op.
        - Slots differ and force=False -> refuse with a clear pointer.
        - Slots differ and force=True -> overlay (caller opted in).

        (issue #138)
        """
        existing_name = ITsString(feat.Name.get_String(wsHandle)).Text or ""
        existing_abbr = ITsString(feat.Abbreviation.get_String(wsHandle)).Text or ""

        if not force and (existing_name or existing_abbr):
            if existing_name == name and existing_abbr == abbreviation:
                # Already labeled exactly as requested; idempotent.
                return
            raise FP_ParameterError(
                f"Inflection feature for catalog id {catalogSourceId!r} "
                f"already exists with canonical labels "
                f"Name={existing_name!r} Abbreviation={existing_abbr!r}. "
                f"Refusing to overwrite with Name={name!r} "
                f"Abbreviation={abbreviation!r}. Pass force=True to "
                f"overlay anyway."
            )

        # The idempotent-return and refuse-to-clobber guards above stay
        # outside: neither may open an empty named undo entry. Callers reach
        # this from inside their own bracket, so this joins (B1).
        mkstr_name = TsStringUtils.MakeString(name, wsHandle)
        mkstr_abbr = TsStringUtils.MakeString(abbreviation, wsHandle)

        with self._TransactionCM(f"Overlay canonical labels '{name}'"):
            feat.Name.set_String(wsHandle, mkstr_name)
            feat.Abbreviation.set_String(wsHandle, mkstr_abbr)

    def __Unwrap(self, obj):
        """
        Peel off LCMObjectWrapper-style wrappers, if any. Plain LCM
        objects pass through unchanged. Mirrors PhonFeatureOperations.__Unwrap
        so that wrapper objects can be passed as feature/value/owner
        arguments to MakeFeatStruc (issue #120).
        """
        if hasattr(obj, "_obj") and not hasattr(obj, "Hvo"):
            return obj._obj
        if hasattr(obj, "_obj") and hasattr(obj._obj, "Hvo"):
            return obj._obj
        return obj

    def __WSHandle(self, wsHandle):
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
