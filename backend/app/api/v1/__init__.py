"""
API v1 Router
"""
from fastapi import APIRouter

from app.api.v1.endpoints import auth, agents, strategies, marketplace, executions, vibe_coding

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(agents.router, prefix="/agents", tags=["Agents"])
api_router.include_router(strategies.router, prefix="/strategies", tags=["Strategies"])
api_router.include_router(marketplace.router, prefix="/marketplace", tags=["Marketplace"])
api_router.include_router(executions.router, prefix="/executions", tags=["Executions"])
api_router.include_router(vibe_coding.router, prefix="/vibe", tags=["Vibe Coding"])

