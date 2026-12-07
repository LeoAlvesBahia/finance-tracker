from pathlib import Path

from alembic import command
from alembic.config import Config

ALEMBIC_INI = Path(__file__).resolve().parents[1] / "alembic.ini"


def test_migrations_match_the_table_classes(database_url: str) -> None:
    # Fails when a table class changes without a new migration.
    config = Config(ALEMBIC_INI)
    config.attributes["database_url"] = database_url
    command.check(config)
