#
#   ScrAnnotationsOperations.py
#
#   Class: ScrAnnotationsOperations
#          Scripture book annotations operations for FieldWorks Language Explorer
#          projects via SIL Language and Culture Model (LCM) API.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2025
#

import warnings

# Import BaseOperations parent class
from ..BaseOperations import BaseOperations, OperationsMethod

# Import FLEx LCM types
from SIL.LCModel import (
    IScrBookAnnotationsFactory,
)

# Import flexlibs exceptions
from ..FLExProject import (
    FP_ParameterError,
)


class ScrAnnotationsOperations(BaseOperations):
    """
    This class provides operations for managing Scripture book annotations in a
    FieldWorks project.

    Scripture book annotations are containers for notes (translator notes,
    consultant notes, etc.) associated with a Scripture book.

    This class should be accessed via FLExProject.ScrAnnotations property.

    Usage::

        from flexicon import FLExProject

        project = FLExProject()
        project.OpenProject("my project", writeEnabled=True)

        # Get a book
        genesis = project.ScrBooks.Find(1)

        # Create annotations container
        annotations = project.ScrAnnotations.Create(genesis)

        # Get annotations for a book
        annotations = project.ScrAnnotations.GetForBook(genesis)

        # Get notes in annotations
        notes = project.ScrAnnotations.GetNotes(annotations)

        project.CloseProject()
    """

    def __init__(self, project):
        """
        Initialize ScrAnnotationsOperations with a FLExProject instance.

        Args:
            project: The FLExProject instance to operate on.
        """
        super().__init__(project)

    # --- Core CRUD Operations ---

    @OperationsMethod
    def Create(self, book_or_hvo, type=None):
        """
        Create a new Scripture book annotations container.

        Args:
            book_or_hvo: Either an IScrBook object or its HVO
            type (str, optional): Deprecated, ignored. The
                ``IScrBookAnnotations`` container has no
                ``AnnotationTypeRA`` slot in LCM (it is one container
                per book, keyed by ``CanonicalNum``); note types live
                on the notes themselves (``ScrNotes.Create(type=...)``).
                Passing a value emits ``DeprecationWarning``.

        Returns:
            IScrBookAnnotations: The newly created annotations object

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled
            FP_NullParameterError: If book_or_hvo is None
            FP_ParameterError: If book doesn't exist or annotations already exist

        Example:
            >>> genesis = project.ScrBooks.Find(1)
            >>> annotations = project.ScrAnnotations.Create(genesis)

            >>> # Note types are set per note, not on the container:
            >>> note = project.ScrNotes.Create(
            ...     genesis, para, "Check this", "consultant_note"
            ... )

        Notes:
            - Annotations container is created per book
            - Each book can have one annotations container
            - Container holds all notes for the book
            - ``type`` is accepted only for backward compatibility and
              has no effect (issue #1693 class audit)

        See Also:
            Delete, GetForBook
        """
        self._EnsureWriteEnabled()

        if type is not None:
            warnings.warn(
                "ScrAnnotations.Create type parameter is deprecated and "
                "ignored: IScrBookAnnotations has no AnnotationTypeRA; "
                "set the type per note via ScrNotes.Create(type=...)",
                DeprecationWarning,
                stacklevel=2,
            )

        self._ValidateParam(book_or_hvo, "book_or_hvo")

        # Resolve to book object
        book = self._Resolve(book_or_hvo, "ScrBook")

        if self.__GetBookAnnotations(book) is not None:
            raise FP_ParameterError("Book already has annotations container. Use GetForBook() instead.")

        with self._TransactionCM("Create annotations"):
            factory = self.project.project.ServiceLocator.GetService(IScrBookAnnotationsFactory)
            new_annotations = factory.Create()
            new_annotations.CanonicalNum = book.CanonicalNum
            self.__GetScripture().BookAnnotationsOS.Add(new_annotations)

            return new_annotations

    @OperationsMethod
    def Delete(self, annotations_or_hvo):
        """
        Delete a Scripture book annotations container from the FLEx project.

        Args:
            annotations_or_hvo: Either an IScrBookAnnotations object or its HVO

        Raises:
            FP_ReadOnlyError: If project is not opened with write enabled
            FP_NullParameterError: If annotations_or_hvo is None
            FP_ParameterError: If annotations doesn't exist

        Example:
            >>> annotations = project.ScrAnnotations.GetForBook(genesis)
            >>> if annotations:
            ...     project.ScrAnnotations.Delete(annotations)

        Warning:
            - This is a destructive operation
            - All notes in the container will be deleted
            - Cannot be undone

        Notes:
            - Deletion cascades to all owned notes

        See Also:
            Create
        """
        self._EnsureWriteEnabled()

        self._ValidateParam(annotations_or_hvo, "annotations_or_hvo")

        # Resolve to annotations object
        annotations = self._Resolve(annotations_or_hvo, "ScrBookAnnotations")

        with self._TransactionCM("Delete scripture annotations"):
            # Delete the annotations (LCM handles removal from repository)
            annotations.Delete()

    @OperationsMethod
    def GetForBook(self, book_or_hvo):
        """
        Get the annotations container for a Scripture book.

        Args:
            book_or_hvo: Either an IScrBook object or its HVO

        Returns:
            IScrBookAnnotations or None: The annotations object if found, None otherwise

        Raises:
            FP_NullParameterError: If book_or_hvo is None

        Example:
            >>> genesis = project.ScrBooks.Find(1)
            >>> annotations = project.ScrAnnotations.GetForBook(genesis)
            >>> if annotations:
            ...     notes = project.ScrAnnotations.GetNotes(annotations)
            ...     print(f"Book has {len(notes)} notes")

        Notes:
            - Returns None if book has no annotations container
            - Each book can have one annotations container
            - Container holds all notes for the book

        See Also:
            Create, GetNotes
        """
        self._ValidateParam(book_or_hvo, "book_or_hvo")

        # Resolve to book object
        book = self._Resolve(book_or_hvo, "ScrBook")

        return self.__GetBookAnnotations(book)

    # --- Annotations Properties ---

    @OperationsMethod
    def GetNotes(self, annotations_or_hvo):
        """
        Get all notes in a Scripture book annotations container.

        Args:
            annotations_or_hvo: Either an IScrBookAnnotations object or its HVO

        Returns:
            list: List of IScrScriptureNote objects (empty list if none)

        Raises:
            FP_NullParameterError: If annotations_or_hvo is None

        Example:
            >>> annotations = project.ScrAnnotations.GetForBook(genesis)
            >>> if annotations:
            ...     notes = project.ScrAnnotations.GetNotes(annotations)
            ...     for note in notes:
            ...         text = project.ScrNotes.GetText(note)
            ...         print(f"Note: {text}")

        Notes:
            - Returns empty list if container has no notes
            - Notes are in database order
            - Use ScrNoteOperations for note-level operations

        See Also:
            GetForBook, ScrNoteOperations
        """
        self._ValidateParam(annotations_or_hvo, "annotations_or_hvo")

        annotations = self._Resolve(annotations_or_hvo, "ScrBookAnnotations")
        return list(annotations.NotesOS)

    # --- Private Helper Methods ---

    def __GetScripture(self):
        scripture = self.project.lp.TranslatedScriptureOA
        if scripture is None:
            raise FP_ParameterError(
                "Project has no Scripture (TranslatedScriptureOA is not set)"
            )
        return scripture

    def __GetBookAnnotations(self, book):
        """Return this book's IScrBookAnnotations from Scripture.BookAnnotationsOS."""
        scripture = self.__GetScripture()
        canon = book.CanonicalNum
        for annotations in scripture.BookAnnotationsOS:
            if annotations.CanonicalNum == canon:
                return annotations
        return None

