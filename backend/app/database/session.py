"""
Database engine, session factory, and FastAPI dependency.

What:
    Manages the SQLAlchemy Engine and per-request database sessions.

Why:
    Centralizes connection pooling (important for Neon PostgreSQL) and
    ensures every request session is properly closed after completion.

How:
    Uses pool_pre_ping=True to recover cleanly from serverless/idle
    connection drops, and provides get_db() for FastAPI dependency injection.
"""

from collections.abc import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings, get_settings
from app.logging.logger import get_logger

logger = get_logger(__name__)


def build_engine(settings: Settings) -> Engine:
    """
    Create a SQLAlchemy Engine from application settings.

    Args:
        settings: Validated application configuration.

    Returns:
        Engine: Configured SQLAlchemy database engine.
    """
    return create_engine(
        settings.database_url,
        echo=settings.db_echo,
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        pool_pre_ping=True,
    )


_settings = get_settings()
engine: Engine = build_engine(_settings)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    """
    Yield a SQLAlchemy Session for a single request and close it afterward.

    Yields:
        Session: Active SQLAlchemy database session.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def check_database_connection(db: Session) -> bool:
    """
    Verify that the database responds to a lightweight SELECT 1 query.

    Why:
        Used by the /health endpoint to report real database readiness
        without exposing connection strings or credentials.

    Args:
        db: Active SQLAlchemy session.

    Returns:
        bool: True if the query succeeded, False otherwise.
    """
    try:
        db.execute(text("SELECT 1"))
        return True
    except SQLAlchemyError as exc:
        logger.error("Database health check failed: %s", exc.__class__.__name__)
        return False
