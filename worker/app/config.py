from __future__ import annotations

from beartype import beartype
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Worker configuration loaded from environment variables and .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = "postgresql+asyncpg://user:pass@localhost:5432/dbname"
    job_processor_poll_interval: float = 0.1
    max_concurrent_jobs: int = 10
    job_retry_intervals: str = "10,30,60,120,240,240,240,240,240,240"

    @property
    def retry_intervals(self) -> list[int]:
        return [int(x.strip()) for x in self.job_retry_intervals.split(",")]

    @property
    def max_retries(self) -> int:
        return len(self.retry_intervals)


@beartype
def get_settings() -> Settings:
    """Create and return a Settings instance."""
    return Settings()


settings = get_settings()
