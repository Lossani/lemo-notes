"""Notes module.

This module contains the complete notes functionality following
hexagonal/clean architecture principles.
"""

# Import main components from each layer
from .api import router as notes_router
from .application import NotesUseCases
from .domain import Note, NotesRepository
from .infra import NotesRepositorySqlAlchemy

__all__ = [
    # API
    "notes_router",
    # Application
    "NotesUseCases", 
    # Domain
    "Note",
    "NotesRepository",
    # Infrastructure
    "NotesRepositorySqlAlchemy",
]
