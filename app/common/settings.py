"""Application settings using Pydantic Settings.

This module provides configuration management for the application
using environment variables and default values.
"""

from functools import lru_cache
from typing import Any

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # Application
    app_name: str = Field(default="LemoNotes", description="Application name")
    app_version: str = Field(default="0.1.0", description="Application version")
    environment: str = Field(default="development", description="Environment (development, staging, production)")
    debug: bool = Field(default=True, description="Debug mode")
    
    # Server
    host: str = Field(default="0.0.0.0", description="Server host")
    port: int = Field(default=7100, description="Server port")
    reload: bool = Field(default=True, description="Auto-reload on code changes")
    
    # Database
    database_url: str = Field(
        default="postgresql+asyncpg://postgres:password@localhost:5432/lemonotes",
        description="Database URL"
    )
    database_echo: bool = Field(default=False, description="Echo SQL queries")
    database_pool_pre_ping: bool = Field(default=True, description="Enable pool pre-ping")
    
    # OIDC/Authentication
    oidc_server_url: str = Field(
        default="http://localhost:8080/auth",
        description="OIDC server URL"
    )
    oidc_realm: str = Field(default="lemonotes", description="OIDC realm")
    oidc_client_id: str = Field(default="lemonotes-api", description="OIDC client ID")
    oidc_client_secret: str = Field(default="", description="OIDC client secret")

    # MinIO/S3
    minio_endpoint: str | None = Field(
        default=None,
        description="MinIO endpoint (optional)"
    )
    minio_access_key: str = Field(default="minioadmin", description="MinIO access key")
    minio_secret_key: str = Field(default="minioadmin", description="MinIO secret key")
    minio_secure: bool = Field(default=False, description="Use HTTPS for MinIO")
    
    # File Storage (fallback to local)
    file_storage_path: str = Field(
        default="./storage",
        description="Local file storage path"
    )
    
    # Observability
    log_level: str = Field(default="INFO", description="Log level")
    
    # CORS
    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:3000", "http://127.0.0.1:3000"],
        description="CORS allowed origins"
    )
    cors_credentials: bool = Field(default=True, description="CORS allow credentials")
    cors_methods: list[str] = Field(
        default_factory=lambda: ["*"],
        description="CORS allowed methods"
    )
    cors_headers: list[str] = Field(
        default_factory=lambda: ["*"],
        description="CORS allowed headers"
    )
    
    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.environment.lower() == "development"
    
    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.environment.lower() == "production"
    
    def get_database_config(self) -> dict[str, Any]:
        """Get database configuration dictionary."""
        return {
            "database_url": self.database_url,
            "echo": self.database_echo,
            "pool_pre_ping": self.database_pool_pre_ping
        }


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
