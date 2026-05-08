from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

from src.settings import settings


def get_postgres_uri():
    user, db_name = "postgres", "postgres"
    return f"postgresql+asyncpg://{user}:{settings.DB_PASSWORD}@{settings.DB_HOST}:{settings.DB_PORT}/{db_name}"


engine = create_async_engine(get_postgres_uri())


DEFAULT_SESSION_FACTORY: async_sessionmaker[AsyncSession] = async_sessionmaker(
    bind=engine, class_=AsyncSession, expire_on_commit=False
)

# async with async_session() as session:
#     yield session


async def create_db_and_tables():
    # Initialize imperative mappings (registers tables on SQLModel.metadata)
    # Create all tables (both SQLModel and imperatively mapped)
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
