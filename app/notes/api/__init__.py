"""Notes API module.

This module contains the FastAPI router and dependencies
for the notes HTTP API endpoints.
"""

from .deps import (
    CurrentUser,
    FileStorageService,
    NotesService,
    get_auth_service,
    get_current_user,
    get_file_storage,
    get_notes_use_cases,
    get_unit_of_work,
)
from .routers import router

__all__ = [
    # Router
    "router",
    # Dependencies
    "get_auth_service",
    "get_file_storage",
    "get_unit_of_work",
    "get_notes_use_cases",
    "get_current_user",
    # Type aliases
    "CurrentUser",
    "NotesService",
    "FileStorageService",
]
