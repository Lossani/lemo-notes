"""Domain entities for the notes module.

This module contains the core business entities that represent the domain concepts.
Entities are rich domain objects with identity and behavior.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class Note(BaseModel):
    """Note entity representing a user's note.
    
    This is the core domain entity that encapsulates note behavior and business rules.
    """
    
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    tenant_id: uuid.UUID
    title: str = Field(min_length=1, max_length=200)
    body: str = Field(default="")
    tags: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        """Pydantic configuration."""
        frozen = True  # Immutable by default
        use_enum_values = True
    
    def update_content(self, title: str | None = None, body: str | None = None) -> Note:
        """Create a new Note with updated content.
        
        Args:
            title: New title for the note
            body: New body content in Markdown
            
        Returns:
            A new Note instance with updated content and timestamp
        """
        updates: dict[str, Any] = {"updated_at": datetime.utcnow()}
        
        if title is not None:
            updates["title"] = title
        if body is not None:
            updates["body"] = body
            
        return self.model_copy(update=updates)
    
    def add_tags(self, *tags: str) -> Note:
        """Create a new Note with additional tags.
        
        Args:
            tags: Tags to add to the note
            
        Returns:
            A new Note instance with added tags
        """
        new_tags = list(set(self.tags + list(tags)))  # Remove duplicates
        return self.model_copy(update={
            "tags": new_tags,
            "updated_at": datetime.utcnow()
        })
    
    def remove_tags(self, *tags: str) -> Note:
        """Create a new Note with specified tags removed.
        
        Args:
            tags: Tags to remove from the note
            
        Returns:
            A new Note instance with specified tags removed
        """
        new_tags = [tag for tag in self.tags if tag not in tags]
        return self.model_copy(update={
            "tags": new_tags,
            "updated_at": datetime.utcnow()
        })
    
    def has_tag(self, tag: str) -> bool:
        """Check if the note has a specific tag.
        
        Args:
            tag: Tag to check for
            
        Returns:
            True if the note has the tag, False otherwise
        """
        return tag in self.tags
