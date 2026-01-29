import os

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

# sqlite_file_name = "database.db"
# sqlite_url = f"sqlite:///{sqlite_file_name}"

# connect_args = {"check_same_thread": False}

# engine = create_async_engine(url=sqlite_url, echo=True, connect_args=connect_args)


def get_postgres_uri():
    host = os.environ.get("DB_HOST", "localhost")
    port = 5432 if host == "localhost" else 5432
    password = os.environ.get("DB_PASSWORD", "1234")
    user, db_name = "postgres", "postgres"
    return f"postgresql+asyncpg://{user}:{password}@{host}:{port}/{db_name}"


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
