"""SQLAlchemy engine & session factory.

The engine is created lazily so that importing the application does not require
the database driver to be installed or the database server to be reachable
(e.g. in unit tests that override `get_db`).
"""
from __future__ import annotations

from collections.abc import Iterator
from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from backend.app.core.config import settings


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    url = settings.database_url
    # SQLite (used by the demo script) is checked into one thread by default;
    # FastAPI runs sync endpoints in a threadpool, so relax that.
    connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
    return create_engine(url, pool_pre_ping=True, future=True, connect_args=connect_args)


@lru_cache(maxsize=1)
def get_session_factory() -> sessionmaker[Session]:
    return sessionmaker(bind=get_engine(), autoflush=False, autocommit=False)


def get_db() -> Iterator[Session]:
    db = get_session_factory()()
    try:
        yield db
    finally:
        db.close()
