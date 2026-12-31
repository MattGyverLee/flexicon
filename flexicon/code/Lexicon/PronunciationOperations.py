#
#   PronunciationOperations.py
#
#   Class: PronunciationOperations
#          Pronunciation operations for FieldWorks Language Explorer
#          projects via SIL Language and Culture Model (LCM) API.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2025
#

import logging

logger = logging.getLogger(__name__)

import System

# Import BaseOperations parent class
from ..Shared.arg_checks import require_lcm_object
from ..BaseOperations import BaseOperations, OperationsMethod, wrap_enumerable

# Import FLEx LCM types
from SIL.LCModel import (
    ILexPronunciationFactory,
    ICmMediaFactory,
)
from SIL.LCModel.Core.KernelInterfaces import ITsString
from SIL.LCModel.Core.Text import TsStringUtils

# Import flexlibs exceptions
from ..FLExProject import (
    FP_ParameterError,
)

# Import string utilities
from ..Shared.string_utils import normalize_text
from ..Shared.object_resolution import concrete


class PronunciationOperations(BaseOperations):
    """
    This class provides operations for managing pronunciations in a FieldWorks project.

    Pronunciations represent the phonetic representation of lexical entries, typically
    using IPA (International Phonetic Alphabet) notation. Each pronunciation can have
    forms in multiple writing systems (e.g., en-fonipa for IPA), associated audio files,
    and optional CV (consonant-vowel) pattern location information.

    This class should be accessed via FLExProject.Pronunciations property.

    Usage::

        from flexicon import FLExProject

        project = FLExProject()
        project.OpenProject("my project", writeEnabled=True)

        # Get all pronunciations for an entry
        entry = list(project.LexiconAllEntries())[0]
        for pron in project.Pronunciations.GetAll(entry):
            ipa = project.Pronunciations.GetForm(pron, "en-fonipa")
            print(f"IPA: {ipa}")

        # Create a new pronunciation
        pron = project.Pronunciations.Create(entry, "rʌn", "en-fonipa")

        # Add audio file
        project.Pronunciations.AddMediaFile(pron, "/path/to/audio.wav")

        # Get media files
        media = project.Pronunciations.GetMediaFiles(pron)
        print(f"Audio files: {len(media)}")

        project.CloseProject()
    """

    def __init__(self, project):
        """
        Initialize PronunciationOperations with a FLExProject instance.

        Args:
            project: The FLExProject instance to operate on.
        """
        super().__init__(project)

    def _GetSequence(self, parent):
        """
        Specify which sequence to reorder for pronunciations.
        For Pronunciation, we reorder entry.PronunciationsOS
        """
        return parent.PronunciationsOS

    # --- Core CRUD Operations ---

    @wrap_enumerable
    @OperationsMethod
    def GetAll(self, entry_or_hvo=None):
        """
        Get all pronunciations for a lexical entry, or all pronunciations in the entire project.

        Args:
            entry_or_hvo: The ILexEntry object or HVO. If None, iterates all pronunciations
                         in the entire project.

        Returns:
            EnumerableWrapper[ILexPronunciation]: Each pronunciation for the entry (or project).

        Example:
            >>> # Get pronunciations for specific entry
            >>> entry = list(project.LexiconAllEntries())[0]
            >>> for pron in project.Pronunciations.GetAll(entry):
            ...     ipa = project.Pronunciations.GetForm(pron, "en-fonipa")
            ...     print(f"IPA: {ipa}")
            IPA: rʌn
            IPA: ɹʌn

            >>> # Get ALL pronunciations in entire project
            >>> for pron in project.Pronunciations.GetAll():
            ...     ipa = project.Pronunciations.GetForm(pron, "en-fonipa")
            ...     print(f"IPA: {ipa}")

        Notes:
            - When entry_or_hvo is provided:
              - Returns pronunciations in the order they appear in FLEx
              - Returns empty generator if entry has no pronunciations
              - Pronunciations are ordered collections (can be reordered)
            - When entry_or_hvo is None:
              - Iterates ALL entries in the project
              - For each entry, yields all pronunciations
              - Useful for project-wide pronunciation operations

        See Also:
            Create, Delete, Reorder
        """
        if entry_or_hvo is None:
            # Iterate ALL pronunciations in entire project
            for entry in self.project.lexDB.Entries:
                if hasattr(entry, "PronunciationsOS"):
                    for pronunciation in entry.PronunciationsOS:
                        yield pronunciation
        else:
            # Iterate pronunciations for specific entry
            entry = self._Resolve(entry_or_hvo, "LexEntry")

            if hasattr(entry, "PronunciationsOS"):
                for pronunciation in entry.PronunciationsOS:
                    yield pronunciation

    @OperationsMethod
    def Create(self, entry_or_hvo, form, wsHandle=None, guid=None):
        """
        Create a new pronunciation for a lexical entry.

        Args:
            entry_or_hvo: The ILexEntry object or HVO.
            form (str): The pronunciation form (typically IPA notation).
            wsHandle: Optional writing system handle. Use "en-fonipa" for IPA,
                     or defaults to vernacular WS.
            guid (optional): GUID for the new pronunciation (``System.Guid`` or
                string), e.g. to keep a source pronunciation's identity when
                importing it (#973, #978). None (default) mints a new one.

        Returns:
            ILexPronunciation: The newly created pronunciation object.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If entry_or_hvo or form is None.
            FP_ParameterError: If form is empty.

        Example:
            >>> entry = list(project.LexiconAllEntries())[0]
            >>> # Create IPA pronunciation
            >>> pron = project.Pronunciations.Create(entry, "rʌn", "en-fonipa")
            >>> print(project.Pronunciations.GetForm(pron, "en-fonipa"))
            rʌn

            >>> # Create with default WS
            >>> pron = project.Pronunciations.Create(entry, "run")

        Notes:
            - The pronunciation is added to the end of the entry's pronunciations list
            - For IPA notation, use "en-fonipa" writing system (English IPA)
            - Other IPA writing systems follow pattern: "{lang}-fonipa" (e.g., "fr-fonipa")
            - Audio files can be added after creation using AddMediaFile()
            - Pronunciation form is set immediately

        See Also:
            Delete, SetForm, AddMediaFile
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(entry_or_hvo, "entry_or_hvo")
        self._ValidateParam(form, "form")

        self._ValidateStringNotEmpty(form, "form")

        entry = self._Resolve(entry_or_hvo, "LexEntry")
        wsHandle = self.__WSHandleVern(wsHandle)

        # Create the new pronunciation using the factory
        factory = self.project.project.ServiceLocator.GetService(ILexPronunciationFactory)

        if not hasattr(entry, "PronunciationsOS"):
            raise FP_ParameterError("Entry does not support pronunciations")

        with self._TransactionCM("Create pronunciation"):
            pronunciation = self._CreateOwnedWithGuid(
                factory, guid, entry, entry.PronunciationsOS.Add, "ILexPronunciation"
            )

            # Set pronunciation form
            mkstr = TsStringUtils.MakeString(form, wsHandle)
            pronunciation.Form.set_String(wsHandle, mkstr)

            return pronunciation

    @OperationsMethod
    def Delete(self, pronunciation_or_hvo):
        """
        Delete a pronunciation.

        Args:
            pronunciation_or_hvo: The ILexPronunciation object or HVO to delete.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If pronunciation_or_hvo is None.

        Example:
            >>> entry = list(project.LexiconAllEntries())[0]
            >>> pronunciations = list(project.Pronunciations.GetAll(entry))
            >>> if pronunciations:
            ...     project.Pronunciations.Delete(pronunciations[0])

        Notes:
            - Permanently removes the pronunciation from the database
            - Associated media files are NOT automatically deleted from disk
            - Cannot be undone
            - The pronunciation is removed from the owning entry's collection

        See Also:
            Create, GetAll
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(pronunciation_or_hvo, "pronunciation_or_hvo")

        pronunciation = self._Resolve(pronunciation_or_hvo, "LexPronunciation")

        # pronunciation.Owner is typed as ICmObject in LCM. pythonnet only
        # surfaces attributes from the static type, so
        # hasattr(entry, "PronunciationsOS") returns False without a cast
        # and the Remove() silently never runs (issue #151).
        entry = concrete(pronunciation.Owner)

        # Membership by HVO (issue #808). PronunciationsOS can yield bare
        # interface views while callers pass cast handles from Object(hvo);
        # Remove with the wrong proxy is a silent no-op on live LCM (cf. #644).
        target_hvo = int(pronunciation.Hvo)
        members = self._Members(entry, "PronunciationsOS")
        member_to_remove = members.get(target_hvo)
        if member_to_remove is None:
            raise FP_ParameterError(
                "Pronunciation is not a member of PronunciationsOS"
            )

        with self._TransactionCM("Delete pronunciation"):
            members.remove(member_to_remove)

    @OperationsMethod
    def Duplicate(self, item_or_hvo, insert_after=True, deep=False):
        """
        Duplicate a pronunciation, creating a new copy with a new GUID.

        Args:
            item_or_hvo: The ILexPronunciation object or HVO to duplicate.
            insert_after (bool): If True (default), insert after the source pronunciation.
                                If False, insert at end of parent's pronunciations list.
            deep (bool): If True, also duplicate owned objects (media files).
                        If False (default), only copy simple properties and references.

        Returns:
            ILexPronunciation: The newly created duplicate pronunciation with a new GUID.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If item_or_hvo is None.

        Example:
            >>> entry = list(project.LexiconAllEntries())[0]
            >>> pronunciations = list(project.Pronunciations.GetAll(entry))
            >>> if pronunciations:
            ...     # Shallow duplicate (no media files)
            ...     dup = project.Pronunciations.Duplicate(pronunciations[0])
            ...     print(f"Original: {project.Pronunciations.GetGuid(pronunciations[0])}")
            ...     print(f"Duplicate: {project.Pronunciations.GetGuid(dup)}")
            ...     ipa = project.Pronunciations.GetForm(dup, "en-fonipa")
            ...     print(f"IPA: {ipa}")
            Original: 12345678-1234-1234-1234-123456789abc
            Duplicate: 87654321-4321-4321-4321-cba987654321
            IPA: rʌn
            ...
            ...     # Deep duplicate (includes media files)
            ...     deep_dup = project.Pronunciations.Duplicate(pronunciations[0], deep=True)
            ...     count = project.Pronunciations.GetMediaCount(deep_dup)
            ...     print(f"Media files: {count}")

        Notes:
            - Factory.Create() automatically generates a new GUID
            - insert_after=True preserves the original pronunciation's position/priority
            - Simple properties copied: Form (MultiString), CVPattern, Tone
            - Reference properties copied: LocationRA
            - Owned objects (deep=True): MediaFilesOS
            - Media entries are duplicated as new ICmMedia objects sharing the source's ICmFile (reference) with Label copied
            - LiftResidue is not copied (import-specific data)

        See Also:
            Create, Delete, GetGuid
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(item_or_hvo, "item_or_hvo")

        # Get source pronunciation and parent
        source = self._Resolve(item_or_hvo, "LexPronunciation")
        # PronunciationsOS is declared only on ILexEntry; cast so pythonnet
        # surfaces the typed collection accessor.
        parent = concrete(source.Owner)

        # Create new pronunciation using factory (auto-generates new GUID)
        factory = self.project.project.ServiceLocator.GetService(ILexPronunciationFactory)

        with self._TransactionCM("Duplicate pronunciation"):
            duplicate = factory.Create()

            # Determine insertion position
            if insert_after:
                # Index by HVO (issue #644). PronunciationsOS can yield bare
                # interface views whose Python identity differs from source.
                self._Members(parent, "PronunciationsOS").insert_after(source, duplicate)
            else:
                # Insert at end
                parent.PronunciationsOS.Add(duplicate)

            # Copy simple MultiString properties (AFTER adding to parent)
            # Use GetString/SetString instead of CopyAlternatives for safer copying
            try:
                duplicate.Form.CopyAlternatives(source.Form)
            except (System.NullReferenceException, AttributeError):
                # Fallback: copy string by string if CopyAlternatives fails
                if hasattr(source, "Form") and source.Form:
                    for ws_id in source.Form.AvailableWritingSystems:
                        try:
                            form_string = source.Form.get_String(ws_id)
                            if form_string:
                                duplicate.Form.set_String(ws_id, form_string)
                        except Exception:
                            # Skip individual strings that fail to copy
                            pass

            # CVPattern / Tone are single-WS ITsStrings (immutable, so
            # sharing the reference is safe); GetSyncableProperties
            # exports both, so Duplicate copies both.
            if hasattr(source, "CVPattern"):
                duplicate.CVPattern = source.CVPattern
            if hasattr(source, "Tone"):
                duplicate.Tone = source.Tone

            # Copy Reference Atomic (RA) properties
            if hasattr(source, "LocationRA"):
                duplicate.LocationRA = source.LocationRA

            # Handle owned objects if deep=True
            if deep and hasattr(source, "MediaFilesOS"):
                # Duplicate media entries. MediaFilesOS holds ICmMedia, which
                # references (does not own) an ICmFile: point the copy at the
                # SAME ICmFile and copy Label (issue #828).
                media_factory = self.project.project.ServiceLocator.GetService(ICmMediaFactory)
                for media in source.MediaFilesOS:
                    new_media = media_factory.Create()
                    duplicate.MediaFilesOS.Add(new_media)
                    new_media.MediaFileRA = media.MediaFileRA
                    new_media.Label.CopyAlternatives(media.Label)

            return duplicate

    # ========== SYNC INTEGRATION METHODS ==========

    @OperationsMethod
    def GetSyncableProperties(self, item, include_stored_inactive=False):
        """
        Get all syncable properties of a pronunciation for comparison.

        Args:
            item: The ILexPronunciation object.

        Returns:
            dict: Dictionary mapping property names to their values.
        """
        props = {}

        # MultiString properties
        # Form - the pronunciation form (typically IPA)
        form_dict = {}
        if hasattr(item, "Form"):
            for ws_def in self._WritingSystemsForSyncExport(include_stored_inactive):
                text = normalize_text(ITsString(item.Form.get_String(ws_def.Handle)).Text)
                if text:
                    form_dict[ws_def.Id] = text
        props["Form"] = form_dict

        # CVPattern / Tone - single-string (ITsString) fields (#826, #970).
        # Emitted per writing system so apply does not retag them in the
        # target's default analysis writing system (#957).
        if hasattr(item, "CVPattern"):
            props["CVPattern"] = self._ReadTsStringByWs(item.CVPattern)
        else:
            props["CVPattern"] = {}
        if hasattr(item, "Tone"):
            props["Tone"] = self._ReadTsStringByWs(item.Tone)
        else:
            props["Tone"] = {}

        # Reference Atomic (RA) properties
        # LocationRA - CV pattern location
        if hasattr(item, "LocationRA") and item.LocationRA:
            props["LocationRA"] = str(item.LocationRA.Guid)
        else:
            props["LocationRA"] = None

        # Note: MediaFilesOS is an Owning Sequence (OS) - not included

        return props

    @OperationsMethod
    def CompareTo(self, item1, item2, ops1=None, ops2=None):
        """
        Compare two pronunciations and return their differences.

        Args:
            item1: The first ILexPronunciation object.
            item2: The second ILexPronunciation object.
            ops1: Optional PronunciationOperations instance for item1.
            ops2: Optional PronunciationOperations instance for item2.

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
    def Reorder(self, entry_or_hvo, pronunciation_list):
        """
        Reorder pronunciations for a lexical entry.

        Args:
            entry_or_hvo: The ILexEntry object or HVO.
            pronunciation_list: List of ILexPronunciation objects in desired order.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If entry_or_hvo or pronunciation_list is None.
            FP_ParameterError: If pronunciation_list is invalid or contains
                              pronunciations not owned by this entry.

        Example:
            >>> entry = list(project.LexiconAllEntries())[0]
            >>> prons = list(project.Pronunciations.GetAll(entry))
            >>> if len(prons) > 1:
            ...     # Reverse the order
            ...     project.Pronunciations.Reorder(entry, list(reversed(prons)))

        Notes:
            - All pronunciations in the list must belong to the entry
            - The list must contain all current pronunciations (no partial reordering)
            - Useful for prioritizing preferred pronunciations
            - Order affects display in FLEx UI

        See Also:
            GetAll, Create
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(entry_or_hvo, "entry_or_hvo")
        self._ValidateParam(pronunciation_list, "pronunciation_list")

        entry = self._Resolve(entry_or_hvo, "LexEntry")

        if not hasattr(entry, "PronunciationsOS"):
            raise FP_ParameterError("Entry does not support pronunciations")

        pronunciation_list = list(pronunciation_list)

        current_count = entry.PronunciationsOS.Count
        if len(pronunciation_list) != current_count:
            raise FP_ParameterError(
                f"Pronunciation list must contain all {current_count} pronunciations"
            )

        ordered_hvos = []
        seen_hvo = set()
        for pron in pronunciation_list:
            pronunciation = self._Resolve(pron, "LexPronunciation")
            hvo = pronunciation.Hvo
            if hvo in seen_hvo:
                raise FP_ParameterError("Duplicate pronunciation in pronunciation_list")
            seen_hvo.add(hvo)
            ordered_hvos.append(hvo)

        # Partition by HVO (issue #700). PronunciationsOS can yield bare interface
        # views while callers pass cast handles from Object(hvo); Python set
        # membership on proxies then rejects valid reorder lists.
        current_hvos = {p.Hvo for p in entry.PronunciationsOS}
        if set(ordered_hvos) != current_hvos:
            raise FP_ParameterError(
                "Pronunciation list must contain exactly the same pronunciations as the entry"
            )

        pronunciation_by_hvo = {p.Hvo: p for p in entry.PronunciationsOS}
        desired_order = [pronunciation_by_hvo[hvo] for hvo in ordered_hvos]

        with self._TransactionCM("Reorder pronunciations"):
            self._ApplySequenceOrder(entry.PronunciationsOS, desired_order)

    # --- Form Management ---

    @OperationsMethod
    def GetForm(self, pronunciation_or_hvo, wsHandle=None):
        """
        Get the pronunciation form (e.g., IPA transcription).

        Args:
            pronunciation_or_hvo: The ILexPronunciation object or HVO.
            wsHandle: Optional writing system handle or tag (e.g., "en-fonipa" for IPA).
                     Defaults to vernacular WS.

        Returns:
            str: The pronunciation form text, or empty string if not set.

        Raises:
            FP_NullParameterError: If pronunciation_or_hvo is None.

        Example:
            >>> pron = list(project.Pronunciations.GetAll(entry))[0]
            >>> # Get IPA form
            >>> ipa = project.Pronunciations.GetForm(pron, "en-fonipa")
            >>> print(f"IPA: {ipa}")
            IPA: rʌn

            >>> # Get default WS form
            >>> form = project.Pronunciations.GetForm(pron)

        Notes:
            - For IPA notation, use "{lang}-fonipa" writing system (e.g., "en-fonipa")
            - Returns empty string if form is not set for the specified WS
            - Can retrieve forms in multiple writing systems if set
            - Pronunciation forms are typically phonetic transcriptions

        See Also:
            SetForm, Create
        """
        self._ValidateParam(pronunciation_or_hvo, "pronunciation_or_hvo")

        pronunciation = self._Resolve(pronunciation_or_hvo, "LexPronunciation")
        wsHandle = self.__WSHandleVern(wsHandle)

        # MultiUnicodeAccessor
        form = ITsString(pronunciation.Form.get_String(wsHandle)).Text
        return self._NormalizeMultiString(form)

    @OperationsMethod
    def SetForm(self, pronunciation_or_hvo, text, wsHandle=None):
        """
        Set the pronunciation form (e.g., IPA transcription).

        Args:
            pronunciation_or_hvo: The ILexPronunciation object or HVO.
            text (str): The pronunciation form text (typically IPA notation).
            wsHandle: Optional writing system handle or tag (e.g., "en-fonipa" for IPA).
                     Defaults to vernacular WS.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If pronunciation_or_hvo or text is None.

        Example:
            >>> pron = list(project.Pronunciations.GetAll(entry))[0]
            >>> # Set IPA form
            >>> project.Pronunciations.SetForm(pron, "ɹʌn", "en-fonipa")

            >>> # Update default WS form
            >>> project.Pronunciations.SetForm(pron, "run")

        Notes:
            - For IPA notation, use "{lang}-fonipa" writing system (e.g., "en-fonipa")
            - Can set forms in multiple writing systems
            - Empty string clears the form for that writing system
            - Forms can contain Unicode IPA characters

        See Also:
            GetForm, Create
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(pronunciation_or_hvo, "pronunciation_or_hvo")
        self._ValidateParam(text, "text")

        pronunciation = self._Resolve(pronunciation_or_hvo, "LexPronunciation")
        wsHandle = self.__WSHandleVern(wsHandle)

        # MultiUnicodeAccessor
        mkstr = TsStringUtils.MakeString(text, wsHandle)

        with self._TransactionCM("Set pronunciation form"):
            pronunciation.Form.set_String(wsHandle, mkstr)


    @OperationsMethod
    def GetCVPattern(self, pronunciation_or_hvo, wsHandle=None):
        """
        Get the CV pattern of a pronunciation.

        Args:
            pronunciation_or_hvo: The ILexPronunciation object or HVO.

        Returns:
            str: The CV pattern, or empty string if not set.

        Raises:
            FP_NullParameterError: If pronunciation_or_hvo is None.

        Example:
            >>> entry = project.LexEntry.Find("run")
            >>> prons = list(project.Pronunciations.GetAll(entry))
            >>> if prons:
            ...     print(project.Pronunciations.GetCVPattern(prons[0]))
            CVC

        Notes:
            - ``CVPattern`` is a single-WS ITsString, not a
              MultiString; the same field ``GetSyncableProperties``
              exports and ``Duplicate`` copies

        See Also:
            SetCVPattern, GetForm, GetTone
        """
        self._ValidateParam(pronunciation_or_hvo, "pronunciation_or_hvo")

        pronunciation = self._Resolve(pronunciation_or_hvo, "LexPronunciation")

        if hasattr(pronunciation, "CVPattern"):
            return self._ReadTsStringForWs(
                pronunciation.CVPattern, self.__WSHandleVern(wsHandle)
        )
        return ""

    @OperationsMethod
    def SetCVPattern(self, pronunciation_or_hvo, text, wsHandle=None):
        """
        Set the CV pattern of a pronunciation.

        Args:
            pronunciation_or_hvo: The ILexPronunciation object or HVO.
            text (str): The CV pattern (e.g. "CVC"). Empty string is
                allowed (clears the pattern).
            wsHandle: Optional writing system handle tagging the
                single ITsString run. Defaults to the vernacular WS,
                like SetForm, since the pattern describes the
                vernacular form.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write
                enabled.
            FP_NullParameterError: If pronunciation_or_hvo or text is
                None.

        Example:
            >>> entry = project.LexEntry.Find("run")
            >>> pron = project.Pronunciations.Create(entry, "r\u028cn")
            >>> project.Pronunciations.SetCVPattern(pron, "CVC")
            >>> print(project.Pronunciations.GetCVPattern(pron))
            CVC

        See Also:
            GetCVPattern, SetForm, SetTone
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(pronunciation_or_hvo, "pronunciation_or_hvo")
        self._ValidateParam(text, "text")

        pronunciation = self._Resolve(pronunciation_or_hvo, "LexPronunciation")
        wsHandle = self.__WSHandleVern(wsHandle)

        mkstr = TsStringUtils.MakeString(text, wsHandle)

        with self._TransactionCM("Set pronunciation CV pattern"):
            pronunciation.CVPattern = mkstr

    @OperationsMethod
    def GetTone(self, pronunciation_or_hvo, wsHandle=None):
        """
        Get the tone of a pronunciation.

        Args:
            pronunciation_or_hvo: The ILexPronunciation object or HVO.

        Returns:
            str: The tone, or empty string if not set.

        Raises:
            FP_NullParameterError: If pronunciation_or_hvo is None.

        Example:
            >>> entry = project.LexEntry.Find("run")
            >>> prons = list(project.Pronunciations.GetAll(entry))
            >>> if prons:
            ...     print(project.Pronunciations.GetTone(prons[0]))

        Notes:
            - ``Tone`` is a single-WS ITsString, not a MultiString;
              the same field ``GetSyncableProperties`` exports and
              ``Duplicate`` copies

        See Also:
            SetTone, GetForm, GetCVPattern
        """
        self._ValidateParam(pronunciation_or_hvo, "pronunciation_or_hvo")

        pronunciation = self._Resolve(pronunciation_or_hvo, "LexPronunciation")

        if hasattr(pronunciation, "Tone"):
            return self._ReadTsStringForWs(
                pronunciation.Tone, self.__WSHandleVern(wsHandle)
        )
        return ""

    @OperationsMethod
    def SetTone(self, pronunciation_or_hvo, text, wsHandle=None):
        """
        Set the tone of a pronunciation.

        Args:
            pronunciation_or_hvo: The ILexPronunciation object or HVO.
            text (str): The tone marking. Empty string is allowed
                (clears the tone).
            wsHandle: Optional writing system handle tagging the
                single ITsString run. Defaults to the vernacular WS,
                like SetForm, since tone is part of the vernacular
                form.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write
                enabled.
            FP_NullParameterError: If pronunciation_or_hvo or text is
                None.

        Example:
            >>> entry = project.LexEntry.Find("run")
            >>> pron = project.Pronunciations.Create(entry, "r\u028cn")
            >>> project.Pronunciations.SetTone(pron, "H")
            >>> print(project.Pronunciations.GetTone(pron))
            H

        See Also:
            GetTone, SetForm, SetCVPattern
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(pronunciation_or_hvo, "pronunciation_or_hvo")
        self._ValidateParam(text, "text")

        pronunciation = self._Resolve(pronunciation_or_hvo, "LexPronunciation")
        wsHandle = self.__WSHandleVern(wsHandle)

        mkstr = TsStringUtils.MakeString(text, wsHandle)

        with self._TransactionCM("Set pronunciation tone"):
            pronunciation.Tone = mkstr

    # --- Media Files ---

    @OperationsMethod
    def GetMediaFiles(self, pronunciation_or_hvo):
        """
        Get all media files (typically audio) associated with a pronunciation.

        Args:
            pronunciation_or_hvo: The ILexPronunciation object or HVO.

        Returns:
            list: List of media file objects (empty list if none).

        Raises:
            FP_NullParameterError: If pronunciation_or_hvo is None.

        Example:
            >>> pron = list(project.Pronunciations.GetAll(entry))[0]
            >>> media = project.Pronunciations.GetMediaFiles(pron)
            >>> for m in media:
            ...     print(f"Media: {m}")
            Media: audio_recording.wav

        Notes:
            - Returns media file objects from MediaFilesOS collection
            - Media files are typically audio recordings of pronunciation
            - Can also include video or other media types
            - File objects contain path and metadata information
            - Empty list if no media files attached

        See Also:
            GetMediaCount, AddMediaFile, RemoveMediaFile
        """
        self._ValidateParam(pronunciation_or_hvo, "pronunciation_or_hvo")

        pronunciation = self._Resolve(pronunciation_or_hvo, "LexPronunciation")

        if hasattr(pronunciation, "MediaFilesOS"):
            return list(pronunciation.MediaFilesOS)
        return []

    @OperationsMethod
    def GetMediaCount(self, pronunciation_or_hvo):
        """
        Get the count of media files associated with a pronunciation.

        Args:
            pronunciation_or_hvo: The ILexPronunciation object or HVO.

        Returns:
            int: The number of media files.

        Raises:
            FP_NullParameterError: If pronunciation_or_hvo is None.

        Example:
            >>> pron = list(project.Pronunciations.GetAll(entry))[0]
            >>> count = project.Pronunciations.GetMediaCount(pron)
            >>> print(f"This pronunciation has {count} audio files")
            This pronunciation has 2 audio files

        Notes:
            - More efficient than len(GetMediaFiles()) for just counting
            - Returns 0 if no media files attached
            - Includes all media types (audio, video, etc.)

        See Also:
            GetMediaFiles, AddMediaFile
        """
        self._ValidateParam(pronunciation_or_hvo, "pronunciation_or_hvo")

        pronunciation = self._Resolve(pronunciation_or_hvo, "LexPronunciation")

        if hasattr(pronunciation, "MediaFilesOS"):
            return pronunciation.MediaFilesOS.Count
        return 0

    @OperationsMethod
    def AddMediaFile(self, pronunciation_or_hvo, file_path, label=None):
        """
        Add a media file (typically audio) to a pronunciation.

        Copies the file to the project's LinkedFiles directory and creates
        a media reference linked to the pronunciation.

        Args:
            pronunciation_or_hvo: The ILexPronunciation object or HVO.
            file_path (str): Path to the external media file to import.
            label (str, optional): Descriptive label for the media file.

        Returns:
            ICmMedia: The created media entry (owned by the pronunciation's
            MediaFilesOS). ``MediaFileRA`` is the ICmFile copied into the project.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If pronunciation_or_hvo or file_path is None.
            FP_ParameterError: If file_path is empty or file doesn't exist.

        Example:
            >>> pron = list(project.Pronunciations.GetAll(entry))[0]
            >>> # Add audio recording
            >>> media = project.Pronunciations.AddMediaFile(
            ...     pron,
            ...     "/path/to/audio.wav",
            ...     label="Speaker pronunciation"
            ... )
            >>> print(f"Added media file")
            Added media file

        Notes:
            - File is copied to LinkedFiles/AudioVisual directory
            - Unique filename generated if collision occurs (audio_1.wav, etc.)
            - Creates an ICmFile (LinkedFiles path) and wraps it in an ICmMedia
              (ICmMediaFactory) added to MediaFilesOS; issue #828
            - Returns ICmMedia, the same type GetMediaFiles returns
            - Supported formats: WAV, MP3, OGG, WMA (audio), MP4, AVI (video)
            - Multiple media files can be added to one pronunciation

        See Also:
            LinkMediaFile, RemoveMediaFile, GetMediaFiles, GetMediaCount,
            project.Media.CopyToProject
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(pronunciation_or_hvo, "pronunciation_or_hvo")
        self._ValidateParam(file_path, "file_path")

        self._ValidateStringNotEmpty(file_path, "file_path")

        pronunciation = self._Resolve(pronunciation_or_hvo, "LexPronunciation")

        # Capability check BEFORE copying, so a rejected call copies nothing and
        # leaves no orphan ICmFile. It stays outside the bracket so the rejection
        # path raises without opening an empty named undo entry (D5).
        if not hasattr(pronunciation, "MediaFilesOS"):
            raise FP_ParameterError("Pronunciation does not support media files")

        # Copy file to project and get the ICmFile reference
        media_file = self.project.Media.CopyToProject(file_path, internal_subdir="AudioVisual", label=label)

        # MediaFilesOS holds ICmMedia (not ICmFile): wrap the ICmFile (issue #828).
        with self._TransactionCM("Add pronunciation media file"):
            media_factory = self.project.project.ServiceLocator.GetService(ICmMediaFactory)
            new_media = media_factory.Create()
            pronunciation.MediaFilesOS.Add(new_media)
            new_media.MediaFileRA = media_file
            if label:
                ws = self.project.project.DefaultAnalWs
                new_media.Label.set_String(ws, TsStringUtils.MakeString(label, ws))

        return new_media

    @OperationsMethod
    def LinkMediaFile(self, pronunciation_or_hvo, media_file, label=None):
        """
        Link an existing LinkedFiles catalog file to a pronunciation.

        Unlike :meth:`AddMediaFile`, does not copy bytes from disk. Wraps the
        given catalog ``ICmFile`` in a new ``ICmMedia`` on ``MediaFilesOS``
        (issue #828), matching ``DataNotebookOperations.AddMediaFile``.

        Args:
            pronunciation_or_hvo: The ILexPronunciation object or HVO.
            media_file: Catalog ``ICmFile`` (from ``project.Media``), an
                ``ICmMedia`` already on this pronunciation, or an HVO for either.
            label (str, optional): Descriptive label stored on ``ICmMedia.Label``.

        Returns:
            ICmMedia: The owned media entry (existing when already linked).

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If pronunciation_or_hvo or media_file is None.
            FP_ParameterError: If the pronunciation has no media collection, the
                catalog file does not exist, or ``ICmMedia`` is not on this
                pronunciation.

        Example:
            >>> pron = list(project.Pronunciations.GetAll(entry))[0]
            >>> catalog = project.Media.Find("shared.wav")
            >>> owned = project.Pronunciations.LinkMediaFile(pron, catalog)
            >>> pron2 = entry.PronunciationsOS[1]
            >>> project.Pronunciations.LinkMediaFile(pron2, catalog)  # same ICmFile, two ICmMedia

        See Also:
            AddMediaFile, RemoveMediaFile, GetMediaFiles
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(pronunciation_or_hvo, "pronunciation_or_hvo")
        self._ValidateParam(media_file, "media_file")

        pronunciation = self._Resolve(pronunciation_or_hvo, "LexPronunciation")

        if not hasattr(pronunciation, "MediaFilesOS"):
            raise FP_ParameterError("Pronunciation does not support media files")

        try:
            return self.__FindOwnedMedia(pronunciation, media_file)
        except FP_ParameterError:
            pass

        target = self._Resolve(media_file, ("CmMedia", "CmFile"))
        if target.ClassName == "CmMedia":
            raise FP_ParameterError("Media is not linked to this pronunciation")

        catalog_file = target

        with self._TransactionCM("Link pronunciation catalog media"):
            media_factory = self.project.project.ServiceLocator.GetService(ICmMediaFactory)
            new_media = media_factory.Create()
            pronunciation.MediaFilesOS.Add(new_media)
            new_media.MediaFileRA = catalog_file
            if label:
                ws = self.project.project.DefaultAnalWs
                new_media.Label.set_String(ws, TsStringUtils.MakeString(label, ws))

        return new_media

    def __FindOwnedMedia(self, pronunciation, media_or_hvo):
        """
        Resolve an ICmMedia, ICmFile or HVO to the ICmMedia in
        pronunciation.MediaFilesOS (issue #828).

        An ICmFile matches the owning ICmMedia via MediaFileRA.Hvo.

        Raises:
            FP_ParameterError: If no entry of the pronunciation matches.
        """
        target_hvo = media_or_hvo if isinstance(media_or_hvo, int) else require_lcm_object(
            media_or_hvo, "ICmMedia or ICmFile"
        ).Hvo
        # Membership by HVO (issue #686): MediaFilesOS can yield bare interface
        # views while callers pass cast handles.
        media = self._Members(pronunciation, "MediaFilesOS").get(target_hvo)
        if media is not None:
            return media
        for f in pronunciation.MediaFilesOS:
            ref = f.MediaFileRA
            if ref is not None and ref.Hvo == target_hvo:
                return f
        raise FP_ParameterError("Media file not found in the pronunciation's media collection")

    @OperationsMethod
    def RemoveMediaFile(self, pronunciation_or_hvo, media_or_hvo):
        """
        Remove a media file from a pronunciation.

        Args:
            pronunciation_or_hvo: The ILexPronunciation object or HVO.
            media_or_hvo: The ICmMedia (as returned by GetMediaFiles), its HVO,
                or the ICmFile it references.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If pronunciation_or_hvo or media_or_hvo is None.
            FP_ParameterError: If the media is not in the pronunciation, or the
                pronunciation object has no media collection ("Pronunciation
                does not support media files").

        Example:
            >>> pron = list(project.Pronunciations.GetAll(entry))[0]
            >>> media_files = project.Pronunciations.GetMediaFiles(pron)
            >>> if media_files:
            ...     project.Pronunciations.RemoveMediaFile(pron, media_files[0])

        Notes:
            - Removes the media file reference from the pronunciation
            - Does NOT delete the actual file from disk
            - The ICmMedia entry is deleted; the referenced ICmFile object is kept
            - Cannot be undone

        See Also:
            AddMediaFile, GetMediaFiles
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(pronunciation_or_hvo, "pronunciation_or_hvo")
        self._ValidateParam(media_or_hvo, "media_or_hvo")

        pronunciation = self._Resolve(pronunciation_or_hvo, "LexPronunciation")

        if not hasattr(pronunciation, "MediaFilesOS"):
            raise FP_ParameterError("Pronunciation does not support media files")

        media = self.__FindOwnedMedia(pronunciation, media_or_hvo)
        with self._TransactionCM("Remove pronunciation media file"):
            self._Members(pronunciation, "MediaFilesOS").remove(media)

    @OperationsMethod
    def MoveMediaFile(self, media, from_pronunciation_or_hvo, to_pronunciation_or_hvo):
        """
        Move a media file from one pronunciation to another pronunciation.

        This is useful when reorganizing pronunciations or moving audio recordings to the
        correct pronunciation variant.

        Args:
            media: ICmMedia (as returned by GetMediaFiles), its HVO, or the
                ICmFile it references (matched via MediaFileRA.Hvo)
            from_pronunciation_or_hvo: Source ILexPronunciation object or HVO
            to_pronunciation_or_hvo: Destination ILexPronunciation object or HVO

        Returns:
            bool: True if media was successfully moved, False if source and destination
                 are the same pronunciation (no-op)

        Raises:
            FP_ReadOnlyError: If project not writable
            FP_ParameterError: If media not in source pronunciation's collection

        Example:
            >>> # Move audio from one pronunciation to another
            >>> entry = list(project.LexiconAllEntries())[0]
            >>> pron1 = entry.PronunciationsOS[0]  # IPA: [rʌn]
            >>> pron2 = entry.PronunciationsOS[1]  # IPA: [ɹʌn]
            >>>
            >>> media_files = project.Pronunciations.GetMediaFiles(pron1)
            >>> # Move the audio to the correct pronunciation variant
            >>> project.Pronunciations.MoveMediaFile(media_files[0], pron1, pron2)
            >>>
            >>> # Verify the move
            >>> print(f"Pron 1 media: {project.Pronunciations.GetMediaCount(pron1)}")
            >>> print(f"Pron 2 media: {project.Pronunciations.GetMediaCount(pron2)}")

            >>> # Can also move between different entries
            >>> entry2 = list(project.LexiconAllEntries())[1]
            >>> other_pron = entry2.PronunciationsOS[0]
            >>> project.Pronunciations.MoveMediaFile(media_files[1], pron1, other_pron)

        Notes:
            - LCM re-parents on a single ``Add`` to the destination owning
              sequence; do not ``Remove`` then ``Add`` (that deletes the media)
            - File reference and description are preserved
            - The physical media file is NOT moved/copied
            - Cannot move to the same pronunciation (no-op, returns False)
            - Media object's GUID remains the same

        Warning:
            - Moving media between different entries' pronunciations is allowed
            - Ensure the audio is appropriate for the target pronunciation
            - The media will be associated with the new pronunciation

        See Also:
            AddMediaFile, RemoveMediaFile, GetMediaFiles
        """
        self._EnsureWriteEnabled()

        from_pron = (
            self._Resolve(from_pronunciation_or_hvo, "LexPronunciation")
            if isinstance(from_pronunciation_or_hvo, int)
            else from_pronunciation_or_hvo
        )
        to_pron = (
            self._Resolve(to_pronunciation_or_hvo, "LexPronunciation")
            if isinstance(to_pronunciation_or_hvo, int)
            else to_pronunciation_or_hvo
        )

        # Can't move to same pronunciation
        if from_pron == to_pron:
            logger.warning("Source and destination are the same pronunciation")
            return False

        # Membership by HVO (issue #686), resolved to the owning ICmMedia
        # (issue #828); see __FindOwnedMedia.
        owned_media = self.__FindOwnedMedia(from_pron, media)

        with self._TransactionCM("Move media file"):
            # LCM owning sequences re-parent on Add; Remove deletes (#471).
            to_pron.MediaFilesOS.Add(owned_media)

            logger.info(f"Moved media from pronunciation {from_pron.Guid} to pronunciation {to_pron.Guid}")

            return True

    # --- CV Pattern/Location ---

    @OperationsMethod
    def GetLocation(self, pronunciation_or_hvo):
        """
        Get the CV pattern location for the pronunciation.

        The location refers to where in a CV (consonant-vowel) pattern analysis
        this pronunciation applies. This is used in phonological analysis.

        Args:
            pronunciation_or_hvo: The ILexPronunciation object or HVO.

        Returns:
            object: The location object, or None if not set.

        Raises:
            FP_NullParameterError: If pronunciation_or_hvo is None.

        Example:
            >>> pron = list(project.Pronunciations.GetAll(entry))[0]
            >>> location = project.Pronunciations.GetLocation(pron)
            >>> if location:
            ...     print(f"CV Location: {location}")

        Notes:
            - Location is used for phonological CV pattern analysis
            - Returns None if no location is set
            - Location objects reference phonological environments
            - Not commonly used in basic pronunciation entry

        See Also:
            SetLocation
        """
        self._ValidateParam(pronunciation_or_hvo, "pronunciation_or_hvo")

        pronunciation = self._Resolve(pronunciation_or_hvo, "LexPronunciation")

        if hasattr(pronunciation, "LocationRA"):
            return pronunciation.LocationRA
        return None

    @OperationsMethod
    def SetLocation(self, pronunciation_or_hvo, location):
        """
        Set the CV pattern location for the pronunciation.

        Args:
            pronunciation_or_hvo: The ILexPronunciation object or HVO.
            location: The location object (phonological environment) to set,
                     or None to clear.

        Raises:
            FP_ReadOnlyError: If the project is not opened with write enabled.
            FP_NullParameterError: If pronunciation_or_hvo is None.

        Example:
            >>> pron = list(project.Pronunciations.GetAll(entry))[0]
            >>> # Set location (requires a valid phonological environment object)
            >>> # env = project.Environments.Find("word-final")
            >>> # project.Pronunciations.SetLocation(pron, env)

            >>> # Clear location
            >>> project.Pronunciations.SetLocation(pron, None)

        Notes:
            - Location must be a valid phonological environment object
            - Pass None to clear the location
            - Used for phonological CV pattern analysis
            - Not commonly used in basic pronunciation entry

        See Also:
            GetLocation
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(pronunciation_or_hvo, "pronunciation_or_hvo")

        pronunciation = self._Resolve(pronunciation_or_hvo, "LexPronunciation")

        if hasattr(pronunciation, "LocationRA"):
            with self._TransactionCM("Set pronunciation location"):
                pronunciation.LocationRA = location

    # --- Utilities ---

    @OperationsMethod
    def GetOwningEntry(self, pronunciation_or_hvo):
        """
        Get the lexical entry that owns this pronunciation.

        Args:
            pronunciation_or_hvo: The ILexPronunciation object or HVO.

        Returns:
            ILexEntry: The owning entry object.

        Raises:
            FP_NullParameterError: If pronunciation_or_hvo is None.

        Example:
            >>> pron = list(project.Pronunciations.GetAll(entry))[0]
            >>> owner = project.Pronunciations.GetOwningEntry(pron)
            >>> headword = project.LexEntry.GetHeadword(owner)
            >>> print(f"Pronunciation belongs to: {headword}")
            Pronunciation belongs to: run

        Notes:
            - Returns the ILexEntry that contains this pronunciation
            - Useful when you have a pronunciation object without context
            - The owner is determined by the LCM ownership hierarchy

        See Also:
            GetGuid, GetAll
        """
        self._ValidateParam(pronunciation_or_hvo, "pronunciation_or_hvo")

        pronunciation = self._Resolve(pronunciation_or_hvo, "LexPronunciation")
        # Cast to declared return type ILexEntry. Raw pronunciation.Owner is
        # typed as ICmObject in LCM; pythonnet only surfaces ILexEntry
        # properties after the explicit interface cast.
        return concrete(pronunciation.Owner)

    @OperationsMethod
    def GetGuid(self, pronunciation_or_hvo):
        """
        Get the GUID of a pronunciation.

        Args:
            pronunciation_or_hvo: The ILexPronunciation object or HVO.

        Returns:
            System.Guid: The GUID of the pronunciation.

        Raises:
            FP_NullParameterError: If pronunciation_or_hvo is None.

        Example:
            >>> pron = list(project.Pronunciations.GetAll(entry))[0]
            >>> guid = project.Pronunciations.GetGuid(pron)
            >>> print(f"Pronunciation GUID: {guid}")
            Pronunciation GUID: 12345678-1234-1234-1234-123456789abc

        Notes:
            - GUIDs are globally unique identifiers
            - Persistent across project versions
            - Use for external references and tracking
            - Same GUID across different copies of the project

        See Also:
            GetOwningEntry
        """
        self._ValidateParam(pronunciation_or_hvo, "pronunciation_or_hvo")

        pronunciation = self._Resolve(pronunciation_or_hvo, "LexPronunciation")
        return pronunciation.Guid

    # --- Private Helper Methods ---

    def __WSHandle(self, wsHandle):
        """
        Get writing system handle, defaulting to vernacular WS.

        Args:
            wsHandle: Optional writing system handle or tag.

        Returns:
            int: The writing system handle.
        """
        if wsHandle is None:
            return self.project.project.DefaultVernWs

        # If it's a string (like "en-fonipa"), convert to handle
        if isinstance(wsHandle, str):
            handle = self.project.WSHandle(wsHandle)
            if handle is None:
                # Fallback to default vernacular if WS not found
                return self.project.project.DefaultVernWs
            return handle

        return wsHandle

    def __WSHandleVern(self, wsHandle):
        """
        Get writing system handle, defaulting to vernacular WS for pronunciation forms.

        Args:
            wsHandle: Optional writing system handle or tag (e.g., "en-fonipa").

        Returns:
            int: The writing system handle.
        """
        return self.__WSHandle(wsHandle)
