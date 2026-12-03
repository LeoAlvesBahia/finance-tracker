from identity.security import hash_password

PASSWORD = "correct horse battery staple"


async def test_hash_password_uses_argon2id() -> None:
    password_hash = await hash_password(PASSWORD)

    assert password_hash.startswith("$argon2id$")


async def test_hash_password_does_not_contain_the_password() -> None:
    password_hash = await hash_password(PASSWORD)

    assert PASSWORD not in password_hash


async def test_hash_password_salts_each_hash() -> None:
    first = await hash_password(PASSWORD)
    second = await hash_password(PASSWORD)

    assert first != second
