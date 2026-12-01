from sqlalchemy import text

from identity.config import get_settings
from identity.db import make_engine, make_sessionmaker


async def test_database_answers_select_one() -> None:
    engine = make_engine(get_settings().database_url)
    session_factory = make_sessionmaker(engine)
    try:
        async with session_factory() as session:
            result = await session.execute(text("SELECT 1"))
            assert result.scalar_one() == 1
    finally:
        await engine.dispose()
