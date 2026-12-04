import base64
import hashlib
import json
from pathlib import Path
from typing import Any

from cryptography.hazmat.primitives.asymmetric.rsa import RSAPrivateKey
from cryptography.hazmat.primitives.serialization import load_pem_private_key
from fastapi import Request
from jwt.algorithms import RSAAlgorithm


def _thumbprint(jwk: dict[str, Any]) -> str:
    # RFC 7638: hash only the required members, sorted, with no spaces, so
    # everyone who computes it from the same key gets the same bytes.
    required = {name: jwk[name] for name in ("e", "kty", "n")}
    canonical = json.dumps(required, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(canonical.encode()).digest()
    return base64.urlsafe_b64encode(digest, padded=False).decode()


def public_jwk(private_key: RSAPrivateKey) -> dict[str, Any]:
    jwk = RSAAlgorithm.to_jwk(private_key.public_key(), as_dict=True)
    # Pick each published field by name, so nothing else is ever exposed.
    return {
        "kty": jwk["kty"],
        "kid": _thumbprint(jwk),
        "alg": "RS256",
        "use": "sig",
        "n": jwk["n"],
        "e": jwk["e"],
    }


def load_private_key(path: Path) -> RSAPrivateKey:
    key = load_pem_private_key(path.read_bytes(), password=None)
    if not isinstance(key, RSAPrivateKey):
        raise TypeError(f"{path} is not an RSA private key")
    return key


def get_private_key(request: Request) -> RSAPrivateKey:
    return request.app.state.private_key
