"""
🗄️ FastAPI Database Module
==========================

Database configuration and session management for FastAPI applications.

Supports:
- SQLite for development/testing
- PostgreSQL for production
- Async SQLAlchemy integration with FastAPI
- Automatic table creation
- Connection pooling

Key Features:
- Async engine creation
- Session dependency injection
- Context manager support
- Migration-ready (Alembic compatible)
"""

import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import event
from typing import AsyncGenerator, Optional

from app.core.config import settings

# ---------------------------------------------------------
# Engine Configuration
# ---------------------------------------------------------

# Database URL configuration
# Supported formats:
# - SQLite: sqlite+aiosqlite:///./file.db (async) or sqlite:///./file.db (sync)
# - PostgreSQL: postgresql+psycopg2://user:pass@host/db
# - MySQL: mysql+aiomysql://user:pass@host/db
#
# For SQLite with async support, use: sqlite+aiosqlite:///./file.db

# Use the database URL directly - it should already be async-compatible
# The format sqlite+aiosqlite:///./fastapi_learning.db is valid for SQLAlchemy async
ASYNC_DATABASE_URL = settings.database_url

# Create async engine
# Note: For SQLite, we need to ensure the driver is available
# aiocsqlite is included as a dependency of SQLAlchemy
async_engine: AsyncEngine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo=settings.database_echo,
    future=True,
    # Pool settings (important for production)
    pool_size=5,
    max_overflow=10,
    pool_timeout=30,
    pool_pre_ping=True,  # Reconnect on stale connections
)

# ---------------------------------------------------------
# Session Factory
# ---------------------------------------------------------

# Create session class for async sessions
AsyncSessionLocal = sessionmaker(
    bind=async_engine,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)

# ---------------------------------------------------------
# Base Class for Models
# ---------------------------------------------------------

# Declarative base for all SQLAlchemy models
Base = declarative_base()

# ---------------------------------------------------------
# Database Dependency Injection
# ---------------------------------------------------------


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency that provides an async database session.
    
    Usage:
        @app.get("/items/{item_id}")
        async def read_item(db: AsyncSession = Depends(get_db)):
            ...
    
    Yields:
        AsyncSession: An async database session that is automatically closed
                      after the request completes.
    """
    async with AsyncSessionLocal() as session:
        yield session


# ---------------------------------------------------------
# Database Lifecycle Management
# ---------------------------------------------------------


async def init_db():
    """
    Initialize the database by creating all tables.
    
    This should be called on application startup.
    Creates tables based on all model metadata.
    
    Usage:
        @app.on_event("startup")
        async def on_startup():
            await init_db()
    """
    # Import all models to ensure they are registered
    from app.models import all_models  # noqa: F401
    
    # Create all tables
    async with async_engine.begin() as conn:
        # Drop existing tables in development (for clean starts)
        if settings.is_development:
            await conn.run_sync(Base.metadata.drop_all)
        
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)


async def close_db():
    """
    Close the database engine connection pool.
    
    Should be called on application shutdown.
    """
    await async_engine.dispose()


# ---------------------------------------------------------
# Debugging: SQL Query Logging
# ---------------------------------------------------------


@event.listens_for(async_engine.sync_engine, "before_cursor_execute")
async def before_cursor_execute(conn, cursor, statement, parameters, context, execopts):
    """
    Log SQL queries for debugging purposes.
    
    Only active when settings.database_echo is True.
    """
    if settings.database_echo:
        print(f"🔍 SQL: {statement}")
        print(f"   Parameters: {parameters}")


# ---------------------------------------------------------
# Health Check
# ---------------------------------------------------------


async def db_health_check() -> bool:
    """
    Perform a database health check.
    
    Returns True if the database is reachable, False otherwise.
    
    Usage:
        @app.get("/health/db")
        async def db_health():
            healthy = await db_health_check()
            if not healthy:
                raise HTTPException(status_code=503, detail="Database unavailable")
            return {"status": "healthy"}
    """
    try:
        async with AsyncSessionLocal() as session:
            from sqlalchemy import text
            result = await session.execute(text("SELECT 1"))
            result.scalar()
        return True
    except Exception:
        return False
