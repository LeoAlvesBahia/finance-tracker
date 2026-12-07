import os
import time
from collections.abc import AsyncGenerator, Callable
from typing import Any

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from httpx import ASGITransport, AsyncClient
from jwt.algorithms import RSAAlgorithm

from household.auth import get_jwks_client
from household.main import app

ISSUER = "https://issuer.test"
JWKS_URL = "https://issuer.test/jwks"
KID = "test-key"

# household reads its settings from the environment, which beats a local .env,
# so the tests always use these values and never a developer's real ones.
os.environ.update(
    HOUSEHOLD_AUTH_ISSUER=ISSUER,
    HOUSEHOLD_AUTH_JWKS_URL=JWKS_URL,
    # No test uses the database yet; this only lets the settings load.
    HOUSEHOLD_DATABASE_URL="postgresql+asyncpg://unused",
)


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
            "iat": now,
            "exp": now + 900,
        } | claims
        return jwt.encode(payload, key, algorithm="RS256", headers={"kid": KID})

    return make


@pytest.fixture
async def client(private_key: rsa.RSAPrivateKey) -> AsyncGenerator[AsyncClient]:
    jwk = RSAAlgorithm.to_jwk(private_key.public_key(), as_dict=True)
    jwks = {"keys": [jwk | {"kid": KID, "alg": "RS256", "use": "sig"}]}
    app.dependency_overrides[get_jwks_client] = lambda: StaticJWKSClient(jwks)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
    app.dependency_overrides.clear()
