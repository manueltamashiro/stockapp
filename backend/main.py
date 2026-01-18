"""
FastAPI application for stock analysis and portfolio tracking.

This module provides the main FastAPI application with CORS middleware,
async database session dependency, and lifespan management for database
initialization and cleanup.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from database import init_db, close_db, get_db
from api.stocks import router as stocks_router
from api.portfolio import router as portfolio_router
from api.watchlist import router as watchlist_router
from api.profile import router as profile_router
from api.insights import router as insights_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for application startup and shutdown.

    Handles database initialization on startup and proper cleanup on shutdown.
    """
    # Startup: Initialize database
    await init_db()
    yield
    # Shutdown: Close database connections
    await close_db()


# Create FastAPI application with lifespan management
app = FastAPI(
    title="Stock Analysis API",
    description="AI-powered stock analysis and portfolio tracking API",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware to allow requests from frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(stocks_router)
app.include_router(portfolio_router)
app.include_router(watchlist_router)
app.include_router(profile_router)
app.include_router(insights_router)


@app.get("/")
async def root():
    """
    Root endpoint providing API information.

    Returns:
        dict: API metadata with documentation links
    """
    return {
        "message": "Stock Analysis API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health"
    }


@app.get("/api/health")
async def health_check():
    """
    Health check endpoint for monitoring service status.

    Returns:
        dict: Service health status
    """
    return {
        "status": "healthy",
        "service": "stock-backend"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
