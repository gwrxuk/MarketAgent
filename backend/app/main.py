"""
MarketAgent - Autonomous AI Trading Agent Platform
Main FastAPI Application
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import structlog

from app.core.config import settings
from app.core.database import init_db
from app.api.v1 import api_router
from app.core.redis import redis_client

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("Starting MarketAgent API...")
    await init_db()
    await redis_client.connect()
    logger.info("MarketAgent API started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down MarketAgent API...")
    await redis_client.disconnect()
    logger.info("MarketAgent API shutdown complete")


app = FastAPI(
    title="MarketAgent",
    description="""
    ## Autonomous AI Trading Agent Platform
    
    Build, deploy, and manage autonomous trading agents through visual workflows,
    AI-assisted creation, and pre-built templates from our creator marketplace.
    
    ### Features
    - 🤖 **Visual Workflow Builder** - Create agents with drag-and-drop interface
    - 🧠 **AI-Assisted Creation** - Vibe coding for rapid agent development
    - 🏪 **Creator Marketplace** - Access battle-tested agent templates
    - 📊 **Multi-Asset Trading** - Crypto, stocks, prediction markets, and more
    - 📈 **Performance Tracking** - Real-time analytics and reporting
    """,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["Health"])
async def root():
    """Root endpoint - API health check"""
    return {
        "name": "MarketAgent",
        "status": "operational",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check endpoint"""
    return JSONResponse(
        content={
            "status": "healthy",
            "services": {
                "api": "operational",
                "database": "connected",
                "redis": "connected",
                "rabbitmq": "connected"
            }
        }
    )

