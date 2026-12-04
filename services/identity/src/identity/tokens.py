import uuid
from datetime import UTC, datetime, timedelta

import jwt
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPrivateKey

from identity.keys import public_jwk

ISSUER = "finance-tracker-identity"
AUDIENCE = "finance-tracker"
TOKEN_LIFETIME = timedelta(minutes=60)


def create_access_token(user_id: uuid.UUID, private_key: RSAPrivateKey) -> str:
    now = datetime.now(UTC)
    claims = {
        "sub": str(user_id),
        "iss": ISSUER,
        "aud": AUDIENCE,
        "iat": now,
        "exp": now + TOKEN_LIFETIME,
    }
    kid = public_jwk(private_key)["kid"]
    return jwt.encode(claims, private_key, algorithm="RS256", headers={"kid": kid})
