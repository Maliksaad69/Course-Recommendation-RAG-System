import os
from typing import List, Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # API & Environment
    PROJECT_NAME: str = "NASTP Course Recommendation RAG API"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"
    CORS_ORIGINS: List[str] = ["*"]

    # Vector DB
    QDRANT_URL: Optional[str] = "http://localhost:6333"
    QDRANT_PATH: Optional[str] = None
    QDRANT_API_KEY: Optional[str] = None
    COLLECTION_NAME: str = "course_catalog"

    # LLM Providers
    GROQ_API_KEY: Optional[str] = None
    MISTRAL_API_KEY: Optional[str] = None
    PINECONE_API_KEY: Optional[str] = None

    # Error Tracking & Telemetry
    SENTRY_DSN: Optional[str] = None

    # Authentication & User Security
    JWT_SECRET_KEY: str = "super-secret-nastp-rag-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 120

    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
