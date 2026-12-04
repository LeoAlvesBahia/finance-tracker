from pathlib import Path

from alembic import command
from alembic.config import Config

ALEMBIC_INI = Path(__file__).resolve().parents[1] / "alembic.ini"


def test_migrations_match_the_models(database_url: str) -> None:
    config = Config(ALEMBIC_INI)
    config.attributes["database_url"] = database_url
    command.check(config)
