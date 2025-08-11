"""
Custom exception classes
"""

from typing import Optional, Dict, Any


class AppException(Exception):
    """
    Base application exception
    """
    
    def __init__(
        self,
        message: str,
        status_code: int = 500,
        error_code: str = "INTERNAL_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)


class ValidationException(AppException):
    """Validation error"""
    
    def __init__(self, message: str, field: Optional[str] = None):
        details = {"field": field} if field else {}
        super().__init__(
            message=message,
            status_code=400,
            error_code="VALIDATION_ERROR",
            details=details,
        )


class AuthenticationException(AppException):
    """Authentication error"""
    
    def __init__(self, message: str = "Authentication required"):
        super().__init__(
            message=message,
            status_code=401,
            error_code="UNAUTHORIZED",
        )


class AuthorizationException(AppException):
    """Authorization error"""
    
    def __init__(self, message: str = "Insufficient permissions"):
        super().__init__(
            message=message,
            status_code=403,
            error_code="FORBIDDEN",
        )


class NotFoundException(AppException):
    """Resource not found"""
    
    def __init__(self, resource: str, identifier: Optional[str] = None):
        message = f"{resource} not found"
        if identifier:
            message += f": {identifier}"
        super().__init__(
            message=message,
            status_code=404,
            error_code="NOT_FOUND",
        )


class ConflictException(AppException):
    """Resource conflict"""
    
    def __init__(self, message: str):
        super().__init__(
            message=message,
            status_code=409,
            error_code="CONFLICT",
        )


class RateLimitException(AppException):
    """Rate limit exceeded"""
    
    def __init__(self, message: str = "Too many requests"):
        super().__init__(
            message=message,
            status_code=429,
            error_code="RATE_LIMITED",
        )


class ProviderException(AppException):
    """External provider error"""
    
    def __init__(self, provider: str, message: str):
        super().__init__(
            message=f"{provider} error: {message}",
            status_code=502,
            error_code="PROVIDER_ERROR",
            details={"provider": provider},
        )


class TimeoutException(AppException):
    """Request timeout"""
    
    def __init__(self, message: str = "Request timeout"):
        super().__init__(
            message=message,
            status_code=504,
            error_code="TIMEOUT",
        )