"""
Workspace, membership, and audit-event API routes (/api/v1/workspaces).
"""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import (
    WorkspaceContext,
    get_current_user,
    get_workspace_context,
    require_workspace_permission,
)
from app.core.permissions import get_permissions_for_role
from app.database.session import get_db
from app.models.enums import Permission, WorkspaceRole
from app.models.user import User
from app.models.workspace import Workspace, WorkspaceMember
from app.schemas.audit import AuditEventResponse
from app.schemas.workspace import (
    WorkspaceCreateRequest,
    WorkspaceMemberAddRequest,
    WorkspaceMemberResponse,
    WorkspaceMemberUpdateRequest,
    WorkspaceResponse,
)
from app.services.workspace_service import WorkspaceService

router = APIRouter(prefix="/api/v1/workspaces", tags=["Workspaces"])


def _to_workspace_response(workspace: Workspace, role: WorkspaceRole) -> WorkspaceResponse:
    return WorkspaceResponse(
        id=workspace.id,
        name=workspace.name,
        slug=workspace.slug,
        description=workspace.description,
        is_active=workspace.is_active,
        role=role,
        permissions=sorted(get_permissions_for_role(role), key=lambda p: p.value),
        created_at=workspace.created_at,
    )


def _to_member_response(member: WorkspaceMember) -> WorkspaceMemberResponse:
    return WorkspaceMemberResponse(
        id=member.id,
        workspace_id=member.workspace_id,
        user_id=member.user_id,
        email=member.user.email,
        full_name=member.user.full_name,
        role=member.role,
        created_at=member.created_at,
    )


@router.post(
    "",
    response_model=WorkspaceResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new workspace",
)
def create_workspace(
    payload: WorkspaceCreateRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> WorkspaceResponse:
    """Create a workspace and assign the authenticated creator as Owner."""
    workspace, role = WorkspaceService(db).create_workspace(
        actor=current_user,
        name=payload.name,
        slug=payload.slug,
        description=payload.description,
    )
    return _to_workspace_response(workspace, role)


@router.get(
    "",
    response_model=list[WorkspaceResponse],
    summary="List authorized workspaces for the current user",
)
def list_workspaces(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[WorkspaceResponse]:
    """Return only workspaces the authenticated user belongs to."""
    rows = WorkspaceService(db).list_user_workspaces(user_id=current_user.id)
    return [_to_workspace_response(workspace, role) for workspace, role in rows]


@router.get(
    "/{workspace_id}",
    response_model=WorkspaceResponse,
    summary="Get an authorized workspace by ID",
)
def get_workspace(
    ctx: Annotated[WorkspaceContext, Depends(get_workspace_context)],
) -> WorkspaceResponse:
    """Return details for a workspace the caller is a member of."""
    return _to_workspace_response(ctx.workspace, ctx.role)


@router.get(
    "/{workspace_id}/members",
    response_model=list[WorkspaceMemberResponse],
    summary="List members of a workspace",
)
def list_members(
    ctx: Annotated[
        WorkspaceContext,
        Depends(require_workspace_permission(Permission.VIEW_WORKSPACE)),
    ],
    db: Annotated[Session, Depends(get_db)],
) -> list[WorkspaceMemberResponse]:
    """List all members and roles in the authorized workspace."""
    members = WorkspaceService(db).list_members(
        workspace=ctx.workspace,
        actor_role=ctx.role,
    )
    return [_to_member_response(member) for member in members]


@router.post(
    "/{workspace_id}/members",
    response_model=WorkspaceMemberResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add a user to a workspace",
)
def add_member(
    payload: WorkspaceMemberAddRequest,
    ctx: Annotated[
        WorkspaceContext,
        Depends(require_workspace_permission(Permission.MANAGE_MEMBERS)),
    ],
    db: Annotated[Session, Depends(get_db)],
) -> WorkspaceMemberResponse:
    """Add an existing user to the workspace (Owner only)."""
    member = WorkspaceService(db).add_member(
        workspace=ctx.workspace,
        actor=ctx.user,
        actor_role=ctx.role,
        user_email=payload.user_email,
        role=payload.role,
    )
    return _to_member_response(member)


@router.patch(
    "/{workspace_id}/members/{target_user_id}",
    response_model=WorkspaceMemberResponse,
    summary="Update a workspace member's role",
)
def update_member_role(
    target_user_id: uuid.UUID,
    payload: WorkspaceMemberUpdateRequest,
    ctx: Annotated[
        WorkspaceContext,
        Depends(require_workspace_permission(Permission.MANAGE_MEMBERS)),
    ],
    db: Annotated[Session, Depends(get_db)],
) -> WorkspaceMemberResponse:
    """Change a member's role in the workspace (Owner only)."""
    member = WorkspaceService(db).update_member_role(
        workspace=ctx.workspace,
        actor=ctx.user,
        actor_role=ctx.role,
        target_user_id=target_user_id,
        new_role=payload.role,
    )
    return _to_member_response(member)


@router.get(
    "/{workspace_id}/audit-events",
    response_model=list[AuditEventResponse],
    summary="List audit events for a workspace",
)
def list_audit_events(
    ctx: Annotated[
        WorkspaceContext,
        Depends(require_workspace_permission(Permission.VIEW_AUDIT_EVENTS)),
    ],
    db: Annotated[Session, Depends(get_db)],
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
) -> list[AuditEventResponse]:
    """Return recent audit events scoped to the authorized workspace."""
    events = WorkspaceService(db).list_audit_events(
        workspace=ctx.workspace,
        actor_role=ctx.role,
        limit=limit,
    )
    return [AuditEventResponse.model_validate(event) for event in events]
