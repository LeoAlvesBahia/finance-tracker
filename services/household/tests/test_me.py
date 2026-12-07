import time
from collections.abc import Callable

import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from httpx import AsyncClient


async def test_valid_token_returns_the_user_id(
    client: AsyncClient, make_token: Callable[..., str]
) -> None:
    token = make_token()

    response = await client.get("/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    assert response.json() == {"user_id": "user-123"}


async def test_missing_token_is_rejected(client: AsyncClient) -> None:
    response = await client.get("/me")

    assert response.status_code == 401


@pytest.mark.parametrize(
    "claims",
    [
        pytest.param({"exp": int(time.time()) - 60}, id="expired"),
        pytest.param({"iss": "https://other-issuer.test"}, id="wrong issuer"),
        pytest.param({"client_id": "other-client"}, id="wrong client id"),
        pytest.param({"token_use": "id"}, id="id token"),
    ],
)
async def test_invalid_claims_are_rejected(
    client: AsyncClient, make_token: Callable[..., str], claims: dict[str, object]
) -> None:
    token = make_token(**claims)

    response = await client.get("/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 401


async def test_token_signed_with_another_key_is_rejected(
    client: AsyncClient, make_token: Callable[..., str]
) -> None:
    other_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    token = make_token(key=other_key)

    response = await client.get("/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 401


async def test_malformed_token_is_rejected(client: AsyncClient) -> None:
    response = await client.get("/me", headers={"Authorization": "Bearer not-a-jwt"})

    assert response.status_code == 401
