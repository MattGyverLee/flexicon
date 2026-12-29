#
#   ExampleOperations.py
#
#   Class: ExampleOperations
#          Example sentence operations for FieldWorks Language Explorer
#          projects via SIL Language and Culture Model (LCM) API.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2025
#

import logging
import threading
import warnings

logger = logging.getLogger(__name__)

# Import BaseOperations parent class
from ..BaseOperations import (
    BaseOperations,
    OperationsMethod,
    wrap_enumerable,
    _resolve_ws_handle,
)

# Import FLEx LCM types
from SIL.LCModel import (
    ILexExampleSentenceFactory,
    ICmTranslationFactory,
)
from SIL.LCModel.Core.KernelInterfaces import ITsString
from SIL.LCModel.Core.Text import TsStringUtils

from ..Shared.compare_to import CompareToDifferences, translation_rows_equal_modulo_guid

# Import flexlibs exceptions
from ..FLExProject import (
    FP_ParameterError,
)

# Import string utilities
from ..Shared.string_utils import normalize_match_key, normalize_text
from ..Shared.ws_text import candidate_texts, read_text
from ..Shared.object_resolution import concrete

# Shared withdrawal message for the five example media methods (issue #831).
_EXAMPLE_MEDIA_WITHDRAWN = (
    "ExampleOperations media methods (GetMediaFiles, GetMediaCount, "
    "AddMediaFile, RemoveMediaFile, MoveMediaFile) are withdrawn: "
    "ILexExampleSentence has no media collection. In surveyed projects FLEx "
    "stores example audio as a file name in the audio writing-system "
    "alternative of the Example field; writing that alternative with "
    "ExampleOperations.SetExample(example, text, wsHandle) is the expected "
    "route (not yet exercised by flexicon tests). No dedicated audio methods "
    "ship in 4.14.0; these methods are removed in 5.0."
)


