from functools import lru_cache
from typing import Any

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Application
    app_name: str = "youtube-trend-analyzer"
    app_env: str = "development"
    debug: bool = True
    log_level: str = "INFO"

    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/youtube_trends"
    database_sync_url: str = "postgresql://postgres:postgres@localhost:5432/youtube_trends"
    redis_url: str = "redis://localhost:6379/0"

    # YouTube API
    youtube_api_key: str = ""

    # Claude API
    anthropic_api_key: str = ""

    # n8n Integration
    n8n_webhook_url: str = ""
    n8n_api_key: str = ""

    # Scheduler
    scheduler_timezone: str = "Asia/Seoul"

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_workers: int = 4

    # Viral Score Weights
    viral_weight_views_per_hour: float = 0.40
    viral_weight_subscriber_ratio: float = 0.35
    viral_weight_engagement_rate: float = 0.25

    # Collection Settings
    shorts_max_duration: int = 60  # seconds
    collection_days_limit: int = 7  # collect videos from last N days
    youtube_api_daily_quota: int = 10000

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in valid_levels:
            raise ValueError(f"log_level must be one of {valid_levels}")
        return v.upper()

    @property
    def is_production(self) -> bool:
        return self.app_env.lower() == "production"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
