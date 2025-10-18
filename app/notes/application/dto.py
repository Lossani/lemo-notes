"""Data Transfer Objects (DTOs) for the Lemo notes application layer.

DTOs define the input and output contracts for the application layer.
They are used to transfer data between the API and application layers.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class CreateNoteRequest(BaseModel):
    """Request DTO for creating a new note."""
    
    title: str = Field(min_length=1, max_length=200)
    body: str = Field(default="", description="Note content in Markdown format")
    tags: list[str] = Field(default_factory=list, description="List of tags for the note")


class UpdateNoteRequest(BaseModel):
    """Request DTO for updating an existing note."""
    
    title: str | None = Field(None, min_length=1, max_length=200)
    body: str | None = Field(None, description="Note content in Markdown format")
    tags: list[str] | None = Field(None, description="List of tags for the note")


class NoteResponse(BaseModel):
    """Response DTO for note data."""
    
    id: uuid.UUID
    tenant_id: uuid.UUID
    title: str
    body: str
    tags: list[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        """Pydantic configuration."""
        from_attributes = True


class NotesListResponse(BaseModel):
    """Response DTO for paginated notes list."""
    
    notes: list[NoteResponse]
    total: int | None = None
    limit: int
    offset: int
    has_more: bool = False


class TagOperationRequest(BaseModel):
    """Request DTO for tag operations (add/remove)."""
    
    tags: list[str] = Field(min_items=1, description="List of tags to add or remove")


class BulkOperationRequest(BaseModel):
    """Request DTO for bulk operations on notes."""
    
    note_ids: list[uuid.UUID] = Field(min_items=1, description="List of note IDs to operate on")
    operation: str = Field(description="Operation to perform: 'delete' or 'add_tags' or 'remove_tags'")
    tags: list[str] = Field(default_factory=list, description="Tags for tag operations")


class BulkOperationResponse(BaseModel):
    """Response DTO for bulk operations."""
    
    success_count: int
    failed_count: int
    failed_ids: list[uuid.UUID] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)


class ExportNotesRequest(BaseModel):
    """Request DTO for exporting notes."""
    
    format: str = Field(default="json", description="Export format: 'json', 'markdown', 'csv'")
    tag_filter: list[str] = Field(default_factory=list, description="Filter by tags")
    date_from: datetime | None = Field(None, description="Filter notes from this date")
    date_to: datetime | None = Field(None, description="Filter notes up to this date")


class ExportNotesResponse(BaseModel):
    """Response DTO for export operation."""
    
    download_url: str
    filename: str
    expires_at: datetime
