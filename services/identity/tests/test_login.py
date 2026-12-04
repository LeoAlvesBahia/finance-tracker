import jwt
from httpx import AsyncClient

from identity.tokens import AUDIENCE, ISSUER

USER = {"email": "ana@example.com", "password": "correct horse", "name": "Ana"}
CREDENTIALS = {"email": USER["email"], "password": USER["password"]}


async def test_login_returns_a_token_that_verifies_with_the_jwks(
    client: AsyncClient,
) -> None:
    registered = (await client.post("/users", json=USER)).json()

    response = await client.post("/auth/login", json=CREDENTIALS)

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["expires_in"] == 3600
    [key] = (await client.get("/.well-known/jwks.json")).json()["keys"]
    token = body["access_token"]
    assert jwt.get_unverified_header(token)["kid"] == key["kid"]
    claims = jwt.decode(
        token, jwt.PyJWK(key), algorithms=["RS256"], audience=AUDIENCE, issuer=ISSUER
    )
    assert claims["sub"] == registered["id"]
    assert claims["exp"] == claims["iat"] + 3600


async def test_login_rejects_unknown_email_and_wrong_password_the_same_way(
    client: AsyncClient,
) -> None:
    await client.post("/users", json=USER)

    wrong_password = await client.post(
        "/auth/login", json={**CREDENTIALS, "password": "wrong password"}
    )
    unknown_email = await client.post(
        "/auth/login", json={**CREDENTIALS, "email": "bob@example.com"}
    )

    assert wrong_password.status_code == unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()


async def test_login_accepts_the_email_in_any_case(client: AsyncClient) -> None:
    await client.post("/users", json=USER)

    response = await client.post(
        "/auth/login", json={**CREDENTIALS, "email": "ANA@Example.com"}
    )

    assert response.status_code == 200
