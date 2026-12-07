from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="HOUSEHOLD_", env_file=".env")

    # The identity provider that issues the access tokens household accepts.
    auth_issuer: str
    auth_jwks_url: str
    auth_client_id: str
    auth_authorization_url: str
    auth_token_url: str


@lru_cache
def get_settings() -> Settings:
    # Fields are filled from environment variables at runtime, which a static
    # type checker can't see, so it wrongly reports them as missing.
    return Settings()  # pyright: ignore[reportCallIssue]
