"""
Linguistic Validation Framework

Validates linguistic data integrity before sync operations.
Prevents orphaned references, broken hierarchies, and data corruption.

Author: FlexTools Development Team
Date: 2025-11-27
"""

import logging
from typing import Any, Collection, List, Dict, Optional, Set
from dataclasses import dataclass, field
from enum import Enum

from .dependency_resolver import is_import_data_error
from ..code.exceptions import FP_ParameterError
from ..code.lcm_casting import cast_to_concrete

logger = logging.getLogger(__name__)

# The parts of speech an MSA can name; which exist depends on its class
# (stem / inflectional / unclassified: PartOfSpeechRA; derivational:
# From/ToPartOfSpeechRA).
_MSA_POS_PROPS = ("PartOfSpeechRA", "FromPartOfSpeechRA", "ToPartOfSpeechRA")


class ValidationSeverity(Enum):
    """Severity levels for validation issues."""

    CRITICAL = "critical"  # Blocks operation
    WARNING = "warning"  # User should review
    INFO = "info"  # Informational only


@dataclass
class ValidationIssue:
    """
    A single validation issue found during pre-sync checks.

    Attributes:
        severity: How serious the issue is
        category: Type of issue (reference, hierarchy, etc.)
        object_type: Type of object with issue
        object_guid: GUID of problematic object
        message: Human-readable description
        details: Additional context
    """

    severity: ValidationSeverity
    category: str
    object_type: str
    object_guid: str
    message: str
    details: Dict[str, Any] = field(default_factory=dict)

    def __str__(self):
        return f"[{self.severity.value.upper()}] {self.object_type} {self.object_guid[:8]}: {self.message}"


@dataclass
class ValidationResult:
    """
    Results from validation checks.

    Tracks all issues found and provides summary.
    """

    issues: List[ValidationIssue] = field(default_factory=list)

    @property
    def has_critical(self) -> bool:
        """Check if any critical issues found."""
        return any(issue.severity == ValidationSeverity.CRITICAL for issue in self.issues)

    @property
    def has_warnings(self) -> bool:
        """Check if any warnings found."""
        return any(issue.severity == ValidationSeverity.WARNING for issue in self.issues)

    @property
    def num_critical(self) -> int:
        """Count critical issues."""
        return sum(1 for issue in self.issues if issue.severity == ValidationSeverity.CRITICAL)

    @property
    def num_warnings(self) -> int:
        """Count warnings."""
        return sum(1 for issue in self.issues if issue.severity == ValidationSeverity.WARNING)

    @property
    def num_info(self) -> int:
        """Count info messages."""
        return sum(1 for issue in self.issues if issue.severity == ValidationSeverity.INFO)

    def add_issue(self, issue: ValidationIssue):
        """Add a validation issue."""
        self.issues.append(issue)
        logger.debug(f"Validation issue: {issue}")

    def summary(self) -> str:
        """Generate summary report."""
        lines = [
            "VALIDATION RESULTS",
            "-" * 40,
            f"Critical Issues: {self.num_critical}",
            f"Warnings: {self.num_warnings}",
            f"Info: {self.num_info}",
            f"Total: {len(self.issues)}",
            "",
        ]

        # ASCII only: this text is logged and printed on Windows consoles.
        if self.has_critical:
            lines.append("[FAIL] CRITICAL ISSUES - OPERATION BLOCKED")
        elif self.has_warnings:
            lines.append("[WARN] WARNINGS - REVIEW RECOMMENDED")
        else:
            lines.append("[OK] VALIDATION PASSED")

        return "\n".join(lines)

    def detailed_report(self) -> str:
        """Generate detailed report with all issues."""
        lines = [self.summary(), "", "ISSUES:", "-" * 40]

        for issue in sorted(self.issues, key=lambda i: (i.severity.value, i.category)):
            lines.append(str(issue))
            if issue.details:
                for key, value in issue.details.items():
                    lines.append(f"  {key}: {value}")

        return "\n".join(lines)


