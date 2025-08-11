"""
User management endpoints
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
import structlog

from app.database import get_db
from app.schemas.user import (
    UserSubscriptionResponse,
    UpdateStockRequest,
    UpdatePersonaRequest,
    EmailStatusResponse,
)
from app.services.user_service import UserService
from app.services.auth_service import get_current_user
from app.models.user import User

router = APIRouter()
logger = structlog.get_logger()


@router.get("/subscription", response_model=UserSubscriptionResponse)
async def get_user_subscription(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get the current user's subscription details.
    """
    service = UserService(db)
    subscription = await service.get_user_subscription(current_user.id)
    
    if not subscription:
        raise HTTPException(status_code=404, detail="Subscription not found")
    
    return UserSubscriptionResponse.from_orm(subscription)


@router.put("/stock", response_model=dict)
async def update_stock_symbol(
    request: UpdateStockRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Change the stock symbol the user is tracking.
    """
    service = UserService(db)
    
    # Validate stock symbol
    from app.services.stock_service import StockService
    stock_service = StockService()
    
    if not await stock_service.validate_symbol(request.symbol):
        raise HTTPException(status_code=400, detail="Invalid stock symbol")
    
    # Get current subscription
    subscription = await service.get_user_subscription(current_user.id)
    if not subscription:
        # Create new subscription if doesn't exist
        subscription = await service.create_subscription(
            user_id=current_user.id,
            stock_symbol=request.symbol,
        )
        return {
            "status": "success",
            "message": "Stock symbol set",
            "new_symbol": request.symbol,
        }
    
    # Update existing subscription
    previous_symbol = subscription.stock_symbol
    await service.update_stock_symbol(subscription.id, request.symbol)
    
    logger.info(
        "Stock symbol updated",
        user_id=str(current_user.id),
        previous_symbol=previous_symbol,
        new_symbol=request.symbol,
    )
    
    return {
        "status": "success",
        "message": "Stock symbol updated",
        "previous_symbol": previous_symbol,
        "new_symbol": request.symbol,
    }


@router.put("/persona", response_model=dict)
async def update_persona(
    request: UpdatePersonaRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Update the user's persona type for personalization.
    
    Valid persona types:
    - overwhelmed_beginner
    - cautious_saver
    - experienced_investor
    - ambitious_professional
    """
    service = UserService(db)
    
    # Validate persona type
    valid_personas = [
        "overwhelmed_beginner",
        "cautious_saver",
        "experienced_investor",
        "ambitious_professional",
    ]
    
    if request.persona_type not in valid_personas:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid persona type. Must be one of: {', '.join(valid_personas)}",
        )
    
    await service.update_persona(current_user.id, request.persona_type)
    
    logger.info(
        "Persona updated",
        user_id=str(current_user.id),
        persona_type=request.persona_type,
    )
    
    return {
        "status": "success",
        "message": "Persona updated",
        "persona_type": request.persona_type,
    }


@router.get("/email-status", response_model=EmailStatusResponse)
async def get_email_status(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Check email delivery status for a user.
    """
    service = UserService(db)
    status = await service.get_email_status(current_user.id)
    
    return EmailStatusResponse(**status)