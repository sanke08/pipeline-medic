"""
Application configuration loaded from environment variables.

What:
    Defines typed application settings using Pydantic Settings.

Why:
    Centralizes all environment-dependent configuration (database URL,
    logging, CORS, environment mode) so no module reads raw os.environ
    directly or hardcodes secrets.

How:
    Reads values from `.env` and process environment variables, validates
    types at startup, and caches a single Settings instance.
"""

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed configuration for the PipelineMedic backend."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = Field(default="PipelineMedic", description="Display name of the application.")
    app_env: Literal["development", "test", "production"] = Field(
        default="development",
        description="Runtime environment name.",
    )
    debug: bool = Field(default=False, description="Enable debug mode.")

    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO",
        description="Minimum severity level for application logs.",
    )
    log_format: Literal["json", "text"] = Field(
        default="json",
        description="Log output format: structured JSON or human-readable text.",
    )

    database_url: str = Field(
        default="postgresql+psycopg://postgres:postgres@localhost:5432/pipelinemedic",
        description="SQLAlchemy PostgreSQL connection string (Neon in deployed/dev).",
    )
    db_echo: bool = Field(default=False, description="Log SQL statements emitted by SQLAlchemy.")
    db_pool_size: int = Field(default=5, ge=1, description="SQLAlchemy connection pool size.")
    db_max_overflow: int = Field(
        default=10,
        ge=0,
        description="Maximum overflow connections above pool_size.",
    )

    cors_origins: list[str] = Field(
        default=["http://localhost:5173"],
        description="Allowed CORS origins for the frontend.",
    )

    auth_secret_key: str = Field(
        default="dev-only-insecure-secret-change-in-production",
        description="HMAC secret key used to sign authentication tokens.",
    )
    auth_token_ttl_minutes: int = Field(
        default=1440,
        ge=1,
        description="Access token lifetime in minutes.",
    )


@lru_cache
def get_settings() -> Settings:
    """
    Return the cached application Settings instance.

    Why:
        Avoids re-parsing environment variables and `.env` on every request
        or dependency call.

    Returns:
        Settings: Validated application configuration.
    """
    return Settings()
