from sqlmodel import SQLModel, create_engine

from src.auth import models  # noqa: F401
from src.shop.adapters.orm import start_mappers
from src.shop.adapters.orm import payments, shipments  # noqa: F401

sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

connect_args = {"check_same_thread": False}

engine = create_engine(sqlite_url, echo=True, connect_args=connect_args)


def create_db_and_tables():
    # Initialize imperative mappings (registers tables on SQLModel.metadata)
    start_mappers()

    # Create all tables (both SQLModel and imperatively mapped)
    SQLModel.metadata.create_all(engine)
