from dataclasses import dataclass
from functools import lru_cache
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from household.config import Settings, get_settings

# The name this service expects in a token's aud (ADR 0010).
AUDIENCE = "household"

# Reads the "Authorization: Bearer <token>" header. In /docs, Authorize asks for
# a token to paste.
bearer = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class CurrentUser:
    id: str
    # Set only when the provider has verified the email (ADR 0011), in lowercase.
    email: str | None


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
def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
    settings: Annotated[Settings, Depends(get_settings)],
    jwks_client: Annotated[jwt.PyJWKClient, Depends(get_jwks_client)],
) -> CurrentUser:
    """Return the user behind a valid access token, following ADR 0010."""
    if credentials is None:
        raise unauthorized()
    token = credentials.credentials
    try:
        signing_key = jwks_client.get_signing_key_from_jwt(token)
        claims = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            issuer=settings.auth_issuer,
            # Only access tokens carry household in aud, so ID tokens fail here.
            audience=AUDIENCE,
            options={"require": ["exp", "iss", "aud", "sub"]},
        )
    except jwt.PyJWTError:
        raise unauthorized() from None
    email = claims.get("email") if claims.get("email_verified") is True else None
    return CurrentUser(id=claims["sub"], email=email.lower() if email else None)
