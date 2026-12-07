from httpx import AsyncClient


async def test_api_description_offers_the_provider_sign_in(client: AsyncClient) -> None:
    response = await client.get("/openapi.json")

    schemes = response.json()["components"]["securitySchemes"]
    flow = schemes["OAuth2AuthorizationCodeBearer"]["flows"]["authorizationCode"]
    assert flow["authorizationUrl"] == "https://issuer.test/authorize"
    assert flow["tokenUrl"] == "https://issuer.test/token"


async def test_docs_page_uses_pkce_with_our_client(client: AsyncClient) -> None:
    response = await client.get("/docs")

    assert '"clientId": "test-client"' in response.text
    assert '"usePkceWithAuthorizationCodeGrant": true' in response.text