class LinguisticValidator:
    """
    Validates linguistic data integrity before sync operations.

    Checks for:
    - Missing reference targets (the POS behind a sense's grammatical
      info, semantic domains, morph types)
    - Owned objects (examples, subsenses) that will not be copied
    - Missing owners
    - Data-quality hints (no gloss, no lexeme form, ...)

    A reference or owner is satisfied if it is already in the target, or
    (``importing_guids``) is imported in the same run.

    Usage:
        >>> validator = LinguisticValidator(target_project)
        >>> result = validator.validate_before_create(source_obj, source_project)
        >>> if result.has_critical:
        ...     raise ValidationError(result.summary())
    """

    def __init__(self, target_project: Any):
        """
        Initialize validator.

        Args:
            target_project: Target FLEx project to validate against
        """
        self.target_project = target_project
        self._cache: Dict[str, Set[str]] = {}

    def validate_before_create(
        self,
        source_obj: Any,
        source_project: Any,
        object_type: str,
        importing_guids: Optional[Collection[str]] = None,
    ) -> ValidationResult:
        """
        Validate object before creating in target.

        Usage::

            validator = LinguisticValidator(target_project)
            result = validator.validate_before_create(sense, source_project, "LexSense")

        Args:
            source_obj: Object to be created
            source_project: Source project
            object_type: Type of object
            importing_guids: GUIDs of the source objects imported in the same
                run (HierarchicalImporter passes its dependency graph,
                #962). A reference to, or owner among, these objects is
                satisfied, and owned examples / subsenses among them are not
                reported as left behind. None (SelectiveImport): one object
                at a time, so every reference and owner must already be in
                the target.

        Returns:
            ValidationResult with any issues found. A data error while
            checking (an object the LCM cannot read) is reported as a
            WARNING issue; programming errors propagate.
        """
        result = ValidationResult()
        importing = frozenset(importing_guids or ())
        guid = "unknown"

        try:
            # Get object GUID for reporting
            guid = str(source_obj.Guid) if hasattr(source_obj, "Guid") else "unknown"

            # Check references
            self._validate_references(source_obj, object_type, guid, result, importing)

            # Check owned objects
            self._check_owned_objects(source_obj, object_type, guid, result, importing)

            # Check hierarchical relationships
            self._validate_hierarchy(source_obj, source_project, object_type, guid, result, importing)

            # Type-specific validation
            if object_type == "LexSense":
                self._validate_sense(source_obj, guid, result)
            elif object_type == "Allomorph" or object_type == "MoForm":
                self._validate_allomorph(source_obj, guid, result)
            elif object_type == "LexEntry":
                self._validate_entry(source_obj, guid, result)

        except Exception as e:
            # Only data errors become an issue; a bug must not read as a
            # validation warning (#962, the #934 pattern).
            if not is_import_data_error(e):
                raise
            logger.error(f"Validation error: {e}")
            result.add_issue(
                ValidationIssue(
                    severity=ValidationSeverity.WARNING,
                    category="validation_error",
                    object_type=object_type,
                    object_guid=guid,
                    message=f"Validation failed: {e}",
                )
            )

        return result

    def _validate_references(
        self, obj: Any, object_type: str, guid: str, result: ValidationResult, importing: frozenset = frozenset()
    ):
        """Check that referenced objects are in the target or being imported."""

        # A sense's MorphoSyntaxAnalysisRA is an MSA owned by its ENTRY; MSAs
        # are never shared across projects, so the MSA itself is never in the
        # target. What must be there is the part of speech it names (#962).
        if hasattr(obj, "MorphoSyntaxAnalysisRA"):
            msa = obj.MorphoSyntaxAnalysisRA
            if msa is not None:
                msa = cast_to_concrete(msa)  # typed IMoMorphSynAnalysis
                for prop in _MSA_POS_PROPS:
                    pos = getattr(msa, prop, None)
                    if pos is not None and not self._available(pos, importing):
                        result.add_issue(
                            ValidationIssue(
                                severity=ValidationSeverity.CRITICAL,
                                category="missing_reference",
                                object_type=object_type,
                                object_guid=guid,
                                message="Part of speech of the grammatical info is not in the target project "
                                "and is not being imported",
                                details={"pos_guid": str(pos.Guid), "msa_property": prop},
                            )
                        )

        # Check SemanticDomains
        if hasattr(obj, "SemanticDomainsRC"):
            domains = obj.SemanticDomainsRC
            if domains:
                for domain in domains:
                    if not self._available(domain, importing):
                        result.add_issue(
                            ValidationIssue(
                                severity=ValidationSeverity.CRITICAL,
                                category="missing_reference",
                                object_type=object_type,
                                object_guid=guid,
                                message="Semantic domain not found in target and is not being imported",
                                details={"domain_guid": str(domain.Guid)},
                            )
                        )

        # Check MorphType reference
        if hasattr(obj, "MorphTypeRA"):
            morph_type = obj.MorphTypeRA
            if morph_type is not None and not self._available(morph_type, importing):
                result.add_issue(
                    ValidationIssue(
                        severity=ValidationSeverity.CRITICAL,
                        category="missing_reference",
                        object_type=object_type,
                        object_guid=guid,
                        message="Morph type does not exist in target project",
                        details={"morph_type_guid": str(morph_type.Guid)},
                    )
                )

    def _check_owned_objects(
        self, obj: Any, object_type: str, guid: str, result: ValidationResult, importing: frozenset = frozenset()
    ):
        """Warn about owned examples / subsenses that won't be copied.

        Those in ``importing`` are copied with their owner (#962). (A former
        check read ``PhonologicalEnvironments``, which is not an LCM
        property; it never fired on a real object and is gone.)
        """
        for prop, noun, key in (
            ("ExamplesOS", "example(s)", "num_examples"),
            ("SensesOS", "subsense(s)", "num_subsenses"),
        ):
            if not hasattr(obj, prop):
                continue
            owned = getattr(obj, prop)
            if not owned:
                continue
            left_behind = [o for o in owned if not self._guid_in(o, importing)]
            if not left_behind:
                continue
            result.add_issue(
                ValidationIssue(
                    severity=ValidationSeverity.WARNING,
                    category="owned_objects",
                    object_type=object_type,
                    object_guid=guid,
                    message=f"Sense has {len(left_behind)} {noun} that will NOT be copied",
                    details={key: len(left_behind)},
                )
            )

    def _validate_hierarchy(
        self,
        obj: Any,
        source_project: Any,
        object_type: str,
        guid: str,
        result: ValidationResult,
        importing: frozenset = frozenset(),
    ):
        """Validate hierarchical relationships: the owner must be in the target or being imported."""

        # Check if object requires parent
        if object_type in ["Allomorph", "MoForm"]:
            # Allomorphs must belong to an entry
            if hasattr(obj, "Owner"):
                owner = obj.Owner
                if owner is not None:
                    owner_guid = str(owner.Guid)
                    if owner_guid not in importing and not self._exists_in_target_by_guid(owner_guid):
                        result.add_issue(
                            ValidationIssue(
                                severity=ValidationSeverity.CRITICAL,
                                category="missing_parent",
                                object_type=object_type,
                                object_guid=guid,
                                message="Parent entry does not exist in target project",
                                details={"parent_guid": owner_guid},
                            )
                        )

        elif object_type == "LexSense":
            # Senses must belong to entry or parent sense
            if hasattr(obj, "Owner"):
                owner = obj.Owner
                if owner is not None:
                    owner_guid = str(owner.Guid)
                    if owner_guid not in importing and not self._exists_in_target_by_guid(owner_guid):
                        result.add_issue(
                            ValidationIssue(
                                severity=ValidationSeverity.CRITICAL,
                                category="missing_parent",
                                object_type=object_type,
                                object_guid=guid,
                                message="Parent entry/sense does not exist in target project",
                                details={"parent_guid": owner_guid},
                            )
                        )

    def _validate_sense(self, obj: Any, guid: str, result: ValidationResult):
        """Sense-specific validation."""

        # Check if sense has gloss or definition
        has_content = False

        if hasattr(obj, "Gloss"):
            gloss = obj.Gloss
            if gloss and hasattr(gloss, "AnalysisDefaultWritingSystem"):
                if gloss.AnalysisDefaultWritingSystem:
                    has_content = True

        if not has_content and hasattr(obj, "Definition"):
            definition = obj.Definition
            if definition and hasattr(definition, "AnalysisDefaultWritingSystem"):
                if definition.AnalysisDefaultWritingSystem:
                    has_content = True

        if not has_content:
            result.add_issue(
                ValidationIssue(
                    severity=ValidationSeverity.INFO,
                    category="data_quality",
                    object_type="LexSense",
                    object_guid=guid,
                    message="Sense has no gloss or definition",
                )
            )

    def _validate_allomorph(self, obj: Any, guid: str, result: ValidationResult):
        """Allomorph-specific validation."""

        # Check if allomorph has form
        if hasattr(obj, "Form"):
            form = obj.Form
            if not form or not hasattr(form, "VernacularDefaultWritingSystem"):
                result.add_issue(
                    ValidationIssue(
                        severity=ValidationSeverity.WARNING,
                        category="data_quality",
                        object_type="Allomorph",
                        object_guid=guid,
                        message="Allomorph has no vernacular form",
                    )
                )

    def _validate_entry(self, obj: Any, guid: str, result: ValidationResult):
        """Entry-specific validation."""

        # Check if entry has lexeme form
        has_lexeme = False
        if hasattr(obj, "LexemeFormOA"):
            if obj.LexemeFormOA is not None:
                has_lexeme = True

        if not has_lexeme:
            result.add_issue(
                ValidationIssue(
                    severity=ValidationSeverity.WARNING,
                    category="data_quality",
                    object_type="LexEntry",
                    object_guid=guid,
                    message="Entry has no lexeme form",
                )
            )

        # Check if entry has at least one sense
        has_senses = False
        if hasattr(obj, "SensesOS"):
            if obj.SensesOS and len(obj.SensesOS) > 0:
                has_senses = True

        if not has_senses:
            result.add_issue(
                ValidationIssue(
                    severity=ValidationSeverity.INFO,
                    category="data_quality",
                    object_type="LexEntry",
                    object_guid=guid,
                    message="Entry has no senses",
                )
            )

    @staticmethod
    def _guid_in(obj: Any, guids: frozenset) -> bool:
        return bool(guids) and hasattr(obj, "Guid") and str(obj.Guid) in guids

    def _available(self, obj: Any, importing: frozenset) -> bool:
        """True if obj is being imported in the same run or is already in the target."""
        return self._guid_in(obj, importing) or self._exists_in_target(obj)

    def _exists_in_target(self, obj: Any) -> bool:
        """Check if object exists in target project."""
        if obj is None:
            return False

        try:
            guid = str(obj.Guid)
            return self._exists_in_target_by_guid(guid)
        except (AttributeError, KeyError):
            return False

    def _exists_in_target_by_guid(self, guid: str) -> bool:
        """Check if object with GUID exists in target."""
        # FLExProject.Object() raises FP_ParameterError for a GUID the
        # project does not have (it never returns None). Before #962 that
        # escaped to validate_before_create's catch-all, which turned the
        # first missing reference into a WARNING and skipped the rest.
        try:
            target_obj = self.target_project.Object(guid)
            return target_obj is not None
        except (FP_ParameterError, AttributeError, KeyError):
            return False


class ValidationError(Exception):
    """Raised when validation fails with critical issues."""

    def __init__(self, validation_result: ValidationResult):
        self.result = validation_result
        super().__init__(validation_result.summary())
