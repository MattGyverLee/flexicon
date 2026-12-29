#
#   PhonFeatureOperations.py
#
#   Class: PhonFeatureOperations
#          Phonological feature operations for FieldWorks Language Explorer
#          projects via SIL Language and Culture Model (LCM) API.
#
#          Manages the phonological feature system (PhFeatureSystemOA),
#          which owns IFsClosedFeature definitions and their IFsSymFeatVal
#          values. Also provides a helper for composing IFsFeatStruc objects
#          that attach to phonemes / natural classes.
#
#          The MGA PhonFeatsEticGlossList.xml catalog is the canonical
#          source for the standard set of phonological features and
#          their +/- values.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

# Import BaseOperations parent class and decorators
from ..Shared.arg_checks import is_non_lcm_value
from ..BaseOperations import BaseOperations, OperationsMethod, wrap_enumerable

# Import FLEx LCM types
from SIL.LCModel import (
    IFsClosedFeature,
    IFsClosedFeatureFactory,
    IFsSymFeatVal,
    IFsSymFeatValFactory,
    IFsClosedValue,
    IFsFeatDefn,
)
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
from ..Shared.string_utils import best_analysis_text, normalize_match_key

# Catalog (eticGlossList) parsing helpers
from ..Shared.catalog import parse_etic_gloss_list
from ..Shared.catalog_backed import CatalogBackedMixin


# Canonical relative subdir for the PhonFeats catalog under FWCodeDir.
# Kept as a module constant so verification / tests can reference it.
PHON_FEATS_CATALOG_FILENAME = "PhonFeatsEticGlossList.xml"
PHON_FEATS_CATALOG_SUBDIR = "Language Explorer/MGA/GlossLists"

# Optional prefix the wrapper accepts on CatalogSourceId values. Bare
# ids ("fPAConsonantal") are what FieldWorks itself writes; "PHON:" is
# accepted as a user-facing convenience and is stripped before lookup.
CATALOG_PREFIX = "PHON"


