"""
API v1 router aggregation
"""

from fastapi import APIRouter

from app.api.v1.reports import router as reports_router
from app.api.v1.tasks import router as tasks_router
from app.api.v1.users import router as users_router
from app.api.v1.stocks import router as stocks_router
from app.api.v1.email import router as email_router
from app.api.v1.health import router as health_router

api_router = APIRouter()

# Include all routers
api_router.include_router(reports_router, prefix="/reports", tags=["reports"])
api_router.include_router(tasks_router, prefix="/tasks", tags=["tasks"])
api_router.include_router(users_router, prefix="/user", tags=["users"])
api_router.include_router(stocks_router, prefix="/stocks", tags=["stocks"])
api_router.include_router(email_router, prefix="/email", tags=["email"])
api_router.include_router(health_router, prefix="/health", tags=["health"])

__all__ = ["api_router"]