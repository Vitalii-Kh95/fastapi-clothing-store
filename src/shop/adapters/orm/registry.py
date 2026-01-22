from sqlalchemy.orm import registry
from sqlmodel import SQLModel

# Use SQLModel's metadata so all tables are in one place
# This allows SQLModel models to reference imperatively mapped tables via FKs
mapper_registry = registry(metadata=SQLModel.metadata)
metadata = mapper_registry.metadata
