import redis
import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

from src.app.auth_router import auth_router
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


# SQLite's Python driver (aiosqlite) has its own implicit transaction management that conflicts with SAVEPOINT operations. That's why I just drop tables.
@pytest.fixture
async def _cleanup(setup_db_and_orm_and_return_engine):
    yield
    # the  Deleting in reverse dependency order avoids database from rejecting the command on account of a foreign key violation..
    async with setup_db_and_orm_and_return_engine.begin() as conn:
        for table in reversed(SQLModel.metadata.sorted_tables):
            await conn.execute(table.delete())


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


@pytest.fixture
async def session_factory(setup_db_and_orm_and_return_engine):
    yield async_sessionmaker(
        bind=setup_db_and_orm_and_return_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )


@pytest.fixture
async def session(session_factory, _cleanup):
    async with session_factory() as s:
        yield s


@pytest.fixture
async def client(session_factory):
    from src.app.auth_router import user_service

    original = user_service.session_factory
    user_service.session_factory = session_factory

    app = FastAPI()
    app.include_router(router=auth_router)

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://x",
    ) as ac:
        yield ac

    user_service.session_factory = original
