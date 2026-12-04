from functools import lru_cache

from pydantic import FilePath
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseSettings):
    # The .env file also holds settings this class doesn't declare, like the key
    # path; ignore them instead of failing.
    model_config = SettingsConfigDict(
        env_prefix="IDENTITY_", env_file=".env", extra="ignore"
    )

    database_url: str


class Settings(DatabaseSettings):
    private_key_path: FilePath


@lru_cache
def get_settings() -> Settings:
    # Fields are filled from environment variables at runtime, which a static
    # type checker can't see, so it wrongly reports them as missing.
    return Settings()  # pyright: ignore[reportCallIssue]
