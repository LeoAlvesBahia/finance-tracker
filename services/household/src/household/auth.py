from functools import lru_cache
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2AuthorizationCodeBearer

from household.config import Settings, get_settings

# Describes the provider's sign-in for /docs. It reads the same
# "Authorization: Bearer" header as any other client sends.
oauth2_scheme = OAuth2AuthorizationCodeBearer(
    authorizationUrl=get_settings().auth_authorization_url,
    tokenUrl=get_settings().auth_token_url,
    auto_error=False,
)


@lru_cache
def get_jwks_client() -> jwt.PyJWKClient:
    # One client for the whole app, so every request shares its key cache. It
    # keeps the keys for 5 minutes and fetches them again on an unknown kid.
    return jwt.PyJWKClient(get_settings().auth_jwks_url)


def unauthorized() -> HTTPException:
    return HTTPException(
        status.HTTP_401_UNAUTHORIZED,
        "Invalid or missing access token",
        headers={"WWW-Authenticate": "Bearer"},
    )


# A plain def, not async: fetching the keys blocks, so FastAPI runs this in its
# thread pool instead of on the event loop.
def get_current_user_id(
    token: Annotated[str | None, Depends(oauth2_scheme)],
    settings: Annotated[Settings, Depends(get_settings)],
    jwks_client: Annotated[jwt.PyJWKClient, Depends(get_jwks_client)],
) -> str:
    """Return the user id of a valid access token, following ADR 0008."""
    if token is None:
        raise unauthorized()
    try:
        signing_key = jwks_client.get_signing_key_from_jwt(token)
        claims = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            issuer=settings.auth_issuer,
            options={"require": ["exp", "iss", "sub", "client_id", "token_use"]},
        )
    except jwt.PyJWTError:
        raise unauthorized() from None
    # Cognito access tokens name the app in client_id instead of aud, and
    # token_use tells access tokens apart from ID tokens.
    if claims["client_id"] != settings.auth_client_id:
        raise unauthorized()
    # "access" is a token type, not a password, which is what ruff's S105 suspects.
    if claims["token_use"] != "access":  # noqa: S105
        raise unauthorized()
    return claims["sub"]
