from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Annotated, Any

from cryptography.hazmat.primitives.asymmetric.rsa import RSAPrivateKey
from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from identity.config import get_settings
from identity.db import get_session, make_sessionmaker
from identity.keys import get_private_key, load_private_key, public_jwk
from identity.models import User
from identity.schemas import UserCreate, UserRead
from identity.security import hash_password


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    settings = get_settings()
    engine = create_async_engine(settings.database_url)
    app.state.sessionmaker = make_sessionmaker(engine)
    app.state.private_key = load_private_key(settings.private_key_path)
    yield
    await engine.dispose()


app = FastAPI(title="identity", lifespan=lifespan)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/.well-known/jwks.json")
async def jwks(
    private_key: Annotated[RSAPrivateKey, Depends(get_private_key)],
) -> dict[str, list[dict[str, Any]]]:
    return {"keys": [public_jwk(private_key)]}


@app.post("/users", status_code=status.HTTP_201_CREATED, response_model=UserRead)
async def create_user(
    body: UserCreate, session: Annotated[AsyncSession, Depends(get_session)]
) -> User:
    password_hash = await hash_password(body.password)
    user = User(email=body.email, name=body.name, password_hash=password_hash)
    session.add(user)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status.HTTP_409_CONFLICT, "Email already registered"
        ) from None
    return user
