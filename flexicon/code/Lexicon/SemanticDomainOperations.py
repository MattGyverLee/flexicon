#
#   SemanticDomainOperations.py
#
#   Class: SemanticDomainOperations
#          Semantic domain operations for FieldWorks Language Explorer
#          projects via SIL Language and Culture Model (LCM) API.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2025
#

# Import BaseOperations parent class
from ..BaseOperations import (
    BaseOperations,
    OperationsMethod,
    _resolve_ws_handle,
    wrap_enumerable,
)
from ..Shared.string_utils import normalize_match_key, best_analysis_text
from ..Shared.catalog_backed import _LCMNativeCatalogImportMixin

# Import FLEx LCM types
from SIL.LCModel import (
    ICmSemanticDomain,
    ICmSemanticDomainFactory,
    ICmDomainQFactory,
    ILexSenseRepository,
)
from SIL.LCModel.Core.KernelInterfaces import ITsString
from SIL.LCModel.Core.Text import TsStringUtils

# Import flexlibs exceptions
from ..FLExProject import (
    FP_ParameterError,
)
from ..Shared.object_resolution import concrete


class SemanticDomainOperations(BaseOperations, _LCMNativeCatalogImportMixin):
    """
    This class provides operations for managing semantic domains in a
    FieldWorks project.

    Semantic domains are hierarchical categorizations of word meanings used
    to organize the lexicon semantically. Most projects use predefined domain
    lists (e.g., from SIL), but custom domains can also be created.

    This class should be accessed via FLExProject.SemanticDomains property.

    Usage::

        from flexicon import FLExProject

        project = FLExProject()
        project.OpenProject("my project", writeEnabled=True)

        # Get all semantic domains (flat list)
        for domain in project.SemanticDomains.GetAll():
            number = project.SemanticDomains.GetNumber(domain)
            name = project.SemanticDomains.GetName(domain)
            print(f"{number} - {name}")

        # Find a specific domain by number
        domain = project.SemanticDomains.Find("7.2.1")
        if domain:
            name = project.SemanticDomains.GetName(domain)
            desc = project.SemanticDomains.GetDescription(domain)
            print(f"{name}: {desc}")

        # Get all senses in a domain
        senses = project.SemanticDomains.GetSensesInDomain(domain)
        print(f"Found {len(senses)} senses in this domain")

        project.CloseProject()
    """

    # ---- _LCMNativeCatalogImportMixin configuration -------------------
    # SemDom ships as LCM-native XML in <FWCodeDir>/Templates/SemDom.xml;
    # ImportCatalog delegates to XmlList.ImportList via the mixin's
    # _import_lcm_native_catalog helper. See catalog_backed.py.
    CATALOG_FILE = "SemDom.xml"
    CATALOG_SUBDIR = "Templates"
    LCM_FIELD_NAME = "SemanticDomainList"
    LANG_PROJECT_LIST_ATTR = "SemanticDomainListOA"
    DOMAIN_ITEM_LABEL_SINGULAR = "domain"
    DOMAIN_ITEM_LABEL_PLURAL = "domains"

    def __init__(self, project):
        """
        Initialize SemanticDomainOperations with a FLExProject instance.

        Args:
            project: The FLExProject instance to operate on.
        """
        super().__init__(project)

    # --- Core Read Operations ---

    @wrap_enumerable
    @OperationsMethod
    def GetAll(self, recursive=True, **kwargs):
        """
        Get all semantic domains in the project.

        Args:
            recursive (bool): If True (default), returns every domain in the
                hierarchy (depth-first, parents before children). If False,
                returns only top-level domains and the caller must descend
                via GetSubdomains.

        Returns:
            list[ICmSemanticDomain]: All semantic domains.

        Example:
            >>> for domain in project.SemanticDomains.GetAll():
            ...     print(project.SemanticDomains.GetNumber(domain),
            ...           project.SemanticDomains.GetName(domain))
            1 - Universe, creation
            1.1 - Sky
            1.1.1 - Sun
            ...

            >>> # Top-level only
            >>> for domain in project.SemanticDomains.GetAll(recursive=False):
            ...     print(project.SemanticDomains.GetName(domain))

        See Also:
            Find, FindByName, GetSubdomains
        """
        self._RejectLegacyKwargs(kwargs, {
            "flat": ("recursive", "semantics inverted: flat=True is now recursive=True"),
        })
        domain_list = self.project.lp.SemanticDomainListOA
        if not domain_list:
            return []

        if not recursive:
            # Top-level only. UnpackNestedPossibilityList(flat=False) yields
            # nested Python lists interleaved with items, so it must not be
            # used here (issue #603).
            return [concrete(item) for item in domain_list.PossibilitiesOS]

        return list(self.project.UnpackNestedPossibilityList(
            domain_list.PossibilitiesOS, ICmSemanticDomain, True))

    @OperationsMethod
    def Find(self, number):
        """
        Find a semantic domain by its number.

        Args:
            number (str): The domain number to search for (e.g., "3.5.1.1").

        Returns:
            ICmSemanticDomain or None: The domain object if found, None otherwise.

        Raises:
            Exception: If number is None.

        Example:
            >>> # Find a specific domain
            >>> domain = project.SemanticDomains.Find("7.2.1")
            >>> if domain:
            ...     name = project.SemanticDomains.GetName(domain)
            ...     print(f"Found: {name}")
            Found: Walk

            >>> # Try to find non-existent domain
            >>> missing = project.SemanticDomains.Find("999.999")
            >>> print(missing)
            None

        Notes:
            - Number format is hierarchical (e.g., "1.2.3.4")
            - Search is exact match on the abbreviation field
            - Returns first match only (should be unique)
            - Returns None if not found (doesn't raise exception)
            - Number comparison is string-based, not numeric

        See Also:
            FindByName, Exists, GetNumber
        """
        self._ValidateParam(number, "number")

        if not number or not number.strip():
            return None

        number = number.strip()

        # Search through all domains (flat)
        for domain in self.GetAll():
            domain_num = self.GetNumber(domain)
            if domain_num == number:
                return domain

        return None

    @OperationsMethod
    def FindByName(self, name, wsHandle=None):
        """
        Find a semantic domain by its name.

        Args:
            name (str): The domain name to search for (case-insensitive).
            wsHandle: Optional writing system (handle or language tag). When
                given, only the name stored in that writing system is
                compared. When omitted, the name is matched against the
                best analysis alternative first and then against every
                current analysis writing system (see Notes).

        Returns:
            ICmSemanticDomain or None: The domain object if found, None otherwise.

        Raises:
            Exception: If name is None.

        Example:
            >>> # Find by English name
            >>> domain = project.SemanticDomains.FindByName("Walk")
            >>> if domain:
            ...     number = project.SemanticDomains.GetNumber(domain)
            ...     print(f"Domain number: {number}")
            Domain number: 7.2.1

            >>> # Case-insensitive search
            >>> domain = project.SemanticDomains.FindByName("walk")
            >>> print(domain is not None)
            True

        Notes:
            - Search is case-insensitive
            - With no ``wsHandle``, a domain matches if its name in the
              best analysis alternative OR in any current analysis writing
              system equals the search text. Canonical-catalog names are
              often populated only in English, so matching on the default
              analysis WS alone misses them when that WS is, say,
              Portuguese (issue #604; same treatment #183 gave Find).
            - Returns first match only
            - Returns None if not found (doesn't raise exception)
            - For vernacular or other-language searches pass ``wsHandle``

        See Also:
            Find, Exists, GetName
        """
        self._ValidateParam(name, "name")

        if not name or not name.strip():
            return None

        target = normalize_match_key(name, casefold=True).strip()

        explicit_ws = None
        if wsHandle is not None:
            explicit_ws = self.__WSHandle(wsHandle)

        # Search through all domains
        for domain in self.GetAll():
            if explicit_ws is not None:
                candidates = [ITsString(domain.Name.get_String(explicit_ws)).Text]
            else:
                candidates = self.__NameCandidates(domain)
            for candidate in candidates:
                if not candidate:
                    continue
                if normalize_match_key(candidate, casefold=True).strip() == target:
                    return domain

        return None

    @OperationsMethod
    def Exists(self, number):
        """
        Check if a semantic domain with the given number exists.

        Args:
            number (str): The domain number to check (e.g., "3.5.1.1").

        Returns:
            bool: True if domain exists, False otherwise.

        Raises:
            Exception: If number is None.

        Example:
            >>> if project.SemanticDomains.Exists("7.2.1"):
            ...     print("Walk domain exists")
            Walk domain exists

            >>> if not project.SemanticDomains.Exists("999.999"):
            ...     print("Custom domain 999.999 does not exist")
            Custom domain 999.999 does not exist

        Notes:
            - Returns False for empty or whitespace-only numbers
            - More efficient than Find() when you only need existence check
            - Use Find() if you need the actual domain object

        See Also:
            Find, FindByName
        """
        self._ValidateParam(number, "number")

        return self.Find(number) is not None

    # --- Domain Properties ---

    @OperationsMethod
    def GetName(self, domain_or_hvo, wsHandle=None):
        """
        Get the name of a semantic domain.

        Args:
            domain_or_hvo: The ICmSemanticDomain object or HVO.
            wsHandle: Optional writing system handle. When omitted, the
                best analysis alternative is returned (see Notes).

        Returns:
            str: The domain name, or empty string if not set.

        Raises:
            Exception: If domain_or_hvo is None.

        Example:
            >>> domain = project.SemanticDomains.Find("7.2.1")
            >>> name = project.SemanticDomains.GetName(domain)
            >>> print(name)
            Walk

            >>> # Get name in a specific writing system
            >>> name_fr = project.SemanticDomains.GetName(domain,
            ...                                            project.WSHandle('fr'))
            >>> print(name_fr)
            Marcher

        Notes:
            - With an explicit ``wsHandle`` returns exactly that writing
              system's text (empty string if not set there)
            - With no ``wsHandle`` resolves via BestAnalysisAlternative, so
              names populated only in a non-default analysis WS (e.g. the
              English-only canonical catalog on a Portuguese-analysis
              project) are still returned (issue #604)
            - Names are typically set in multiple writing systems

        See Also:
            SetName, GetDescription, GetAbbreviation
        """
        self._ValidateParam(domain_or_hvo, "domain_or_hvo")

        domain = self._Resolve(domain_or_hvo, "CmSemanticDomain")
        if wsHandle is None:
            return best_analysis_text(domain.Name)

        wsHandle = self.__WSHandle(wsHandle)
        name = ITsString(domain.Name.get_String(wsHandle)).Text
        return name or ""

    @OperationsMethod
    def SetName(self, domain_or_hvo, name, wsHandle=None):
        """
        Set the name of a semantic domain.

        Args:
            domain_or_hvo: The ICmSemanticDomain object or HVO.
            name (str): The new name.
            wsHandle: Optional writing system handle. Writes always target
                one explicit alternative: when omitted this is the
                project's default analysis WS. Pass ``wsHandle`` to write
                a different alternative (e.g. the English catalog name).

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If domain_or_hvo or name is None.

        Notes:
            - GetName() without a ``wsHandle`` reads the best analysis
              alternative, which prefers the default analysis WS, so a
              default-WS write is read back by the default GetName().

        Example:
            >>> domain = project.SemanticDomains.Find("900.1")  # custom domain
            >>> project.SemanticDomains.SetName(domain, "Custom Category")
            >>> print(project.SemanticDomains.GetName(domain))
            Custom Category

        Warning:
            - Modifying standard semantic domains (e.g., SIL domains) may
              cause compatibility issues with other projects
            - Consider creating custom domains instead of modifying standard ones

        See Also:
            GetName, Create
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(domain_or_hvo, "domain_or_hvo")
        self._ValidateParam(name, "name")

        domain = self._Resolve(domain_or_hvo, "CmSemanticDomain")
        wsHandle = self.__WSHandle(wsHandle)

        mkstr = TsStringUtils.MakeString(name, wsHandle)

        with self._TransactionCM(f"Set semantic domain name '{name}'"):
            domain.Name.set_String(wsHandle, mkstr)

    @OperationsMethod
    def GetDescription(self, domain_or_hvo, wsHandle=None):
        """
        Get the description of a semantic domain.

        Args:
            domain_or_hvo: The ICmSemanticDomain object or HVO.
            wsHandle: Optional writing system handle. When omitted, the best analysis
                alternative is returned (issue #604).

        Returns:
            str: The domain description, or empty string if not set.

        Raises:
            FP_NullParameterError: If domain_or_hvo is None.

        Example:
            >>> domain = project.SemanticDomains.Find("7.2.1")
            >>> desc = project.SemanticDomains.GetDescription(domain)
            >>> print(desc)
            Use this domain for words related to walking.

        Notes:
            - Description provides guidance on domain usage
            - Often includes examples of words that belong in the domain
            - Returns empty string if not set in specified writing system
            - Descriptions can be quite lengthy

        See Also:
            SetDescription, GetName, GetQuestions
        """
        self._ValidateParam(domain_or_hvo, "domain_or_hvo")

        domain = self._Resolve(domain_or_hvo, "CmSemanticDomain")

        # No explicit WS: best analysis alternative (issue #604).
        if wsHandle is None:
            return best_analysis_text(domain.Description)

        wsHandle = self.__WSHandle(wsHandle)
        # Description is a MultiString
        desc = ITsString(domain.Description.get_String(wsHandle)).Text
        return desc or ""

    @OperationsMethod
    def SetDescription(self, domain_or_hvo, description, wsHandle=None):
        """
        Set the description of a semantic domain.

        Args:
            domain_or_hvo: The ICmSemanticDomain object or HVO.
            description (str): The new description text.
            wsHandle: Optional writing system handle. Writes target one explicit
                alternative; when omitted, the default analysis WS.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If domain_or_hvo or description is None.

        Example:
            >>> domain = project.SemanticDomains.Find("900.1")  # custom domain
            >>> project.SemanticDomains.SetDescription(domain,
            ...     "Use this domain for words related to modern technology.")

        See Also:
            GetDescription, SetName
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(domain_or_hvo, "domain_or_hvo")
        self._ValidateParam(description, "description")

        domain = self._Resolve(domain_or_hvo, "CmSemanticDomain")
        wsHandle = self.__WSHandle(wsHandle)

        mkstr = TsStringUtils.MakeString(description, wsHandle)

        # Description is a MultiString
        with self._TransactionCM("Set semantic domain description"):
            domain.Description.set_String(wsHandle, mkstr)

    @OperationsMethod
    def GetAbbreviation(self, domain_or_hvo, wsHandle=None):
        """
        Get the abbreviation of a semantic domain.

        The abbreviation typically contains the domain number.

        Args:
            domain_or_hvo: The ICmSemanticDomain object or HVO.
            wsHandle: Optional writing system handle. When omitted, the best analysis
                alternative is returned (issue #604).

        Returns:
            str: The domain abbreviation, or empty string if not set.

        Raises:
            FP_NullParameterError: If domain_or_hvo is None.

        Example:
            >>> domain = project.SemanticDomains.Find("7.2.1")
            >>> abbr = project.SemanticDomains.GetAbbreviation(domain)
            >>> print(abbr)
            7.2.1

        Notes:
            - Abbreviation usually equals the domain number
            - Returns empty string if not set in specified writing system
            - For domain number specifically, use GetNumber()

        See Also:
            SetAbbreviation, GetNumber, GetName
        """
        self._ValidateParam(domain_or_hvo, "domain_or_hvo")

        domain = self._Resolve(domain_or_hvo, "CmSemanticDomain")

        # No explicit WS: best analysis alternative (issue #604).
        if wsHandle is None:
            return best_analysis_text(domain.Abbreviation)

        wsHandle = self.__WSHandle(wsHandle)
        abbr = ITsString(domain.Abbreviation.get_String(wsHandle)).Text
        return abbr or ""

    @OperationsMethod
    def SetAbbreviation(self, domain_or_hvo, abbreviation, wsHandle=None):
        """
        Set the abbreviation of a semantic domain.

        Args:
            domain_or_hvo: The ICmSemanticDomain object or HVO.
            abbreviation (str): The new abbreviation text (often the domain number).
            wsHandle: Optional writing system handle. Writes target one explicit
                alternative; when omitted, the default analysis WS.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If domain_or_hvo or abbreviation is None.

        Example:
            >>> domain = project.SemanticDomains.Find("900.1")
            >>> project.SemanticDomains.SetAbbreviation(domain, "900.2")
            >>> print(project.SemanticDomains.GetAbbreviation(domain))
            900.2

        Notes:
            - Domain numbers are stored in the abbreviation field; use after
              ``Duplicate`` when the copy needs a unique number.
            - Empty string clears the abbreviation in the target writing system.

        See Also:
            GetAbbreviation, GetNumber, SetName
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(domain_or_hvo, "domain_or_hvo")
        self._ValidateParam(abbreviation, "abbreviation")

        domain = self._Resolve(domain_or_hvo, "CmSemanticDomain")
        wsHandle = self.__WSHandle(wsHandle)

        mkstr = TsStringUtils.MakeString(abbreviation, wsHandle)

        with self._TransactionCM("Set semantic domain abbreviation"):
            domain.Abbreviation.set_String(wsHandle, mkstr)

    @OperationsMethod
    def GetNumber(self, domain_or_hvo, wsHandle=None):
        """
        Get the domain number of a semantic domain.

        Args:
            domain_or_hvo: The ICmSemanticDomain object or HVO.

        Returns:
            str: The domain number (e.g., "7.2.1"), or empty string if not set.

        Raises:
            FP_NullParameterError: If domain_or_hvo is None.

        Example:
            >>> domain = project.SemanticDomains.FindByName("Walk")
            >>> number = project.SemanticDomains.GetNumber(domain)
            >>> print(number)
            7.2.1

            >>> # Use number to navigate hierarchy
            >>> parent_num = ".".join(number.split(".")[:-1])
            >>> parent = project.SemanticDomains.Find(parent_num)
            >>> print(project.SemanticDomains.GetName(parent))
            Move

        Notes:
            - Domain number is stored in the abbreviation field
            - Numbers are hierarchical (e.g., 1.2.3.4)
            - Resolves via BestAnalysisAlternative so canonical-catalog
              numbers (only populated in English by SemDom.xml) are
              still found when the project's default analysis WS is a
              language without translated abbreviations.
            - Returns empty string if domain has no number

        See Also:
            GetAbbreviation, SetNumber, Find, GetDepth
        """
        self._ValidateParam(domain_or_hvo, "domain_or_hvo")

        domain = self._Resolve(domain_or_hvo, "CmSemanticDomain")

        if wsHandle is not None:
            # Explicit WS: exactly that alternative, no best-analysis
            # fallback (WS-honoring ratchet).
            wsHandle = self.__WSHandle(wsHandle)
            return ITsString(domain.Abbreviation.get_String(wsHandle)).Text or ""
        # Domain number is stored in the abbreviation. SemDom.xml only
        # populates the English alternative, so BestAnalysisAlternative
        # is required for projects whose default analysis WS is not
        # English (e.g., Sena 3, where DefaultAnalWs is Portuguese).
        number = best_analysis_text(domain.Abbreviation)
        return number or ""

    @OperationsMethod
    def SetNumber(self, domain_or_hvo, number, wsHandle=None):
        """
        Set the domain number of a semantic domain.

        The number is stored in the ``Abbreviation`` multistring (same
        field ``GetNumber`` reads and ``Create`` writes).

        Args:
            domain_or_hvo: The ICmSemanticDomain object or HVO.
            number (str): The new domain number (e.g., ``"900.2"``).
            wsHandle: Optional writing system handle. Writes target one explicit
                alternative; when omitted, the default analysis WS.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If domain_or_hvo or number is None.
            FP_ParameterError: If number is empty/whitespace-only, or another
                domain already owns the number.

        Example:
            >>> dup = project.SemanticDomains.Duplicate(domain)
            >>> project.SemanticDomains.SetNumber(dup, "900.2")
            >>> print(project.SemanticDomains.GetNumber(dup))
            900.2

        See Also:
            GetNumber, GetAbbreviation, Create
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(domain_or_hvo, "domain_or_hvo")
        self._ValidateParam(number, "number")

        if not number or not number.strip():
            raise FP_ParameterError("Number cannot be empty")

        number = number.strip()
        domain = self._Resolve(domain_or_hvo, "CmSemanticDomain")
        wsHandle = self.__WSHandle(wsHandle)

        existing = self.Find(number)
        if existing is not None and int(existing.Hvo) != int(domain.Hvo):
            raise FP_ParameterError(f"Semantic domain '{number}' already exists")

        mkstr = TsStringUtils.MakeString(number, wsHandle)

        with self._TransactionCM(f"Set semantic domain number '{number}'"):
            domain.Abbreviation.set_String(wsHandle, mkstr)

    @OperationsMethod
    def GetQuestions(self, domain_or_hvo, wsHandle=None):
        """
        Get elicitation questions for a semantic domain.

        Args:
            domain_or_hvo: The ICmSemanticDomain object or HVO.
            wsHandle: Optional writing system handle. When omitted, the best analysis
                alternative is returned (issue #604).

        Returns:
            str: The elicitation questions, or empty string if not set.

        Raises:
            FP_NullParameterError: If domain_or_hvo is None.

        Example:
            >>> domain = project.SemanticDomains.Find("7.2.1")
            >>> questions = project.SemanticDomains.GetQuestions(domain)
            >>> print(questions)
            (1) What words refer to walking?
            (2) What words refer to the way a person walks?
            (3) What words refer to walking a long distance?
            ...

        Notes:
            - Questions are used for elicitation during fieldwork
            - Questions help speakers think of words in the domain
            - Returns empty string if no questions are defined
            - Questions may be numbered or bulleted
            - Standard SIL domains include comprehensive question sets

        See Also:
            SetQuestions, GetDescription, GetName
        """
        self._ValidateParam(domain_or_hvo, "domain_or_hvo")

        domain = self._Resolve(domain_or_hvo, "CmSemanticDomain")
        if wsHandle is not None:
            wsHandle = self.__WSHandle(wsHandle)

        # Questions is an owning sequence of CmDomainQ objects (QuestionsOS)
        # Each CmDomainQ has a Question property (MultiUnicode)
        # No explicit WS: best analysis alternative per question (issue #604).
        questions_list = []
        if hasattr(domain, "QuestionsOS"):
            for domain_q in domain.QuestionsOS:
                if hasattr(domain_q, "Question"):
                    if wsHandle is None:
                        q_text = best_analysis_text(domain_q.Question)
                    else:
                        q_text = ITsString(domain_q.Question.get_String(wsHandle)).Text
                    if q_text:
                        questions_list.append(q_text)
        return "\n".join(questions_list)

    @OperationsMethod
    def SetQuestions(self, domain_or_hvo, questions, wsHandle=None):
        """
        Set elicitation questions for a semantic domain.

        Args:
            domain_or_hvo: The ICmSemanticDomain object or HVO.
            questions (str): Newline-joined question lines for one writing
                system (same shape as ``GetQuestions`` returns).
            wsHandle: Optional writing system handle. Writes target one
                explicit alternative; when omitted, the default analysis WS.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If domain_or_hvo or questions is None.

        Example:
            >>> domain = project.SemanticDomains.Find("900.1")
            >>> project.SemanticDomains.SetQuestions(
            ...     domain,
            ...     "(1) What words refer to walking?\\n(2) How do people walk?",
            ... )

        Notes:
            - Each non-empty line becomes one ``ICmDomainQ`` in ``QuestionsOS``.
            - Questions in other writing systems on the same line index are
              preserved when shortening the line list for the target WS.
            - Empty string clears all questions in the target writing system.

        See Also:
            GetQuestions, SetDescription
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(domain_or_hvo, "domain_or_hvo")
        self._ValidateParam(questions, "questions")

        domain = self._Resolve(domain_or_hvo, "CmSemanticDomain")
        wsHandle = self.__WSHandle(wsHandle)
        lines = [ln for ln in questions.split("\n") if ln]

        q_factory = self.project.project.ServiceLocator.GetService(ICmDomainQFactory)

        with self._TransactionCM("Set semantic domain questions"):
            while domain.QuestionsOS.Count < len(lines):
                domain.QuestionsOS.Add(q_factory.Create())
            for idx, line in enumerate(lines):
                mkstr = TsStringUtils.MakeString(line, wsHandle)
                domain.QuestionsOS[idx].Question.set_String(wsHandle, mkstr)
            for idx in range(len(lines), domain.QuestionsOS.Count):
                mkstr = TsStringUtils.MakeString("", wsHandle)
                domain.QuestionsOS[idx].Question.set_String(wsHandle, mkstr)

    @OperationsMethod
    def GetOcmCodes(self, domain_or_hvo):
        """
        Get OCM (Outline of Cultural Materials) codes for a semantic domain.

        Args:
            domain_or_hvo: The ICmSemanticDomain object or HVO.

        Returns:
            str: The OCM codes, or empty string if not set.

        Raises:
            FP_NullParameterError: If domain_or_hvo is None.

        Example:
            >>> domain = project.SemanticDomains.Find("7.2.1")
            >>> ocm = project.SemanticDomains.GetOcmCodes(domain)
            >>> print(ocm)
            484

        Notes:
            - OCM codes link to the Outline of Cultural Materials
            - OCM is a standard anthropological classification system
            - Returns empty string if no OCM codes are assigned
            - Multiple codes may be separated by spaces or commas
            - OcmCodes is a scalar string field (no writing-system variants)

        See Also:
            GetNumber, GetDescription
        """
        self._ValidateParam(domain_or_hvo, "domain_or_hvo")

        domain = self._Resolve(domain_or_hvo, "CmSemanticDomain")

        # OcmCodes is a scalar String property on ICmSemanticDomain,
        # not a MultiUnicode field, so a writing-system loop is wrong here.
        ocm = domain.OcmCodes or ""
        return ocm

    @OperationsMethod
    def SetOcmCodes(self, domain_or_hvo, codes):
        """
        Set OCM (Outline of Cultural Materials) codes for a semantic domain.

        Args:
            domain_or_hvo: The ICmSemanticDomain object or HVO.
            codes (str): The OCM codes text (empty string clears the field).

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If domain_or_hvo or codes is None.

        Example:
            >>> domain = project.SemanticDomains.Create("Custom", "900.1")
            >>> project.SemanticDomains.SetOcmCodes(domain, "484")
            >>> assert project.SemanticDomains.GetOcmCodes(domain) == "484"

        Notes:
            - OcmCodes is a scalar string field (no writing-system variants).
            - Multiple codes may be separated by spaces or commas.

        See Also:
            GetOcmCodes, SetLouwNidaCodes
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(domain_or_hvo, "domain_or_hvo")
        self._ValidateParam(codes, "codes")

        domain = self._Resolve(domain_or_hvo, "CmSemanticDomain")

        with self._TransactionCM("Set semantic domain OCM codes"):
            domain.OcmCodes = codes or ""

    @OperationsMethod
    def GetLouwNidaCodes(self, domain_or_hvo):
        """
        Get Louw-Nida classification codes for a semantic domain.

        Args:
            domain_or_hvo: The ICmSemanticDomain object or HVO.

        Returns:
            str: The Louw-Nida codes, or empty string if not set.

        Raises:
            FP_NullParameterError: If domain_or_hvo is None.

        Example:
            >>> domain = project.SemanticDomains.Find("33")
            >>> codes = project.SemanticDomains.GetLouwNidaCodes(domain)
            >>> print(codes)

        Notes:
            - Louw-Nida codes link to the Greek-English lexicon classification
            - LouwNidaCodes is a scalar String property on
              ICmSemanticDomain, not a MultiUnicode field (sibling of
              OcmCodes; see GetOcmCodes).

        See Also:
            GetOcmCodes, GetNumber, GetDescription
        """
        self._ValidateParam(domain_or_hvo, "domain_or_hvo")

        domain = self._Resolve(domain_or_hvo, "CmSemanticDomain")

        return domain.LouwNidaCodes or ""

    @OperationsMethod
    def SetLouwNidaCodes(self, domain_or_hvo, codes):
        """
        Set Louw-Nida classification codes for a semantic domain.

        Args:
            domain_or_hvo: The ICmSemanticDomain object or HVO.
            codes (str): The Louw-Nida codes text (empty string clears the field).

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If domain_or_hvo or codes is None.

        Example:
            >>> domain = project.SemanticDomains.Create("Faith", "33")
            >>> project.SemanticDomains.SetLouwNidaCodes(domain, "31.35")
            >>> assert project.SemanticDomains.GetLouwNidaCodes(domain) == "31.35"

        Notes:
            - LouwNidaCodes is a scalar String property, sibling of OcmCodes.

        See Also:
            GetLouwNidaCodes, SetOcmCodes
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(domain_or_hvo, "domain_or_hvo")
        self._ValidateParam(codes, "codes")

        domain = self._Resolve(domain_or_hvo, "CmSemanticDomain")

        with self._TransactionCM("Set semantic domain Louw-Nida codes"):
            domain.LouwNidaCodes = codes or ""

    # --- Hierarchy Operations ---

    @OperationsMethod
    def GetSubdomains(self, domain_or_hvo, recursive=True, **kwargs):
        """
        Get the subdomains of a semantic domain.

        Args:
            domain_or_hvo: The ICmSemanticDomain object or HVO.
            recursive (bool): If True (default), returns every descendant
                domain (depth-first, parents before children). If False,
                returns only direct children.

        Returns:
            list: List of ICmSemanticDomain objects (empty list if none).

        Raises:
            FP_NullParameterError: If domain_or_hvo is None.

        Example:
            >>> top = project.SemanticDomains.Find("1")
            >>> for sub in project.SemanticDomains.GetSubdomains(top):
            ...     print(project.SemanticDomains.GetNumber(sub))   # All descendants

            >>> # Direct children only
            >>> for sub in project.SemanticDomains.GetSubdomains(top, recursive=False):
            ...     print(project.SemanticDomains.GetNumber(sub))

        See Also:
            GetParent, GetAll, GetDepth
        """
        self._RejectLegacyKwargs(kwargs, {
            "flat": ("recursive", "semantics inverted: flat=True is now recursive=True"),
        })
        self._ValidateParam(domain_or_hvo, "domain_or_hvo")

        domain = self._Resolve(domain_or_hvo, "CmSemanticDomain")

        if not recursive:
            return [concrete(child) for child in domain.SubPossibilitiesOS]

        result = []
        def walk(collection):
            for raw in collection:
                child = concrete(raw)
                result.append(child)
                if child.SubPossibilitiesOS.Count > 0:
                    walk(child.SubPossibilitiesOS)
        walk(domain.SubPossibilitiesOS)
        return result

    @OperationsMethod
    def GetParent(self, domain_or_hvo):
        """
        Get the parent domain of a semantic domain.

        Args:
            domain_or_hvo: The ICmSemanticDomain object or HVO.

        Returns:
            ICmSemanticDomain or None: The parent domain, or None if top-level.

        Raises:
            FP_NullParameterError: If domain_or_hvo is None.

        Example:
            >>> # Get parent of "Walk" (7.2.1)
            >>> walk = project.SemanticDomains.Find("7.2.1")
            >>> parent = project.SemanticDomains.GetParent(walk)
            >>> if parent:
            ...     number = project.SemanticDomains.GetNumber(parent)
            ...     name = project.SemanticDomains.GetName(parent)
            ...     print(f"Parent: {number} - {name}")
            Parent: 7.2 - Move

            >>> # Top-level domains have no parent
            >>> top = project.SemanticDomains.Find("1")
            >>> parent = project.SemanticDomains.GetParent(top)
            >>> print(parent)
            None

        Notes:
            - Returns None for top-level domains
            - Parent is determined by ownership hierarchy
            - Use GetNumber() and string parsing for alternative navigation
            - Parent-child relationships form a tree structure

        See Also:
            GetSubdomains, GetDepth, GetNumber
        """
        self._ValidateParam(domain_or_hvo, "domain_or_hvo")

        domain = self._Resolve(domain_or_hvo, "CmSemanticDomain")
        owner = domain.Owner

        # Check if owner is a semantic domain (subdomain) or the list (top-level)
        if owner and hasattr(owner, "ClassName"):
            if owner.ClassName == "CmSemanticDomain":
                # Cast to typed interface; raw owner is ICmObject in LCM.
                return concrete(owner)

        return None

    @OperationsMethod
    def GetDepth(self, domain_or_hvo):
        """
        Get the depth of a semantic domain in the hierarchy.

        Args:
            domain_or_hvo: The ICmSemanticDomain object or HVO.

        Returns:
            int: The depth (0 for top-level, 1 for first level subdomains, etc.).

        Raises:
            FP_NullParameterError: If domain_or_hvo is None.

        Example:
            >>> # Top-level domain
            >>> universe = project.SemanticDomains.Find("1")
            >>> depth = project.SemanticDomains.GetDepth(universe)
            >>> print(depth)
            0

            >>> # Third-level domain
            >>> walk = project.SemanticDomains.Find("7.2.1")
            >>> depth = project.SemanticDomains.GetDepth(walk)
            >>> print(depth)
            2

        Notes:
            - Depth is 0-based (top-level = 0)
            - Depth equals the number of dots in domain number
            - Calculated by traversing parent chain
            - Useful for indentation in tree displays

        See Also:
            GetParent, GetNumber, GetSubdomains
        """
        self._ValidateParam(domain_or_hvo, "domain_or_hvo")

        domain = self._Resolve(domain_or_hvo, "CmSemanticDomain")

        # Count parents by traversing ownership chain
        depth = 0
        current = domain
        while True:
            parent = self.GetParent(current)
            if parent is None:
                break
            depth += 1
            current = parent

        return depth

    # --- Usage Operations ---

    @OperationsMethod
    def GetSensesInDomain(self, domain_or_hvo):
        """
        Get all lexical senses that belong to this semantic domain.

        Args:
            domain_or_hvo: The ICmSemanticDomain object or HVO.

        Returns:
            list: List of ILexSense objects that reference this domain.

        Raises:
            FP_NullParameterError: If domain_or_hvo is None.

        Example:
            >>> domain = project.SemanticDomains.Find("7.2.1")
            >>> senses = project.SemanticDomains.GetSensesInDomain(domain)
            >>> for sense in senses:
            ...     entry = sense.Entry
            ...     headword = project.LexiconGetHeadword(entry)
            ...     gloss = project.LexiconGetSenseGloss(sense)
            ...     print(f"{headword}: {gloss}")
            walk: to move on foot
            stroll: to walk leisurely
            march: to walk in formation
            ...

        Notes:
            - Searches all senses in the lexicon
            - Returns empty list if no senses use this domain
            - May be slow for large lexicons
            - Senses can belong to multiple domains
            - Use GetSenseCount() for just the count

        See Also:
            GetSenseCount, GetSubdomains
        """
        self._ValidateParam(domain_or_hvo, "domain_or_hvo")

        domain = self._Resolve(domain_or_hvo, "CmSemanticDomain")
        domain_hvo = domain.Hvo

        # Search all senses for this domain
        senses = []
        sense_repo = self.project.project.ServiceLocator.GetService(ILexSenseRepository)

        for sense in sense_repo.AllInstances():
            # Membership by HVO (issue #734). SemanticDomainsRC can yield bare
            # interface views while domain is a cast handle from _Resolve;
            # Python ``in`` then false-negates and GetSensesInDomain omits the
            # sense. GetSenseCount already matches by Hvo (issue #106).
            if self._Members(sense, "SemanticDomainsRC").contains(domain_hvo):
                senses.append(sense)

        return senses

    @OperationsMethod
    def GetSenseCount(self, domain_or_hvo, recursive=False):
        """
        Get the count of lexical senses that belong to this semantic domain.

        Args:
            domain_or_hvo: The ICmSemanticDomain object or HVO.
            recursive (bool): If False (default), counts only senses
                tagged with this domain exactly -- matches what FLEx's UI
                shows in the Semantic Domain browse view (every count
                column in FLEx is direct-only, same convention as
                POSOperations.GetEntryCount). If True, rolls up senses
                tagged with this domain OR any descendant domain
                (e.g. counting "1" rolls up everything under
                "1.1", "1.1.1", ...).

        Returns:
            int: The count of senses using this domain (direct-only by
            default; including descendants when ``recursive=True``).

        Raises:
            FP_NullParameterError: If domain_or_hvo is None.

        Example:
            >>> domain = project.SemanticDomains.Find("7.2.1")
            >>> count = project.SemanticDomains.GetSenseCount(domain)
            >>> print(f"Domain 7.2.1 (Walk) has {count} senses (direct)")
            Domain 7.2.1 (Walk) has 15 senses (direct)

            >>> # Roll up: include 7.2.1.x sub-domains
            >>> rollup = project.SemanticDomains.GetSenseCount(domain, recursive=True)

            >>> # Find empty domains
            >>> for domain in project.SemanticDomains.GetAll():
            ...     count = project.SemanticDomains.GetSenseCount(domain)
            ...     if count == 0:
            ...         number = project.SemanticDomains.GetNumber(domain)
            ...         name = project.SemanticDomains.GetName(domain)
            ...         print(f"Empty: {number} - {name}")

        Notes:
            - More efficient than len(GetSensesInDomain())
            - May still be slow for large lexicons
            - Returns 0 for domains with no senses
            - Useful for coverage analysis
            - Counting queries default to ``recursive=False`` (FLEx UI
              parity), matching POSOperations.GetEntryCount. Collection
              queries (GetAll, GetSubdomains) default to True; the
              asymmetry is intentional. (issue #106 part 1)

        See Also:
            GetSensesInDomain, GetSubdomains
        """
        self._ValidateParam(domain_or_hvo, "domain_or_hvo")

        domain = self._Resolve(domain_or_hvo, "CmSemanticDomain")

        # Build the set of domain HVOs to match. With recursive=True
        # this expands to include every descendant domain so callers
        # don't miss senses tagged with a sub-domain of the requested
        # one. (issue #106 part 1)
        match_hvos = {domain.Hvo}
        if recursive:
            match_hvos.update(
                d.Hvo for d in self.GetSubdomains(domain, recursive=True)
            )

        count = 0
        sense_repo = self.project.project.ServiceLocator.GetService(ILexSenseRepository)

        for sense in sense_repo.AllInstances():
            for sense_domain in sense.SemanticDomainsRC:
                if sense_domain.Hvo in match_hvos:
                    count += 1
                    break  # Count each sense only once

        return count

    # --- Custom Domain Management ---

    @OperationsMethod
    def Create(self, name, number, parent=None, wsHandle=None, guid=None):
        """
        Create a new custom semantic domain.

        Args:
            name (str): The name of the new domain.
            number (str): The domain number (e.g., "900.1").
            parent: Optional parent ICmSemanticDomain object or HVO. If None,
                creates a top-level domain.
            wsHandle: Optional writing system handle. Name and number are written to
                this one alternative; when omitted, the default analysis WS.
                Reads without a wsHandle use the best analysis alternative.
            guid (optional): GUID for the new domain (``System.Guid`` or
                string), e.g. to keep a source domain's identity when
                importing it (#973). None (default) mints a new one. If LCM
                refuses it, a WARNING is logged and a new GUID is used.

        Returns:
            ICmSemanticDomain: The newly created domain object.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If name or number is None.
            FP_ParameterError: If name or number is empty, or domain number
                already exists.

        Example:
            >>> # Create a top-level custom domain
            >>> custom = project.SemanticDomains.Create("Technology", "900")
            >>> print(project.SemanticDomains.GetName(custom))
            Technology

            >>> # Create a subdomain
            >>> computers = project.SemanticDomains.Create(
            ...     "Computers", "900.1", parent=custom)
            >>> print(project.SemanticDomains.GetNumber(computers))
            900.1

        Warning:
            - Custom domain numbers should not conflict with standard domains
            - Standard SIL domains use numbers 1-9
            - Consider using 900+ for custom domains
            - Creating many custom domains may impact performance

        Notes:
            - Domain is added to parent's subdomains or to top level
            - Number must be unique across all domains
            - Name is set in specified writing system
            - Use SetDescription() and GetQuestions() to add more details

        See Also:
            Delete, SetName, SetDescription, GetSubdomains
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(name, "name")
        self._ValidateParam(number, "number")

        if not name or not name.strip():
            raise FP_ParameterError("Name cannot be empty")
        if not number or not number.strip():
            raise FP_ParameterError("Number cannot be empty")

        # Check if domain number already exists
        if self.Exists(number):
            raise FP_ParameterError(f"Semantic domain '{number}' already exists")

        wsHandle = self.__WSHandle(wsHandle)

        with self._TransactionCM(f"Create semantic domain {number}"):
            # Create the new domain using the factory
            factory = self.project.project.ServiceLocator.GetService(ICmSemanticDomainFactory)
            # Add to parent or top-level list (must be done before setting properties)
            if parent:
                owner = self._Resolve(parent, "CmSemanticDomain")
                attach = owner.SubPossibilitiesOS.Add
            else:
                owner = self.project.lp.SemanticDomainListOA
                attach = owner.PossibilitiesOS.Add
            new_domain = self._CreateOwnedWithGuid(factory, guid, owner, attach, "ICmSemanticDomain")

            # Set name
            mkstr_name = TsStringUtils.MakeString(name, wsHandle)
            new_domain.Name.set_String(wsHandle, mkstr_name)

            # Set abbreviation (domain number)
            mkstr_num = TsStringUtils.MakeString(number, wsHandle)
            new_domain.Abbreviation.set_String(wsHandle, mkstr_num)

            return new_domain

    @OperationsMethod
    def Delete(self, domain_or_hvo):
        """
        Delete a semantic domain.

        Args:
            domain_or_hvo: The ICmSemanticDomain object or HVO to delete.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If domain_or_hvo is None.

        Example:
            >>> # Delete a custom domain
            >>> custom = project.SemanticDomains.Find("900.1")
            >>> if custom:
            ...     project.SemanticDomains.Delete(custom)

        Warning:
            - DO NOT delete standard semantic domains (1-9)
            - Deletion is permanent and cannot be undone
            - Deletes all subdomains recursively
            - Senses using this domain will lose the domain reference
            - Consider removing from senses first

        Notes:
            - Best practice: only delete custom domains (900+)
            - Deletion cascades to all subdomains
            - Domain references in senses are automatically cleaned up
            - Use with caution on shared projects

        See Also:
            Create, GetSensesInDomain
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(domain_or_hvo, "domain_or_hvo")

        domain = self._Resolve(domain_or_hvo, "CmSemanticDomain")

        # Get the parent or top-level list
        parent = self.GetParent(domain)

        # Membership by HVO (issue #760). SubPossibilitiesOS / PossibilitiesOS
        # can yield bare interface views while callers pass cast handles from
        # Object(hvo); Remove on the wrong proxy can leave the domain linked.
        if parent:
            members = self._Members(parent, "SubPossibilitiesOS")
        else:
            # Remove from top-level list
            domain_list = self.project.lp.SemanticDomainListOA
            if domain_list is None or not hasattr(domain_list, "PossibilitiesOS"):
                return
            members = self._Members(domain_list, "PossibilitiesOS")

        # A domain that is not in the list stays a silent no-op, and the
        # bracket opens only when there is something to remove (D5).
        member_to_remove = members.get(domain)
        if member_to_remove is not None:
            with self._TransactionCM("Delete semantic domain"):
                members.remove(member_to_remove)

    @OperationsMethod
    def Duplicate(self, item_or_hvo, insert_after=True, deep=True):
        """
        Duplicate a semantic domain, creating a new copy with a new GUID.

        Args:
            item_or_hvo: The ICmSemanticDomain object or HVO to duplicate.
            insert_after (bool): If True (default), insert after the source domain.
                                If False, insert at end of parent's subdomain list.
            deep (bool): If True (default), also duplicate owned objects (subdomains, examples).
                        If False, only copy simple properties.

        Returns:
            ICmSemanticDomain: The newly created duplicate domain with a new GUID.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If item_or_hvo is None.

        Example:
            >>> # Deep duplicate (default: includes all subdomains)
            >>> domain = project.SemanticDomains.Find("900.1")
            >>> if domain:
            ...     dup = project.SemanticDomains.Duplicate(domain)  # deep=True by default
            ...     print(f"Original: {project.SemanticDomains.GetNumber(domain)}")
            ...     print(f"Duplicate: {project.SemanticDomains.GetNumber(dup)}")
            ...     subdomains = project.SemanticDomains.GetSubdomains(dup)
            ...     print(f"Subdomains: {len(subdomains)}")
            ...     # Note: Duplicate number - must be set manually
            ...
            ...     # Shallow duplicate (no subdomains)
            ...     shallow_dup = project.SemanticDomains.Duplicate(domain, deep=False)

        Notes:
            - Factory.Create() automatically generates a new GUID
            - insert_after=True preserves the original domain's position
            - Simple properties copied: Name, Description, Abbreviation, OcmCodes,
              LouwNidaCodes
            - Questions (QuestionsOS, an owning sequence) and subdomains are copied
              when deep=True; shallow duplicates (deep=False) drop them
            - Owned objects (deep=True): SubPossibilitiesOS (subdomains)
            - Abbreviation (domain number) is copied but should typically be changed
            - ReferringObjects (senses) are not copied (back-references)

        Warning:
            - After duplication, update the Abbreviation (domain number) to be unique
            - Domain numbers must be unique across the project
            - Deep duplication of standard domains (1-9) is not recommended

        See Also:
            Create, Delete, GetNumber
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(item_or_hvo, "item_or_hvo")

        # Get source domain and parent
        source = self._Resolve(item_or_hvo, "CmSemanticDomain")
        parent = self.GetParent(source)

        with self._TransactionCM("Duplicate semantic domain"):
            # Create new domain using factory (auto-generates new GUID)
            factory = self.project.project.ServiceLocator.GetService(ICmSemanticDomainFactory)
            duplicate = factory.Create()

            # Determine insertion position - ADD TO PARENT FIRST
            if parent:
                # Has a parent - add to parent's subdomains
                if insert_after:
                    # Index by HVO (issue #656). SubPossibilitiesOS can yield bare
                    # interface views whose Python identity differs from source.
                    self._Members(parent, "SubPossibilitiesOS").insert_after(source, duplicate)
                else:
                    parent.SubPossibilitiesOS.Add(duplicate)
            else:
                # Top-level domain - add to main list
                domain_list = self.project.lp.SemanticDomainListOA
                if insert_after:
                    # Index by HVO (issue #656). PossibilitiesOS can yield bare
                    # interface views whose Python identity differs from source.
                    self._Members(domain_list, "PossibilitiesOS").insert_after(source, duplicate)
                else:
                    domain_list.PossibilitiesOS.Add(duplicate)

            # Copy simple MultiString properties (AFTER adding to parent)
            duplicate.Name.CopyAlternatives(source.Name)
            duplicate.Description.CopyAlternatives(source.Description)
            duplicate.Abbreviation.CopyAlternatives(source.Abbreviation)

            # OcmCodes/LouwNidaCodes are scalar String properties, not
            # multistrings - assign directly
            duplicate.OcmCodes = source.OcmCodes or ""
            duplicate.LouwNidaCodes = source.LouwNidaCodes or ""

            # Questions is an owning sequence of ICmDomainQ objects (QuestionsOS),
            # each with a MultiUnicode Question field - duplicate them explicitly
            q_factory = self.project.project.ServiceLocator.GetService(ICmDomainQFactory)
            for domain_q in source.QuestionsOS:
                new_q = q_factory.Create()
                duplicate.QuestionsOS.Add(new_q)
                new_q.Question.CopyAlternatives(domain_q.Question)

            # Handle owned objects if deep=True
            if deep:
                # Duplicate subdomains recursively
                for subdomain in source.SubPossibilitiesOS:
                    self.Duplicate(subdomain, insert_after=False, deep=True)

            return duplicate

    # ========== CATALOG IMPORT METHODS ==========
    #
    # Unlike POS / PhonFeatures / InflectionFeatures (which use the etic
    # CatalogEntry parser via CatalogBackedMixin), the semantic-domain
    # catalog ships as LCM-native XML at:
    #
    #     <FWCodeDir>/Templates/SemDom.xml
    #
    # i.e. <LangProject><SemanticDomainList><CmPossibilityList>... with
    # <CmSemanticDomain guid="..."> items. That shape is what
    # SIL.LCModel.Application.ApplicationServices.XmlList.ImportList
    # consumes natively, so we delegate to it directly rather than
    # reimplementing the parser. Items whose canonical GUIDs already
    # exist in the project are reused; new ones are created; localized
    # Name/Abbreviation/Description, OcmCodes, LouwNidaCodes, Questions,
    # and nested SubPossibilities all come from the catalog.

    @OperationsMethod
    def ImportCatalog(self, progress=None, force=False):
        """
        Import the full SemDom semantic-domain catalog into this project.

        Loads SIL's standard semantic-domain hierarchy (~1700 domains)
        from ``<FWCodeDir>/Templates/SemDom.xml`` via LCM's native
        ``XmlList.ImportList``. The catalog supplies localized Name /
        Abbreviation / Description, OcmCodes, LouwNidaCodes, Questions
        and the full nested SubPossibilities hierarchy.

        **Idempotency guard**: LCM's underlying ``XmlList.ImportList``
        APPENDS items into ``SemanticDomainListOA.PossibilitiesOS``
        without checking for canonical-GUID duplicates -- each call
        adds another full set of top-level domains. To prevent
        accidental duplication, this method refuses by default when
        the list is already non-empty. Pass ``force=True`` to import
        anyway (e.g. to layer a second-language localization on top of
        an existing import). The caller then takes responsibility for
        any resulting duplicates.

        **Recovery from past duplication**: If a project already has
        duplicate top-level domains from prior unguarded imports, this
        method does NOT clean them up automatically -- that would be
        destructive. Recovery requires either manual cleanup via the
        FieldWorks GUI, or deliberate ``bulk_delete``-style code the
        caller writes to remove duplicate GUID groups.

        Note: single-domain import via ``CreateFromCatalog(source_id)``
        is not yet supported for this catalog. The SemDom catalog is
        hierarchical and large (~2.7 MB); the typical workflow is a
        full import, after which existing operations (``Find``,
        ``FindByName``, ``GetAll``) work normally. File a request if
        you need single-item import.

        Args:
            progress: Optional ``SIL.LCModel.Utils.IProgress`` instance
                      to report import progress. Pass ``None`` (the
                      default) for silent import.
            force: If True, skip the non-empty list check and import
                   anyway. Default False (refuse if list is non-empty).

        Returns:
            int: Number of top-level domains in
                 ``LangProject.SemanticDomainListOA.PossibilitiesOS``
                 after import. Useful as a sanity check for callers.

        Raises:
            FP_ReadOnlyError: If the project is not write-enabled.
            FP_FileNotFoundError: If SemDom.xml cannot be located under
                                  the FieldWorks install.
            FP_ParameterError: If ``SemanticDomainListOA`` already has
                               domains and ``force`` is False.
        """
        # Body extracted to _LCMNativeCatalogImportMixin in Phase Q-3a;
        # this thin wrapper preserves the @OperationsMethod descriptor
        # on the class itself (tests introspect via __dict__).
        return self._import_lcm_native_catalog(progress=progress, force=force)

    # ========== SYNC INTEGRATION METHODS ==========

    @OperationsMethod
    def GetSyncableProperties(self, item, include_stored_inactive=False):
        """
        Get all syncable properties of a semantic domain for comparison.

        Args:
            item: The ICmSemanticDomain object.

        Returns:
            dict: Dictionary mapping property names to their values.
        """
        props = {}

        # MultiString properties
        # Name - domain name
        name_dict = {}
        if hasattr(item, "Name"):
            for ws_def in self._WritingSystemsForSyncExport(include_stored_inactive):
                text = ITsString(item.Name.get_String(ws_def.Handle)).Text
                if text:
                    name_dict[ws_def.Id] = text
        props["Name"] = name_dict

        # Description - domain description
        description_dict = {}
        if hasattr(item, "Description"):
            for ws_def in self._WritingSystemsForSyncExport(include_stored_inactive):
                text = ITsString(item.Description.get_String(ws_def.Handle)).Text
                if text:
                    description_dict[ws_def.Id] = text
        props["Description"] = description_dict

        # Abbreviation - domain number
        abbreviation_dict = {}
        if hasattr(item, "Abbreviation"):
            for ws_def in self._WritingSystemsForSyncExport(include_stored_inactive):
                text = ITsString(item.Abbreviation.get_String(ws_def.Handle)).Text
                if text:
                    abbreviation_dict[ws_def.Id] = text
        props["Abbreviation"] = abbreviation_dict

        # Questions - elicitation questions; QuestionsOS is an owning sequence of
        # ICmDomainQ objects, each with a MultiUnicode Question field. Aggregate
        # per writing system (mirrors GetQuestions).
        questions_dict = {}
        if hasattr(item, "QuestionsOS"):
            for ws_def in self._WritingSystemsForSyncExport(include_stored_inactive):
                texts = []
                for domain_q in item.QuestionsOS:
                    q_text = ITsString(domain_q.Question.get_String(ws_def.Handle)).Text
                    if q_text:
                        texts.append(q_text)
                if texts:
                    questions_dict[ws_def.Id] = "\n".join(texts)
        props["Questions"] = questions_dict

        # OcmCodes - OCM codes (scalar String property, not a multistring)
        props["OcmCodes"] = item.OcmCodes or ""

        # LouwNidaCodes - Louw-Nida codes (scalar String, like OcmCodes)
        props["LouwNidaCodes"] = item.LouwNidaCodes or ""

        # Note: SubPossibilitiesOS is an Owning Sequence (OS) - not included
        # Note: ICmSemanticDomain has no Occurrences reference sequence
        # (issue #230 gap 2 ruled out; live reflection in
        # specs/_archive/closed/352-copyalternatives-audit).

        return props

    @OperationsMethod
    def CompareTo(self, item1, item2, ops1=None, ops2=None):
        """
        Compare two semantic domains and return their differences.

        Args:
            item1: The first ICmSemanticDomain object.
            item2: The second ICmSemanticDomain object.
            ops1: Optional SemanticDomainOperations instance for item1.
            ops2: Optional SemanticDomainOperations instance for item2.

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
    def ApplySyncableProperties(self, item, props, ws_map=None, fill_gaps=False):
        """
        Apply syncable properties (from GetSyncableProperties) onto a domain.

        Handles the aggregated ``Questions`` dict (newline-joined lines per
        writing system) by rebuilding ``QuestionsOS``. All other keys delegate
        to ``BaseOperations.ApplySyncableProperties`` unchanged.

        Args:
            item: Target ``ICmSemanticDomain`` (or HVO), already owned in the
                target project.
            props: dict produced by ``GetSyncableProperties``.
            ws_map: Optional source-to-target writing-system Id mapping.
            fill_gaps: When True, skip replacing non-empty ``QuestionsOS``.

        Raises:
            FP_NullParameterError: If ``item`` is None.
            FP_ParameterError: If ``props`` is not a dict.
        """
        if item is None:
            raise FP_ParameterError("ApplySyncableProperties: item is None")
        if not isinstance(props, dict):
            raise FP_ParameterError(
                f"ApplySyncableProperties: props must be a dict, got "
                f"{type(props).__name__}"
            )

        domain = self._Resolve(item, "CmSemanticDomain")
        questions = props.get("Questions")
        base_props = {k: v for k, v in props.items() if k != "Questions"}

        if isinstance(questions, dict) and questions:
            self.__ApplyQuestionsSyncDict(domain, questions, ws_map, fill_gaps)

        super().ApplySyncableProperties(
            domain, base_props, ws_map=ws_map, fill_gaps=fill_gaps
        )

    # --- Private Helper Methods ---

    def __ApplyQuestionsSyncDict(
        self, domain, questions_dict, ws_map=None, fill_gaps=False
    ):
        """Rebuild QuestionsOS from the GetSyncableProperties Questions shape."""
        if not hasattr(domain, "QuestionsOS"):
            return
        if fill_gaps and domain.QuestionsOS.Count > 0:
            return

        target_ws_by_id = {
            ws.Id: ws.Handle for ws in self._WritingSystemsForSyncExport()
        }
        ws_resolve_cache = {}

        per_ws_lines = {}
        for src_ws_id, blob in questions_dict.items():
            if not blob or not isinstance(blob, str):
                continue
            tgt_ws_id = ws_map.get(src_ws_id, src_ws_id) if ws_map else src_ws_id
            tgt_handle = _resolve_ws_handle(
                target_ws_by_id, tgt_ws_id, _index_cache=ws_resolve_cache
            )
            if tgt_handle is None:
                continue
            per_ws_lines[tgt_handle] = [ln for ln in blob.split("\n") if ln]

        if not per_ws_lines:
            return

        max_lines = max(len(lines) for lines in per_ws_lines.values())

        q_factory = self.project.project.ServiceLocator.GetService(ICmDomainQFactory)

        with self._TransactionCM("Apply semantic domain questions"):
            while domain.QuestionsOS.Count > 0:
                domain.QuestionsOS.RemoveAt(0)
            for idx in range(max_lines):
                new_q = q_factory.Create()
                domain.QuestionsOS.Add(new_q)
                for tgt_handle, lines in per_ws_lines.items():
                    if idx < len(lines):
                        mkstr = TsStringUtils.MakeString(lines[idx], tgt_handle)
                        new_q.Question.set_String(tgt_handle, mkstr)

    def __NameCandidates(self, domain):
        """
        Return the domain's name texts to match against when no explicit
        writing system was requested: the best analysis alternative first,
        then each current analysis writing system's alternative (issue #604).
        """
        candidates = [best_analysis_text(domain.Name)]
        for ws in self.project.lp.CurrentAnalysisWritingSystems:
            text = ITsString(domain.Name.get_String(ws.Handle)).Text
            if text and text not in candidates:
                candidates.append(text)
        return candidates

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
