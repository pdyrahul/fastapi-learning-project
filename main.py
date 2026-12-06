"""
🚀 FastAPI Learning Project - Main Entry Point
==============================================

This is the main application file for the FastAPI learning project.
It demonstrates a production-ready FastAPI application structure.

Run with: uvicorn main:app --reload
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import routers first
from app.api.v1.router import api_router as api_router

# Import configuration
from app.core.config import settings

# Create FastAPI app instance
app = FastAPI(
    title=settings.project_name,
    description=settings.project_description,
    version=settings.version,
    openapi_url=f"{settings.api_v1_prefix}/openapi.json",
)

# Set up CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoint
@app.get("/", tags=["root"])
async def root():
    """
    Root endpoint - basic health check.
    
    Returns a welcome message with API information.
    """
    return {
        "message": "Welcome to the FastAPI Learning Project!",
        "version": settings.version,
        "docs": "/docs",
        "api_v1": settings.api_v1_prefix,
    }


# API version info endpoint
@app.get("/api/info", tags=["root"])
async def api_info():
    """
    API information endpoint.
    
    Returns details about the available API versions.
    """
    return {
        "api": "FastAPI",
        "version": settings.version,
        "available_versions": [settings.api_v1_prefix.strip("/")],
    }


# Include versioned API routers
app.include_router(
    api_router,
    prefix=settings.api_v1_prefix,
    tags=["v1 API"],
)

# Note: Legacy router not yet implemented - can be added later
# app.include_router(
#     legacy_router,
#     prefix="/legacy",
#     tags=["Legacy API"],
# )


# Development/debug endpoint (only in development)
if settings.debug:
    @app.get("/debug/info", tags=["debug"])
    async def debug_info():
        """
        Debug endpoint - only available when DEBUG=True.
        
        Returns internal application state for debugging.
        """
        from app.core.database import engine, Base
        from app.models import all_models
        
        return {
            "debug": settings.debug,
            "database_tables": [m.__name__ for m in all_models],
        }


# Exception handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    """
    Custom 404 exception handler.
    
    Returns a user-friendly 404 response.
    """
    from fastapi.responses import JSONResponse
    return JSONResponse(
        status_code=404,
        content={
            "error": "Not Found",
            "detail": "The requested resource was not found on this server.",
            "path": str(request.url.path),
        },
    )


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    """
    Custom 500 exception handler.
    
    Returns a user-friendly 500 response.
    """
    from fastapi.responses import JSONResponse
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "detail": "An unexpected error occurred on the server.",
        },
    )


# ---------------------------------------------------------
# Core Configuration Verification
# ---------------------------------------------------------
from app.core.config import settings as settings_import

# Verify settings are properly loaded
assert settings_import is settings, "Settings import mismatch"


# ---------------------------------------------------------
# Database Initialization (commented out for safety)
# ---------------------------------------------------------
# Uncomment the following lines to create tables on startup:
# from app.core.database import engine, Base
# Base.metadata.create_all(bind=engine)
