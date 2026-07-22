from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "YouTube OAuth Dashboard Demo"
    app_env: str = "development"
    database_url: str = "sqlite+aiosqlite:///./youtube_demo.db"
    base_url: str = "http://localhost:8000"
    oauth_mock_mode: bool = True

    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/oauth/youtube/callback"

    token_encryption_key: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
