import os
import time
from collections.abc import AsyncGenerator, Callable
from typing import Any

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from httpx import ASGITransport, AsyncClient
from jwt.algorithms import RSAAlgorithm

ISSUER = "https://issuer.test"
JWKS_URL = "https://issuer.test/jwks"
CLIENT_ID = "test-client"
KID = "test-key"

# household reads its settings when it's imported (the /docs sign-in needs the
# provider's URLs then), so the test values are set before any import of it.
os.environ.update(
    HOUSEHOLD_AUTH_ISSUER=ISSUER,
    HOUSEHOLD_AUTH_JWKS_URL=JWKS_URL,
    HOUSEHOLD_AUTH_CLIENT_ID=CLIENT_ID,
    HOUSEHOLD_AUTH_AUTHORIZATION_URL="https://issuer.test/authorize",
    HOUSEHOLD_AUTH_TOKEN_URL="https://issuer.test/token",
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
            "client_id": CLIENT_ID,
            "token_use": "access",
            "iat": now,
            "exp": now + 900,
        } | claims
        return jwt.encode(payload, key, algorithm="RS256", headers={"kid": KID})

    return make


@pytest.fixture
async def client(private_key: rsa.RSAPrivateKey) -> AsyncGenerator[AsyncClient]:
    # Imported here, not at the top, so the settings above are already set.
    from household.auth import get_jwks_client
    from household.main import app

    jwk = RSAAlgorithm.to_jwk(private_key.public_key(), as_dict=True)
    jwks = {"keys": [jwk | {"kid": KID, "alg": "RS256", "use": "sig"}]}
    app.dependency_overrides[get_jwks_client] = lambda: StaticJWKSClient(jwks)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
    app.dependency_overrides.clear()
