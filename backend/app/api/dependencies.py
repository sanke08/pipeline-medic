"""
FastAPI dependencies for authentication, workspace isolation, and RBAC.

What:
    Provides reusable Annotated-compatible dependencies that authenticate
    the caller, resolve the target workspace, verify membership (workspace
    isolation), and enforce centralized role permissions.
"""

import uuid
from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.exceptions import AuthenticationError, AuthorizationError, NotFoundError
from app.core.permissions import require_permission
from app.core.security import decode_access_token
from app.database.session import get_db
from app.models.enums import Permission, WorkspaceRole
from app.models.user import User
from app.models.workspace import Workspace
from app.repositories.user_repository import UserRepository
from app.repositories.workspace_repository import WorkspaceRepository

_bearer_scheme = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class WorkspaceContext:
    """Verified workspace, authenticated user, and the user's role in that workspace."""

    workspace: Workspace
    user: User
    role: WorkspaceRole


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer_scheme)],
    db: Annotated[Session, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> User:
    """Authenticate a request via Bearer token and return the active User."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise AuthenticationError("Authentication credentials were not provided.")

    user_id = decode_access_token(
        credentials.credentials,
        secret_key=settings.auth_secret_key,
    )
    user = UserRepository(db).get_by_id(user_id)
    if user is None or not user.is_active:
        raise AuthenticationError("Authenticated user account is invalid or inactive.")
    return user


def get_workspace_context(
    workspace_id: uuid.UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> WorkspaceContext:
    """
    Resolve a workspace and verify that the current user is a member.

    Why:
        Centralizes workspace isolation so no endpoint can access a workspace
        unless the authenticated user has an explicit membership record.
    """
    repo = WorkspaceRepository(db)
    workspace = repo.get_by_id(workspace_id)
    if workspace is None or not workspace.is_active:
        raise NotFoundError("Workspace not found.")

    membership = repo.get_membership(workspace.id, current_user.id)
    if membership is None:
        raise AuthorizationError("You do not have access to this workspace.")

    return WorkspaceContext(
        workspace=workspace,
        user=current_user,
        role=membership.role,
    )


def require_workspace_permission(permission: Permission):
    """Return a FastAPI dependency that enforces a specific workspace Permission."""

    def _dependency(
        ctx: Annotated[WorkspaceContext, Depends(get_workspace_context)],
    ) -> WorkspaceContext:
        require_permission(ctx.role, permission)
        return ctx

    return _dependency
