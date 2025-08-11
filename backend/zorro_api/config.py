"""Configuration settings for Zorro Daily API."""

import os
from typing import List, Optional
from pydantic import Field, validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database Configuration
    supabase_url: str = Field(..., env="SUPABASE_URL")
    supabase_anon_key: str = Field(..., env="SUPABASE_ANON_KEY")
    supabase_service_key: str = Field(..., env="SUPABASE_SERVICE_KEY")
    database_url: str = Field(..., env="DATABASE_URL")
    
    # Email Service Configuration
    resend_api_key: Optional[str] = Field(None, env="RESEND_API_KEY")
    sendgrid_api_key: Optional[str] = Field(None, env="SENDGRID_API_KEY")
    from_email: str = Field("daily@zorrotrading.com", env="FROM_EMAIL")
    from_name: str = Field("Zorro Daily", env="FROM_NAME")
    
    # Redis Configuration
    redis_url: str = Field("redis://localhost:6379/0", env="REDIS_URL")
    
    # JWT Configuration
    jwt_secret_key: str = Field(..., env="JWT_SECRET_KEY")
    jwt_algorithm: str = Field("HS256", env="JWT_ALGORITHM")
    jwt_access_token_expire_minutes: int = Field(30, env="JWT_ACCESS_TOKEN_EXPIRE_MINUTES")
    
    # Application Configuration
    environment: str = Field("development", env="ENVIRONMENT")
    debug: bool = Field(True, env="DEBUG")
    api_v1_str: str = Field("/api/v1", env="API_V1_STR")
    project_name: str = Field("Zorro Daily API", env="PROJECT_NAME")
    cors_origins: str = Field("http://localhost:3000", env="CORS_ORIGINS")
    
    # Frontend Configuration
    frontend_url: str = Field("http://localhost:3000", env="FRONTEND_URL")
    discord_invite_url: str = Field("", env="DISCORD_INVITE_URL")
    
    # Stock Data Configuration
    yahoo_finance_timeout: int = Field(30, env="YAHOO_FINANCE_TIMEOUT")
    stock_validation_cache_ttl: int = Field(3600, env="STOCK_VALIDATION_CACHE_TTL")
    
    # Report Generation Configuration
    report_generation_time: str = Field("05:00", env="REPORT_GENERATION_TIME")
    email_send_time: str = Field("08:00", env="EMAIL_SEND_TIME")
    report_timezone: str = Field("America/New_York", env="REPORT_TIMEZONE")
    
    # Logging Configuration
    log_level: str = Field("INFO", env="LOG_LEVEL")
    log_file: str = Field("logs/zorro_api.log", env="LOG_FILE")
    
    # Rate Limiting Configuration
    rate_limit_per_minute: int = Field(60, env="RATE_LIMIT_PER_MINUTE")
    rate_limit_burst: int = Field(100, env="RATE_LIMIT_BURST")
    
    # TradingAgents Integration
    tradingagents_path: str = Field("../TradingAgents", env="TRADINGAGENTS_PATH")
    tradingagents_timeout: int = Field(300, env="TRADINGAGENTS_TIMEOUT")
    
    @validator("cors_origins")
    def parse_cors_origins(cls, v: str) -> List[str]:
        """Parse CORS origins from comma-separated string."""
        return [origin.strip() for origin in v.split(",")]
    
    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.environment.lower() == "production"
    
    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.environment.lower() == "development"
    
    @property
    def email_service(self) -> str:
        """Determine which email service to use based on available keys."""
        if self.resend_api_key:
            return "resend"
        elif self.sendgrid_api_key:
            return "sendgrid"
        else:
            raise ValueError("No email service API key configured")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()


# Database URL for SQLAlchemy
DATABASE_URL = settings.database_url

# Create logs directory if it doesn't exist
os.makedirs(os.path.dirname(settings.log_file), exist_ok=True)