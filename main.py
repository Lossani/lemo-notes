"""Main FastAPI application entry point.

This module creates and configures the FastAPI application
with all necessary middleware, routers, and dependencies.
"""

import logging
from contextlib import asynccontextmanager
from typing import Any, AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.common import get_settings
from app.notes.api import router as notes_router
from app.notes.infra import Base, DatabaseConfig, get_database, initialize_database


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan events."""
    settings = get_settings()
        
    # Initialize database
    db_config = DatabaseConfig(
        database_url=settings.database_url,
        echo=settings.database_echo,
        pool_pre_ping=settings.database_pool_pre_ping
    )
    database = initialize_database(db_config)
    
    logging.info("Application startup complete")
    
    yield
    
    # Cleanup
    await database.close()
    logging.info("Application shutdown complete")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()
    
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="A notes, journal, and to-do application built with FastAPI and clean architecture",
        lifespan=lifespan,
        debug=settings.debug
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=settings.cors_credentials,
        allow_methods=settings.cors_methods,
        allow_headers=settings.cors_headers,
    )
    
    # Include routers
    app.include_router(notes_router)
    
    # Health check endpoint
    @app.get("/healthz", tags=["health"])
    async def health_check() -> dict[str, Any]:
        """Application health check."""
        return {
            "status": "healthy",
            "app": settings.app_name,
            "version": settings.app_version,
            "environment": settings.environment
        }
    
    # Global exception handler
    @app.exception_handler(Exception)
    async def global_exception_handler(request: Any, exc: Exception) -> JSONResponse:
        """Handle unexpected exceptions."""
        logging.error(f"Unhandled exception: {exc}", exc_info=True)
        
        if settings.is_development:
            return JSONResponse(
                status_code=500,
                content={
                    "error": "INTERNAL_SERVER_ERROR",
                    "message": str(exc),
                    "type": type(exc).__name__
                }
            )
        else:
            return JSONResponse(
                status_code=500,
                content={
                    "error": "INTERNAL_SERVER_ERROR",
                    "message": "An unexpected error occurred"
                }
            )
    
    return app


# Create the app instance
app = create_app()

if __name__ == "__main__":
    import uvicorn
    
    settings = get_settings()
    
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload and settings.is_development,
        log_level=settings.log_level.lower()
    )
