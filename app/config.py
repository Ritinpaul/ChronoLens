from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "ChronoLens"
    database_url: str = Field(default="sqlite:///./chronolens.db", alias="DATABASE_URL")
    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4.1-mini", alias="OPENAI_MODEL")
    judge_threshold: float = Field(default=0.5, alias="JUDGE_THRESHOLD")


@lru_cache
def get_settings() -> Settings:
    return Settings()
