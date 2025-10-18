"""Domain value objects for the notes module.

Value objects are immutable objects that describe aspects of the domain 
with no conceptual identity.
"""

import uuid
from typing import Any

from pydantic import BaseModel, Field, validator


class TenantId(BaseModel):
    """Value object representing a tenant identifier."""
    
    value: uuid.UUID
    
    class Config:
        """Pydantic configuration."""
        frozen = True
    
    @classmethod
    def generate(cls) -> 'TenantId':
        """Generate a new tenant ID."""
        return cls(value=uuid.uuid4())
    
    @classmethod
    def from_string(cls, tenant_id: str) -> 'TenantId':
        """Create TenantId from string."""
        return cls(value=uuid.UUID(tenant_id))
    
    def __str__(self) -> str:
        return str(self.value)


class NoteId(BaseModel):
    """Value object representing a note identifier."""
    
    value: uuid.UUID
    
    class Config:
        """Pydantic configuration."""
        frozen = True
    
    @classmethod
    def generate(cls) -> 'NoteId':
        """Generate a new note ID."""
        return cls(value=uuid.uuid4())
    
    @classmethod
    def from_string(cls, note_id: str) -> 'NoteId':
        """Create NoteId from string."""
        return cls(value=uuid.UUID(note_id))
    
    def __str__(self) -> str:
        return str(self.value)


class Tag(BaseModel):
    """Value object representing a tag."""
    
    name: str = Field(min_length=1, max_length=50)
    
    class Config:
        """Pydantic configuration."""
        frozen = True
    
    @validator('name')
    def validate_name(cls, v: str) -> str:
        """Validate tag name."""
        # Remove extra whitespace and convert to lowercase
        normalized = v.strip().lower()
        if not normalized:
            raise ValueError("Tag name cannot be empty")
        # Ensure no special characters except hyphens and underscores
        if not all(c.isalnum() or c in '-_' for c in normalized):
            raise ValueError("Tag name can only contain letters, numbers, hyphens, and underscores")
        return normalized
    
    def __str__(self) -> str:
        return self.name
    
    def __hash__(self) -> int:
        return hash(self.name)


class SearchFilter(BaseModel):
    """Value object for search filtering criteria."""
    
    tenant_id: TenantId
    query: str | None = None
    tags: list[Tag] = Field(default_factory=list)
    limit: int = Field(default=50, ge=1, le=100)
    offset: int = Field(default=0, ge=0)
    
    class Config:
        """Pydantic configuration."""
        frozen = True
    
    def has_text_search(self) -> bool:
        """Check if filter includes text search."""
        return self.query is not None and len(self.query.strip()) > 0
    
    def has_tag_filter(self) -> bool:
        """Check if filter includes tag filtering."""
        return len(self.tags) > 0
