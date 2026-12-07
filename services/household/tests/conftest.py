import os
import time
from collections.abc import AsyncGenerator, Callable, Iterator
from pathlib import Path
from typing import Any

import jwt
import pytest
from alembic import command
from alembic.config import Config
from cryptography.hazmat.primitives.asymmetric import rsa
from httpx import ASGITransport, AsyncClient
from jwt.algorithms import RSAAlgorithm
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from testcontainers.community.postgres import PostgresContainer

from household.auth import get_jwks_client
from household.db import get_session
from household.main import app

ISSUER = "https://issuer.test"
JWKS_URL = "https://issuer.test/jwks"
KID = "test-key"
ALEMBIC_INI = Path(__file__).resolve().parents[1] / "alembic.ini"

# household reads its settings from the environment, which beats a local .env,
# so the tests always use these values and never a developer's real ones.
os.environ.update(
    HOUSEHOLD_AUTH_ISSUER=ISSUER,
    HOUSEHOLD_AUTH_JWKS_URL=JWKS_URL,
    # Tests give the endpoints their own database, so this URL is never used.
    HOUSEHOLD_DATABASE_URL="postgresql+asyncpg://unused",
)


@pytest.fixture(scope="session")
def database_url() -> Iterator[str]:
    """One real PostgreSQL for the whole test run, with the migrations applied."""
    with PostgresContainer("postgres:19", driver="asyncpg") as postgres:
        url = postgres.get_connection_url()
        config = Config(ALEMBIC_INI)
        config.attributes["database_url"] = url
        command.upgrade(config, "head")
        yield url


class StaticJWKSClient(jwt.PyJWKClient):
    """Serves fixed keys instead of fetching them over the network."""

    def __init__(self, jwks: dict[str, Any]) -> None:
        super().__init__(JWKS_URL)
        self.jwks = jwks

    def fetch_data(self) -> dict[str, Any]:
        return self.jwks


@pytest.fixture(scope="session")
def private_key() -> rsa.RSAPrivateKey:
    # Tests sign with their own key, so they never need the real provider.
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


@pytest.fixture
def make_token(private_key: rsa.RSAPrivateKey) -> Callable[..., str]:
    """Build a signed access token; keyword arguments replace or add claims."""

    def make(key: rsa.RSAPrivateKey = private_key, **claims: Any) -> str:
        now = int(time.time())
        payload = {
            "sub": "user-123",
            "iss": ISSUER,
            "aud": "household",
            "email": "ana@example.com",
            "email_verified": True,
            "iat": now,
            "exp": now + 900,
        } | claims
        return jwt.encode(payload, key, algorithm="RS256", headers={"kid": KID})

    return make


@pytest.fixture
async def client(
    private_key: rsa.RSAPrivateKey, database_url: str
) -> AsyncGenerator[AsyncClient]:
    jwk = RSAAlgorithm.to_jwk(private_key.public_key(), as_dict=True)
    jwks = {"keys": [jwk | {"kid": KID, "alg": "RS256", "use": "sig"}]}
    app.dependency_overrides[get_jwks_client] = lambda: StaticJWKSClient(jwks)
    # A new engine per test: each test runs in its own event loop, and SQLAlchemy
    # says not to share an engine between loops.
    engine = create_async_engine(database_url)
    sessionmaker = async_sessionmaker(engine, expire_on_commit=False)

    async def get_test_session() -> AsyncGenerator[AsyncSession]:
        async with sessionmaker() as session:
            yield session

    app.dependency_overrides[get_session] = get_test_session
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
    app.dependency_overrides.clear()
    # Every test starts with empty tables.
    async with engine.begin() as connection:
        await connection.execute(text("TRUNCATE households, memberships"))
    await engine.dispose()
