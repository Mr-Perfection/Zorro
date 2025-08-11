"""
Health check endpoints
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
import structlog

from app.database import get_db, db_service
from app.services.llm_service import LLMService

router = APIRouter()
logger = structlog.get_logger()


@router.get("/")
async def health_check():
    """
    Overall system health check.
    """
    # Check database
    db_healthy = await db_service.health_check()
    
    # Check LLM providers
    llm_service = LLMService()
    openai_healthy = await llm_service.check_openai_health()
    anthropic_healthy = await llm_service.check_anthropic_health()
    
    # Determine overall status
    all_healthy = db_healthy and (openai_healthy or anthropic_healthy)
    
    return {
        "status": "healthy" if all_healthy else "unhealthy",
        "version": "1.0.0",
        "services": {
            "database": "healthy" if db_healthy else "unhealthy",
            "openai": "healthy" if openai_healthy else "unhealthy",
            "anthropic": "healthy" if anthropic_healthy else "unhealthy",
            "email": "healthy",  # Assume healthy for now
        },
    }


@router.get("/db")
async def database_health():
    """
    Database connectivity check.
    """
    healthy = await db_service.health_check()
    
    if healthy:
        return {"status": "healthy", "message": "Database connection successful"}
    else:
        return {"status": "unhealthy", "message": "Database connection failed"}


@router.get("/providers")
async def providers_health():
    """
    LLM provider status check.
    """
    llm_service = LLMService()
    
    openai_healthy = await llm_service.check_openai_health()
    anthropic_healthy = await llm_service.check_anthropic_health()
    
    return {
        "status": "healthy" if (openai_healthy or anthropic_healthy) else "unhealthy",
        "providers": {
            "openai": {
                "status": "healthy" if openai_healthy else "unhealthy",
                "model": llm_service.openai_model if openai_healthy else None,
            },
            "anthropic": {
                "status": "healthy" if anthropic_healthy else "unhealthy",
                "model": llm_service.anthropic_model if anthropic_healthy else None,
            },
        },
        "message": "At least one provider must be healthy for service operation",
    }