# config.py
"""
Application Configuration

Singleton access to environment-driven settings. Values are read once from
the process environment (or a local .env file) and cached.
"""

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    database_url: str = "postgresql+psycopg://rca:rca@localhost:5432/rca"
    groq_api_key: str = ""
    groq_model: str = "openai/gpt-oss-120b"
    groq_fallback_model: str = "openai/gpt-oss-20b"
    cors_origins: List[str] = ["http://localhost:5173"]
    max_upload_mb: int = 10


@lru_cache
def get_settings() -> Settings:
    """
    Returns the process-wide Settings instance.

    Returns:
        The cached Settings object (created on first call).
    """
    return Settings()
