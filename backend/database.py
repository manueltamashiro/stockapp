"""
Async database session management and initialization.

This module provides the database engine, session factory, and dependency
injection for FastAPI routes. It follows SQLAlchemy 2.0 async patterns.

Key components:
- engine: Async database engine for SQLite
- AsyncSessionLocal: Async session factory
- get_db(): FastAPI dependency for database sessions
"""

import os
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.pool import StaticPool


# Get database URL from environment variable with fallback
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite+aiosqlite:///./data/stocks.db"
)

# Create async engine with SQLite-specific configuration
# connect_args is needed for SQLite to ensure thread safety
# StaticPool is used for SQLite to maintain a single connection per thread
engine = create_async_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
    poolclass=StaticPool if DATABASE_URL.startswith("sqlite") else None,
    echo=False,  # Set to True for SQL query logging during development
)

# Create async session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,  # Prevent objects from being expired after commit
    autocommit=False,
    autoflush=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency injection for database sessions.

    This function provides a database session to FastAPI route handlers.
    The session is automatically closed after the request completes.

    Usage in FastAPI routes:
        @router.get("/api/stocks")
        async def get_stocks(db: AsyncSession = Depends(get_db)):
            result = await db.execute(select(Stock))
            stocks = result.scalars().all()
            return stocks

    Yields:
        AsyncSession: SQLAlchemy async session for database operations

    Example:
        ```python
        from fastapi import Depends
        from database import get_db
        from sqlalchemy import select

        @router.get("/stocks")
        async def list_stocks(db: AsyncSession = Depends(get_db)):
            result = await db.execute(select(Stock))
            return result.scalars().all()
        ```
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            # Session is automatically closed by the context manager
            pass


async def init_db() -> None:
    """
    Initialize the database by creating all tables.

    This function should be called on application startup to ensure
    all tables are created. It uses SQLAlchemy's async create_all.

    Note: In production, consider using Alembic for database migrations
    instead of create_all for better version control.

    Example:
        ```python
        from database import init_db
        from models.database import Base

        async def startup():
            await init_db()
        ```
    """
    # Import Base here to avoid circular imports
    from models.database import Base

    async with engine.begin() as conn:
        # Create all tables that don't exist yet
        await conn.run_sync(Base.metadata.create_all)


async def close_db() -> None:
    """
    Close the database engine.

    This function should be called on application shutdown to properly
    close all database connections.

    Example:
        ```python
        from database import close_db

        async def shutdown():
            await close_db()
        ```
    """
    await engine.dispose()
