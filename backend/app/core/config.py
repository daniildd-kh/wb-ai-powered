from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    database_url: str = "postgresql+psycopg://assistant:assistant@localhost:5432/assistant"
    wb_api_token: str | None = None
    llm_provider: str = "mock"
    llm_api_key: str | None = None
    embeddings_provider: str = "mock"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


@lru_cache
def get_settings() -> Settings:
    return Settings()
