from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="IDENTITY_", env_file=".env")

    database_url: str


@lru_cache
def get_settings() -> Settings:
    # Fields are filled from environment variables at runtime, which a static
    # type checker can't see, so it wrongly reports database_url as missing.
    return Settings()  # pyright: ignore[reportCallIssue]
