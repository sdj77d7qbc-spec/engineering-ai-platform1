"""Exercise the Alembic migration against a throwaway SQLite database."""
import sqlalchemy as sa
from alembic import command
from alembic.config import Config


def _config(url: str) -> Config:
    cfg = Config("alembic.ini")
    cfg.set_main_option("script_location", "backend/migrations")
    cfg.set_main_option("sqlalchemy.url", url)
    return cfg


def test_migration_upgrade_then_downgrade(tmp_path) -> None:
    url = f"sqlite:///{tmp_path / 'migration.db'}"
    cfg = _config(url)

    # Upgrade creates the projects table with the expected columns.
    command.upgrade(cfg, "head")
    engine = sa.create_engine(url)
    inspector = sa.inspect(engine)
    assert "projects" in inspector.get_table_names()
    columns = {c["name"] for c in inspector.get_columns("projects")}
    assert {"id", "name", "client", "description"} <= columns
    indexes = {i["name"] for i in inspector.get_indexes("projects")}
    assert "ix_projects_name" in indexes
    engine.dispose()

    # Downgrade drops it again.
    command.downgrade(cfg, "base")
    engine = sa.create_engine(url)
    assert "projects" not in sa.inspect(engine).get_table_names()
    engine.dispose()
