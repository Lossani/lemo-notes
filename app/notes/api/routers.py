"""FastAPI routers for the notes API.

This module contains the HTTP API endpoints for notes functionality,
including CRUD operations, search, and bulk operations.
"""

import uuid
from typing import Any

from fastapi import APIRouter, HTTPException, Path, Query, status

from app.notes.application import (
    CreateNoteRequest,
    NoteResponse,
    NotesListResponse,
    TagOperationRequest,
    UpdateNoteRequest,
)
from app.notes.domain import NoteNotFoundError, NotesError

from .deps import CurrentUser, FileStorageService, NotesService

# Create router
router = APIRouter(prefix="/api/v1/notes", tags=["notes"])


@router.post("/", response_model=NoteResponse, status_code=status.HTTP_201_CREATED)
async def create_note(
    request: CreateNoteRequest,
    current_user: CurrentUser,
    notes_service: NotesService
) -> NoteResponse:
    """Create a new note."""
    try:
        return await notes_service.create_note(request, current_user.tenant_id.value)
    except NotesError as e:
        raise HTTPException(status_code=400, detail=e.message) from e
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        ) from e


@router.get("/{note_id}", response_model=NoteResponse)
async def get_note(
    note_id: uuid.UUID = Path(..., description="ID of the note to retrieve"),
    current_user: CurrentUser = None,
    notes_service: NotesService = None
) -> NoteResponse:
    """Get a note by ID."""
    try:
        return await notes_service.get_note(note_id, current_user.tenant_id.value)
    except NoteNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.message) from e
    except NotesError as e:
        raise HTTPException(status_code=400, detail=e.message) from e
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        ) from e


@router.put("/{note_id}", response_model=NoteResponse)
async def update_note(
    request: UpdateNoteRequest,
    note_id: uuid.UUID = Path(..., description="ID of the note to update"),
    current_user: CurrentUser = None,
    notes_service: NotesService = None
) -> NoteResponse:
    """Update an existing note."""
    try:
        return await notes_service.update_note(note_id, request, current_user.tenant_id.value)
    except NoteNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.message) from e
    except NotesError as e:
        raise HTTPException(status_code=400, detail=e.message) from e
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        ) from e


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_note(
    note_id: uuid.UUID = Path(..., description="ID of the note to delete"),
    current_user: CurrentUser = None,
    notes_service: NotesService = None
) -> None:
    """Delete a note."""
    try:
        deleted = await notes_service.delete_note(note_id, current_user.tenant_id.value)
        if not deleted:
            raise HTTPException(status_code=404, detail="Note not found")
    except HTTPException:
        raise
    except NotesError as e:
        raise HTTPException(status_code=400, detail=e.message) from e
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        ) from e


@router.get("/", response_model=NotesListResponse)
async def list_notes(
    limit: int = Query(50, ge=1, le=100, description="Number of notes to return"),
    offset: int = Query(0, ge=0, description="Number of notes to skip"),
    current_user: CurrentUser = None,
    notes_service: NotesService = None
) -> NotesListResponse:
    """List notes for the current user."""
    try:
        return await notes_service.list_notes(
            current_user.tenant_id.value,
            limit=limit,
            offset=offset
        )
    except NotesError as e:
        raise HTTPException(status_code=400, detail=e.message) from e
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        ) from e


@router.post("/{note_id}/tags", response_model=NoteResponse)
async def add_tags_to_note(
    request: TagOperationRequest,
    note_id: uuid.UUID = Path(..., description="ID of the note"),
    current_user: CurrentUser = None,
    notes_service: NotesService = None
) -> NoteResponse:
    """Add tags to a note."""
    try:
        return await notes_service.add_tags_to_note(
            note_id,
            request.tags,
            current_user.tenant_id.value
        )
    except NoteNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.message) from e
    except NotesError as e:
        raise HTTPException(status_code=400, detail=e.message) from e
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        ) from e


@router.delete("/{note_id}/tags", response_model=NoteResponse)
async def remove_tags_from_note(
    request: TagOperationRequest,
    note_id: uuid.UUID = Path(..., description="ID of the note"),
    current_user: CurrentUser = None,
    notes_service: NotesService = None
) -> NoteResponse:
    """Remove tags from a note."""
    try:
        return await notes_service.remove_tags_from_note(
            note_id,
            request.tags,
            current_user.tenant_id.value
        )
    except NoteNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.message) from e
    except NotesError as e:
        raise HTTPException(status_code=400, detail=e.message) from e
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        ) from e


# Health check endpoint
@router.get("/health", include_in_schema=False)
async def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "healthy", "service": "notes"}
