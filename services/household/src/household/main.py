import uuid
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from household.auth import CurrentUser, get_current_user
from household.db import get_session
from household.models import Household, Membership

app = FastAPI(title="household")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/me")
async def me(user: Annotated[CurrentUser, Depends(get_current_user)]) -> dict[str, str]:
    return {"user_id": user.id}


async def get_member(
    user: Annotated[CurrentUser, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> CurrentUser:
    """Return the caller, linked first to a membership added for their email."""
    # ADR 0011: a verified email fills in the user id of the membership added
    # for it. After the first request there's nothing left to fill in.
    if user.email is not None:
        try:
            await session.execute(
                update(Membership)
                .where(Membership.email == user.email, Membership.user_id.is_(None))
                .values(user_id=user.id)
            )
            await session.commit()
        except IntegrityError:
            # They're already linked to another membership (their email changed).
            # One household per user, so they stay where they are.
            await session.rollback()
    return user


class NewHousehold(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class HouseholdOut(BaseModel):
    id: uuid.UUID
    name: str


@app.post("/households", status_code=status.HTTP_201_CREATED)
async def create_household(
    body: NewHousehold,
    user: Annotated[CurrentUser, Depends(get_member)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> HouseholdOut:
    # ADR 0011: members are matched by verified email, so the creator needs one.
    if user.email is None:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "A verified email is required")
    household = Household(name=body.name)
    session.add(household)
    # Sends the INSERT now, so household.id has its value for the membership.
    await session.flush()
    session.add(
        Membership(household_id=household.id, email=user.email, user_id=user.id)
    )
    try:
        await session.commit()
    except IntegrityError:
        # The unique rules on email and user_id (ADR 0011): one household each in v0.
        raise HTTPException(
            status.HTTP_409_CONFLICT, "You are already in a household"
        ) from None
    return HouseholdOut(id=household.id, name=household.name)


@app.get("/households")
async def list_households(
    user: Annotated[CurrentUser, Depends(get_member)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> list[HouseholdOut]:
    households = await session.scalars(
        select(Household)
        .join(Membership, Membership.household_id == Household.id)
        .where(Membership.user_id == user.id)
    )
    return [HouseholdOut(id=h.id, name=h.name) for h in households]


class NewMember(BaseModel):
    email: EmailStr


class MemberOut(BaseModel):
    email: str
    linked: bool


async def require_membership(
    session: AsyncSession, household_id: uuid.UUID, user: CurrentUser
) -> None:
    # The same 404 for a missing household and one you're not in, so nobody can
    # find out which household ids exist.
    membership = await session.scalar(
        select(Membership.id).where(
            Membership.household_id == household_id, Membership.user_id == user.id
        )
    )
    if membership is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Household not found")


@app.post("/households/{household_id}/members", status_code=status.HTTP_201_CREATED)
async def add_member(
    household_id: uuid.UUID,
    body: NewMember,
    user: Annotated[CurrentUser, Depends(get_member)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> MemberOut:
    await require_membership(session, household_id, user)
    # EmailStr lowercases only the domain; ADR 0011 stores the whole email so.
    email = body.email.lower()
    session.add(Membership(household_id=household_id, email=email))
    try:
        await session.commit()
    except IntegrityError:
        raise HTTPException(
            status.HTTP_409_CONFLICT, "This email is already in a household"
        ) from None
    return MemberOut(email=email, linked=False)


@app.get("/households/{household_id}/members")
async def list_members(
    household_id: uuid.UUID,
    user: Annotated[CurrentUser, Depends(get_member)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> list[MemberOut]:
    await require_membership(session, household_id, user)
    members = await session.scalars(
        select(Membership)
        .where(Membership.household_id == household_id)
        .order_by(Membership.email)
    )
    return [MemberOut(email=m.email, linked=m.user_id is not None) for m in members]
