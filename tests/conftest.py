"""
Root-level pytest fixtures shared by all test packages.

Database lifecycle
------------------
A single in-memory SQLite DB backs every test in the suite:

  session scope   setup_db_and_orm_and_return_engine  — engine created once,
                                                        all SQLModel tables built
  function scope  session_factory                     — async_sessionmaker bound to that engine

Db cleanup lives directly in session_factory (after its yield), so any fixture
that requests a session automatically gets cleanup.

Redis
-----
`test_redis` swaps the global token blocklist for Redis db=1 and flushes it
after each test, so blocklist state never bleeds between tests or into prod data.
"""

import pytest
import redis
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

from src.settings import settings
from src.utils import blocklist

TEST_DB_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
async def setup_db_and_orm_and_return_engine():
    engine = create_async_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    yield engine
    await engine.dispose()


@pytest.fixture
async def session_factory(setup_db_and_orm_and_return_engine):
    yield async_sessionmaker(
        bind=setup_db_and_orm_and_return_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    # clean up rows after each test;
    # aiosqlite conflicts with SQLAlchemy SAVEPOINTs, so we DELETE rows instead
    # of rolling back;
    # Reverse order avoids FK violations.
    async with setup_db_and_orm_and_return_engine.begin() as conn:
        for table in reversed(SQLModel.metadata.sorted_tables):
            await conn.execute(table.delete())


# ── Redis ───────────────────────────────────────────────────────────────────
@pytest.fixture
def test_redis():
    test_client = redis.StrictRedis(
        host=settings.REDIS_HOST, port=settings.REDIS_PORT, db=1, decode_responses=True
    )
    original = blocklist.token_blocklist
    blocklist.token_blocklist = test_client

    yield test_client

    test_client.flushdb()
    blocklist.token_blocklist = original
