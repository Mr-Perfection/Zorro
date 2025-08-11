"""FastAPI main application for Zorro Daily.

Production-ready FastAPI backend with PostgreSQL task queue,
Supabase authentication, and LLM integration.
"""

import logging
import time
import traceback
from contextlib import asynccontextmanager
from typing import Dict, Any

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
import structlog

from app.config import settings
from app.database import database, engine, metadata
from app.api.v1 import api_router


# Configure structured logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format="%(message)s",
)
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan events."""
    # Startup
    logger.info("Starting Zorro Daily API", environment=settings.environment)
    
    try:
        # Connect to database
        await database.connect()
        logger.info("Database connected successfully")
        
        # Create tables if they don't exist (development only)
        if settings.is_development:
            metadata.create_all(bind=engine)
            logger.info("Database tables ensured")
        
        yield
        
    except Exception as e:
        logger.error("Failed to start application", error=str(e), traceback=traceback.format_exc())
        raise
    finally:
        # Shutdown
        logger.info("Shutting down Zorro Daily API")
        await database.disconnect()
        logger.info("Database disconnected")


# Create FastAPI application
app = FastAPI(
    title=settings.project_name,
    version="1.0.0",
    description="AI-powered stock analysis and newsletter platform",
    openapi_url=f"{settings.api_v1_str}/openapi.json" if settings.is_development else None,
    docs_url=f"{settings.api_v1_str}/docs" if settings.is_development else None,
    redoc_url=f"{settings.api_v1_str}/redoc" if settings.is_development else None,
    lifespan=lifespan,
)


# Security middleware
if settings.is_production:
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["api.zorrohq.com", "*.zorrohq.com"]
    )

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


# Exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Handle HTTP exceptions with structured format."""
    logger.warning(
        "HTTP exception",
        status_code=exc.status_code,
        detail=exc.detail,
        path=request.url.path,
        method=request.method,
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": f"HTTP_{exc.status_code}",
                "message": exc.detail,
            },
            "request_id": request.headers.get("x-request-id"),
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Handle request validation errors."""
    logger.warning(
        "Validation error",
        errors=exc.errors(),
        path=request.url.path,
        method=request.method,
    )
    
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Invalid request parameters",
                "details": exc.errors(),
            },
            "request_id": request.headers.get("x-request-id"),
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle unexpected exceptions."""
    logger.error(
        "Unexpected error",
        error=str(exc),
        traceback=traceback.format_exc(),
        path=request.url.path,
        method=request.method,
    )
    
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "An unexpected error occurred" if settings.is_production else str(exc),
            },
            "request_id": request.headers.get("x-request-id"),
        },
    )


# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all incoming requests."""
    start_time = time.time()
    
    # Add request ID for tracing
    request_id = request.headers.get("x-request-id", f"req_{int(start_time * 1000)}")
    
    logger.info(
        "Request started",
        method=request.method,
        path=request.url.path,
        request_id=request_id,
    )
    
    response = await call_next(request)
    
    # Log response
    duration = time.time() - start_time
    logger.info(
        "Request completed",
        method=request.method,
        path=request.url.path,
        status_code=response.status_code,
        duration_ms=round(duration * 1000, 2),
        request_id=request_id,
    )
    
    # Add request ID to response headers
    response.headers["x-request-id"] = request_id
    
    return response


# Include API routes
app.include_router(api_router, prefix=settings.api_v1_str)


# Root endpoint
@app.get("/")
async def root() -> Dict[str, Any]:
    """Root endpoint with basic API information."""
    return {
        "name": settings.project_name,
        "version": "1.0.0",
        "environment": settings.environment,
        "docs_url": f"{settings.api_v1_str}/docs" if settings.is_development else None,
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.is_development,
        log_level=settings.log_level.lower(),
    )