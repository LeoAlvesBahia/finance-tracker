import asyncio

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from identity.models import User

NEW_USER = {"email": "ana@example.com", "password": "correct horse", "name": "Ana"}


async def test_register_returns_the_created_user(client: AsyncClient) -> None:
    response = await client.post("/users", json=NEW_USER)

    assert response.status_code == 201
    body = response.json()
    assert set(body) == {"id", "email", "name", "created_at"}
    assert body["email"] == "ana@example.com"
    assert body["name"] == "Ana"


async def test_register_stores_an_argon2id_hash(
    client: AsyncClient, session: AsyncSession
) -> None:
    await client.post("/users", json=NEW_USER)

    user = await session.scalar(select(User).where(User.email == NEW_USER["email"]))
    assert user is not None
    assert user.password_hash.startswith("$argon2id$")
    assert NEW_USER["password"] not in user.password_hash


async def test_register_normalizes_the_email(client: AsyncClient) -> None:
    response = await client.post(
        "/users", json={**NEW_USER, "email": "  Ana@Example.COM "}
    )

    assert response.status_code == 201
    assert response.json()["email"] == "ana@example.com"


async def test_register_rejects_a_duplicate_email(client: AsyncClient) -> None:
    await client.post("/users", json=NEW_USER)

    response = await client.post("/users", json=NEW_USER)

    assert response.status_code == 409
    assert response.json() == {"detail": "Email already registered"}


async def test_register_rejects_the_same_email_in_another_case(
    client: AsyncClient,
) -> None:
    await client.post("/users", json=NEW_USER)

    response = await client.post(
        "/users", json={**NEW_USER, "email": "ANA@example.com"}
    )

    assert response.status_code == 409


@pytest.mark.parametrize(
    "changes",
    [
        {"email": "not-an-email"},
        {"password": "short"},
        {"password": "x" * 129},
        {"name": "   "},
        {"name": "x" * 101},
    ],
    ids=["bad email", "short password", "long password", "blank name", "long name"],
)
async def test_register_rejects_invalid_input(
    client: AsyncClient, changes: dict[str, str]
) -> None:
    response = await client.post("/users", json={**NEW_USER, **changes})

    assert response.status_code == 422


@pytest.mark.parametrize("missing", ["email", "password", "name"])
async def test_register_requires_every_field(client: AsyncClient, missing: str) -> None:
    body = {field: value for field, value in NEW_USER.items() if field != missing}

    response = await client.post("/users", json=body)

    assert response.status_code == 422


async def test_simultaneous_registrations_with_the_same_email(
    committing_client: AsyncClient,
) -> None:
    async with asyncio.TaskGroup() as group:
        first = group.create_task(committing_client.post("/users", json=NEW_USER))
        second = group.create_task(committing_client.post("/users", json=NEW_USER))

    status_codes = sorted([first.result().status_code, second.result().status_code])
    assert status_codes == [201, 409]
