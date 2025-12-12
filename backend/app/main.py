"""
FastAPI application entry point
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1.api import api_router
from app.api.v1.endpoints.websocket import router as websocket_router
from app.db.session import engine
from app.db.elasticsearch import es_client
from app.core.websocket import manager as ws_manager
from app.services.broadcaster import broadcaster


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events
    """
    # Startup: Verify database connection
    try:
        async with engine.begin() as conn:
            # Test database connection
            await conn.run_sync(lambda _: None)
        print("✓ Database connection established")
    except Exception as e:
        print(f"✗ Database connection failed: {e}")
        raise
    
    # Startup: Connect to Elasticsearch
    try:
        await es_client.connect()
        print("✓ Elasticsearch connection established")
    except Exception as e:
        print(f"⚠ Elasticsearch connection failed: {e}")
        print("  (Application will continue, but search features may not work)")
    
    # Startup: Initialize WebSocket manager
    try:
        await ws_manager.initialize()
        print("✓ WebSocket manager initialized")
    except Exception as e:
        print(f"⚠ WebSocket manager initialization failed: {e}")
        print("  (Real-time notifications will not work)")
    
    # Startup: Initialize event broadcaster
    try:
        broadcaster.initialize()
        print("✓ Event broadcaster initialized")
    except Exception as e:
        print(f"⚠ Event broadcaster initialization failed: {e}")
        print("  (Real-time notifications will not work)")
    
    yield
    
    # Shutdown: Close WebSocket manager
    try:
        await ws_manager.shutdown()
        print("✓ WebSocket manager shut down")
    except Exception as e:
        print(f"⚠ Error shutting down WebSocket manager: {e}")
    
    # Shutdown: Close event broadcaster
    try:
        broadcaster.close()
        print("✓ Event broadcaster closed")
    except Exception as e:
        print(f"⚠ Error closing event broadcaster: {e}")
    
    # Shutdown: Close Elasticsearch connection
    try:
        await es_client.close()
        print("✓ Elasticsearch connection closed")
    except Exception as e:
        print(f"⚠ Error closing Elasticsearch: {e}")
    
    # Shutdown: Close database connections
    await engine.dispose()
    print("✓ Database connections closed")


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Backend API for SnapDev - AI-Powered Development Platform",
    version="0.1.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API v1 router
app.include_router(api_router, prefix=settings.API_V1_STR)

# Include WebSocket router
app.include_router(websocket_router, prefix=settings.API_V1_STR, tags=["websocket"])


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "SnapDev API",
        "version": "0.1.0",
        "docs": f"{settings.API_V1_STR}/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}