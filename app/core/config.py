"""
🔧 FastAPI Project Configuration
==================================

Central configuration module using pydantic-settings for environment-based
settings management. This is the backbone of any production FastAPI application.

Key Features:
- Environment variable support via .env files
- Nested settings classes for organization
- Type-annotated settings with defaults
- Secure handling of sensitive data
"""

import os
from pathlib import Path
from pydantic import Field, validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings configured via environment variables.
    
    All settings are loaded from the .env file in the project root,
    with sensible defaults for development.
    """
    
    model_config = SettingsConfigDict(
        env_file=".env/settings.env",
        env_file_encoding="utf-8",
        env_override=True,
        extra="ignore",
    )
    
    # --- Application Basic Info ---
    project_name: str = Field(default="FastAPI Learning Project", description="Project name")
    project_description: str = Field(
        default="A comprehensive FastAPI learning project from 0 to production level",
        description="Project description"
    )
    version: str = Field(default="0.1.0", description="API version")
    api_v1_prefix: str = Field(default="/api/v1", description="API v1 prefix")
    api_v2_prefix: str = Field(default="/api/v2", description="API v2 prefix")
    
    # --- Server Configuration ---
    host: str = Field(default="127.0.0.1", description="Server host")
    port: int = Field(default=8000, ge=1, le=65535, description="Server port")
    debug: bool = Field(default=False, description="Debug mode")
    reload: bool = Field(default=True, description="Auto-reload on change")
    
    # --- CORS Configuration ---
    cors_origins: str = Field(
        default="http://localhost,http://localhost:3000,http://127.0.0.1:3000",
        description="Comma-separated list of CORS origins"
    )
    cors_origins_list: list = Field(
        default_factory=lambda: [
            "http://localhost",
            "http://localhost:3000",
            "http://127.0.0.1:3000"
        ],
        description="Parsed CORS origins list"
    )
    
    @validator("cors_origins_list", pre=True)
    def parse_cors_origins(cls, v):
        """Parse the comma-separated CORS origins string into a list."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v
    
    # --- Database Configuration ---
    database_url: str = Field(
        default="sqlite+aiosqlite:///./fastapi_learning.db",
        description="Database connection URL"
    )
    database_echo: bool = Field(
        default=False, description="SQL query logging"
    )
    
    # --- Security Configuration ---
    secret_key: str = Field(
        default="change-this-to-a-secure-random-key-in-production",
        min_length=32,
        description="Secret key for JWT tokens"
    )
    algorithm: str = Field(default="HS256", description="JWT algorithm")
    access_token_expire_minutes: int = Field(
        default=30, ge=1, le=1440, description="Access token expiry in minutes"
    )
    
    # --- Rate Limiting ---
    rate_limit_enabled: bool = Field(default=False, description="Enable rate limiting")
    rate_limit_per_minute: int = Field(
        default=60, ge=1, description="Rate limit per minute"
    )
    
    # --- File Upload ---
    max_upload_size: int = Field(
        default=10 * 1024 * 1024,  # 10MB
        ge=1,
        le=100 * 1024 * 1024,
        description="Maximum upload size in bytes"
    )
    
    # --- Environment ---
    environment: str = Field(
        default="development",
        pattern="^(development|staging|production)$",
        description="Deployment environment"
    )
    
    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.environment == "development"
    
    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.environment == "production"
    
    @property
    def is_staging(self) -> bool:
        """Check if running in staging environment."""
        return self.environment == "staging"
    
    def get_cors_settings(self) -> dict:
        """Get CORS configuration dictionary."""
        return {
            "allow_origins": self.cors_origins_list,
            "allow_credentials": True,
            "allow_methods": ["*"],
            "allow_headers": ["*"],
        }


# Singleton instance - will be imported wherever needed
settings = Settings()

# Print configuration on import (helpful for debugging)
if settings.is_development:
    print(f"Configuration loaded: {settings.project_name}")
    print(f"   Environment: {settings.environment}")
    print(f"   Debug mode: {settings.debug}")
    print(f"   Database: {settings.database_url}")
    print(f"   API prefix: {settings.api_v1_prefix}")
