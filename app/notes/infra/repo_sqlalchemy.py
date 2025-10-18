"""SQLAlchemy implementation of the notes repository.

This module implements the NotesRepository port using SQLAlchemy
for PostgreSQL persistence.
"""

import uuid
from typing import Any

from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.notes.domain import (
    Note,
    NoteId,
    NotesRepository,
    RepositoryError,
    SearchFilter,
    TenantId,
    UnitOfWork,
)

from .orm import NoteModel


class NotesRepositorySqlAlchemy:
    """SQLAlchemy implementation of NotesRepository."""
    
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
    
    async def save(self, note: Note) -> Note:
        """Save a note and return the persisted version."""
        try:
            # Check if note already exists
            stmt = select(NoteModel).where(
                and_(
                    NoteModel.id == note.id,
                    NoteModel.tenant_id == note.tenant_id
                )
            )
            result = await self._session.execute(stmt)
            existing_model = result.scalar_one_or_none()
            
            if existing_model:
                # Update existing note
                existing_model.update_from_domain(note)
                await self._session.flush()
                return existing_model.to_domain()
            else:
                # Create new note
                note_model = NoteModel.from_domain(note)
                self._session.add(note_model)
                await self._session.flush()
                return note_model.to_domain()
                
        except Exception as e:
            raise RepositoryError(f"Failed to save note: {str(e)}", e) from e
    
    async def find_by_id(self, note_id: NoteId, tenant_id: TenantId) -> Note | None:
        """Find a note by ID within a tenant."""
        try:
            stmt = select(NoteModel).where(
                and_(
                    NoteModel.id == note_id.value,
                    NoteModel.tenant_id == tenant_id.value
                )
            )
            result = await self._session.execute(stmt)
            note_model = result.scalar_one_or_none()
            
            return note_model.to_domain() if note_model else None
            
        except Exception as e:
            raise RepositoryError(f"Failed to find note by ID: {str(e)}", e) from e
    
    async def find_by_tenant(self, tenant_id: TenantId, limit: int = 50, offset: int = 0) -> list[Note]:
        """Find all notes for a tenant with pagination."""
        try:
            stmt = (
                select(NoteModel)
                .where(NoteModel.tenant_id == tenant_id.value)
                .order_by(NoteModel.updated_at.desc())
                .limit(limit)
                .offset(offset)
            )
            result = await self._session.execute(stmt)
            note_models = result.scalars().all()
            
            return [model.to_domain() for model in note_models]
            
        except Exception as e:
            raise RepositoryError(f"Failed to find notes by tenant: {str(e)}", e) from e
    
    async def search(self, filter: SearchFilter) -> list[Note]:
        """Search notes based on filter criteria."""
        try:
            stmt = select(NoteModel).where(NoteModel.tenant_id == filter.tenant_id.value)
            
            # Add text search if provided
            if filter.has_text_search() and filter.query:
                query_lower = filter.query.lower()
                text_conditions = or_(
                    NoteModel.title.ilike(f"%{query_lower}%"),
                    NoteModel.body_md.ilike(f"%{query_lower}%")
                )
                stmt = stmt.where(text_conditions)
            
            # Add tag filter if provided
            if filter.has_tag_filter():
                tag_names = [tag.name for tag in filter.tags]
                # Check if any of the specified tags are present in the note's tags array
                for tag_name in tag_names:
                    stmt = stmt.where(NoteModel.tags.any(tag_name))
            
            # Add ordering and pagination
            stmt = (
                stmt
                .order_by(NoteModel.updated_at.desc())
                .limit(filter.limit)
                .offset(filter.offset)
            )
            
            result = await self._session.execute(stmt)
            note_models = result.scalars().all()
            
            return [model.to_domain() for model in note_models]
            
        except Exception as e:
            raise RepositoryError(f"Failed to search notes: {str(e)}", e) from e
    
    async def delete(self, note_id: NoteId, tenant_id: TenantId) -> bool:
        """Delete a note. Returns True if deleted, False if not found."""
        try:
            stmt = select(NoteModel).where(
                and_(
                    NoteModel.id == note_id.value,
                    NoteModel.tenant_id == tenant_id.value
                )
            )
            result = await self._session.execute(stmt)
            note_model = result.scalar_one_or_none()
            
            if note_model:
                await self._session.delete(note_model)
                await self._session.flush()
                return True
            
            return False
            
        except Exception as e:
            raise RepositoryError(f"Failed to delete note: {str(e)}", e) from e
    
    async def exists(self, note_id: NoteId, tenant_id: TenantId) -> bool:
        """Check if a note exists."""
        try:
            stmt = select(NoteModel.id).where(
                and_(
                    NoteModel.id == note_id.value,
                    NoteModel.tenant_id == tenant_id.value
                )
            )
            result = await self._session.execute(stmt)
            return result.scalar_one_or_none() is not None
            
        except Exception as e:
            raise RepositoryError(f"Failed to check note existence: {str(e)}", e) from e


class SqlAlchemyUnitOfWork:
    """SQLAlchemy implementation of Unit of Work pattern."""
    
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._notes_repository: NotesRepositorySqlAlchemy | None = None
    
    async def __aenter__(self) -> 'SqlAlchemyUnitOfWork':
        """Enter async context manager."""
        return self
    
    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Exit async context manager."""
        if exc_type is not None:
            await self.rollback()
    
    async def commit(self) -> None:
        """Commit the current transaction."""
        try:
            await self._session.commit()
        except Exception as e:
            await self.rollback()
            raise RepositoryError(f"Failed to commit transaction: {str(e)}", e) from e
    
    async def rollback(self) -> None:
        """Rollback the current transaction."""
        try:
            await self._session.rollback()
        except Exception as e:
            raise RepositoryError(f"Failed to rollback transaction: {str(e)}", e) from e
    
    @property
    def notes_repository(self) -> NotesRepository:
        """Get the notes repository within this unit of work."""
        if self._notes_repository is None:
            self._notes_repository = NotesRepositorySqlAlchemy(self._session)
        return self._notes_repository
