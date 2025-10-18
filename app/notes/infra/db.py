"""Database configuration and session management.

This module provides SQLAlchemy database engine and session management
for the Lemo notes infrastructure layer.
"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Any

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import NullPool


class DatabaseConfig:
    """Database configuration container."""
    
    def __init__(
        self,
        database_url: str,
        echo: bool = False,
        pool_pre_ping: bool = True,
        **engine_kwargs: Any
    ) -> None:
        self.database_url = database_url
        self.echo = echo
        self.pool_pre_ping = pool_pre_ping
        self.engine_kwargs = engine_kwargs


class Database:
    """Database session manager."""
    
    def __init__(self, config: DatabaseConfig) -> None:
        self._config = config
        self._engine: AsyncEngine | None = None
        self._session_factory: async_sessionmaker[AsyncSession] | None = None
    
    def create_engine(self) -> AsyncEngine:
        """Create and return the SQLAlchemy async engine."""
        if self._engine is None:
            self._engine = create_async_engine(
                self._config.database_url,
                echo=self._config.echo,
                pool_pre_ping=self._config.pool_pre_ping,
                poolclass=NullPool,  # Use NullPool for development simplicity
                **self._config.engine_kwargs
            )
        return self._engine
    
    def get_session_factory(self) -> async_sessionmaker[AsyncSession]:
        """Get the session factory."""
        if self._session_factory is None:
            engine = self.create_engine()
            self._session_factory = async_sessionmaker(
                engine,
                class_=AsyncSession,
                expire_on_commit=False,
                autoflush=False,
                autocommit=False
            )
        return self._session_factory
    
    @asynccontextmanager
    async def session(self) -> AsyncGenerator[AsyncSession, None]:
        """Async context manager for database sessions."""
        session_factory = self.get_session_factory()
        async with session_factory() as session:
            try:
                yield session
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()
    
    async def close(self) -> None:
        """Close the database engine and all connections."""
        if self._engine:
            await self._engine.dispose()
            self._engine = None
            self._session_factory = None


# Global database instance
_database_instance: Database | None = None


def initialize_database(config: DatabaseConfig) -> Database:
    """Initialize the global database instance."""
    global _database_instance
    _database_instance = Database(config)
    return _database_instance


def get_database() -> Database:
    """Get the global database instance."""
    if _database_instance is None:
        raise RuntimeError("Database not initialized. Call initialize_database() first.")
    return _database_instance


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Dependency function to get database session."""
    database = get_database()
    async with database.session() as session:
        yield session
