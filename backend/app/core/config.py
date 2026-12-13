"""Application configuration loaded from environment variables."""
from functools import lru_cache
import os
from pathlib import Path
from typing import Annotated, List
from urllib.parse import urlsplit

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(PROJECT_ROOT / ".env", ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "SmartVeg API"
    ENVIRONMENT: str = Field(
        default_factory=lambda: os.getenv("VERCEL_ENV")
        or ("preview" if os.getenv("VERCEL") else "development")
    )
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api"

    # Database
    MONGODB_URL: str = "mongodb://localhost:27017/smartveg"
    MONGODB_DATABASE: str = "smartveg"
    MONGODB_TEST_MODE: bool = False

    # Auth
    JWT_SECRET_KEY: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    GOOGLE_REDIRECT_URI: str = "http://localhost:3000/oauth/callback"
    GITHUB_CLIENT_ID: str = ""
    GITHUB_CLIENT_SECRET: str = ""
    GITHUB_REDIRECT_URI: str = "http://localhost:3000/oauth/callback"
    FIREBASE_PROJECT_ID: str = ""
    FIREBASE_SERVICE_ACCOUNT_JSON: str = ""

    # OpenRouter chat assistant
    OPENROUTER_API_KEY: str = ""
    OPENROUTER_MODEL: str = "openai/gpt-4o-mini"
    OPENROUTER_SITE_URL: str = ""
    OPENROUTER_APP_NAME: str = "SmartVeg Assistant"

    # Email verification
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = ""
    SMTP_STARTTLS: bool = True

    # CORS
    CORS_ORIGINS: Annotated[List[str], NoDecode] = Field(
        default_factory=lambda: ["http://localhost:3000", "http://127.0.0.1:3000"]
    )
    CORS_ORIGIN_REGEX: str = ""

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def _split_origins(cls, value):
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        return value

    @model_validator(mode="after")
    def _validate_deployed_settings(self):
        if self.ENVIRONMENT.lower() not in {"preview", "production"}:
            return self

        hostname = urlsplit(self.MONGODB_URL).hostname
        if not hostname or hostname.lower() in {"localhost", "127.0.0.1", "::1"}:
            raise ValueError("MONGODB_URL must point to remote MongoDB in deployed environments")
        if self.JWT_SECRET_KEY == "change-me-in-production":
            raise ValueError("JWT_SECRET_KEY must be configured in deployed environments")
        if any("localhost" in origin or "127.0.0.1" in origin for origin in self.CORS_ORIGINS):
            raise ValueError("CORS_ORIGINS must contain deployed frontend origins")
        if not self.CORS_ORIGINS and not self.CORS_ORIGIN_REGEX:
            raise ValueError("Configure CORS_ORIGINS or CORS_ORIGIN_REGEX for deployed frontend")
        if self.STORAGE_BACKEND == "local":
            raise ValueError("Use persistent or cloud storage in deployed environments")
        return self

    # Storage
    STORAGE_BACKEND: str = "local"  # local | cloudinary
    LOCAL_STORAGE_DIR: str = "storage/uploads"
    PUBLIC_STORAGE_BASE_URL: str = "http://localhost:8000/storage"
    CLOUDINARY_CLOUD_NAME: str = ""
    CLOUDINARY_API_KEY: str = ""
    CLOUDINARY_API_SECRET: str = ""

    # AI
    AI_MODEL_PATH: str = "storage/models/vegetable_classifier.pt"
    AI_DEMO_MODE: bool = True

    # Routing
    OSRM_BASE_URL: str = "https://router.project-osrm.org"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
