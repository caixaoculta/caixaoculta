import os

from sqlalchemy import text
from sqlmodel import Session, SQLModel, create_engine

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError(
        "DATABASE_URL environment variable is not set. "
        "Please configure the PostgreSQL connection string."
    )

engine = create_engine(DATABASE_URL, echo=False)


def create_db_and_tables():
    """Create all tables if they don't exist (for development convenience)."""
    with engine.connect() as conn:
        conn.execute(text('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"'))
        conn.commit()
    SQLModel.metadata.create_all(engine)


def get_session():
    """FastAPI dependency that provides a SQLModel session."""
    with Session(engine) as session:
        yield session