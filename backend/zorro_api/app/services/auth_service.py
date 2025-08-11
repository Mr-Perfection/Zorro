"""
Authentication service for Supabase integration
"""

from typing import Optional
from fastapi import Depends, HTTPException, Header
from sqlalchemy.ext.asyncio import AsyncSession
import structlog
from jose import JWTError, jwt

from app.config import settings
from app.database import get_db
from app.models.user import User

logger = structlog.get_logger()


async def get_current_user(
    authorization: str = Header(...),
    db: AsyncSession = Depends(get_db)
) -> User:
    """
    Get current user from JWT token.
    
    This is a simplified version for MVP.
    In production, integrate with Supabase Auth properly.
    """
    try:
        # Extract token from "Bearer <token>" format
        if not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Invalid authorization header")
        
        token = authorization.replace("Bearer ", "")
        
        # Decode JWT token (simplified for MVP)
        # In production, verify with Supabase
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm]
        )
        
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token")
        
        # Get user from database
        from sqlalchemy import select
        result = await db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            # Create user if doesn't exist (for MVP)
            user = User(
                id=user_id,
                email=payload.get("email", "user@example.com"),
                provider=payload.get("provider", "email")
            )
            db.add(user)
            await db.commit()
        
        return user
        
    except JWTError as e:
        logger.error(f"JWT validation error: {e}")
        raise HTTPException(status_code=401, detail="Invalid token")
    except Exception as e:
        logger.error(f"Authentication error: {e}")
        raise HTTPException(status_code=401, detail="Authentication failed")