class PhonFeatureOperations(BaseOperations, CatalogBackedMixin):
    """
    This class provides operations for managing phonological features and
    feature values in a FieldWorks project.

    Phonological features are owned by ``LangProject.PhFeatureSystemOA``
    (an ``IFsFeatureSystem``). Each feature is an ``IFsClosedFeature`` with
    one or more ``IFsSymFeatVal`` value children (typically ``+`` and ``-``
    for binary features). Phonemes and natural classes attach an
    ``IFsFeatStruc`` whose ``FeatureSpecsOC`` references (feature, value)
    pairs.

    The MGA ``PhonFeatsEticGlossList.xml`` catalog provides the canonical
    set of features and values with stable GUIDs; ``ImportCatalog`` and
    ``CreateFromCatalog`` populate the project from it.

    Usage::

        from flexicon import FLExProject

        project = FLExProject()
        project.OpenProject("my project", writeEnabled=True)

        phonFeats = project.PhonFeatures

        # Bulk-import the standard MGA feature set.
        result = phonFeats.ImportCatalog()
        print(f"Created {result.created_count}, "
              f"skipped {result.skipped_count}")

        # Or create a specific feature with its +/- values.
        cons = phonFeats.CreateFromCatalog("fPAConsonantal")

        # Compose a feature structure for a phoneme.
        plus = next(v for v in phonFeats.GetValues(cons)
                    if phonFeats.GetAbbreviation(v) == "+")
        struct = phonFeats.MakeFeatStruc([(cons, plus)], owner=phoneme)

        project.CloseProject()
    """

    # --- CatalogBackedMixin configuration ------------------------------
    # The PhonFeats catalog ships with FW under
    # Language Explorer/MGA/GlossLists/PhonFeatsEticGlossList.xml and is
    # parsed by parse_etic_gloss_list. Unlike POS, FW writes BARE entry
    # ids (no "PHON:" prefix) to CatalogSourceId; the mixin honours that
    # with CATALOG_PREFIX_WRITE = None. Features are flat (each top-level
    # entry owns IFsSymFeatVal value children handled by
    # _handle_entry_children), so the recursive-entries flag is off.
    CATALOG_FILE = PHON_FEATS_CATALOG_FILENAME
    CATALOG_SUBDIR = PHON_FEATS_CATALOG_SUBDIR
    CATALOG_PARSER = staticmethod(parse_etic_gloss_list)
    CATALOG_PREFIX_WRITE = None
    DOMAIN_LABEL = "feature"
    _supports_recursive_entries = False

    def __init__(self, project):
        """
        Initialize PhonFeatureOperations with a FLExProject instance.

        Args:
            project: The FLExProject instance to operate on.
        """
        super().__init__(project)

    # ========================================================================
    # READ METHODS
    # ========================================================================

    @wrap_enumerable
    @OperationsMethod
    def GetAll(self):
        """
        Get all phonological features in the project.

        Returns:
            EnumerableWrapper[IFsClosedFeature]: Each feature in PhFeatureSystemOA.FeaturesOC.

        Notes:
            - ``FeaturesOC`` is typed as ``IFsFeatDefn`` in C#. Each yielded
              item is cast to ``IFsClosedFeature`` (the only concrete shape
              this catalog uses) so callers can access ``ValuesOC`` directly.
            - Returns nothing if the project has no PhFeatureSystemOA.
        """
        feature_system = self.project.lp.PhFeatureSystemOA
        if feature_system is None:
            return
        for feat in feature_system.FeaturesOC:
            yield IFsClosedFeature(feat)

    @OperationsMethod
    def GetName(self, feature_or_hvo, wsHandle=None):
        """
        Get the name of a phonological feature or value.

        Args:
            feature_or_hvo: An IFsClosedFeature, IFsSymFeatVal, or HVO.
            wsHandle: Optional writing system handle. Defaults to analysis WS.

        Returns:
            str: The Name in the requested WS, or "" if not set.
        """
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")
        obj = self._Resolve(feature_or_hvo, ("FsFeatDefn", "FsSymFeatVal"))
        wsHandle = self.__WSHandle(wsHandle)
        name = ITsString(obj.Name.get_String(wsHandle)).Text
        return name or ""

    @OperationsMethod
    def GetAbbreviation(self, feature_or_hvo, wsHandle=None):
        """
        Get the abbreviation of a phonological feature or value.

        For values, the abbreviation is typically ``+`` or ``-``.
        """
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")
        obj = self._Resolve(feature_or_hvo, ("FsFeatDefn", "FsSymFeatVal"))
        wsHandle = self.__WSHandle(wsHandle)
        abbr = ITsString(obj.Abbreviation.get_String(wsHandle)).Text
        return abbr or ""

    @OperationsMethod
    def GetDescription(self, feature_or_hvo, wsHandle=None):
        """
        Get the description of a phonological feature or value.

        Returns "" if the object has no Description property.
        """
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")
        obj = self._Resolve(feature_or_hvo, ("FsFeatDefn", "FsSymFeatVal"))
        wsHandle = self.__WSHandle(wsHandle)
        if not hasattr(obj, "Description"):
            return ""
        desc = ITsString(obj.Description.get_String(wsHandle)).Text
        return desc or ""


    @OperationsMethod
    def GetCatalogSourceId(self, feature_or_hvo):
        """
        Get the catalog source ID of a phonological feature.

        Returns "" if the feature has no catalog source ID set.

        Example:
            >>> cons = project.PhonFeatures.Find("consonantal")
            >>> print(project.PhonFeatures.GetCatalogSourceId(cons))
            fPAConsonantal
        """
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")
        feat = self._Resolve(feature_or_hvo, "FsClosedFeature")
        return feat.CatalogSourceId or ""

    @OperationsMethod
    def GetGlossAbbreviation(self, feature_or_hvo, wsHandle=None):
        """
        Get the gloss abbreviation of a phonological feature.

        Returns "" if the feature has no GlossAbbreviation property
        or no value in the requested WS.

        Example:
            >>> cons = project.PhonFeatures.Find("consonantal")
            >>> print(project.PhonFeatures.GetGlossAbbreviation(cons))
            cons
        """
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")
        feat = self._Resolve(feature_or_hvo, "FsClosedFeature")
        wsHandle = self.__WSHandle(wsHandle)
        if not hasattr(feat, "GlossAbbreviation"):
            return ""
        abbr = ITsString(feat.GlossAbbreviation.get_String(wsHandle)).Text
        return abbr or ""

    @OperationsMethod
    def GetRightGlossSep(self, feature_or_hvo, wsHandle=None):
        """
        Get the right gloss separator of a phonological feature.

        Returns "" if the feature has no RightGlossSep property or
        no value in the requested WS.

        Example:
            >>> cons = project.PhonFeatures.Find("consonantal")
            >>> print(repr(project.PhonFeatures.GetRightGlossSep(cons)))
            '.'
        """
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")
        feat = self._Resolve(feature_or_hvo, "FsClosedFeature")
        wsHandle = self.__WSHandle(wsHandle)
        if not hasattr(feat, "RightGlossSep"):
            return ""
        sep = ITsString(feat.RightGlossSep.get_String(wsHandle)).Text
        return sep or ""

    @OperationsMethod
    def GetShowInGloss(self, feature_or_hvo):
        """
        Check if a phonological feature is shown in glosses.

        Returns False if the feature has no ShowInGloss property.

        Example:
            >>> cons = project.PhonFeatures.Find("consonantal")
            >>> print(project.PhonFeatures.GetShowInGloss(cons))
            True
        """
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")
        feat = self._Resolve(feature_or_hvo, "FsClosedFeature")
        if hasattr(feat, "ShowInGloss"):
            return bool(feat.ShowInGloss)
        return False

    @wrap_enumerable
    @OperationsMethod
    def GetValues(self, feature_or_hvo):
        """
        Get all IFsSymFeatVal values defined on a closed feature.

        Args:
            feature_or_hvo: The IFsClosedFeature object or HVO.

        Yields:
            IFsSymFeatVal: Each value (typically "+" and "-" for binary
            phonological features).
        """
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")
        feature = self.__Unwrap(self._Resolve(feature_or_hvo, "FsClosedFeature"))
        # Cast to IFsClosedFeature so ValuesOC is accessible. Only closed
        # phonological features own ValuesOC; wrong handles must not reach
        # the collection reader with opaque LCM errors (issue #866).
        try:
            feature = IFsClosedFeature(feature)
        except (AttributeError, System.InvalidCastException):
            raise FP_ParameterError(
                "GetValues requires an IFsClosedFeature; complex features "
                "do not have a ValuesOC collection."
            )
        for val in feature.ValuesOC:
            yield IFsSymFeatVal(val)

    @OperationsMethod
    def Find(self, name, wsHandle=None):
        """
        Find a phonological feature by name.

        Args:
            name (str): The name to search for. Compared via NFD-normalised
                        casefold match against each feature's Name in the
                        chosen WS.
            wsHandle: Optional writing system handle. Defaults to analysis WS.

        Returns:
            IFsClosedFeature or None: First match, or None.

        Notes:
            - Does NOT search value names; values are looked up via
              ``GetValues(feature)``.
            - Matches the feature-name convention used by other linguistic
              Find methods (case-insensitive, NFD-normalised).
        """
        self._ValidateParam(name, "name")
        target = normalize_match_key(name, casefold=True)
        if not target:
            return None
        wsHandle = self.__WSHandle(wsHandle)

        feature_system = self.project.lp.PhFeatureSystemOA
        if feature_system is None:
            return None

        for raw in feature_system.FeaturesOC:
            feat = IFsClosedFeature(raw)
            feat_name = ITsString(feat.Name.get_String(wsHandle)).Text
            if feat_name and normalize_match_key(feat_name, casefold=True) == target:
                return feat
        return None

    @OperationsMethod
    def Exists(self, name, wsHandle=None):
        """
        Check whether a phonological feature with the given name exists.
        """
        self._ValidateParam(name, "name")
        return self.Find(name, wsHandle=wsHandle) is not None

    # ========================================================================
    # WRITE METHODS - FEATURE
    # ========================================================================

    @OperationsMethod
    def Create(self, name, abbreviation, catalogSourceId=None, force=False):
        """
        Create a new phonological feature (IFsClosedFeature).

        Args:
            name (str): Feature name (e.g. "consonantal").
            abbreviation (str): Short abbreviation (e.g. "cons").
            catalogSourceId (str, optional): Optional catalog id. If it
                starts with the ``PHON:`` prefix (case-insensitive),
                the feature is created from the MGA catalog (canonical
                GUID + localized strings + +/- value children). When
                the canonical feature already exists in the project,
                ``CreateFromCatalog`` is idempotent by GUID and returns
                the existing object; the user-supplied name/abbreviation
                are only overlaid when the analysis-WS slots are empty
                (a fresh import). When the canonical labels already match
                the user's args, the call is a no-op. When they conflict,
                the call refuses with FP_ParameterError -- pass
                ``force=True`` to overlay anyway. Otherwise the value is
                written verbatim to ``CatalogSourceId``.
            force (bool): If True, overlay name/abbreviation onto a
                pre-existing canonical feature even when the labels
                conflict. Default False (refuse). (issue #138)

        Returns:
            IFsClosedFeature: The newly created feature.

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

        # Catalog-driven creation: defer to CreateFromCatalog for the
        # canonical GUID + values, then overlay user-supplied strings
        # ONLY when the canonical labels are empty or force=True.
        # Otherwise the canonical labels (possibly set by the FLEx UI
        # user or a prior programmatic call) would be silently
        # overwritten. (issue #138)
        if catalogSourceId and catalogSourceId.upper().startswith(CATALOG_PREFIX + ":"):
            with self._TransactionCM(f"Create phonological feature '{name}'"):
                wsHandle = self.project.project.DefaultAnalWs
                new_feat = self.CreateFromCatalog(catalogSourceId)
                self.__OverlayCanonicalLabels(
                    new_feat, name, abbreviation, wsHandle, force, catalogSourceId
                )
                return new_feat

        # Uniqueness check by name within the feature system.
        if self.Exists(name):
            raise FP_ParameterError(
                f"Phonological feature '{name}' already exists"
            )

        wsHandle = self.project.project.DefaultAnalWs

        feature_system = self.project.lp.PhFeatureSystemOA
        if feature_system is None:
            raise FP_ParameterError(
                "Project has no PhFeatureSystemOA; cannot create "
                "phonological features."
            )

        # Phase 2 ownership-ordering rule: attach to the owning collection
        # FIRST, then mutate properties. The parameterless factory create
        # returns an unowned object whose property setters will NPE until
        # it is added to FeaturesOC.
        factory = self.project.project.ServiceLocator.GetService(
            IFsClosedFeatureFactory
        )
        with self._TransactionCM(f"Create phonological feature '{name}'"):
            new_feat = factory.Create()
            feature_system.FeaturesOC.Add(new_feat)
            new_feat = IFsClosedFeature(new_feat)

            # Set name + abbreviation in default analysis WS.
            mkstr_name = TsStringUtils.MakeString(name, wsHandle)
            new_feat.Name.set_String(wsHandle, mkstr_name)
            mkstr_abbr = TsStringUtils.MakeString(abbreviation, wsHandle)
            new_feat.Abbreviation.set_String(wsHandle, mkstr_abbr)

            # Verbatim CatalogSourceId for non-PHON: prefixes (and bare ids).
            if catalogSourceId:
                new_feat.CatalogSourceId = catalogSourceId

            return new_feat

    @OperationsMethod
    def SetName(self, feature_or_hvo, name, wsHandle=None):
        """
        Set the name of a phonological feature or value.
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")
        self._ValidateParam(name, "name")

        if not name or not name.strip():
            raise FP_ParameterError("Name cannot be empty")

        obj = self._Resolve(feature_or_hvo, ("FsFeatDefn", "FsSymFeatVal"))
        wsHandle = self.__WSHandle(wsHandle)
        mkstr = TsStringUtils.MakeString(name, wsHandle)

        with self._TransactionCM(f"Set feature name '{name}'"):
            obj.Name.set_String(wsHandle, mkstr)

    @OperationsMethod
    def SetAbbreviation(self, feature_or_hvo, abbrev, wsHandle=None):
        """
        Set the abbreviation of a phonological feature or value.

        For values, the abbreviation is typically ``+`` or ``-``.
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")
        self._ValidateParam(abbrev, "abbrev")

        if not abbrev or not str(abbrev).strip():
            raise FP_ParameterError("Abbreviation cannot be empty")

        obj = self._Resolve(feature_or_hvo, ("FsFeatDefn", "FsSymFeatVal"))
        wsHandle = self.__WSHandle(wsHandle)
        mkstr = TsStringUtils.MakeString(abbrev, wsHandle)

        with self._TransactionCM(f"Set feature abbreviation '{abbrev}'"):
            obj.Abbreviation.set_String(wsHandle, mkstr)

    @OperationsMethod
    def SetDescription(self, feature_or_hvo, description, wsHandle=None):
        """
        Set the description of a phonological feature or value.

        Raises:
            FP_ParameterError: If the object has no Description property.
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")
        self._ValidateParam(description, "description")

        obj = self._Resolve(feature_or_hvo, ("FsFeatDefn", "FsSymFeatVal"))
        if not hasattr(obj, "Description"):
            raise FP_ParameterError(
                "Target object has no Description multistring property."
            )
        wsHandle = self.__WSHandle(wsHandle)
        mkstr = TsStringUtils.MakeString(description, wsHandle)

        with self._TransactionCM("Set feature description"):
            obj.Description.set_String(wsHandle, mkstr)


    @OperationsMethod
    def SetCatalogSourceId(self, feature_or_hvo, catalogSourceId):
        """
        Set the catalog source ID of a phonological feature.

        The value is written verbatim, like the non-``PHON:`` path in
        Create; empty string is allowed (clears the catalog linkage).

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled.
            FP_NullParameterError: If feature_or_hvo or catalogSourceId
                is None.

        Example:
            >>> cons = project.PhonFeatures.Find("consonantal")
            >>> project.PhonFeatures.SetCatalogSourceId(cons, "fPAConsonantal")
            >>> print(project.PhonFeatures.GetCatalogSourceId(cons))
            fPAConsonantal
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")
        self._ValidateParam(catalogSourceId, "catalogSourceId")

        feat = self._Resolve(feature_or_hvo, "FsClosedFeature")

        with self._TransactionCM("Set feature catalog source ID"):
            feat.CatalogSourceId = catalogSourceId

    @OperationsMethod
    def SetGlossAbbreviation(self, feature_or_hvo, abbreviation, wsHandle=None):
        """
        Set the gloss abbreviation of a phonological feature.

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled.
            FP_NullParameterError: If feature_or_hvo or abbreviation
                is None.
            FP_ParameterError: If abbreviation is empty, or the
                closed feature has no GlossAbbreviation property.

        Example:
            >>> cons = project.PhonFeatures.Find("consonantal")
            >>> project.PhonFeatures.SetGlossAbbreviation(cons, "cons")
            >>> print(project.PhonFeatures.GetGlossAbbreviation(cons))
            cons
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")
        self._ValidateParam(abbreviation, "abbreviation")

        if not abbreviation or not str(abbreviation).strip():
            raise FP_ParameterError("Abbreviation cannot be empty")

        feat = self._Resolve(feature_or_hvo, "FsClosedFeature")
        if not hasattr(feat, "GlossAbbreviation"):
            raise FP_ParameterError(
                "Target object has no GlossAbbreviation multistring property."
            )
        wsHandle = self.__WSHandle(wsHandle)
        mkstr = TsStringUtils.MakeString(abbreviation, wsHandle)

        with self._TransactionCM(f"Set feature gloss abbreviation '{abbreviation}'"):
            feat.GlossAbbreviation.set_String(wsHandle, mkstr)

    @OperationsMethod
    def SetRightGlossSep(self, feature_or_hvo, separator, wsHandle=None):
        """
        Set the right gloss separator of a phonological feature.

        Empty string is allowed (clears the separator).

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled.
            FP_NullParameterError: If feature_or_hvo or separator is None.
            FP_ParameterError: If the closed feature has no
                RightGlossSep property.

        Example:
            >>> cons = project.PhonFeatures.Find("consonantal")
            >>> project.PhonFeatures.SetRightGlossSep(cons, ".")
            >>> print(project.PhonFeatures.GetRightGlossSep(cons))
            .
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")
        self._ValidateParam(separator, "separator")

        feat = self._Resolve(feature_or_hvo, "FsClosedFeature")
        if not hasattr(feat, "RightGlossSep"):
            raise FP_ParameterError(
                "Target object has no RightGlossSep multistring property."
            )
        wsHandle = self.__WSHandle(wsHandle)
        mkstr = TsStringUtils.MakeString(separator, wsHandle)

        with self._TransactionCM("Set feature right gloss separator"):
            feat.RightGlossSep.set_String(wsHandle, mkstr)

    @OperationsMethod
    def SetShowInGloss(self, feature_or_hvo, show_in_gloss):
        """
        Set whether a phonological feature is shown in glosses.

        A feature without a ShowInGloss property is a genuine no-op.

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled.
            FP_NullParameterError: If feature_or_hvo or show_in_gloss
                is None.

        Example:
            >>> cons = project.PhonFeatures.Find("consonantal")
            >>> project.PhonFeatures.SetShowInGloss(cons, True)
            >>> print(project.PhonFeatures.GetShowInGloss(cons))
            True
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")
        self._ValidateParam(show_in_gloss, "show_in_gloss")

        feat = self._Resolve(feature_or_hvo, "FsClosedFeature")

        # hasattr guard stays OUTSIDE the bracket: a feature without the
        # property is a genuine no-op and must not open an empty unit of work.
        if hasattr(feat, "ShowInGloss"):
            with self._TransactionCM("Set feature show-in-gloss flag"):
                feat.ShowInGloss = bool(show_in_gloss)

    @OperationsMethod
    def Delete(self, feature_or_hvo):
        """
        Delete a phonological feature.

        Args:
            feature_or_hvo: The IFsClosedFeature, wrapper, or HVO to delete.

        Notes:
            - Per Phase 4 lesson, accepts a wrapped form and unwraps it
              before talking to the LCM collection.
            - Deletion removes the feature from PhFeatureSystemOA.FeaturesOC.
              LCM will cascade-delete its IFsSymFeatVal children and any
              references from IFsClosedValue.FeatureRA.
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")

        feat = self.__Unwrap(self._Resolve(feature_or_hvo, "FsFeatDefn"))
        feature_system = self.project.lp.PhFeatureSystemOA
        if feature_system is not None:
            # Membership by HVO (issue #816). FeaturesOC can yield bare
            # interface views while callers pass cast handles from Object(hvo);
            # Remove with the wrong proxy is a silent no-op on live LCM.
            target_hvo = int(feat.Hvo)
            members = self._Members(feature_system, "FeaturesOC")
            member_to_remove = members.get(target_hvo)
            if member_to_remove is None:
                raise FP_ParameterError(
                    "Feature is not a member of FeaturesOC"
                )
            with self._TransactionCM("Delete phonological feature"):
                members.remove(member_to_remove)

    # ========================================================================
    # WRITE METHODS - VALUE (IFsSymFeatVal under a feature)
    # ========================================================================

    @OperationsMethod
    def CreateValue(self, feature_or_hvo, name, abbreviation, value_marker=None):
        """
        Create a new symbolic value (IFsSymFeatVal) under a closed feature.

        Args:
            feature_or_hvo: The IFsClosedFeature or HVO that owns the value.
            name (str): Value name (e.g. "positive", "negative").
            abbreviation (str): Short abbreviation. For standard binary
                                phonological features, conventionally
                                "+" or "-".
            value_marker (str, optional): Currently informational only --
                                accepted for API symmetry with FW UIs that
                                ask the user to choose +/-, but the abbreviation
                                itself carries the actual marker. Defaults to
                                None (no constraint).

        Returns:
            IFsSymFeatVal: The newly created value.

        Notes:
            - Applies the Phase 2 ownership-ordering rule: factory.Create()
              -> feature.ValuesOC.Add() -> set Name + Abbreviation.
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(feature_or_hvo, "feature_or_hvo")
        self._ValidateParam(name, "name")
        self._ValidateParam(abbreviation, "abbreviation")

        if not name or not name.strip():
            raise FP_ParameterError("Name cannot be empty")
        if not abbreviation or not str(abbreviation).strip():
            raise FP_ParameterError("Abbreviation cannot be empty")

        feature = self.__Unwrap(self._Resolve(feature_or_hvo, "FsClosedFeature"))
        # Cast to IFsClosedFeature so ValuesOC is accessible. Only closed
        # phonological features own ValuesOC; wrong handles must not reach
        # the collection mutator with opaque LCM errors (issue #852).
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

            # value_marker is reserved for a future strict-mode check (e.g.
            # enforce that abbreviation == value_marker when both supplied).
            # Phase 5b deliberately leaves it informational only.
            _ = value_marker

            return new_val

    @OperationsMethod
    def DeleteValue(self, value_or_hvo):
        """
        Delete a phonological feature value.

        Removes the value from its owning feature's ValuesOC.
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(value_or_hvo, "value_or_hvo")

        val = self.__Unwrap(self._Resolve(value_or_hvo, "FsSymFeatVal"))
        owner = val.Owner
        if owner is not None:
            # ValuesOC is declared on IFsClosedFeature; cast so pythonnet
            # surfaces the typed collection accessor. Only invalid-owner cast
            # failures are swallowed (issue #844); membership errors must raise.
            try:
                feat = IFsClosedFeature(owner)
            except (AttributeError, System.InvalidCastException):
                return

            # Membership by HVO (issue #816); same proxy gap as Delete().
            target_hvo = int(val.Hvo)
            members = self._Members(feat, "ValuesOC")
            member_to_remove = members.get(target_hvo)
            if member_to_remove is None:
                raise FP_ParameterError(
                    "Value is not a member of ValuesOC"
                )
            with self._TransactionCM("Delete feature value"):
                members.remove(member_to_remove)

    # ========================================================================
    # COMPOSE - FsFeatStruc
    # ========================================================================

    @OperationsMethod
    def MakeFeatStruc(self, specs, owner=None, slot=None):
        """
        Build an IFsFeatStruc populated from user-facing specs.

        Thin call-through to ``BaseOperations._MakeFeatStruc`` (spec
        ``feature-structure-sync-gap``, contract C3; closes issue #256).
        The two previously byte-identical-except-for-the-owner-check
        bodies here and in ``InflectionFeatureOperations.MakeFeatStruc``
        are now ONE generalized implementation, resolved via T2's
        ``ClassName``-driven ``_ResolveFeatureStrucOwner`` instead of the
        ``hasattr(owner, "FeaturesOA")`` gate. See
        ``BaseOperations._MakeFeatStruc`` for the full contract (both
        accepted ``specs`` shapes, ``slot=`` disambiguation, per-operand
        resolution, and the Raises list).

        Args:
            specs: Recursive dict (canonical) OR a flat list of
                ``(feature, value)`` tuples (legacy, supported
                indefinitely). See ``BaseOperations._MakeFeatStruc``.
            owner: LCM object that owns the struct via its C1-resolved
                owning property. **Required** -- ``owner=None`` always
                raises (issue #28). Phonemes and natural classes both
                use ``FeaturesOA``, resolved the same way as every other
                owner in the C1 table.
            slot: Disambiguates an owner with more than one
                feature-structure-owning property. Ignored for
                single-property owners (phonemes/natural classes always
                are). See ``BaseOperations._ResolveFeatureStrucOwner``.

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
    def DescribeFeatStruc(self, fs_or_owner, slot=None):
        """
        Render a feature structure as a short human-readable string
        (READ-ONLY, display only).

        The phonological sibling of
        ``InflectionFeatureOperations.DescribeFeatStruc`` -- same
        contract, mirrored exactly. ``project.PhonFeatures.GetSyncableProperties``
        returns GUID-keyed specs so they round-trip safely through
        ``MakeFeatStruc``; this method turns such a spec -- or a live
        ``IFsFeatStruc`` -- into abbreviated bracket notation, e.g.
        ``"[cons: +; voice: -]"``, with complex values nested:
        ``"[manner: [nasal: +]]"``.

        Args:
            fs_or_owner: Any of:

                - a spec dict as returned by the feature getters
                  (``{featGuid: valGuid | {...}}``); keys/values may also
                  be HVOs, LCM objects or wrappers, as ``MakeFeatStruc``
                  accepts;
                - the C4 sync dict produced for ``GetSyncableProperties``
                  (``{"TypeGuid": ..., "specs": {...}}``);
                - an ``IFsFeatStruc`` (object, HVO or wrapper);
                - an object that owns a feature structure (a phoneme,
                  a natural class, ...), read via its owning property
                  (``FeaturesOA`` for phonology owners);
                - ``None``.
            slot: Only for an owner with two feature-structure properties
                (none exist in the phonology domain -- phonemes and
                natural classes are single-property ``FeaturesOA``
                owners). Ignored otherwise.

        Returns:
            str: ``""`` for ``None`` (or an owner whose feature structure
            is null); ``"[]"`` for an empty structure; otherwise
            ``"[feat: val; ...]"``. Each feature and value is labelled by
            its analysis abbreviation, falling back to its name, falling
            back to the raw key when neither is set or the GUID/HVO no
            longer resolves.

        Raises:
            FP_ParameterError: If ``fs_or_owner`` is not one of the shapes
                above, or is an owner whose ``ClassName`` does not own a
                feature structure (or needs ``slot=`` and none was given).

        Example:
            >>> phoneme = project.Phonemes.Find("/p/")
            >>> print(project.PhonFeatures.DescribeFeatStruc(phoneme))
            [cons: +; voice: -]
            >>> struct = phoneme.FeaturesOA
            >>> project.PhonFeatures.DescribeFeatStruc(struct)
            '[cons: +; voice: -]'

        Notes:
            - Display only. Abbreviations can be renamed or collide, so the
              result is NOT valid ``MakeFeatStruc`` input -- keep the GUID
              spec for round-trips.
            - Features appear in the spec's own order (for an
              ``IFsFeatStruc``, the ``FeatureSpecsOC`` order LCM returns).
            - A complex feature literally named ``specs`` keeps its
              label and nesting; only the C4 envelope (``TypeGuid``
              plus ``specs``) is unwrapped.
            - Only closed and complex values are shown; disjunctions and
              malformed specs are skipped.
            - Closes issue #578.

        See Also:
            MakeFeatStruc, GetFeatureSpecs
        """
        if fs_or_owner is None:
            return ""

        if isinstance(fs_or_owner, dict):
            spec = fs_or_owner
        else:
            # Pre-check wrong-type scalars so this method-specific message
            # wins over the resolver's generic one (issue #618).
            if is_non_lcm_value(fs_or_owner):
                raise FP_ParameterError(
                    f"DescribeFeatStruc: expected a spec dict, an "
                    f"IFsFeatStruc or a feature-structure owner; got "
                    f"{type(fs_or_owner).__name__}."
                )
            obj = self._Resolve(fs_or_owner, "CmObject")
            if not hasattr(obj, "ClassName"):
                raise FP_ParameterError(
                    f"DescribeFeatStruc: expected a spec dict, an "
                    f"IFsFeatStruc or a feature-structure owner; got "
                    f"{type(fs_or_owner).__name__}."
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

    @OperationsMethod
    def GetFeatureSpecs(self, fs_or_owner):
        """
        Get the resolved (feature, value) object pairs of a feature
        structure (READ-ONLY).

        The object-returning companion to ``DescribeFeatStruc``: where
        that method renders a display string, this one returns the
        ``IFsClosedFeature`` / ``IFsSymFeatVal`` objects themselves, for
        callers that need to sort or dedupe by abbreviation (as the
        phoneme-feature-uniqueness recipe does) rather than read a
        rendered string.

        Args:
            fs_or_owner: Any of:

                - an ``IFsFeatStruc`` (object, HVO or wrapper);
                - an object that owns a feature structure (a phoneme,
                  a natural class, ...), read via its owning property
                  (``FeaturesOA`` for phonology owners);
                - ``None``.

        Returns:
            list[tuple[IFsClosedFeature, IFsSymFeatVal]]: The resolved
            pairs, in ``FeatureSpecsOC`` order. ``[]`` for ``None`` or an
            owner whose feature structure is null. Specs that are not
            ``IFsClosedValue`` entries (complex values, disjunctions) and
            malformed specs (null ``FeatureRA``/``ValueRA``) are skipped.

        Raises:
            FP_ParameterError: If ``fs_or_owner`` is a spec dict (dicts
                have no live objects to resolve -- use ``MakeFeatStruc``
                first), or is not an ``IFsFeatStruc`` or a
                feature-structure owner.

        Example:
            >>> phoneme = project.Phonemes.Find("/p/")
            >>> specs = project.PhonFeatures.GetFeatureSpecs(phoneme)
            >>> for feature, value in specs:
            ...     abbr = project.PhonFeatures.GetAbbreviation(feature)
            ...     print(f"{abbr}: {value.Abbreviation.BestAnalysisAlternative.Text}")
            cons: +
            voice: -

        Notes:
            - READ-ONLY: the returned objects are live LCM references;
              mutate them through ``MakeFeatStruc``, not by editing the
              struct's specs directly.
            - Closes issue #578.

        See Also:
            DescribeFeatStruc, MakeFeatStruc
        """
        if fs_or_owner is None:
            return []

        if isinstance(fs_or_owner, dict):
            raise FP_ParameterError(
                "GetFeatureSpecs: expected an IFsFeatStruc or a "
                "feature-structure owner; got a spec dict. Build the "
                "struct with MakeFeatStruc first."
            )

        if is_non_lcm_value(fs_or_owner):
            # Method-specific message wins over the resolver's (issue #618).
            raise FP_ParameterError(
                f"GetFeatureSpecs: expected an IFsFeatStruc or a "
                f"feature-structure owner; got "
                f"{type(fs_or_owner).__name__}."
            )
        obj = self._Resolve(fs_or_owner, "CmObject")
        if not hasattr(obj, "ClassName"):
            raise FP_ParameterError(
                f"GetFeatureSpecs: expected an IFsFeatStruc or a "
                f"feature-structure owner; got "
                f"{type(fs_or_owner).__name__}."
            )
        if obj.ClassName == "FsFeatStruc":
            struct = obj
        else:
            concrete_owner, prop_name = self._ResolveFeatureStrucOwner(
                obj, slot=None
            )
            struct = getattr(concrete_owner, prop_name)

        if struct is None:
            return []

        pairs = []
        for spec in struct.FeatureSpecsOC:
            if getattr(spec, "ClassName", None) != "FsClosedValue":
                continue
            closed = IFsClosedValue(spec)
            feature = (
                IFsClosedFeature(closed.FeatureRA)
                if closed.FeatureRA is not None
                else None
            )
            value = (
                IFsSymFeatVal(closed.ValueRA)
                if closed.ValueRA is not None
                else None
            )
            if feature is None or value is None:
                continue
            pairs.append((feature, value))
        return pairs

    # Keys of the C4 sync envelope: ``_GetFeatureStruc`` emits exactly
    # ``{"TypeGuid", "specs"}`` at the top level, plus ``"Guid"`` on
    # nested levels. A bare feature spec is a mapping of feature
    # operands to values, and a complex feature may itself be named
    # ``"specs"`` -- so the ``"specs"`` member alone cannot mark the
    # envelope. Mirrors InflectionFeatureOperations.__IsC4Envelope.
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

    # ========================================================================
    # SYNC INTEGRATION METHODS
    # ========================================================================
    #
    # Symmetric with the 8 Grammar Operations subclasses that support
    # property-level cross-project transfer (GramTrans). Unlike the flat
    # POS / InflectionClass cases, an IFsClosedFeature OWNS its symbolic
    # values (ValuesOC -> IFsSymFeatVal). GetSyncableProperties therefore
    # surfaces each value with its own GUID + Name/Abbreviation/Description
    # so ApplySyncableProperties can co-create them GUID-aligned; a synced
    # feature would otherwise be an empty shell and per-phoneme FeaturesOA
    # specs could not be rewired against it (issue #222).

    @OperationsMethod
    def GetSyncableProperties(self, item, include_stored_inactive=False):
        """
        Get dictionary of syncable properties for cross-project sync.

        Args:
            item: The IFsClosedFeature object, wrapper, or HVO.

        Returns:
            dict: Property names mapped to values. Shapes emitted:

            - ``Name`` / ``Abbreviation`` / ``Description``:
              ``{ws_id: text}`` multistring dicts (non-empty alts only).
            - ``CatalogSourceId``: plain ``str`` provenance tag, when set.
            - ``GlossAbbreviation`` / ``RightGlossSep``: ``{ws_id: text}``
              multistring dicts (IMultiUnicode; issue #876).
            - ``ShowInGloss``: ``bool`` scalar (issue #876).
            - ``Values``: a list of dicts, one per owned ``IFsSymFeatVal``,
              each ``{"Guid": str, "Name": {...}, "Abbreviation": {...},
              "Description": {...}}``. The per-value ``Guid`` is preserved
              so a downstream GUID-aligned create rebuilds the value on the
              target side.

        Notes:
            - Does not include the feature's own GUID/HVO (identity is
              managed by the caller / match strategy).
            - Value string reads are guarded so a single malformed alt
              never aborts the whole extraction (issue #222).
        """
        resolved = self.__Unwrap(self._Resolve(item, "FsClosedFeature"))
        # Cast to IFsClosedFeature before scalar/value reads. Only closed
        # phonological features own ValuesOC; wrong handles must not reach
        # ValuesOC iteration with opaque LCM errors (issue #860; cf.
        # ApplySyncableProperties #854 / CreateValue #852).
        try:
            feat = IFsClosedFeature(resolved)
        except (AttributeError, System.InvalidCastException):
            raise FP_ParameterError(
                "GetSyncableProperties requires an IFsClosedFeature; complex "
                "features do not have a ValuesOC collection."
            )
        all_ws = {ws.Id: ws.Handle for ws in self._WritingSystemsForSyncExport(include_stored_inactive)}

        props = {}
        for prop_name in ("Name", "Abbreviation", "Description"):
            ws_values = self.__ReadMultiString(feat, prop_name, all_ws)
            if ws_values:
                props[prop_name] = ws_values

        # CatalogSourceId is a plain-string provenance tag; carry it so the
        # target feature keeps its catalog linkage. The base apply loop
        # handles the str shape via setattr.
        csid = getattr(feat, "CatalogSourceId", None)
        if csid:
            props["CatalogSourceId"] = str(csid)

        # Gloss interlinear metadata (IFsClosedFeature; issue #876 / #826).
        for prop_name in ("GlossAbbreviation", "RightGlossSep"):
            ws_values = self.__ReadMultiString(feat, prop_name, all_ws)
            if ws_values:
                props[prop_name] = ws_values

        if hasattr(feat, "ShowInGloss"):
            props["ShowInGloss"] = bool(feat.ShowInGloss)

        # Owned symbolic values. Each carries its own GUID for GUID-aligned
        # co-create on the target side.
        values = []
        for raw in feat.ValuesOC:
            val = IFsSymFeatVal(raw)
            value_dict = {"Guid": str(val.Guid)}
            for prop_name in ("Name", "Abbreviation", "Description"):
                ws_values = self.__ReadMultiString(val, prop_name, all_ws)
                if ws_values:
                    value_dict[prop_name] = ws_values
            values.append(value_dict)
        if values:
            props["Values"] = values

        return props

    @OperationsMethod
    def ApplySyncableProperties(self, item, props, ws_map=None, fill_gaps=False):
        """
        Apply syncable properties (from GetSyncableProperties) onto a feature.

        Handles the feature's own multistring / CatalogSourceId fields via
        the BaseOperations loop, then co-creates the owned ``Values``
        (IFsSymFeatVal) GUID-aligned so the synced feature is not left an
        empty shell (issue #222).

        Args:
            item: Target IFsClosedFeature (already created + owned +
                GUID-assigned by the caller).
            props: dict produced by GetSyncableProperties.
            ws_map: Optional source->target writing-system Id mapping.
            fill_gaps: If True, only fill empty target alts / add missing
                values; never overwrite existing target data.

        Notes:
            - Value identity is by GUID: an existing value with the same
              GUID is updated in place; a missing one is created with that
              GUID via the IFsSymFeatVal factory (Create(guid, feature),
              falling back to Create(guid)+Add).
            - Must run inside the caller's unit of work (same contract as
              the base implementation, which sets strings without opening
              its own transaction).
        """
        if item is None:
            raise FP_ParameterError("ApplySyncableProperties: item is None")
        if not isinstance(props, dict):
            raise FP_ParameterError(
                f"ApplySyncableProperties: props must be a dict, got "
                f"{type(props).__name__}"
            )

        # Resolve once so an HVO or wrapper input is handled uniformly by the
        # base loop and the value co-create below.
        resolved = self.__Unwrap(self._Resolve(item, "FsClosedFeature"))
        # Cast to IFsClosedFeature before value sync. Only closed phonological
        # features own ValuesOC; wrong handles must not reach __ApplyValues with
        # opaque LCM errors (issue #854; cf. CreateValue #852 / inflection #850).
        try:
            feature = IFsClosedFeature(resolved)
        except (AttributeError, System.InvalidCastException):
            raise FP_ParameterError(
                "ApplySyncableProperties requires an IFsClosedFeature; complex "
                "features do not have a ValuesOC collection."
            )

        # Feature-level scalar/multistring fields via the base loop.
        values = props.get("Values")
        scalar_props = {k: v for k, v in props.items() if k != "Values"}
        super().ApplySyncableProperties(
            feature, scalar_props, ws_map, fill_gaps=fill_gaps
        )

        if values:
            self.__ApplyValues(feature, values, ws_map, fill_gaps)

    def __ApplyValues(self, item, values, ws_map, fill_gaps):
        """
        Co-create / update the IFsSymFeatVal children of a feature from a
        list of value dicts emitted by GetSyncableProperties.
        """
        resolved = self.__Unwrap(self._Resolve(item, "FsClosedFeature"))
        # Cast to IFsClosedFeature before ValuesOC enumeration. Only closed
        # phonological features own ValuesOC; wrong handles must not reach
        # the GUID index with opaque LCM errors (issue #870; cf.
        # ApplySyncableProperties #854 / GetSyncableProperties #860).
        try:
            feature = IFsClosedFeature(resolved)
        except (AttributeError, System.InvalidCastException):
            raise FP_ParameterError(
                "__ApplyValues requires an IFsClosedFeature; complex "
                "features do not have a ValuesOC collection."
            )
        existing_by_guid = {
            str(v.Guid).lower(): IFsSymFeatVal(v) for v in feature.ValuesOC
        }

        for value_dict in values:
            if not isinstance(value_dict, dict):
                continue
            # Distinguish "key absent, mint a GUID" from "key present but empty",
            # which would silently fabricate identity (issue #336, lex-lead ruling).
            if "Guid" in value_dict and value_dict["Guid"] == "":
                raise FP_ParameterError(
                    "Empty 'Guid' in props; omit the key to mint a new GUID, "
                    "or supply a well-formed GUID string."
                )
            guid_str = value_dict.get("Guid")
            val = None
            if guid_str:
                val = existing_by_guid.get(guid_str.lower())
            if val is None:
                val = self.__CreateValueWithGuid(feature, guid_str)
                if guid_str:
                    existing_by_guid[guid_str.lower()] = val

            # Apply the value's own multistrings through the base loop.
            sub_props = {
                k: value_dict[k]
                for k in ("Name", "Abbreviation", "Description")
                if k in value_dict
            }
            if sub_props:
                super().ApplySyncableProperties(
                    val, sub_props, ws_map, fill_gaps=fill_gaps
                )

    def __CreateValueWithGuid(self, feature, guid_str):
        """
        Create an IFsSymFeatVal under ``feature`` preserving ``guid_str``.

        Mirrors the catalog-import value creation (Path A 2-arg factory
        overload, Path B Create(Guid)+Add). Falls back to a random-GUID
        create only if no GUID was supplied or both GUID paths fail, so a
        value is never silently dropped.
        """
        factory = self.project.project.ServiceLocator.GetService(
            IFsSymFeatValFactory
        )

        # Every exit path creates a value, so the whole Path A / Path B /
        # last-resort chain is one unit: a Path-B create whose Add then fails
        # must not leave a free-floating value behind.
        with self._TransactionCM("Create feature value"):
            new_val = None
            if guid_str == "":
                raise FP_ParameterError(
                    "Empty 'Guid' in props; omit the key to mint a new GUID, "
                    "or supply a well-formed GUID string."
                )
            if guid_str:
                try:
                    guid = System.Guid(guid_str)
                except (System.FormatException, System.ArgumentNullException) as e:
                    raise FP_ParameterError(
                        f"Invalid Guid value '{guid_str}' in props; "
                        f"'Guid' must be a well-formed GUID string."
                    ) from e
                # Path A: 2-arg factory overload if pythonnet exposes it.
                try:
                    new_val = factory.Create(guid, feature)
                except Exception:
                    new_val = None
                if new_val is None:
                    # Path B: implementation-side Create(Guid) then Add().
                    concrete_factory = concrete(factory)
                    try:
                        new_val = concrete_factory.Create(guid)
                        feature.ValuesOC.Add(new_val)
                    except Exception:
                        new_val = None

            if new_val is None:
                # Last resort: random GUID (no canonical GUID available or both
                # aligned-create paths failed). Ownership-first as elsewhere.
                new_val = factory.Create()
                feature.ValuesOC.Add(new_val)

            return IFsSymFeatVal(new_val)

    def __ReadMultiString(self, obj, prop_name, all_ws):
        """
        Read a multistring property into a ``{ws_id: text}`` dict, guarding
        each per-WS read so one malformed alt cannot abort extraction.

        Returns None when the property is absent, empty, or not a
        multistring. Feature / value Name/Abbreviation/Description are all
        IMultiUnicode, so the scalar branch is defensive only.
        """
        if not hasattr(obj, prop_name):
            return None
        prop_obj = getattr(obj, prop_name)
        if prop_obj is None:
            return None

        ws_values = {}
        if hasattr(prop_obj, "get_String"):
            for ws_id, ws_handle in all_ws.items():
                try:
                    text = ITsString(prop_obj.get_String(ws_handle)).Text
                except Exception:
                    continue
                if text:
                    ws_values[ws_id] = text
        return ws_values or None

    # ========================================================================
    # CATALOG (eticGlossList) IMPORT METHODS
    # ========================================================================
    #
    # The public API (ImportCatalog / CreateFromCatalog /
    # FixGuidsAgainstCatalog) and the catalog-walking helpers live on
    # CatalogBackedMixin (extracted in Phase 5c). The hooks below tell
    # the mixin how to talk to the PhonFeats-specific LCM types
    # (IFsClosedFeature + its IFsSymFeatVal value children).
    #
    # Phase 2 ownership-ordering lesson applies: the mixin attaches via
    # the 2-arg factory overload (feature placed into FeaturesOC at
    # creation) THEN sets the multistring properties; never sets
    # properties on a free-floating feature.

    # --- CatalogBackedMixin hooks --------------------------------------

    def _get_root_list(self):
        """Return the top-level owner (PhFeatureSystemOA)."""
        return self.project.lp.PhFeatureSystemOA

    def _get_factory(self):
        """Resolve the IFsClosedFeature factory for the mixin's Path B."""
        return self.project.project.ServiceLocator.GetService(
            IFsClosedFeatureFactory
        )

    def _factory_create_attached(self, guid, parent_obj):
        """
        Path A: try the 2-arg factory overload. For features, parent_obj
        is always None (features are flat, owned directly by
        PhFeatureSystemOA.FeaturesOC), so we always pass the feature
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
            with self._TransactionCM("Create phonological feature from catalog"):
                return factory.Create(guid, feature_system)
        except Exception:
            return None

    def _path_b_attach(self, new_obj, parent_obj):
        """
        Path B fallback: attach a free-floating feature to
        PhFeatureSystemOA.FeaturesOC. parent_obj is ignored (always None
        for top-level features).
        """
        # Joins the mixin's catalog bracket per B1.
        with self._TransactionCM("Attach phonological feature from catalog"):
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
        Yield each IFsClosedFeature in PhFeatureSystemOA. Features are
        flat (no hierarchy among themselves), so this is a single-level
        walk. Value children are NOT included here -- value idempotency
        is checked per-feature in _handle_entry_children.
        """
        feature_system = self.project.lp.PhFeatureSystemOA
        if feature_system is None:
            return
        for raw in feature_system.FeaturesOC:
            yield IFsClosedFeature(raw)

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
        # phonological features own ValuesOC; wrong handles must not reach the
        # collection read with opaque LCM errors (issue #864; cf. inflection
        # _handle_entry_children #862 / _CreateValueFromEntry #856).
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
    # parent shape). Keeping it here keeps the mixin simpler.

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
        # phonological features own ValuesOC; wrong handles must not reach Add
        # with opaque LCM errors (issue #856; cf. CreateValue #852 / sync #854).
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

            # Per-WS strings (abbreviation is the +/- marker; term is the
            # positive/negative name).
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
                f"Phonological feature for catalog id {catalogSourceId!r} "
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
        objects pass through. Mirrors the Phase 4 wrapper-aware pattern.
        """
        # Wrapper classes expose ._obj to the underlying LCM object.
        if hasattr(obj, "_obj") and not hasattr(obj, "Hvo"):
            return obj._obj
        if hasattr(obj, "_obj") and hasattr(obj._obj, "Hvo"):
            # Both shapes: wrapper that proxies .Hvo. Prefer the inner LCM obj.
            return obj._obj
        return obj

    def __WSHandle(self, wsHandle):
        """
        Get writing system handle, defaulting to analysis WS.
        """
        if wsHandle is None:
            return self.project.project.DefaultAnalWs
        return self.project._FLExProject__WSHandle(
            wsHandle, self.project.project.DefaultAnalWs
        )
