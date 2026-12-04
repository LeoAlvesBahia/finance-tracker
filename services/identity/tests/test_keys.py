import base64

from cryptography.hazmat.primitives.asymmetric import rsa

from identity.keys import public_jwk, thumbprint

# The example key and expected thumbprint from RFC 7638, section 3.1.
RFC_7638_JWK = {
    "kty": "RSA",
    "n": (
        "0vx7agoebGcQSuuPiLJXZptN9nndrQmbXEps2aiAFbWhM78LhWx4cbbfAAtVT86zwu1RK7aPFFxuhD"
        "R1L6tSoc_BJECPebWKRXjBZCiFV4n3oknjhMstn64tZ_2W-5JsGY4Hc5n9yBXArwl93lqt7_RN5w6C"
        "f0h4QyQ5v-65YGjQR0_FDW2QvzqY368QQMicAtaSqzs8KJZgnYb9c7d0zgdAZHzu6qMQvRL5hajrn1"
        "n91CbOpbISD08qNLyrdkt-bFTWhAI4vMQFh6WeZu0fM4lFd2NcRwr3XPksINHaQ-G_xBniIqbw0Ls1"
        "jF44-csFCur-kEgU8awapJzKnqDKgw"
    ),
    "e": "AQAB",
    "alg": "RS256",
    "kid": "2011-04-29",
}
RFC_7638_THUMBPRINT = "NzbLsXh8uDCcd-6MNwXF4W_7noWXFZAfHkxZsRGC9Xs"


def decode_int(value: str) -> int:
    padded = value + "=" * (-len(value) % 4)
    return int.from_bytes(base64.urlsafe_b64decode(padded), "big")


def test_thumbprint_matches_the_rfc_7638_example() -> None:
    assert thumbprint(RFC_7638_JWK) == RFC_7638_THUMBPRINT


def test_public_jwk_has_only_the_published_fields(
    private_key: rsa.RSAPrivateKey,
) -> None:
    # Exact match: any private member (d, p, q, dp, dq, qi) would fail this.
    assert set(public_jwk(private_key)) == {"kty", "kid", "alg", "use", "n", "e"}


def test_public_jwk_describes_the_key(private_key: rsa.RSAPrivateKey) -> None:
    jwk = public_jwk(private_key)
    numbers = private_key.public_key().public_numbers()

    assert jwk["kty"] == "RSA"
    assert jwk["alg"] == "RS256"
    assert jwk["use"] == "sig"
    assert decode_int(jwk["n"]) == numbers.n
    assert decode_int(jwk["e"]) == numbers.e


def test_kid_is_stable_for_a_key_and_differs_between_keys(
    private_key: rsa.RSAPrivateKey,
) -> None:
    other_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)

    assert public_jwk(private_key)["kid"] == public_jwk(private_key)["kid"]
    assert public_jwk(private_key)["kid"] != public_jwk(other_key)["kid"]
