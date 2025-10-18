"""Notes application layer module.

This module contains the application services, use cases, and DTOs
that orchestrate domain logic and interact with infrastructure.
"""

from .dto import (
    BulkOperationRequest,
    BulkOperationResponse,
    CreateNoteRequest,
    ExportNotesRequest,
    ExportNotesResponse,
    NoteResponse,
    NotesListResponse,
    TagOperationRequest,
    UpdateNoteRequest,
)

from .use_cases import NotesUseCases

__all__ = [
    # Use Cases
    "NotesUseCases",
    # Services
    # DTOs
    "CreateNoteRequest",
    "UpdateNoteRequest",
    "NoteResponse",
    "NotesListResponse",
    "TagOperationRequest",
    "BulkOperationRequest",
    "BulkOperationResponse",
    "ExportNotesRequest",
    "ExportNotesResponse",
]
