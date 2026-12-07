from collections.abc import Callable
from unittest.mock import ANY

from httpx import AsyncClient


async def test_create_a_household(
    client: AsyncClient, make_token: Callable[..., str]
) -> None:
    headers = {"Authorization": f"Bearer {make_token()}"}

    response = await client.post("/households", json={"name": "Home"}, headers=headers)

    assert response.status_code == 201
    assert response.json() == {"id": ANY, "name": "Home"}


async def test_second_household_is_refused(
    client: AsyncClient, make_token: Callable[..., str]
) -> None:
    headers = {"Authorization": f"Bearer {make_token()}"}
    await client.post("/households", json={"name": "Home"}, headers=headers)

    response = await client.post("/households", json={"name": "Beach"}, headers=headers)

    assert response.status_code == 409


async def test_unverified_email_is_refused(
    client: AsyncClient, make_token: Callable[..., str]
) -> None:
    headers = {"Authorization": f"Bearer {make_token(email_verified=False)}"}

    response = await client.post("/households", json={"name": "Home"}, headers=headers)

    assert response.status_code == 403


async def test_empty_name_is_refused(
    client: AsyncClient, make_token: Callable[..., str]
) -> None:
    headers = {"Authorization": f"Bearer {make_token()}"}

    response = await client.post("/households", json={"name": ""}, headers=headers)

    assert response.status_code == 422


async def test_missing_token_is_refused(client: AsyncClient) -> None:
    response = await client.post("/households", json={"name": "Home"})

    assert response.status_code == 401


async def test_list_my_households(
    client: AsyncClient, make_token: Callable[..., str]
) -> None:
    headers = {"Authorization": f"Bearer {make_token()}"}
    created = await client.post("/households", json={"name": "Home"}, headers=headers)

    response = await client.get("/households", headers=headers)

    assert response.status_code == 200
    assert response.json() == [created.json()]


async def test_households_of_other_users_are_not_listed(
    client: AsyncClient, make_token: Callable[..., str]
) -> None:
    ana = {"Authorization": f"Bearer {make_token()}"}
    await client.post("/households", json={"name": "Home"}, headers=ana)
    bruno = make_token(sub="user-456", email="bruno@example.com")

    response = await client.get(
        "/households", headers={"Authorization": f"Bearer {bruno}"}
    )

    assert response.status_code == 200
    assert response.json() == []


async def test_list_without_token_is_refused(client: AsyncClient) -> None:
    response = await client.get("/households")

    assert response.status_code == 401
