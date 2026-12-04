from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config

ALEMBIC_INI = Path(__file__).resolve().parents[1] / "alembic.ini"


def test_migrations_match_the_models(database_url: str) -> None:
    config = Config(ALEMBIC_INI)
    config.attributes["database_url"] = database_url
    command.check(config)


def test_migrations_need_only_the_database_url(
    database_url: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # Run from an empty folder so no .env file fills in the other settings.
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("IDENTITY_DATABASE_URL", database_url)
    monkeypatch.delenv("IDENTITY_PRIVATE_KEY_PATH", raising=False)

    command.upgrade(Config(ALEMBIC_INI), "head")