class ExampleOperations(BaseOperations):
    """
    This class provides operations for managing example sentences in a FieldWorks project.

    Example sentences illustrate the usage of lexical senses in context. Each example
    can have vernacular text, translations in multiple analysis languages, and
    references to source texts. Example audio in surveyed projects is stored as a
    file name in the audio writing-system alternative of the ``Example`` field
    (use :meth:`SetExample` with ``wsHandle``); ``ILexExampleSentence`` has no
    media collection, and the dedicated media helper methods are withdrawn (issue
    #831, removal in 5.0).

    Usage::

        from flexicon import FLExProject, ExampleOperations

        project = FLExProject()
        project.OpenProject("my project", writeEnabled=True)

        exampleOps = ExampleOperations(project)

        # Get first entry and sense
        entry = project.LexiconAllEntries().__next__()
        sense = entry.SensesOS[0] if entry.SensesOS.Count > 0 else None

        # Get all examples for a sense
        for example in exampleOps.GetAll(sense):
            text = exampleOps.GetExample(example)
            trans = exampleOps.GetTranslation(example)
            print(f"Example: {text}")
            print(f"Translation: {trans}")

        # Create a new example
        example = exampleOps.Create(sense, "The cat sat on the mat.")
        exampleOps.SetTranslation(example, "Le chat s'est assis sur le tapis.")
        exampleOps.SetReference(example, "Example Corpus 1.23")

        project.CloseProject()
    """

    def __init__(self, project):
        """
        Initialize ExampleOperations with a FLExProject instance.

        Args:
            project: The FLExProject instance to operate on.
        """
        super().__init__(project)
        # Per-thread remap state (#1047): one shared project.Examples must not
        # race across concurrent syncs or leak across unrelated applies.
        self._translation_guid_replacement_tls = threading.local()

    def _GetSequence(self, parent):
        """
        Specify which sequence to reorder for examples.
        For Example, we reorder sense.ExamplesOS
        """
        return parent.ExamplesOS

    @wrap_enumerable
    @OperationsMethod
    def GetAll(self, sense_or_hvo=None):
        """
        Get example sentences for a sense or all examples in the project.

        Args:
            sense_or_hvo: Optional ILexSense object or HVO.
                         If provided, returns examples for that sense only.
                         If None, returns ALL examples in the entire project.

        Returns:
            EnumerableWrapper[ILexExampleSentence]: Each example sentence.

        Example:
            >>> exampleOps = ExampleOperations(project)
            >>>
            >>> # Get examples for a specific sense
            >>> entry = project.LexiconAllEntries().__next__()
            >>> sense = entry.SensesOS[0]
            >>> for example in exampleOps.GetAll(sense):
            ...     text = exampleOps.GetExample(example)
            ...     print(f"Example: {text}")
            Example: The dog ran quickly.
            Example: Dogs run faster than cats.
            >>>
            >>> # Get ALL examples in entire project
            >>> for example in exampleOps.GetAll():
            ...     text = exampleOps.GetExample(example)
            ...     print(f"Example: {text}")

        Notes:
            - When called with no argument, iterates all examples in project
            - When called with sense, returns only that sense's examples
            - Returns examples in the order they appear in FLEx
            - Returns empty generator if no examples exist
            - Examples are ordered collections (can be reordered)

        See Also:
            Create, Delete, Reorder
        """
        if sense_or_hvo is None:
            # Iterate ALL examples in entire project
            for entry in self.project.lexDB.Entries:
                for sense in entry.AllSenses:  # Includes subsenses
                    for example in sense.ExamplesOS:
                        yield example
        else:
            # Iterate examples for specific sense
            sense = self._Resolve(sense_or_hvo, "LexSense")
            for example in sense.ExamplesOS:
                yield example

    @OperationsMethod
    def Create(self, sense_or_hvo, example_text, wsHandle=None, guid=None):
        """
        Create a new example sentence for a lexical sense.

        Args:
            sense_or_hvo: The ILexSense object or HVO.
            example_text (str): The example sentence text.
            wsHandle: Optional writing system handle. Defaults to vernacular WS.
            guid (optional): GUID for the new example (``System.Guid`` or
                string), e.g. to keep a source example's identity when
                importing it (#973). None (default) mints a new one. If LCM
                refuses it, a WARNING is logged and a new GUID is used.

        Returns:
            ILexExampleSentence: The newly created example object.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If sense_or_hvo or example_text is None.
            FP_ParameterError: If example_text is empty.

        Example:
            >>> exampleOps = ExampleOperations(project)
            >>> entry = project.LexiconAllEntries().__next__()
            >>> sense = entry.SensesOS[0]
            >>> example = exampleOps.Create(sense, "The cat slept.")
            >>> print(exampleOps.GetExample(example))
            The cat slept.

            >>> # Create with specific writing system
            >>> example = exampleOps.Create(sense, "Le chat dort.",
            ...                              project.WSHandle('fr'))

        Notes:
            - The example is added to the end of the sense's examples list
            - You can add translations after creation using SetTranslation()
            - Audio file names use the audio writing-system alternative via
              SetExample(..., wsHandle=...) (issue #831; not a MediaFilesOS API)
            - Use vernacular writing system for the example text

        See Also:
            Delete, SetExample, SetTranslation
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(sense_or_hvo, "sense_or_hvo")
        self._ValidateParam(example_text, "example_text")

        self._ValidateStringNotEmpty(example_text, "example_text")

        sense = self._Resolve(sense_or_hvo, "LexSense")
        wsHandle = self.__WSHandleVern(wsHandle)

        # Create the new example using the factory
        factory = self.project.project.ServiceLocator.GetService(ILexExampleSentenceFactory)

        with self._TransactionCM("Create example"):
            # factory.Create() is the first mutation; kept inside the transaction
            # so the object is owned atomically with its Add() and property writes.
            # Added to the end of the sense's examples (must be done before
            # setting properties)
            example = self._CreateOwnedWithGuid(factory, guid, sense, sense.ExamplesOS.Add, "ILexExampleSentence")

            # Set example text
            mkstr = TsStringUtils.MakeString(example_text, wsHandle)
            example.Example.set_String(wsHandle, mkstr)

            return example

    @OperationsMethod
    def Delete(self, example_or_hvo):
        """
        Delete an example sentence.

        Args:
            example_or_hvo: The ILexExampleSentence object or HVO to delete.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If example_or_hvo is None.

        Example:
            >>> exampleOps = ExampleOperations(project)
            >>> entry = project.LexiconAllEntries().__next__()
            >>> sense = entry.SensesOS[0]
            >>> examples = list(exampleOps.GetAll(sense))
            >>> if len(examples) > 0:
            ...     exampleOps.Delete(examples[-1])

        Warning:
            - Deletion is permanent and cannot be undone
            - All translations and associated data are also deleted
            - Media file links are removed (but files themselves remain)

        Notes:
            - Removes the example from the owning sense's collection
            - Automatically removes all translations

        See Also:
            Create, GetAll
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(example_or_hvo, "example_or_hvo")

        example = self._Resolve(example_or_hvo, "LexExampleSentence")

        # ExamplesOS lives on ILexSense (the concrete owner), not on the
        # base ICmObject that pythonnet returns from .Owner. The prior
        # hasattr(owner, "ExamplesOS") was always False on the base type
        # and Delete silently no-op'd. Route through _GetTypedOwner to
        # recover the concrete ILexSense first. Same shape as #160 / #98.
        # (issue #162)
        sense = self._GetTypedOwner(example)
        if sense is None or not hasattr(sense, "ExamplesOS"):
            raise FP_ParameterError("Example has no owning sense with ExamplesOS")

        # Membership by HVO (issue #810). ExamplesOS can yield bare interface
        # views while callers pass cast handles from Object(hvo); Remove with
        # the wrong proxy is a silent no-op on live LCM (cf. #552 Duplicate).
        target_hvo = int(example.Hvo)
        members = self._Members(sense, "ExamplesOS")
        member_to_remove = members.get(target_hvo)
        if member_to_remove is None:
            raise FP_ParameterError(
                "Example is not a member of ExamplesOS"
            )

        with self._TransactionCM("Delete example"):
            members.remove(member_to_remove)

    @OperationsMethod
    def Duplicate(self, item_or_hvo, insert_after=True, deep=False):
        """
        Duplicate an example sentence, creating a new copy with a new GUID.

        Args:
            item_or_hvo: The ILexExampleSentence object or HVO to duplicate.
            insert_after (bool): If True (default), insert after the source example.
                                If False, insert at end of parent's examples list.
            deep (bool): If True, also duplicate owned objects (translations).
                        If False (default), only copy simple properties.

        Returns:
            ILexExampleSentence: The newly created duplicate example with a new GUID.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If item_or_hvo is None.

        Example:
            >>> exampleOps = ExampleOperations(project)
            >>> entry = project.LexiconAllEntries().__next__()
            >>> sense = entry.SensesOS[0]
            >>> examples = list(exampleOps.GetAll(sense))
            >>> if examples:
            ...     # Shallow duplicate (no translations)
            ...     dup = exampleOps.Duplicate(examples[0])
            ...     print(f"Original: {exampleOps.GetGuid(examples[0])}")
            ...     print(f"Duplicate: {exampleOps.GetGuid(dup)}")
            Original: 12345678-1234-1234-1234-123456789abc
            Duplicate: 87654321-4321-4321-4321-cba987654321
            ...
            ...     # Deep duplicate (includes translations)
            ...     deep_dup = exampleOps.Duplicate(examples[0], deep=True)
            ...     trans = exampleOps.GetTranslation(deep_dup)
            ...     print(f"Translation: {trans}")

        Notes:
            - Factory.Create() automatically generates a new GUID
            - insert_after=True preserves the original example's position/priority
            - Simple properties copied: Example (MultiString), Reference,
              DoNotPublishInRC
            - Owned objects (deep=True): TranslationsOC
            - LiftResidue is not copied (import-specific data)
            - No media-collection handling (ILexExampleSentence has none; issue #831)

        See Also:
            Create, Delete, GetGuid
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(item_or_hvo, "item_or_hvo")

        # Get source example and parent.  Cast owner to its concrete
        # ILexSense (the only LCM owner of ILexExample) so ExamplesOS is
        # reachable. Raw source.Owner is typed ICmObject; hasattr(...,
        # "ExamplesOS") returns False there, silently no-opping Duplicate.
        source = self._Resolve(item_or_hvo, "LexExampleSentence")
        parent = self._GetTypedOwner(source)
        if parent is None:
            raise FP_ParameterError("Example has no owning sense")

        # Create new example using factory (auto-generates new GUID)
        factory = self.project.project.ServiceLocator.GetService(ILexExampleSentenceFactory)

        with self._TransactionCM("Duplicate example"):
            duplicate = factory.Create()

            # Determine insertion position
            if insert_after:
                # Index by HVO (issue #552). ExamplesOS can yield bare interface
                # views whose Python identity differs from source.
                self._Members(parent, "ExamplesOS").insert_after(source, duplicate)
            else:
                # Insert at end
                parent.ExamplesOS.Add(duplicate)

            # Copy simple MultiString properties (AFTER adding to parent)
            duplicate.Example.CopyAlternatives(source.Example)

            # Reference is a single-WS ITsString (immutable, so sharing
            # the reference is safe -- same pattern as the sense copy in
            # LexSenseOperations.__copy_sense_content). The docstring
            # has always claimed it is copied; it was not.
            duplicate.Reference = source.Reference

            for pub in source.DoNotPublishInRC:
                duplicate.DoNotPublishInRC.Add(pub)

            # Handle owned objects if deep=True
            if deep:
                for translation in source.TranslationsOC:
                    new_trans = self._CreateTranslationOnExample(
                        duplicate, translation.TypeRA
                    )
                    new_trans.Translation.CopyAlternatives(
                        translation.Translation
                    )

            return duplicate

    # ========== SYNC INTEGRATION METHODS ==========

    @OperationsMethod
    def GetSyncableProperties(self, item, include_stored_inactive=False):
        """
        Get all syncable properties of an example sentence for comparison.

        Args:
            item: The ILexExampleSentence object.

        Returns:
            dict: Dictionary mapping property names to their values:
                - MultiString properties as dicts {ws: text}
                - Atomic properties as simple values
                - TranslationsOC: list of dicts, one per owned ICmTranslation:
                  ``{"Guid": str, "Translation": {ws: text}, "TypeRA": str or
                  None}``. ``TypeRA`` is None for a translation with no type.
        """
        props = {}

        # MultiString properties
        # Example - the example sentence in various writing systems
        example_dict = {}
        if hasattr(item, "Example"):
            for ws_def in self._WritingSystemsForSyncExport(include_stored_inactive):
                text = normalize_text(
                    ITsString(item.Example.get_String(ws_def.Handle)).Text
                )
                if text:
                    example_dict[ws_def.Id] = text
        props["Example"] = example_dict

        # Reference - ILexExampleSentence.Reference is ITsString (single-string),
        # NOT IMultiString. Treating it as IMultiString with a WS-handle loop would
        # raise AttributeError at runtime because ITsString has no get_String(handle)
        # method. (P0 bug fix -- Category 8 same-name field: ILexEtymology.Reference
        # is IMultiString, ILexExampleSentence.Reference is ITsString.) Emitted as
        # {ws_id: text} so its writing system survives the round trip (#957).
        if hasattr(item, "Reference"):
            props["Reference"] = self._ReadTsStringByWs(item.Reference)
        else:
            props["Reference"] = {}

        # TranslationsOC - owned collection of ICmTranslation objects.
        # Each ICmTranslation has:
        #   Guid: its identity, kept by ApplySyncableProperties (#985)
        #   Translation: IMultiString (text per writing system)
        #   TypeRA: ICmPossibility (e.g. "Free translation") -- serialized as GUID string
        # Serialize as a list of dicts (order-preserving, matching TranslationsOC order).
        translations_list = []
        if hasattr(item, "TranslationsOC"):
            for trans in item.TranslationsOC:
                trans_text_dict = {}
                if hasattr(trans, "Translation"):
                    for ws_def in self._WritingSystemsForSyncExport(include_stored_inactive):
                        text = normalize_text(
                            ITsString(trans.Translation.get_String(ws_def.Handle)).Text
                        )
                        if text:
                            trans_text_dict[ws_def.Id] = text
                type_guid = None
                type_name = None
                type_abbrev = None
                if hasattr(trans, "TypeRA") and trans.TypeRA is not None:
                    type_ra = trans.TypeRA
                    type_guid = str(type_ra.Guid)
                    type_name = read_text(type_ra.Name) or None
                    type_abbrev = read_text(type_ra.Abbreviation) or None
                row_out = {
                    "Guid": str(trans.Guid),
                    "Translation": trans_text_dict,
                    "TypeRA": type_guid,
                }
                if type_name:
                    row_out["TypeName"] = type_name
                if type_abbrev:
                    row_out["TypeAbbrev"] = type_abbrev
                translations_list.append(row_out)
        props["TranslationsOC"] = translations_list

        # DoNotPublishInRC - publication exclusion reference collection,
        # serialized as a frozenset of GUID strings (same pattern as
        # LexSense/LexEntry). ApplySyncableProperties leaves the key in
        # the base-class pass-through, whose generic *RC handling
        # rebuilds the collection by GUID.
        if hasattr(item, "DoNotPublishInRC"):
            props["DoNotPublishInRC"] = frozenset(
                str(pub.Guid) for pub in item.DoNotPublishInRC
            )
        else:
            props["DoNotPublishInRC"] = frozenset()

        return props

    @OperationsMethod
    def ApplySyncableProperties(
        self, item, props, ws_map=None, fill_gaps=False, strict_translation_types=False
    ):
        """
        Apply a syncable-properties dict onto an ILexExampleSentence item.

        Extends the base implementation to handle:
        - TranslationsOC: owned collection of ICmTranslation objects. The target
          ends up with exactly the payload's translations, matched by GUID: one
          the example already owns is updated in place, a missing one is created
          with the source GUID (#985), and any other is removed.

        Args:
            item: Target ILexExampleSentence (must already exist in target project).
            props: dict produced by GetSyncableProperties on a source example.
            ws_map: Optional source->target writing-system Id mapping.
            fill_gaps (bool): When True, only write fields whose current target
                value is empty/absent; passed through to BaseOperations.
                TranslationsOC is always applied regardless (domain has not
                ruled on it).
            strict_translation_types (bool): When False (default), a
                translation whose ``TypeRA`` GUID is absent in the target is
                matched by ``TypeName`` / ``TypeAbbrev`` when present, then
                kept as untyped text with a warning (#994). When True, that
                case raises instead (the #991 behaviour).

        Raises:
            FP_ParameterError: If a translation cannot be kept as given. The
                example and its translations are left unchanged when:

                - ``strict_translation_types`` is True and its type cannot be
                  resolved in this project's translation types (#994);
                - its ``TypeRA`` GUID is absent, no name/abbrev matches, and
                  ``strict_translation_types`` is True.

            Translation ``Guid`` values are matched in place when this example
            already owns the translation (#985). For rows that would create a
            new translation, a malformed ``Guid``, a duplicate ``Guid`` within
            the payload, or a ``Guid`` already used elsewhere in the project
            is logged and a fresh identity is assigned (#1008), consistent with
            ``_CreateWithGuid`` / sync callers that cannot handle an escape.
            Each requested-to-assigned mapping is available from
            :meth:`GetLastTranslationGuidReplacements` after the call (#1012).

        Note:
            Reference (a single ITsString) is applied by the base class, in
            the writing system of its ``{ws_id: text}`` value through
            ``ws_map`` (#957); it used to be forced into the target's default
            analysis writing system. Like every other single string it now
            honours fill_gaps.
        """
        self._EnsureWriteEnabled()
        self._ResetTranslationGuidReplacements()

        try:
            _special_fields = ("TranslationsOC",)
            remaining_props = {}
            special_props = {}
            for k, v in props.items():
                if k in _special_fields:
                    special_props[k] = v
                else:
                    remaining_props[k] = v

            translations_data = special_props.get("TranslationsOC")
            plan = None
            if isinstance(translations_data, list):
                # Everything that can be rejected is rejected here, before the
                # first write, so a bad row never costs existing translations.
                plan = self.__PlanTranslations(
                    item,
                    translations_data,
                    ws_map,
                    strict_translation_types=strict_translation_types,
                )
            elif "TranslationsOC" in special_props:
                logger.warning(
                    "[WARN] ApplySyncableProperties: TranslationsOC expected list, "
                    "got %s -- skipping", type(translations_data).__name__
                )

            with self._TransactionCM("Apply example sync properties"):
                # Apply plain / multistring fields via base class.
                super().ApplySyncableProperties(item, remaining_props, ws_map=ws_map, fill_gaps=fill_gaps)
                if plan is not None:
                    self.__WriteTranslations(item, plan)
        except Exception:
            self._ResetTranslationGuidReplacements()
            raise

    def _EnsureTranslationGuidTls(self):
        if not hasattr(self, "_translation_guid_replacement_tls"):
            self._translation_guid_replacement_tls = threading.local()

    def _TranslationGuidReplacementBucket(self):
        """Thread-local dict for the current apply's translation Guid remaps."""
        self._EnsureTranslationGuidTls()
        bucket = getattr(self._translation_guid_replacement_tls, "replacements", None)
        if bucket is None:
            bucket = {}
            self._translation_guid_replacement_tls.replacements = bucket
        return bucket

    def _ResetTranslationGuidReplacements(self):
        """Clear translation Guid remap state for the current thread."""
        self._EnsureTranslationGuidTls()
        self._translation_guid_replacement_tls.replacements = {}

    @OperationsMethod
    def GetLastTranslationGuidReplacements(self):
        """
        Translation ``Guid`` remappings from the most recent
        :meth:`ApplySyncableProperties` call on this operations instance.

        When a create-row ``Guid`` was unusable and a fresh identity was
        assigned (#1008), each entry maps the ``Guid`` string from the
        payload (lower-case when it was a valid GUID) to the ``Guid`` LCM
        stored on the new ``ICmTranslation``. The dict is empty when nothing
        was replaced.

        Remap state is **thread-local** on this operations instance (#1047):
        call this method from the **same thread** that ran
        :meth:`ApplySyncableProperties`. Reading from another thread returns
        ``{}`` because that thread has no apply bucket. Concurrent applies on
        shared ``ExampleOperations`` each keep a separate map on their own
        thread.

        After a ``flexicon.sync`` merge path records remaps it may call
        :meth:`TakeLastTranslationGuidReplacements`, which clears the bucket;
        a subsequent ``GetLast…`` is then ``{}`` even when remaps occurred
        (#1019). Sync authors should read merger / ``SyncResult`` state.

        Returns:
            dict: ``{source_guid_str: assigned_guid_str}``

        Example:
            >>> exampleOps.ApplySyncableProperties(example, props)
            >>> remap = exampleOps.GetLastTranslationGuidReplacements()
            >>> if remap:
            ...     source_g, assigned_g = next(iter(remap.items()))
        """
        return dict(self._TranslationGuidReplacementBucket())

    @OperationsMethod
    def TakeLastTranslationGuidReplacements(self):
        """
        Return and clear translation ``Guid`` remaps from the most recent
        :meth:`ApplySyncableProperties` call (#1019).

        Like :meth:`GetLastTranslationGuidReplacements`, the stored map is
        **thread-local**: only the thread that ran the apply has state to
        take; other threads receive ``{}``.

        ``flexicon.sync`` merge paths use this so per-instance ops state
        cannot leak to a later update or a direct
        :meth:`GetLastTranslationGuidReplacements` read on another object.
        """
        out = dict(self._TranslationGuidReplacementBucket())
        self._ResetTranslationGuidReplacements()
        return out

    def _TranslationReplacementKey(self, guid_value):
        """Key for per-apply translation Guid remap entries (payload side)."""
        if guid_value is None:
            return None
        text = str(guid_value)
        try:
            self._ParseGuidArg(text)
        except FP_ParameterError:
            return text
        return text.lower()

    def __WalkTranslationTypes(self):
        """Each translation type in TranslationTagsOA, including subtypes."""
        tags = self.project.lp.TranslationTagsOA
        pending = list(tags.PossibilitiesOS) if tags is not None else []
        while pending:
            tag = pending.pop(0)
            yield tag
            pending.extend(getattr(tag, "SubPossibilitiesOS", None) or ())

    def __TranslationTypesByGuid(self):
        """Translation types as ``{lower-case GUID string: ICmPossibility}``."""
        return {str(tag.Guid).lower(): tag for tag in self.__WalkTranslationTypes()}

    def __TranslationTypesByLabel(self):
        """Normalized type name/abbreviation -> ICmPossibility (first wins)."""
        lp = self.project.lp
        by_label = {}
        for tag in self.__WalkTranslationTypes():
            for attr in ("Name", "Abbreviation"):
                field = getattr(tag, attr, None)
                if field is None:
                    continue
                for text in candidate_texts(field, lp):
                    key = normalize_match_key(text, casefold=True).strip()
                    if key and key not in by_label:
                        by_label[key] = tag
        return by_label

    def __MatchTranslationType(self, row, types_by_guid, types_by_label, strict):
        """
        Map a TranslationsOC row to a target ICmPossibility, or None (untyped).

        Order: ``TypeRA`` GUID, ``TypeName``, ``TypeAbbrev`` (#994).
        """
        type_guid = row.get("TypeRA")
        if not type_guid:
            return None

        type_obj = types_by_guid.get(str(type_guid).lower())
        if type_obj is not None:
            return type_obj

        for label in (row.get("TypeName"), row.get("TypeAbbrev")):
            if not label:
                continue
            key = normalize_match_key(label, casefold=True).strip()
            if key:
                type_obj = types_by_label.get(key)
                if type_obj is not None:
                    return type_obj

        if strict:
            raise FP_ParameterError(
                f"Translation type {type_guid} is not in this project's "
                "translation types, so the translation cannot be copied "
                "with its type. Add the type first, or set TypeRA to None "
                "to keep the text without a type."
            )

        logger.warning(
            "[WARN] ApplySyncableProperties: translation type %s is not in "
            "this project and did not match any type name or abbreviation; "
            "keeping translation text without a type.",
            type_guid,
        )
        return None

    def __GuidInUse(self, guid):
        """
        True if any object in this project has ``guid``.

        Checked up front because LCM does not refuse the clash:
        ``ICmTranslationFactory.Create(owner, type, guid)`` returns normally for
        a GUID another example's translation already has (live, 2026-12-15, #985).
        """
        # Every FLExProject has Object(); only reduced stand-in projects that
        # cannot look objects up lack it.
        lookup = getattr(self.project, "Object", None)
        if lookup is None:
            return False
        try:
            lookup(guid)
        except FP_ParameterError:
            # Any other exception is not treated as "free" -- a lookup
            # failure we do not model defaults to blocking the GUID (#985).
            return False
        return True

    def __PlanTranslationRowGuid(self, row, existing_by_guid, seen):
        """
        Map a TranslationsOC row to ``(existing, guid, replacement_source)``
        without writing.

        ``existing`` is the ICmTranslation on ``item`` to update, or None to
        create. ``guid`` is the System.Guid to pass to the factory on create,
        or None for a new one. ``replacement_source`` is the payload ``Guid``
        string to record when a fresh identity replaces an unusable one (#1012).
        Rows that update an owned translation keep the payload GUID; create rows
        get a fresh identity when the GUID cannot be used (#1008).
        """
        if row.get("Guid") is None:
            return None, None, None

        raw = row["Guid"]
        try:
            guid = self._ParseGuidArg(raw)
        except FP_ParameterError:
            logger.warning(
                "[WARN] ApplySyncableProperties: translation row has malformed "
                "Guid %r; creating with a new identity.", raw
            )
            return None, None, self._TranslationReplacementKey(raw)

        key = str(guid).lower()
        existing = existing_by_guid.get(key)
        if key in seen:
            logger.warning(
                "[WARN] ApplySyncableProperties: TranslationsOC lists "
                "translation GUID %s more than once; creating duplicate row "
                "with a new identity.", key
            )
            return None, None, key

        seen.add(key)

        if existing is None and self.__GuidInUse(guid):
            logger.warning(
                "[WARN] ApplySyncableProperties: translation GUID %s already "
                "belongs to another object in this project; creating with a "
                "new identity.", key
            )
            return None, None, key

        return existing, guid, None

    def __PlanTranslations(self, item, translations_data, ws_map, strict_translation_types=False):
        """
        Check a TranslationsOC payload against ``item`` without writing.

        Returns:
            list: One ``(existing, guid, type_obj, alts, replacement_source)``
                per row: the ICmTranslation to update or None to create one, the
                ``System.Guid`` to create it with (None for a new one), the
                type to store (None for untyped), ``[(ws handle, text)]``, and
                the payload ``Guid`` key when a fresh identity is assigned.

        Raises:
            FP_ParameterError: See ApplySyncableProperties (translation types
            and projects without any translation type). Unusable create-row
            GUIDs are handled in ``__PlanTranslationRowGuid`` with a warning.
        """
        target_ws_by_id = {
            ws.Id: ws.Handle for ws in self.project.WritingSystems.GetAll()
        }
        # Normalized WS-id index, built at most once per apply call (spec 250
        # C-D4-4).
        ws_resolve_cache = {}
        types = self.__TranslationTypesByGuid()
        types_by_label = self.__TranslationTypesByLabel()
        existing_by_guid = {
            str(trans.Guid).lower(): trans for trans in item.TranslationsOC
        }

        plan = []
        seen = set()
        for row in translations_data:
            if not isinstance(row, dict):
                logger.warning(
                    "[WARN] ApplySyncableProperties: TranslationsOC entry "
                    "is not a dict -- skipped"
                )
                continue

            existing, guid, replacement_source = self.__PlanTranslationRowGuid(
                row, existing_by_guid, seen
            )

            type_obj = self.__MatchTranslationType(
                row,
                types,
                types_by_label,
                strict_translation_types,
            )
            # ICmTranslationFactory has no Create() without a type; planning
            # only needs to know whether creation would be possible.
            if type_obj is None and existing is None:
                if not types:
                    raise FP_ParameterError(
                        "This project has no translation types; LCM needs one "
                        "to create a translation, even an untyped one."
                    )

            alts = []
            for src_ws_id, text in (row.get("Translation") or {}).items():
                if not text:
                    continue
                tgt_ws_id = src_ws_id
                if ws_map:
                    tgt_ws_id = ws_map.get(src_ws_id, tgt_ws_id)
                # Raises on an ambiguous normalized spelling (C-D4-3 step 2b).
                tgt_handle = _resolve_ws_handle(
                    target_ws_by_id, tgt_ws_id, _index_cache=ws_resolve_cache
                )
                if tgt_handle is None:
                    # Not an error: source and target projects legitimately
                    # differ in writing systems (spec 250 Defect 3). Always
                    # logged, mirroring BaseOperations._apply_props_loop.
                    logger.warning(
                        "ApplySyncableProperties: dropping "
                        "ICmTranslation.Translation alt for "
                        "writing system %r (resolved target id "
                        "%r) on %s Hvo=%s -- target project has "
                        "no such writing system, active or in "
                        "its LDML store. Call "
                        "WritingSystemOperations.Ensure(tgt_ws_id, "
                        "...) first to activate or create it if "
                        "this text should be kept.",
                        src_ws_id, tgt_ws_id,
                        type(item).__name__, getattr(item, "Hvo", "?"),
                    )
                    continue
                alts.append((tgt_handle, text))

            plan.append((existing, guid, type_obj, alts, replacement_source))
        return plan

    def _CreateTranslationOnExample(self, example, stored_type_ra=None, guid=None):
        """
        Create an owned ``ICmTranslation`` on ``example``.

        ``ICmTranslationFactory`` exposes only ``Create(owner, type[, guid])``
        (#988). When ``stored_type_ra`` is None, a project translation type is
        borrowed for the factory call and ``TypeRA`` is set to None afterwards
        (#986).
        """
        with self._TransactionCM("Create example translation"):
            create_type = stored_type_ra
            if create_type is None:
                types = self.__TranslationTypesByGuid()
                create_type = next(iter(types.values()), None)
                if create_type is None:
                    raise FP_ParameterError(
                        "This project has no translation types; LCM needs one "
                        "to create a translation, even an untyped one."
                    )
            factory = self.project.project.ServiceLocator.GetService(
                ICmTranslationFactory
            )
            guid_args = () if guid is None else (guid,)
            trans = factory.Create(example, create_type, *guid_args)
            example.TranslationsOC.Add(trans)
            trans.TypeRA = stored_type_ra
            return trans

    def __WriteTranslations(self, item, plan):
        """
        Make ``item.TranslationsOC`` match ``plan`` (from __PlanTranslations).

        Joins the caller's transaction (nesting-aware).
        """
        kept = {str(row[0].Guid).lower() for row in plan if row[0] is not None}
        stale = [
            trans for trans in item.TranslationsOC
            if str(trans.Guid).lower() not in kept
        ]

        with self._TransactionCM("Apply example translations"):
            for trans in stale:
                self._Members(item, "TranslationsOC").remove(trans)

            all_handles = [ws.Handle for ws in self.project.WritingSystems.GetAll()]
            for existing, guid, type_obj, alts, replacement_source in plan:
                trans = existing
                if trans is None:
                    trans = self._CreateTranslationOnExample(item, type_obj, guid)
                    if replacement_source is not None:
                        self._TranslationGuidReplacementBucket()[replacement_source] = str(
                            trans.Guid
                        )
                else:
                    trans.TypeRA = type_obj
                if existing is not None:
                    # Only touch what differs, so unchanged text keeps its
                    # embedded formatting.
                    current = {
                        handle: ITsString(trans.Translation.get_String(handle)).Text
                        for handle in all_handles
                    }
                    wanted = dict(alts)
                    for handle, text in current.items():
                        if text and handle not in wanted:
                            trans.Translation.set_String(handle, None)
                    alts = [(h, text) for h, text in alts if current.get(h) != text]
                for tgt_handle, text in alts:
                    trans.Translation.set_String(
                        tgt_handle,
                        TsStringUtils.MakeString(text, tgt_handle)
                    )

    @OperationsMethod
    def CompareTo(self, item1, item2, ops1=None, ops2=None):
        """
        Compare two example sentences and return their differences.

        Args:
            item1: The first ILexExampleSentence object.
            item2: The second ILexExampleSentence object.
            ops1: Optional ExampleOperations instance for item1.
            ops2: Optional ExampleOperations instance for item2.

        Returns:
            tuple: ``(is_different, differences)`` where ``differences`` is a
            :class:`~flexicon.code.Shared.compare_to.CompareToDifferences`
            mapping each property name to ``(value_from_item1,
            value_from_item2)``. When ``TranslationsOC`` differs only by
            per-row GUIDs (same text and type at each index, e.g. after an
            older clear-and-rebuild sync), those rows stay in ``differences``
            and the property name is listed on ``differences.guid_only_keys``
            so sync callers can filter cosmetic drift (#995, #1007).
        """
        ops1 = ops1 or self
        ops2 = ops2 or self

        props1 = ops1.GetSyncableProperties(item1)
        props2 = ops2.GetSyncableProperties(item2)

        differences = CompareToDifferences()
        guid_only_keys = []
        all_keys = set(props1.keys()) | set(props2.keys())
        for key in all_keys:
            val1 = props1.get(key)
            val2 = props2.get(key)
            if val1 != val2:
                differences[key] = (val1, val2)
                if (
                    key == "TranslationsOC"
                    and translation_rows_equal_modulo_guid(val1, val2)
                ):
                    guid_only_keys.append(key)

        if guid_only_keys:
            differences.guid_only_keys = tuple(guid_only_keys)

        is_different = bool(differences)
        return is_different, differences

    @OperationsMethod
    def Reorder(self, sense_or_hvo, example_list):
        """
        Reorder the examples for a sense.

        Args:
            sense_or_hvo: The ILexSense object or HVO.
            example_list: List of ILexExampleSentence objects or HVOs in desired order.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If sense_or_hvo or example_list is None.
            FP_ParameterError: If example_list doesn't contain all examples or
                contains examples not belonging to this sense.

        Example:
            >>> exampleOps = ExampleOperations(project)
            >>> entry = project.LexiconAllEntries().__next__()
            >>> sense = entry.SensesOS[0]
            >>> examples = list(exampleOps.GetAll(sense))
            >>> # Reverse the order
            >>> exampleOps.Reorder(sense, reversed(examples))

        Notes:
            - All examples must be provided in the new order
            - Examples not in the list will be removed
            - All examples must belong to the specified sense
            - This is useful for organizing examples by frequency or importance

        See Also:
            GetAll, Create
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(sense_or_hvo, "sense_or_hvo")
        self._ValidateParam(example_list, "example_list")

        sense = self._Resolve(sense_or_hvo, "LexSense")

        # Convert to list if it's an iterator
        example_list = list(example_list)

        # Resolve all to objects (validates each item exists).
        ordered_hvos = []
        seen_hvo = set()
        for ex in example_list:
            example = self._Resolve(ex, "LexExampleSentence")
            hvo = example.Hvo
            if hvo in seen_hvo:
                raise FP_ParameterError("Duplicate example in example_list")
            seen_hvo.add(hvo)
            ordered_hvos.append(hvo)

        # Partition by HVO (issue #694). ExamplesOS can yield bare interface views
        # while callers pass cast handles from Object(hvo); Python set membership
        # on proxies then rejects valid reorder lists.
        current_hvos = {ex.Hvo for ex in sense.ExamplesOS}
        if set(ordered_hvos) != current_hvos:
            raise FP_ParameterError(
                "Example list must contain exactly the same examples as the sense"
            )

        example_by_hvo = {ex.Hvo: ex for ex in sense.ExamplesOS}
        desired_order = [example_by_hvo[hvo] for hvo in ordered_hvos]

        with self._TransactionCM("Reorder examples"):
            self._ApplySequenceOrder(sense.ExamplesOS, desired_order)

    @OperationsMethod
    def GetExample(self, example_or_hvo, wsHandle=None):
        """
        Get the example text of an example sentence.

        Args:
            example_or_hvo: The ILexExampleSentence object or HVO.
            wsHandle: Optional writing system handle. Defaults to vernacular WS.

        Returns:
            str: The example text, or empty string if not set.

        Raises:
            FP_NullParameterError: If example_or_hvo is None.

        Example:
            >>> exampleOps = ExampleOperations(project)
            >>> entry = project.LexiconAllEntries().__next__()
            >>> sense = entry.SensesOS[0]
            >>> examples = list(exampleOps.GetAll(sense))
            >>> if examples:
            ...     text = exampleOps.GetExample(examples[0])
            ...     print(text)
            The dog ran quickly.

            >>> # Get in specific writing system
            >>> text_fr = exampleOps.GetExample(examples[0],
            ...                                   project.WSHandle('fr'))

        Notes:
            - Returns empty string if text not set in specified writing system
            - Use vernacular writing system for example sentences
            - Different writing systems can contain different text

        See Also:
            SetExample, Create
        """
        self._ValidateParam(example_or_hvo, "example_or_hvo")

        example = self._Resolve(example_or_hvo, "LexExampleSentence")
        wsHandle = self.__WSHandleVern(wsHandle)

        text = ITsString(example.Example.get_String(wsHandle)).Text
        # _NormalizeMultiString turns "***" into "" but leaves None alone.
        # GetExample's docstring promises a str (empty when unset), so coerce
        # the None-on-unset case to "" as well -- callers do not expect to
        # have to .startswith()-guard the return value.
        return self._NormalizeMultiString(text) or ""

    @OperationsMethod
    def SetExample(self, example_or_hvo, text, wsHandle=None):
        """
        Set the example text of an example sentence.

        Args:
            example_or_hvo: The ILexExampleSentence object or HVO.
            text (str): The new example text.
            wsHandle: Optional writing system handle. Defaults to vernacular WS.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If example_or_hvo or text is None.

        Example:
            >>> exampleOps = ExampleOperations(project)
            >>> entry = project.LexiconAllEntries().__next__()
            >>> sense = entry.SensesOS[0]
            >>> examples = list(exampleOps.GetAll(sense))
            >>> if examples:
            ...     exampleOps.SetExample(examples[0], "The cat ran quickly.")
            ...     print(exampleOps.GetExample(examples[0]))
            The cat ran quickly.

        Notes:
            - Empty string is allowed (clears the text)
            - Use different writing systems for different representations
            - Does not affect translations (update those separately)

        See Also:
            GetExample, Create, SetTranslation
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(example_or_hvo, "example_or_hvo")
        self._ValidateParam(text, "text")

        example = self._Resolve(example_or_hvo, "LexExampleSentence")
        wsHandle = self.__WSHandleVern(wsHandle)

        mkstr = TsStringUtils.MakeString(text, wsHandle)

        with self._TransactionCM("Set example text"):
            example.Example.set_String(wsHandle, mkstr)

    @OperationsMethod
    def GetTranslations(self, example_or_hvo):
        """
        Get all translation objects for an example sentence.

        Args:
            example_or_hvo: The ILexExampleSentence object or HVO.

        Returns:
            list: List of ICmTranslation objects (empty list if none).

        Raises:
            FP_NullParameterError: If example_or_hvo is None.

        Example:
            >>> exampleOps = ExampleOperations(project)
            >>> entry = project.LexiconAllEntries().__next__()
            >>> sense = entry.SensesOS[0]
            >>> examples = list(exampleOps.GetAll(sense))
            >>> if examples:
            ...     translations = exampleOps.GetTranslations(examples[0])
            ...     for trans in translations:
            ...         wsHandle = project.GetDefaultAnalysisWSHandle()
            ...         text = ITsString(trans.Translation.get_String(wsHandle)).Text
            ...         print(f"Translation: {text}")
            Translation: The dog ran quickly.
            Translation: El perro corrió rápidamente.

        Notes:
            - Returns ICmTranslation objects, not strings
            - To get text, use GetTranslation() for a specific WS
            - Translations are in analysis writing systems
            - Multiple translations can exist for different languages

        See Also:
            GetTranslation, SetTranslation, AddTranslation
        """
        self._ValidateParam(example_or_hvo, "example_or_hvo")

        example = self._Resolve(example_or_hvo, "LexExampleSentence")
        return list(example.TranslationsOC)

    @OperationsMethod
    def GetTranslation(self, example_or_hvo, wsHandle=None):
        """
        Get the translation text for a specific writing system.

        Args:
            example_or_hvo: The ILexExampleSentence object or HVO.
            wsHandle: Optional writing system handle. Defaults to analysis WS.

        Returns:
            str: The translation text, or empty string if not set.

        Raises:
            FP_NullParameterError: If example_or_hvo is None.

        Example:
            >>> exampleOps = ExampleOperations(project)
            >>> entry = project.LexiconAllEntries().__next__()
            >>> sense = entry.SensesOS[0]
            >>> examples = list(exampleOps.GetAll(sense))
            >>> if examples:
            ...     trans = exampleOps.GetTranslation(examples[0])
            ...     print(trans)
            The dog ran quickly.

            >>> # Get Spanish translation
            >>> trans_es = exampleOps.GetTranslation(examples[0],
            ...                                       project.WSHandle('es'))
            >>> print(trans_es)
            El perro corrió rápidamente.

        Notes:
            - Returns empty string if no translation in specified WS
            - Use analysis writing system for translations
            - Searches through all translation objects for matching WS
            - Returns the first match found

        See Also:
            SetTranslation, GetTranslations, GetExample
        """
        self._ValidateParam(example_or_hvo, "example_or_hvo")

        example = self._Resolve(example_or_hvo, "LexExampleSentence")
        wsHandle = self.__WSHandle(wsHandle)

        # Search through translations for this writing system
        for translation in example.TranslationsOC:
            text = ITsString(translation.Translation.get_String(wsHandle)).Text
            if text:
                return text

        return ""

    @OperationsMethod
    def SetTranslation(self, example_or_hvo, text, wsHandle=None):
        """
        Set the translation text for a specific writing system.

        Creates a translation object if one doesn't exist for the writing system.

        Args:
            example_or_hvo: The ILexExampleSentence object or HVO.
            text (str): The translation text.
            wsHandle: Optional writing system handle. Defaults to analysis WS.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If example_or_hvo or text is None.

        Example:
            >>> exampleOps = ExampleOperations(project)
            >>> entry = project.LexiconAllEntries().__next__()
            >>> sense = entry.SensesOS[0]
            >>> example = exampleOps.Create(sense, "El gato durmió.")
            >>> exampleOps.SetTranslation(example, "The cat slept.")
            >>> print(exampleOps.GetTranslation(example))
            The cat slept.

            >>> # Set French translation
            >>> exampleOps.SetTranslation(example, "Le chat a dormi.",
            ...                            project.WSHandle('fr'))

        Notes:
            - Creates new translation object if needed
            - Updates existing translation if already present
            - Use analysis writing system for translations
            - Empty string is allowed (clears the translation)

        See Also:
            GetTranslation, AddTranslation, RemoveTranslation
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(example_or_hvo, "example_or_hvo")
        self._ValidateParam(text, "text")

        example = self._Resolve(example_or_hvo, "LexExampleSentence")
        wsHandle = self.__WSHandle(wsHandle)

        # Find existing translation for this WS or create new one
        translation = None
        for trans in example.TranslationsOC:
            existing_text = ITsString(trans.Translation.get_String(wsHandle)).Text
            if existing_text:  # This translation has content in our WS
                translation = trans
                break

        with self._TransactionCM("Set translation"):
            if translation is None:
                translation = self._CreateTranslationOnExample(example)

            # Set the translation text
            mkstr = TsStringUtils.MakeString(text, wsHandle)
            translation.Translation.set_String(wsHandle, mkstr)

    @OperationsMethod
    def AddTranslation(self, example_or_hvo, text, wsHandle=None):
        """
        Add a new translation to an example sentence.

        This is an alias for SetTranslation() - both create or update translations.

        Args:
            example_or_hvo: The ILexExampleSentence object or HVO.
            text (str): The translation text.
            wsHandle: Optional writing system handle. Defaults to analysis WS.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If example_or_hvo or text is None.

        Example:
            >>> exampleOps = ExampleOperations(project)
            >>> entry = project.LexiconAllEntries().__next__()
            >>> sense = entry.SensesOS[0]
            >>> example = exampleOps.Create(sense, "Le chien a couru.")
            >>> exampleOps.AddTranslation(example, "The dog ran.")
            >>> exampleOps.AddTranslation(example, "El perro corrió.",
            ...                            project.WSHandle('es'))

        Notes:
            - Identical to SetTranslation() in functionality
            - Creates new translation if needed, updates if exists
            - Use for semantic clarity when adding first translation

        See Also:
            SetTranslation, GetTranslation, RemoveTranslation
        """
        self._EnsureWriteEnabled()

        self.SetTranslation(example_or_hvo, text, wsHandle)

    @OperationsMethod
    def RemoveTranslation(self, example_or_hvo, wsHandle=None):
        """
        Remove the translation for a specific writing system.

        Args:
            example_or_hvo: The ILexExampleSentence object or HVO.
            wsHandle: Optional writing system handle. Defaults to analysis WS.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If example_or_hvo is None.

        Example:
            >>> exampleOps = ExampleOperations(project)
            >>> entry = project.LexiconAllEntries().__next__()
            >>> sense = entry.SensesOS[0]
            >>> examples = list(exampleOps.GetAll(sense))
            >>> if examples:
            ...     # Remove English translation
            ...     exampleOps.RemoveTranslation(examples[0])
            ...     # Remove Spanish translation
            ...     exampleOps.RemoveTranslation(examples[0],
            ...                                   project.WSHandle('es'))

        Notes:
            - Sets translation text to empty string for the WS
            - Does not remove the translation object itself
            - If translation has content in other WSs, those are preserved
            - No error if translation doesn't exist

        See Also:
            SetTranslation, AddTranslation, GetTranslation
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(example_or_hvo, "example_or_hvo")

        example = self._Resolve(example_or_hvo, "LexExampleSentence")
        wsHandle = self.__WSHandle(wsHandle)

        # Find and clear translation for this WS. The search and the
        # emptiness test stay outside the bracket so an example with no
        # translation in this WS is a true no-op rather than an empty
        # named undo entry (D5).
        for translation in example.TranslationsOC:
            text = ITsString(translation.Translation.get_String(wsHandle)).Text
            if text:
                with self._TransactionCM("Remove example translation"):
                    translation.Translation.set_String(wsHandle, None)
                break

    @OperationsMethod
    def GetReference(self, example_or_hvo):
        """
        Get the reference (source citation) for an example sentence.

        Args:
            example_or_hvo: The ILexExampleSentence object or HVO.

        Returns:
            str: The reference text, or empty string if not set.

        Raises:
            FP_NullParameterError: If example_or_hvo is None.

        Example:
            >>> exampleOps = ExampleOperations(project)
            >>> entry = project.LexiconAllEntries().__next__()
            >>> sense = entry.SensesOS[0]
            >>> examples = list(exampleOps.GetAll(sense))
            >>> if examples:
            ...     ref = exampleOps.GetReference(examples[0])
            ...     print(f"Reference: {ref}")
            Reference: Genesis 1:1

        Notes:
            - Reference can be a corpus citation, biblical reference, etc.
            - Format is free-form text
            - Commonly used formats: "Book Chapter:Verse", "Corpus ID"
            - Returns empty string if no reference set

        See Also:
            SetReference
        """
        self._ValidateParam(example_or_hvo, "example_or_hvo")

        example = self._Resolve(example_or_hvo, "LexExampleSentence")

        if hasattr(example, "Reference") and example.Reference:
            ref = ITsString(example.Reference).Text
            return self._NormalizeMultiString(ref)
        return ""

    @OperationsMethod
    def SetReference(self, example_or_hvo, reference_text):
        """
        Set the reference (source citation) for an example sentence.

        Args:
            example_or_hvo: The ILexExampleSentence object or HVO.
            reference_text (str): The reference text (e.g., "Genesis 1:1").

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If example_or_hvo or reference_text is None.

        Example:
            >>> exampleOps = ExampleOperations(project)
            >>> entry = project.LexiconAllEntries().__next__()
            >>> sense = entry.SensesOS[0]
            >>> example = exampleOps.Create(sense, "In the beginning...")
            >>> exampleOps.SetReference(example, "Genesis 1:1")
            >>> print(exampleOps.GetReference(example))
            Genesis 1:1

            >>> # Corpus reference
            >>> exampleOps.SetReference(example, "Corpus A, Text 3, Line 12")

        Notes:
            - Reference format is free-form
            - Common formats: biblical citations, corpus IDs, page numbers
            - Empty string is allowed (clears the reference)
            - Use consistent format within a project

        See Also:
            GetReference
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(example_or_hvo, "example_or_hvo")
        self._ValidateParam(reference_text, "reference_text")

        example = self._Resolve(example_or_hvo, "LexExampleSentence")
        wsHandle = self.project.project.DefaultAnalWs

        mkstr = TsStringUtils.MakeString(reference_text, wsHandle)
        with self._TransactionCM("Set example reference"):
            example.Reference = mkstr

    @OperationsMethod
    def GetMediaFiles(self, example_or_hvo):
        """
        Withdrawn: always returns an empty list.

        This method is deprecated and is removed in 5.0. ILexExampleSentence
        has no media collection (no ``MediaFilesOS``), so there is nothing for
        it to read. In surveyed projects FLEx stores example audio as a bare
        file name in the audio writing-system alternative of the Example
        field, which this method never looked at. It now warns and returns ``[]`` without
        touching the project.

        Args:
            example_or_hvo: The ILexExampleSentence object or HVO. Only
                checked for None.

        Returns:
            list: Always an empty list.

        Raises:
            FP_NullParameterError: If example_or_hvo is None.

        Example:
            >>> exampleOps = ExampleOperations(project)
            >>> entry = project.LexiconAllEntries().__next__()
            >>> sense = entry.SensesOS[0]
            >>> examples = list(exampleOps.GetAll(sense))
            >>> if examples:
            ...     media = exampleOps.GetMediaFiles(examples[0])  # DeprecationWarning
            ...     print(f"Media count: {len(media)}")
            Media count: 0

        Notes:
            - Emits DeprecationWarning on every call
            - See the withdrawal message (_EXAMPLE_MEDIA_WITHDRAWN) for the
              expected (not yet tested) way to work with example audio

        See Also:
            GetMediaCount, SetExample
        """
        warnings.warn(_EXAMPLE_MEDIA_WITHDRAWN, DeprecationWarning, stacklevel=2)
        self._ValidateParam(example_or_hvo, "example_or_hvo")
        return []

    @OperationsMethod
    def GetMediaCount(self, example_or_hvo):
        """
        Withdrawn: always returns 0.

        This method is deprecated and is removed in 5.0. ILexExampleSentence
        has no media collection (no ``MediaFilesOS``), so there is nothing to
        count. It now warns and returns 0 without touching the project.

        Args:
            example_or_hvo: The ILexExampleSentence object or HVO. Only
                checked for None.

        Returns:
            int: Always 0.

        Raises:
            FP_NullParameterError: If example_or_hvo is None.

        Example:
            >>> exampleOps = ExampleOperations(project)
            >>> entry = project.LexiconAllEntries().__next__()
            >>> sense = entry.SensesOS[0]
            >>> examples = list(exampleOps.GetAll(sense))
            >>> if examples:
            ...     count = exampleOps.GetMediaCount(examples[0])  # DeprecationWarning
            ...     print(f"This example has {count} media files")
            This example has 0 media files

        Notes:
            - Emits DeprecationWarning on every call

        See Also:
            GetMediaFiles, SetExample
        """
        warnings.warn(_EXAMPLE_MEDIA_WITHDRAWN, DeprecationWarning, stacklevel=2)
        self._ValidateParam(example_or_hvo, "example_or_hvo")
        return 0

    @OperationsMethod
    def AddMediaFile(self, example_or_hvo, file_path, label=None):
        """
        Withdrawn: always raises FP_ParameterError.

        This method is deprecated and is removed in 5.0. It relied on
        ``MediaFilesOS``, which ILexExampleSentence does not have, so it could
        never attach a file. Earlier versions copied the file into
        LinkedFiles and created an ICmFile before failing, leaving an orphan
        on every call. It now warns and raises immediately, before any file
        copy, LCM read, LCM write or transaction.

        Args:
            example_or_hvo: Ignored.
            file_path (str): Ignored.
            label (str, optional): Ignored.

        Raises:
            FP_ParameterError: Always.

        Example:
            >>> exampleOps = ExampleOperations(project)
            >>> entry = project.LexiconAllEntries().__next__()
            >>> sense = entry.SensesOS[0]
            >>> example = exampleOps.Create(sense, "The dog barked loudly.")
            >>> try:
            ...     exampleOps.AddMediaFile(example, "/path/to/audio.wav")
            ... except FP_ParameterError:
            ...     print("Withdrawn: write the audio writing-system alternative instead")
            Withdrawn: write the audio writing-system alternative instead

        Notes:
            - Emits DeprecationWarning, then raises FP_ParameterError
            - Nothing is copied, created or modified
            - To attach audio, writing the audio writing-system alternative
              with SetExample(example, text, wsHandle) is the expected route
              (not yet exercised by flexicon tests)

        See Also:
            SetExample, RemoveMediaFile, MoveMediaFile
        """
        warnings.warn(_EXAMPLE_MEDIA_WITHDRAWN, DeprecationWarning, stacklevel=2)
        raise FP_ParameterError(_EXAMPLE_MEDIA_WITHDRAWN)

    @OperationsMethod
    def RemoveMediaFile(self, example_or_hvo, media_or_hvo):
        """
        Withdrawn: always raises FP_ParameterError.

        This method is deprecated and is removed in 5.0. It relied on
        ``MediaFilesOS``, which ILexExampleSentence does not have, and used to
        do nothing silently. It now warns and raises immediately, before any
        LCM read, write or transaction.

        Args:
            example_or_hvo: Ignored.
            media_or_hvo: Ignored.

        Raises:
            FP_ParameterError: Always.

        Example:
            >>> exampleOps = ExampleOperations(project)
            >>> entry = project.LexiconAllEntries().__next__()
            >>> sense = entry.SensesOS[0]
            >>> examples = list(exampleOps.GetAll(sense))
            >>> if examples:
            ...     try:
            ...         exampleOps.RemoveMediaFile(examples[0], 0)
            ...     except FP_ParameterError:
            ...         print("Withdrawn")
            Withdrawn

        Notes:
            - Emits DeprecationWarning, then raises FP_ParameterError
            - Nothing is modified

        See Also:
            SetExample, AddMediaFile, MoveMediaFile
        """
        warnings.warn(_EXAMPLE_MEDIA_WITHDRAWN, DeprecationWarning, stacklevel=2)
        raise FP_ParameterError(_EXAMPLE_MEDIA_WITHDRAWN)

    @OperationsMethod
    def MoveMediaFile(self, media, from_example_or_hvo, to_example_or_hvo):
        """
        Withdrawn: always raises FP_ParameterError.

        This method is deprecated and is removed in 5.0. It relied on
        ``MediaFilesOS``, which ILexExampleSentence does not have, so there is
        no media collection to move between. It now warns and raises
        immediately, before any LCM read, write or transaction.

        Args:
            media: Ignored.
            from_example_or_hvo: Ignored.
            to_example_or_hvo: Ignored.

        Raises:
            FP_ParameterError: Always.

        Example:
            >>> exampleOps = ExampleOperations(project)
            >>> entry = project.LexiconAllEntries().__next__()
            >>> sense = entry.SensesOS[0]
            >>> examples = list(exampleOps.GetAll(sense))
            >>> if len(examples) >= 2:
            ...     try:
            ...         exampleOps.MoveMediaFile(None, examples[0], examples[1])
            ...     except FP_ParameterError:
            ...         print("Withdrawn")
            Withdrawn

        Notes:
            - Emits DeprecationWarning, then raises FP_ParameterError
            - Nothing is modified

        See Also:
            SetExample, AddMediaFile, RemoveMediaFile
        """
        warnings.warn(_EXAMPLE_MEDIA_WITHDRAWN, DeprecationWarning, stacklevel=2)
        raise FP_ParameterError(_EXAMPLE_MEDIA_WITHDRAWN)

    @OperationsMethod
    def GetOwningSense(self, example_or_hvo):
        """
        Get the lexical sense that owns this example sentence.

        Args:
            example_or_hvo: The ILexExampleSentence object or HVO.

        Returns:
            ILexSense: The owning sense object.

        Raises:
            FP_NullParameterError: If example_or_hvo is None.

        Example:
            >>> exampleOps = ExampleOperations(project)
            >>> entry = project.LexiconAllEntries().__next__()
            >>> sense = entry.SensesOS[0]
            >>> examples = list(exampleOps.GetAll(sense))
            >>> if examples:
            ...     owner = exampleOps.GetOwningSense(examples[0])
            ...     gloss = project.LexiconGetSenseGloss(owner)
            ...     print(f"Example belongs to sense: {gloss}")
            Example belongs to sense: run (verb)

        Notes:
            - Returns the ILexSense that contains this example
            - Useful for navigation and context
            - Examples always have exactly one owning sense

        See Also:
            GetAll, Create
        """
        self._ValidateParam(example_or_hvo, "example_or_hvo")

        example = self._Resolve(example_or_hvo, "LexExampleSentence")
        return concrete(example.Owner)

    @OperationsMethod
    def GetGuid(self, example_or_hvo):
        """
        Get the GUID of an example sentence.

        Args:
            example_or_hvo: The ILexExampleSentence object or HVO.

        Returns:
            System.Guid: The GUID of the example.

        Raises:
            FP_NullParameterError: If example_or_hvo is None.

        Example:
            >>> exampleOps = ExampleOperations(project)
            >>> entry = project.LexiconAllEntries().__next__()
            >>> sense = entry.SensesOS[0]
            >>> examples = list(exampleOps.GetAll(sense))
            >>> if examples:
            ...     guid = exampleOps.GetGuid(examples[0])
            ...     print(f"Example GUID: {guid}")
            Example GUID: 12345678-1234-1234-1234-123456789abc

        Notes:
            - GUIDs are globally unique identifiers
            - Persistent across project versions
            - Use for external references and tracking
            - Same GUID across different copies of the project

        See Also:
            GetOwningSense
        """
        self._ValidateParam(example_or_hvo, "example_or_hvo")

        example = self._Resolve(example_or_hvo, "LexExampleSentence")
        return example.Guid

    # --- Additional Properties ---

    @OperationsMethod
    def GetLiteralTranslation(self, example_or_hvo, wsHandle=None):
        """
        Get the literal translation of an example sentence.

        Args:
            example_or_hvo: Either an ILexExampleSentence object or its HVO
            wsHandle: Optional writing system handle. Defaults to analysis WS.

        Returns:
            str: The literal translation text

        Example:
            >>> sense = list(project.Senses.GetAll())[0]
            >>> examples = project.Examples.GetAll(sense)
            >>> if examples:
            ...     lit_trans = project.Examples.GetLiteralTranslation(examples[0])
            ...     print(lit_trans)
        """
        self._ValidateParam(example_or_hvo, "example_or_hvo")

        example = self._Resolve(example_or_hvo, "LexExampleSentence")
        wsHandle = self.__WSHandleAnalysis(wsHandle)

        return self._NormalizeMultiString(ITsString(example.LiteralTranslation.get_String(wsHandle)).Text)

    @OperationsMethod
    def SetLiteralTranslation(self, example_or_hvo, text, wsHandle=None):
        """
        Set the literal translation of an example sentence.

        Args:
            example_or_hvo: Either an ILexExampleSentence object or its HVO
            text (str): The literal translation text
            wsHandle: Optional writing system handle. Defaults to analysis WS.

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled
            FP_NullParameterError: If example_or_hvo or text is None

        Example:
            >>> sense = list(project.Senses.GetAll())[0]
            >>> examples = project.Examples.GetAll(sense)
            >>> if examples:
            ...     project.Examples.SetLiteralTranslation(examples[0], "word-for-word translation")
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(example_or_hvo, "example_or_hvo")
        self._ValidateParam(text, "text")

        example = self._Resolve(example_or_hvo, "LexExampleSentence")
        wsHandle = self.__WSHandleAnalysis(wsHandle)

        mkstr = TsStringUtils.MakeString(text, wsHandle)

        with self._TransactionCM("Set literal translation"):
            example.LiteralTranslation.set_String(wsHandle, mkstr)

    @OperationsMethod
    def GetDoNotPublishIn(self, example_or_hvo):
        """
        Get the publications this example should not be published in.

        Args:
            example_or_hvo: Either an ILexExampleSentence object or its HVO

        Returns:
            list: List of publication names

        Example:
            >>> sense = list(project.Senses.GetAll())[0]
            >>> examples = project.Examples.GetAll(sense)
            >>> if examples:
            ...     pubs = project.Examples.GetDoNotPublishIn(examples[0])
            ...     print(pubs)
        """
        self._ValidateParam(example_or_hvo, "example_or_hvo")

        example = self._Resolve(example_or_hvo, "LexExampleSentence")

        result = []
        for pub in example.DoNotPublishInRC:
            name = normalize_text(pub.Name.BestAnalysisAlternative.Text) if pub.Name else str(pub.Guid)
            result.append(name)
        return result

    @OperationsMethod
    def AddDoNotPublishIn(self, example_or_hvo, publication):
        """
        Add a publication to exclude this example from.

        Args:
            example_or_hvo: Either an ILexExampleSentence object or its HVO
            publication: Publication name (str) or ICmPossibility object

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled
            FP_NullParameterError: If example_or_hvo or publication is None
            FP_ParameterError: If publication name not found
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(example_or_hvo, "example_or_hvo")
        self._ValidateParam(publication, "publication")

        example = self._Resolve(example_or_hvo, "LexExampleSentence")
        publication = self.__ResolvePublication(publication)

        target_hvo = publication.Hvo
        # Membership by HVO (issue #732). DoNotPublishInRC can yield bare interface
        # views whose Python identity differs from the caller's object.
        if not self._Members(example, "DoNotPublishInRC").contains(target_hvo):
            with self._TransactionCM("Add example publication exclusion"):
                example.DoNotPublishInRC.Add(publication)

    @OperationsMethod
    def RemoveDoNotPublishIn(self, example_or_hvo, publication):
        """
        Remove a publication from the exclude list for this example.

        Args:
            example_or_hvo: Either an ILexExampleSentence object or its HVO
            publication: Publication name (str) or ICmPossibility object

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled
            FP_NullParameterError: If example_or_hvo or publication is None
            FP_ParameterError: If publication name not found
        """
        self._EnsureWriteEnabled()
        self._ValidateParam(example_or_hvo, "example_or_hvo")
        self._ValidateParam(publication, "publication")

        example = self._Resolve(example_or_hvo, "LexExampleSentence")
        publication = self.__ResolvePublication(publication)

        # Membership by HVO (issue #732). DoNotPublishInRC can yield bare interface
        # views whose Python identity differs from the caller's object.
        target_hvo = publication.Hvo
        members = self._Members(example, "DoNotPublishInRC")
        linked = members.get(target_hvo)
        if linked is not None:
            with self._TransactionCM("Remove example publication exclusion"):
                members.remove(linked)

    # --- Private Helper Methods ---

    def __ResolvePublication(self, publication):
        """Resolve a publication name or object to an ICmPossibility."""
        if isinstance(publication, str):
            pub_obj = self.project.Publications.Find(publication)
            if pub_obj is None:
                raise FP_ParameterError(f"Publication '{publication}' not found")
            return pub_obj
        return publication

    def __WSHandle(self, wsHandle):
        """
        Get writing system handle, defaulting to analysis WS for translations.

        Args:
            wsHandle: Optional writing system handle.

        Returns:
            int: The writing system handle.
        """
        if wsHandle is None:
            return self.project.project.DefaultAnalWs
        return self.project._FLExProject__WSHandle(wsHandle, self.project.project.DefaultAnalWs)

    def __WSHandleVern(self, wsHandle):
        """
        Get writing system handle, defaulting to vernacular WS for example text.

        Args:
            wsHandle: Optional writing system handle.

        Returns:
            int: The writing system handle.
        """
        if wsHandle is None:
            return self.project.project.DefaultVernWs
        return self.project._FLExProject__WSHandle(wsHandle, self.project.project.DefaultVernWs)
