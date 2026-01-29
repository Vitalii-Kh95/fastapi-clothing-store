import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

from src.app.auth_router import auth_router

TEST_DB_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
async def setup_db_and_orm_and_return_engine():
    # Initialize imperative mappings (registers tables on SQLModel.metadata)
    # Create all tables (both SQLModel and imperatively mapped)
    engine = create_async_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    yield engine
    await engine.dispose()


@pytest.fixture
async def session_factory(setup_db_and_orm_and_return_engine):
    engine = setup_db_and_orm_and_return_engine
    yield async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)


@pytest.fixture
async def client(session_factory):
    from src.app.auth_router import user_service

    original = user_service.session_factory
    user_service.session_factory = session_factory

    app = FastAPI()
    app.include_router(router=auth_router)
    yield TestClient(app)

    user_service.session_factory = original
