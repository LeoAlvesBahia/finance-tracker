from collections.abc import Callable

from httpx import AsyncClient


async def test_add_a_member(
    client: AsyncClient, make_token: Callable[..., str]
) -> None:
    ana = {"Authorization": f"Bearer {make_token()}"}
    household = await client.post("/households", json={"name": "Home"}, headers=ana)

    response = await client.post(
        f"/households/{household.json()['id']}/members",
        json={"email": "Bruno@Example.com"},
        headers=ana,
    )

    assert response.status_code == 201
    assert response.json() == {"email": "bruno@example.com", "linked": False}


async def test_add_to_a_household_you_are_not_in_is_refused(
    client: AsyncClient, make_token: Callable[..., str]
) -> None:
    ana = {"Authorization": f"Bearer {make_token()}"}
    household = await client.post("/households", json={"name": "Home"}, headers=ana)
    bruno_token = make_token(sub="user-456", email="bruno@example.com")
    bruno = {"Authorization": f"Bearer {bruno_token}"}

    response = await client.post(
        f"/households/{household.json()['id']}/members",
        json={"email": "carla@example.com"},
        headers=bruno,
    )

    assert response.status_code == 404


async def test_add_an_email_already_in_a_household_is_refused(
    client: AsyncClient, make_token: Callable[..., str]
) -> None:
    ana = {"Authorization": f"Bearer {make_token()}"}
    household = await client.post("/households", json={"name": "Home"}, headers=ana)
    bruno_token = make_token(sub="user-456", email="bruno@example.com")
    bruno = {"Authorization": f"Bearer {bruno_token}"}
    await client.post("/households", json={"name": "Beach"}, headers=bruno)

    response = await client.post(
        f"/households/{household.json()['id']}/members",
        json={"email": "bruno@example.com"},
        headers=ana,
    )

    assert response.status_code == 409


async def test_list_members(
    client: AsyncClient, make_token: Callable[..., str]
) -> None:
    ana = {"Authorization": f"Bearer {make_token()}"}
    household = await client.post("/households", json={"name": "Home"}, headers=ana)
    members_url = f"/households/{household.json()['id']}/members"
    await client.post(members_url, json={"email": "bruno@example.com"}, headers=ana)
    carla_token = make_token(sub="user-789", email="carla@example.com")
    carla = {"Authorization": f"Bearer {carla_token}"}
    await client.post("/households", json={"name": "Beach"}, headers=carla)

    response = await client.get(members_url, headers=ana)

    assert response.status_code == 200
    assert response.json() == [
        {"email": "ana@example.com", "linked": True},
        {"email": "bruno@example.com", "linked": False},
    ]


async def test_list_members_of_a_household_you_are_not_in_is_refused(
    client: AsyncClient, make_token: Callable[..., str]
) -> None:
    ana = {"Authorization": f"Bearer {make_token()}"}
    household = await client.post("/households", json={"name": "Home"}, headers=ana)
    carla_token = make_token(sub="user-789", email="carla@example.com")
    carla = {"Authorization": f"Bearer {carla_token}"}

    response = await client.get(
        f"/households/{household.json()['id']}/members", headers=carla
    )

    assert response.status_code == 404


async def test_added_member_is_linked_on_first_request(
    client: AsyncClient, make_token: Callable[..., str]
) -> None:
    ana = {"Authorization": f"Bearer {make_token()}"}
    household = await client.post("/households", json={"name": "Home"}, headers=ana)
    await client.post(
        f"/households/{household.json()['id']}/members",
        json={"email": "bruno@example.com"},
        headers=ana,
    )
    bruno_token = make_token(sub="user-456", email="bruno@example.com")
    bruno = {"Authorization": f"Bearer {bruno_token}"}

    response = await client.get("/households", headers=bruno)

    assert response.status_code == 200
    assert response.json() == [household.json()]


async def test_unverified_email_is_not_linked(
    client: AsyncClient, make_token: Callable[..., str]
) -> None:
    ana = {"Authorization": f"Bearer {make_token()}"}
    household = await client.post("/households", json={"name": "Home"}, headers=ana)
    await client.post(
        f"/households/{household.json()['id']}/members",
        json={"email": "bruno@example.com"},
        headers=ana,
    )
    bruno_token = make_token(
        sub="user-456", email="bruno@example.com", email_verified=False
    )
    bruno = {"Authorization": f"Bearer {bruno_token}"}

    response = await client.get("/households", headers=bruno)

    assert response.status_code == 200
    assert response.json() == []
