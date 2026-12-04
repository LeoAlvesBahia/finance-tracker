from collections.abc import AsyncGenerator, Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from cryptography.hazmat.primitives.asymmetric import rsa
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncSession, create_async_engine
from testcontainers.community.postgres import PostgresContainer

from identity.db import get_session, make_sessionmaker
from identity.keys import get_private_key
from identity.main import app

ALEMBIC_INI = Path(__file__).resolve().parents[1] / "alembic.ini"


@pytest.fixture(scope="session")
def database_url() -> Iterator[str]:
    with PostgresContainer("postgres:18", driver="asyncpg") as postgres:
        url = postgres.get_connection_url()
        config = Config(ALEMBIC_INI)
        config.attributes["database_url"] = url
        command.upgrade(config, "head")
        yield url


@pytest.fixture(scope="session")
def private_key() -> rsa.RSAPrivateKey:
    # Tests sign with their own key, so they never need the real one.
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


@pytest.fixture
async def connection(database_url: str) -> AsyncGenerator[AsyncConnection]:
    engine = create_async_engine(database_url)
    async with engine.connect() as connection:
        transaction = await connection.begin()
        yield connection
        await transaction.rollback()
    await engine.dispose()


@pytest.fixture
async def session(connection: AsyncConnection) -> AsyncGenerator[AsyncSession]:
    # The app's own session factory, so tests use the same session settings,
    # bound to the test connection and turning commits into savepoints.
    session_factory = make_sessionmaker(connection.engine)
    async with session_factory(
        bind=connection, join_transaction_mode="create_savepoint"
    ) as session:
        yield session


@pytest.fixture
async def client(
    session: AsyncSession, private_key: rsa.RSAPrivateKey
) -> AsyncGenerator[AsyncClient]:
    async def override_get_session() -> AsyncGenerator[AsyncSession]:
        yield session

    app.dependency_overrides[get_session] = override_get_session
    app.dependency_overrides[get_private_key] = lambda: private_key
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture
async def committing_client(database_url: str) -> AsyncGenerator[AsyncClient]:
    # For tests that need real commits on separate connections, like two
    # simultaneous requests. Each request gets its own session, as in the app,
    # and the tables are emptied afterwards instead of rolled back.
    engine = create_async_engine(database_url)
    session_factory = make_sessionmaker(engine)

    async def override_get_session() -> AsyncGenerator[AsyncSession]:
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
    app.dependency_overrides.clear()
    async with engine.begin() as connection:
        await connection.execute(text("TRUNCATE users"))
    await engine.dispose()
