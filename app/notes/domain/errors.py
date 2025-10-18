"""Domain errors for the notes module.

This module contains domain-specific exceptions that represent business rule violations
and error conditions within the notes domain.
"""

from typing import Any


class NotesError(Exception):
    """Base exception for all Lemo notes domain errors."""
    
    def __init__(self, message: str, error_code: str | None = None, **context: Any) -> None:
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.context = context


class NoteNotFoundError(NotesError):
    """Raised when a requested note cannot be found."""
    
    def __init__(self, note_id: str, tenant_id: str) -> None:
        super().__init__(
            f"Note with ID '{note_id}' not found for tenant '{tenant_id}'",
            error_code="NOTE_NOT_FOUND",
            note_id=note_id,
            tenant_id=tenant_id
        )


class NoteValidationError(NotesError):
    """Raised when note data fails validation."""
    
    def __init__(self, message: str, field: str | None = None) -> None:
        super().__init__(
            message,
            error_code="NOTE_VALIDATION_ERROR",
            field=field
        )


class DuplicateNoteError(NotesError):
    """Raised when attempting to create a note that already exists."""
    
    def __init__(self, note_id: str, tenant_id: str) -> None:
        super().__init__(
            f"Note with ID '{note_id}' already exists for tenant '{tenant_id}'",
            error_code="DUPLICATE_NOTE",
            note_id=note_id,
            tenant_id=tenant_id
        )


class UnauthorizedAccessError(NotesError):
    """Raised when a user attempts to access a note they don't own."""
    
    def __init__(self, note_id: str, tenant_id: str) -> None:
        super().__init__(
            f"Unauthorized access to note '{note_id}' for tenant '{tenant_id}'",
            error_code="UNAUTHORIZED_ACCESS",
            note_id=note_id,
            tenant_id=tenant_id
        )


class RepositoryError(NotesError):
    """Raised when there's an error with the repository layer."""
    
    def __init__(self, message: str, original_error: Exception | None = None) -> None:
        super().__init__(
            message,
            error_code="REPOSITORY_ERROR",
            original_error=str(original_error) if original_error else None
        )


class SearchServiceError(NotesError):
    """Raised when there's an error with the search service."""
    
    def __init__(self, message: str, original_error: Exception | None = None) -> None:
        super().__init__(
            message,
            error_code="SEARCH_SERVICE_ERROR",
            original_error=str(original_error) if original_error else None
        )


class FileStorageError(NotesError):
    """Raised when there's an error with file storage operations."""
    
    def __init__(self, message: str, file_key: str | None = None, original_error: Exception | None = None) -> None:
        super().__init__(
            message,
            error_code="FILE_STORAGE_ERROR",
            file_key=file_key,
            original_error=str(original_error) if original_error else None
        )
