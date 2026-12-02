"""
Authentication service for registration, login, and token issuance.

What:
    Coordinates UserRepository, password hashing, token creation, and
    authentication audit events.
"""

from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.exceptions import AuthenticationError, ConflictError, DomainValidationError
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.audit_repository import AuditRepository
from app.repositories.user_repository import UserRepository


class AuthService:
    """Deterministic business logic for user authentication."""

    def __init__(self, db: Session, settings: Settings) -> None:
        self.db = db
        self.settings = settings
        self.users = UserRepository(db)
        self.audit = AuditRepository(db)

    def register(self, *, email: str, full_name: str, password: str) -> tuple[User, str]:
        """
        Register a new user account and issue an initial access token.

        Raises:
            DomainValidationError: If email format is invalid.
            ConflictError: If an account with the email already exists.
        """
        normalized_email = email.strip().lower()
        if "@" not in normalized_email or "." not in normalized_email.split("@")[-1]:
            raise DomainValidationError("A valid email address is required.")

        if self.users.get_by_email(normalized_email) is not None:
            raise ConflictError("An account with this email already exists.")

        user = self.users.create(
            email=normalized_email,
            full_name=full_name,
            password_hash=hash_password(password),
        )
        self.audit.record(
            action="auth.user_registered",
            resource_type="user",
            resource_id=str(user.id),
            actor_user_id=user.id,
            metadata_json={"email": user.email},
        )
        self.db.commit()
        self.db.refresh(user)

        token = create_access_token(
            user.id,
            secret_key=self.settings.auth_secret_key,
            ttl_minutes=self.settings.auth_token_ttl_minutes,
        )
        return user, token

    def login(self, *, email: str, password: str) -> tuple[User, str]:
        """
        Authenticate a user by email and password and issue an access token.

        Raises:
            AuthenticationError: If credentials are invalid or user is inactive.
        """
        user = self.users.get_by_email(email)
        if user is None or not verify_password(password, user.password_hash):
            raise AuthenticationError("Invalid email or password.")

        if not user.is_active:
            raise AuthenticationError("User account is inactive.")

        self.audit.record(
            action="auth.user_logged_in",
            resource_type="user",
            resource_id=str(user.id),
            actor_user_id=user.id,
        )
        self.db.commit()

        token = create_access_token(
            user.id,
            secret_key=self.settings.auth_secret_key,
            ttl_minutes=self.settings.auth_token_ttl_minutes,
        )
        return user, token
