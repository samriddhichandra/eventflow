from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    APP_NAME: str = "EventFlow API"
    APP_VERSION: str = "1.0.0"

    DATABASE_URL: str

    model_config = SettingsConfigDict(
        # Resolve the backend env file independently of the caller's working directory.
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
