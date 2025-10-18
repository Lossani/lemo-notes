"""SQLAlchemy ORM models and mappings.

This module contains SQLAlchemy table definitions and mappings
between domain entities and database tables.
"""

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import ARRAY, DateTime, String, Text, Uuid
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.sql import func

from app.notes.domain import Note


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""
    
    type_annotation_map = {
        uuid.UUID: UUID(as_uuid=True),
    }


class NoteModel(Base):
    """SQLAlchemy model for notes table."""
    
    __tablename__ = "notes"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True
    )
    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )
    body_md: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default=""
    )
    tags: Mapped[list[str]] = mapped_column(
        ARRAY(String(50)),
        nullable=False,
        default=list
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )
    
    def __repr__(self) -> str:
        return f"<NoteModel(id={self.id}, title='{self.title[:20]}...', tenant_id={self.tenant_id})>"
    
    def to_domain(self) -> Note:
        """Convert ORM model to domain entity."""
        return Note(
            id=self.id,
            tenant_id=self.tenant_id,
            title=self.title,
            body=self.body_md,
            tags=self.tags or [],
            created_at=self.created_at,
            updated_at=self.updated_at
        )
    
    @classmethod
    def from_domain(cls, note: Note) -> "NoteModel":
        """Create ORM model from domain entity."""
        return cls(
            id=note.id,
            tenant_id=note.tenant_id,
            title=note.title,
            body_md=note.body,
            tags=note.tags,
            created_at=note.created_at,
            updated_at=note.updated_at
        )
    
    def update_from_domain(self, note: Note) -> None:
        """Update ORM model from domain entity."""
        self.tenant_id = note.tenant_id
        self.title = note.title
        self.body_md = note.body
        self.tags = note.tags
        self.created_at = note.created_at
        self.updated_at = note.updated_at


class TenantModel(Base):
    """SQLAlchemy model for tenants table (for future multi-tenancy features)."""
    
    __tablename__ = "tenants"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )
    is_active: Mapped[bool] = mapped_column(
        nullable=False,
        default=True
    )
    
    def __repr__(self) -> str:
        return f"<TenantModel(id={self.id}, name='{self.name}', is_active={self.is_active})>"
