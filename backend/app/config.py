"""
Application configuration loaded from environment variables.
In production these come from ECS task definition environment injected
from Secrets Manager and Parameter Store at runtime.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # ── Application ──────────────────────────────────────────────────────────
    app_name: str = "TicketDesk"
    app_env: str = "development"
    debug: bool = False
    port: int = 8000

    # ── Database ─────────────────────────────────────────────────────────────
    # Set DATABASE_URL in .env for local dev.
    # In ECS the task role reads the secret and injects it.
    database_url: str = "postgresql+asyncpg://ticketdesk:ticketdesk@localhost:5432/ticketdesk"

    # ── S3 / attachments ─────────────────────────────────────────────────────
    s3_bucket_name: str = "ticketdesk-attachments"
    s3_presigned_expiry: int = 3600          # seconds
    s3_thumbnail_prefix: str = "thumbnails/"
    s3_upload_prefix: str = "uploads/"

    # ── AWS ──────────────────────────────────────────────────────────────────
    aws_region: str = "ap-south-1"

    # ── CORS ─────────────────────────────────────────────────────────────────
    cors_origins: str = "http://localhost:3000,http://localhost:8080"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",")]


@lru_cache
def get_settings() -> Settings:
    return Settings()
