"""
Configuration management using Pydantic Settings
"""

from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, validator
import json


class Settings(BaseSettings):
    """Application settings with environment variable support"""
    
    model_config = SettingsConfigDict(
        env_file=".env.local",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )
    
    # Environment
    environment: str = Field(default="development", description="Environment (development, staging, production)")
    debug: bool = Field(default=False)
    
    # Database
    database_url: str = Field(description="PostgreSQL connection string")
    supabase_url: Optional[str] = Field(default=None)
    supabase_anon_key: Optional[str] = Field(default=None)
    supabase_service_key: Optional[str] = Field(default=None)
    
    # LLM Providers
    openai_api_key: str = Field(description="OpenAI API key")
    openai_model: str = Field(default="gpt-4-turbo-preview")
    openai_timeout: int = Field(default=30)
    
    anthropic_api_key: str = Field(description="Anthropic API key")
    anthropic_model: str = Field(default="claude-3-opus-20240229")
    anthropic_timeout: int = Field(default=30)
    
    # API Configuration
    api_url: str = Field(default="http://localhost:8000")
    api_version: str = Field(default="v1")
    cors_origins: List[str] = Field(default='["http://localhost:3000"]')
    
    # Worker Configuration
    worker_mode: str = Field(default="sqs", description="sqs or polling")
    task_timeout_minutes: int = Field(default=45)
    task_max_retries: int = Field(default=3)
    worker_poll_interval: int = Field(default=5)
    
    # AWS Configuration
    aws_region: str = Field(default="us-west-2")
    aws_access_key_id: Optional[str] = Field(default=None)
    aws_secret_access_key: Optional[str] = Field(default=None)
    aws_endpoint_url: Optional[str] = Field(default=None)  # For LocalStack
    
    # AWS SQS Configuration
    sqs_queue_url: Optional[str] = Field(default=None)
    sqs_endpoint_url: Optional[str] = Field(default=None)  # For LocalStack
    
    # AWS S3 Configuration
    s3_endpoint_url: Optional[str] = Field(default=None)  # For LocalStack
    
    # LocalStack flag
    use_localstack: bool = Field(default=False)
    
    # Email Service
    email_provider: str = Field(default="sendgrid", description="sendgrid or resend")
    sendgrid_api_key: Optional[str] = Field(default=None)
    resend_api_key: Optional[str] = Field(default=None)
    email_from: str = Field(default="reports@zorrohq.com")
    email_reply_to: str = Field(default="support@zorrohq.com")
    
    # Security
    jwt_secret_key: str = Field(description="JWT signing key")
    jwt_algorithm: str = Field(default="HS256")
    jwt_expiration_minutes: int = Field(default=10080)  # 7 days
    cron_api_key: str = Field(description="API key for cron endpoints")
    
    # Stock Data
    yahoo_finance_enabled: bool = Field(default=True)
    
    # Logging
    log_level: str = Field(default="INFO")
    log_format: str = Field(default="json", description="json or text")
    
    # Monitoring
    sentry_dsn: Optional[str] = Field(default=None)
    prometheus_enabled: bool = Field(default=False)
    
    # Rate Limiting
    rate_limit_enabled: bool = Field(default=True)
    rate_limit_reports_per_hour: int = Field(default=5)
    rate_limit_reads_per_minute: int = Field(default=100)
    rate_limit_writes_per_minute: int = Field(default=20)
    
    @validator("cors_origins", pre=True)
    def parse_cors_origins(cls, v):
        """Parse CORS origins from JSON string"""
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return [v]
        return v
    
    @property
    def is_production(self) -> bool:
        """Check if running in production"""
        return self.environment == "production"
    
    @property
    def is_development(self) -> bool:
        """Check if running in development"""
        return self.environment == "development"
    
    @property
    def database_url_async(self) -> str:
        """Get async database URL"""
        if self.database_url.startswith("postgresql://"):
            return self.database_url.replace("postgresql://", "postgresql+asyncpg://")
        return self.database_url


# Create global settings instance
settings = Settings()