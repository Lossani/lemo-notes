"""Dependency injection and wiring for the API layer.

This module provides dependency injection functions that wire together
the domain, application, and infrastructure layers.
"""

from typing import Annotated, Any

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.settings import get_settings
from app.notes.application import NotesUseCases
from app.notes.domain import FileStorage, SearchService, UnitOfWork
from app.notes.infra import (
    AuthenticationError,
    DevAuthService,
    LocalFileStorage,
    OIDCAuthService,
    SqlAlchemyUnitOfWork,
    TokenInfo,
    get_session,
)

# Security scheme
security = HTTPBearer()

# Global service instances
_auth_service: OIDCAuthService | DevAuthService | None = None
_search_service: SearchService | None = None
_file_storage: FileStorage | None = None


def get_auth_service() -> OIDCAuthService | DevAuthService:
    """Get the authentication service instance."""
    global _auth_service
    if _auth_service is None:
        settings = get_settings()
        
        if settings.environment == "development":
            _auth_service = DevAuthService()
        else:
            from app.notes.infra import OIDCConfig
            oidc_config = OIDCConfig(
                server_url=settings.oidc_server_url,
                client_id=settings.oidc_client_id,
                client_secret=settings.oidc_client_secret,
                realm=settings.oidc_realm
            )
            _auth_service = OIDCAuthService(oidc_config)
    
    return _auth_service


def get_file_storage() -> FileStorage:
    """Get the file storage service instance."""
    global _file_storage
    if _file_storage is None:
        settings = get_settings()
        
        if settings.minio_endpoint:
            from app.notes.infra import MinIOFileStorage
            _file_storage = MinIOFileStorage(
                endpoint=settings.minio_endpoint,
                access_key=settings.minio_access_key,
                secret_key=settings.minio_secret_key,
                secure=settings.minio_secure
            )
        else:
            _file_storage = LocalFileStorage(base_path=settings.file_storage_path)
    
    return _file_storage


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    auth_service: Annotated[OIDCAuthService | DevAuthService, Depends(get_auth_service)]
) -> TokenInfo:
    """Get the current authenticated user from the token."""
    try:
        token_info = await auth_service.verify_token(credentials.credentials)
        return token_info
    except AuthenticationError as e:
        raise HTTPException(
            status_code=e.status_code,
            detail=e.message
        ) from e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid authentication token: {str(e)}"
        ) from e


def get_unit_of_work(
    session: Annotated[AsyncSession, Depends(get_session)]
) -> UnitOfWork:
    """Get a unit of work instance."""
    return SqlAlchemyUnitOfWork(session)


def get_notes_use_cases(
    uow: Annotated[UnitOfWork, Depends(get_unit_of_work)]
) -> NotesUseCases:
    """Get the notes use cases with injected dependencies."""
    return NotesUseCases(uow)


# Type aliases for dependency injection
CurrentUser = Annotated[TokenInfo, Depends(get_current_user)]
NotesService = Annotated[NotesUseCases, Depends(get_notes_use_cases)]
FileStorageService = Annotated[FileStorage, Depends(get_file_storage)]
