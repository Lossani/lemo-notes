"""Domain ports (interfaces) for the notes module.

Ports define the contracts that infrastructure must implement.
They are the boundaries between domain and infrastructure layers.
"""

from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable

from .entities import Note
from .value_objects import NoteId, SearchFilter, TenantId


@runtime_checkable
class NotesRepository(Protocol):
    """Repository port for notes persistence."""
    
    async def save(self, note: Note) -> Note:
        """Save a note and return the persisted version."""
        ...
    
    async def find_by_id(self, note_id: NoteId, tenant_id: TenantId) -> Note | None:
        """Find a note by ID within a tenant."""
        ...
    
    async def find_by_tenant(self, tenant_id: TenantId, limit: int = 50, offset: int = 0) -> list[Note]:
        """Find all notes for a tenant with pagination."""
        ...
    
    async def search(self, filter: SearchFilter) -> list[Note]:
        """Search notes based on filter criteria."""
        ...
    
    async def delete(self, note_id: NoteId, tenant_id: TenantId) -> bool:
        """Delete a note. Returns True if deleted, False if not found."""
        ...
    
    async def exists(self, note_id: NoteId, tenant_id: TenantId) -> bool:
        """Check if a note exists."""
        ...


@runtime_checkable  
class SearchService(Protocol):
    """Search service port for advanced text search capabilities."""
    
    async def index_note(self, note: Note) -> None:
        """Index a note for searching."""
        ...
    
    async def search_notes(self, tenant_id: TenantId, query: str, limit: int = 50) -> list[NoteId]:
        """Search for notes and return matching note IDs."""
        ...
    
    async def remove_from_index(self, note_id: NoteId) -> None:
        """Remove a note from the search index."""
        ...


@runtime_checkable
class FileStorage(Protocol):
    """File storage port for handling attachments and exports."""
    
    async def store_file(self, tenant_id: TenantId, file_name: str, content: bytes) -> str:
        """Store a file and return its storage key/path."""
        ...
    
    async def retrieve_file(self, storage_key: str) -> bytes:
        """Retrieve file content by storage key."""
        ...
    
    async def delete_file(self, storage_key: str) -> bool:
        """Delete a file. Returns True if deleted, False if not found."""
        ...
    
    async def file_exists(self, storage_key: str) -> bool:
        """Check if a file exists."""
        ...


class UnitOfWork(ABC):
    """Unit of Work pattern for managing transactions."""
    
    @abstractmethod
    async def __aenter__(self) -> 'UnitOfWork':
        """Enter async context manager."""
        ...
    
    @abstractmethod
    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """Exit async context manager."""
        ...
    
    @abstractmethod
    async def commit(self) -> None:
        """Commit the current transaction."""
        ...
    
    @abstractmethod
    async def rollback(self) -> None:
        """Rollback the current transaction."""
        ...
    
    @property
    @abstractmethod
    def notes_repository(self) -> NotesRepository:
        """Get the notes repository within this unit of work."""
        ...
