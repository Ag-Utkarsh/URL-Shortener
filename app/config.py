"""
Configuration module for URL Shortener.
Loads environment variables and provides app settings.
"""

import os
from functools import lru_cache
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database
    database_url: str = os.getenv(
        "DATABASE_URL", 
        "postgresql://postgres:postgres@localhost:5432/urlshortener"
    )
    
    # Redis
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    
    # Application
    app_host: str = os.getenv("APP_HOST", "0.0.0.0")
    app_port: int = int(os.getenv("APP_PORT", "8000"))
    base_url: str = os.getenv("BASE_URL", "http://localhost:8000")
    
    # Cache TTL in seconds
    cache_ttl: int = int(os.getenv("CACHE_TTL", "3600"))
    
    # Machine ID for Snowflake (0-1023)
    machine_id: int = int(os.getenv("MACHINE_ID", "1"))
    
    class Config:
        env_file = ".env"
        extra = "allow"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
