"""
Repository for User database operations.

What:
    Encapsulates SQLAlchemy queries for creating and looking up User records.
"""

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:
    """Data-access layer for User entities."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, user_id: uuid.UUID) -> User | None:
        """Fetch a user by primary key UUID."""
        return self.db.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        """Fetch a user by normalized lowercase email."""
        stmt = select(User).where(User.email == email.strip().lower())
        return self.db.scalar(stmt)

    def create(self, *, email: str, full_name: str, password_hash: str) -> User:
        """Create and flush a new User record."""
        user = User(
            email=email.strip().lower(),
            full_name=full_name.strip(),
            password_hash=password_hash,
        )
        self.db.add(user)
        self.db.flush()
        return user
