"""Notes infrastructure module.

This module contains infrastructure implementations for the notes domain,
including database repositories, search services, file storage, and authentication.
"""

from .db import Database, DatabaseConfig, get_database, get_session, initialize_database
from .filestorage_s3 import LocalFileStorage, MinIOFileStorage
from .oidc_auth import (
    AuthenticationError,
    AuthorizationError,
    DevAuthService,
    OIDCAuthService,
    OIDCConfig,
    TokenInfo,
)
from .orm import Base, NoteModel, TenantModel
from .repo_sqlalchemy import NotesRepositorySqlAlchemy, SqlAlchemyUnitOfWork

__all__ = [
    # Database
    "Database",
    "DatabaseConfig", 
    "initialize_database",
    "get_database",
    "get_session",
    # ORM
    "Base",
    "NoteModel",
    "TenantModel",
    # Repository
    "NotesRepositorySqlAlchemy",
    "SqlAlchemyUnitOfWork",
    # File Storage
    "MinIOFileStorage",
    "LocalFileStorage",
    # Authentication
    "OIDCAuthService",
    "DevAuthService",
    "OIDCConfig",
    "TokenInfo",
    "AuthenticationError",
    "AuthorizationError",
]
