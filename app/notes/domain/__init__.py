"""Notes domain module.

This module contains the core domain logic for notes functionality.
It includes entities, value objects, ports, and domain errors.
"""

from .entities import Note
from .errors import (
    DuplicateNoteError,
    FileStorageError,
    NoteNotFoundError,
    NotesError,
    NoteValidationError,
    RepositoryError,
    SearchServiceError,
    UnauthorizedAccessError,
)
from .ports import FileStorage, NotesRepository, SearchService, UnitOfWork
from .value_objects import NoteId, SearchFilter, Tag, TenantId

__all__ = [
    # Entities
    "Note",
    # Value Objects
    "NoteId",
    "TenantId",
    "Tag",
    "SearchFilter",
    # Ports
    "NotesRepository",
    "SearchService",
    "FileStorage",
    "UnitOfWork",
    # Errors
    "NotesError",
    "NoteNotFoundError",
    "NoteValidationError",
    "DuplicateNoteError",
    "UnauthorizedAccessError",
    "RepositoryError",
    "SearchServiceError",
    "FileStorageError",
]
