"""Use cases for the notes application layer.

Use cases contain the application's business logic and orchestrate operations
between domain entities and infrastructure services.
"""

import uuid
from typing import Any

from app.notes.domain import (
    Note,
    NoteId,
    NoteNotFoundError,
    NotesRepository,
    SearchFilter,
    SearchService,
    Tag,
    TenantId,
    UnitOfWork,
)

from .dto import (
    CreateNoteRequest,
    NoteResponse,
    NotesListResponse,
    UpdateNoteRequest,
)


class NotesUseCases:
    """Container for all notes-related use cases."""
    
    def __init__(
        self,
        uow: UnitOfWork
    ) -> None:
        self._uow = uow
    
    async def create_note(self, request: CreateNoteRequest, tenant_id: uuid.UUID) -> NoteResponse:
        """Create a new note.
        
        Args:
            request: The create note request
            tenant_id: ID of the tenant creating the note
            
        Returns:
            The created note response
        """
        # Create domain entity
        note = Note(
            tenant_id=tenant_id,
            title=request.title,
            body=request.body_md,
            tags=request.tags
        )
        
        async with self._uow as uow:
            # Save to repository
            saved_note = await uow.notes_repository.save(note)
            
            await uow.commit()
        
        return self._note_to_response(saved_note)
    
    async def get_note(self, note_id: uuid.UUID, tenant_id: uuid.UUID) -> NoteResponse:
        """Get a note by ID.
        
        Args:
            note_id: ID of the note to retrieve
            tenant_id: ID of the tenant requesting the note
            
        Returns:
            The note response
            
        Raises:
            NoteNotFoundError: If the note doesn't exist
        """
        async with self._uow as uow:
            note = await uow.notes_repository.find_by_id(
                NoteId(value=note_id),
                TenantId(value=tenant_id)
            )
        
        if not note:
            raise NoteNotFoundError(str(note_id), str(tenant_id))
        
        return self._note_to_response(note)
    
    async def update_note(
        self,
        note_id: uuid.UUID,
        request: UpdateNoteRequest,
        tenant_id: uuid.UUID
    ) -> NoteResponse:
        """Update an existing note.
        
        Args:
            note_id: ID of the note to update
            request: The update note request
            tenant_id: ID of the tenant updating the note
            
        Returns:
            The updated note response
            
        Raises:
            NoteNotFoundError: If the note doesn't exist
        """
        async with self._uow as uow:
            # Find existing note
            existing_note = await uow.notes_repository.find_by_id(
                NoteId(value=note_id),
                TenantId(value=tenant_id)
            )
            
            if not existing_note:
                raise NoteNotFoundError(str(note_id), str(tenant_id))
            
            # Update content
            updated_note = existing_note.update_content(
                title=request.title,
                body=request.body_md
            )
            
            # Update tags if provided
            if request.tags is not None:
                updated_note = updated_note.model_copy(update={"tags": request.tags})
            
            # Save updated note
            saved_note = await uow.notes_repository.save(updated_note)
            
            # Update search index if search service is available
            if self._search_service:
                await self._search_service.index_note(saved_note)
            
            await uow.commit()
        
        return self._note_to_response(saved_note)
    
    async def delete_note(self, note_id: uuid.UUID, tenant_id: uuid.UUID) -> bool:
        """Delete a note.
        
        Args:
            note_id: ID of the note to delete
            tenant_id: ID of the tenant deleting the note
            
        Returns:
            True if deleted, False if not found
        """
        async with self._uow as uow:
            deleted = await uow.notes_repository.delete(
                NoteId(value=note_id),
                TenantId(value=tenant_id)
            )
            
            if deleted and self._search_service:
                await self._search_service.remove_from_index(NoteId(value=note_id))
            
            await uow.commit()
        
        return deleted
    
    async def list_notes(
        self,
        tenant_id: uuid.UUID,
        limit: int = 50,
        offset: int = 0
    ) -> NotesListResponse:
        """List notes for a tenant.
        
        Args:
            tenant_id: ID of the tenant
            limit: Maximum number of notes to return
            offset: Number of notes to skip
            
        Returns:
            Paginated list of notes
        """
        async with self._uow as uow:
            notes = await uow.notes_repository.find_by_tenant(
                TenantId(value=tenant_id),
                limit=limit + 1,  # Get one extra to check if there are more
                offset=offset
            )
        
        has_more = len(notes) > limit
        if has_more:
            notes = notes[:limit]
        
        return NotesListResponse(
            notes=[self._note_to_response(note) for note in notes],
            limit=limit,
            offset=offset,
            has_more=has_more
        )
    
    async def add_tags_to_note(
        self,
        note_id: uuid.UUID,
        tags: list[str],
        tenant_id: uuid.UUID
    ) -> NoteResponse:
        """Add tags to a note.
        
        Args:
            note_id: ID of the note
            tags: List of tags to add
            tenant_id: ID of the tenant
            
        Returns:
            Updated note response
            
        Raises:
            NoteNotFoundError: If the note doesn't exist
        """
        async with self._uow as uow:
            note = await uow.notes_repository.find_by_id(
                NoteId(value=note_id),
                TenantId(value=tenant_id)
            )
            
            if not note:
                raise NoteNotFoundError(str(note_id), str(tenant_id))
            
            updated_note = note.add_tags(*tags)
            saved_note = await uow.notes_repository.save(updated_note)
            
            if self._search_service:
                await self._search_service.index_note(saved_note)
            
            await uow.commit()
        
        return self._note_to_response(saved_note)
    
    async def remove_tags_from_note(
        self,
        note_id: uuid.UUID,
        tags: list[str],
        tenant_id: uuid.UUID
    ) -> NoteResponse:
        """Remove tags from a note.
        
        Args:
            note_id: ID of the note
            tags: List of tags to remove
            tenant_id: ID of the tenant
            
        Returns:
            Updated note response
            
        Raises:
            NoteNotFoundError: If the note doesn't exist
        """
        async with self._uow as uow:
            note = await uow.notes_repository.find_by_id(
                NoteId(value=note_id),
                TenantId(value=tenant_id)
            )
            
            if not note:
                raise NoteNotFoundError(str(note_id), str(tenant_id))
            
            updated_note = note.remove_tags(*tags)
            saved_note = await uow.notes_repository.save(updated_note)
            
            if self._search_service:
                await self._search_service.index_note(saved_note)
            
            await uow.commit()
        
        return self._note_to_response(saved_note)
    
    def _note_to_response(self, note: Note) -> NoteResponse:
        """Convert a domain Note to a NoteResponse DTO."""
        return NoteResponse(
            id=note.id,
            tenant_id=note.tenant_id,
            title=note.title,
            body_md=note.body,
            tags=note.tags,
            created_at=note.created_at,
            updated_at=note.updated_at
        )
