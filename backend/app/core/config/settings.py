"""
Core Application Settings Configuration.
Uses Pydantic BaseSettings for strong typing, environment variable validation, and production-grade security.
"""

from typing import List, Optional
from pydantic import PostgresDsn, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

    # General Configuration
    PROJECT_NAME: str = "AI Content Agent API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    DEBUG: bool = True

    # Security Configuration
    SECRET_KEY: str = "change_this_secret_key_in_production_32_chars_minimum"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    # Database Configuration
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "ai_content_agent"
    DATABASE_URL: Optional[str] = None

    @computed_field
    @property
    def ASYNC_DATABASE_URI(self) -> str:
        """
        Dynamically constructs the async PostgreSQL connection URI if not explicitly provided.
        Uses postgresql+asyncpg driver for SQLAlchemy 2.0.
        """
        if self.DATABASE_URL:
            # Ensure asyncpg driver prefix is present
            if self.DATABASE_URL.startswith("postgresql://"):
                return self.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://", 1)
            return self.DATABASE_URL
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    # CORS Settings
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    # AI API Keys
    GEMINI_API_KEY: Optional[str] = None

    # News Collection Settings
    NEWS_MAX_AGE_HOURS: int = 24
    MAX_ARTICLES_PER_SOURCE: int = 10


# Instantiate single configuration instance for application lifecycle
settings = Settings()
