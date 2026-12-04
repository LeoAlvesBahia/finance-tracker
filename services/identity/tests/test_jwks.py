import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from httpx import AsyncClient


async def test_jwks_publishes_only_the_public_key_fields(client: AsyncClient) -> None:
    response = await client.get("/.well-known/jwks.json")

    assert response.status_code == 200
    [key] = response.json()["keys"]
    assert set(key) == {"kty", "kid", "alg", "use", "n", "e"}


async def test_jwks_key_verifies_tokens_signed_by_identity(
    client: AsyncClient, private_key: rsa.RSAPrivateKey
) -> None:
    response = await client.get("/.well-known/jwks.json")
    [key] = response.json()["keys"]
    token = jwt.encode({"sub": "ana"}, private_key, algorithm="RS256")

    assert jwt.decode(token, jwt.PyJWK(key), algorithms=["RS256"]) == {"sub": "ana"}
