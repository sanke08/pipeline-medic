"""
Workspace service enforcing workspace isolation, RBAC, and audit logging.

What:
    Handles workspace creation, membership management, and workspace-scoped
    audit event queries.
"""

import uuid

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, DomainValidationError, NotFoundError
from app.core.permissions import require_permission
from app.models.audit import AuditEvent
from app.models.enums import Permission, WorkspaceRole
from app.models.user import User
from app.models.workspace import Workspace, WorkspaceMember
from app.repositories.audit_repository import AuditRepository
from app.repositories.user_repository import UserRepository
from app.repositories.workspace_repository import WorkspaceRepository


class WorkspaceService:
    """Deterministic business logic for workspaces and memberships."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.workspaces = WorkspaceRepository(db)
        self.users = UserRepository(db)
        self.audit = AuditRepository(db)

    def create_workspace(
        self,
        *,
        actor: User,
        name: str,
        slug: str,
        description: str | None,
    ) -> tuple[Workspace, WorkspaceRole]:
        """
        Create a workspace and assign the creator as its initial Owner.

        Raises:
            ConflictError: If a workspace with the same slug already exists.
        """
        if self.workspaces.get_by_slug(slug) is not None:
            raise ConflictError("A workspace with this slug already exists.")

        workspace = self.workspaces.create(
            name=name,
            slug=slug,
            description=description,
            created_by_id=actor.id,
        )
        self.workspaces.add_member(
            workspace_id=workspace.id,
            user_id=actor.id,
            role=WorkspaceRole.OWNER,
        )
        self.audit.record(
            action="workspace.created",
            resource_type="workspace",
            resource_id=str(workspace.id),
            workspace_id=workspace.id,
            actor_user_id=actor.id,
            metadata_json={"slug": workspace.slug, "name": workspace.name},
        )
        self.db.commit()
        self.db.refresh(workspace)
        return workspace, WorkspaceRole.OWNER

    def list_user_workspaces(self, *, user_id: uuid.UUID) -> list[tuple[Workspace, WorkspaceRole]]:
        """List only workspaces the given user is a member of."""
        return self.workspaces.list_for_user(user_id)

    def add_member(
        self,
        *,
        workspace: Workspace,
        actor: User,
        actor_role: WorkspaceRole,
        user_email: str,
        role: WorkspaceRole,
    ) -> WorkspaceMember:
        """
        Add an existing user to a workspace with a specified role.

        Requires Permission.MANAGE_MEMBERS.
        """
        require_permission(actor_role, Permission.MANAGE_MEMBERS)

        target_user = self.users.get_by_email(user_email)
        if target_user is None:
            raise NotFoundError("Target user was not found.")

        existing = self.workspaces.get_membership(workspace.id, target_user.id)
        if existing is not None:
            raise ConflictError("User is already a member of this workspace.")

        member = self.workspaces.add_member(
            workspace_id=workspace.id,
            user_id=target_user.id,
            role=role,
        )
        self.audit.record(
            action="workspace.member_added",
            resource_type="workspace_member",
            resource_id=str(member.id),
            workspace_id=workspace.id,
            actor_user_id=actor.id,
            metadata_json={"target_user_id": str(target_user.id), "role": role.value},
        )
        self.db.commit()
        self.db.refresh(member)
        return member

    def list_members(
        self,
        *,
        workspace: Workspace,
        actor_role: WorkspaceRole,
    ) -> list[WorkspaceMember]:
        """List all members in an authorized workspace."""
        require_permission(actor_role, Permission.VIEW_WORKSPACE)
        return self.workspaces.list_members(workspace.id)

    def update_member_role(
        self,
        *,
        workspace: Workspace,
        actor: User,
        actor_role: WorkspaceRole,
        target_user_id: uuid.UUID,
        new_role: WorkspaceRole,
    ) -> WorkspaceMember:
        """
        Update a member's role while preventing removal of the last owner.

        Requires Permission.MANAGE_MEMBERS.
        """
        require_permission(actor_role, Permission.MANAGE_MEMBERS)

        member = self.workspaces.get_membership(workspace.id, target_user_id)
        if member is None:
            raise NotFoundError("Workspace member not found.")

        if (
            member.role == WorkspaceRole.OWNER
            and new_role != WorkspaceRole.OWNER
            and self.workspaces.count_owners(workspace.id) <= 1
        ):
            raise DomainValidationError("Cannot demote the last owner of a workspace.")

        previous_role = member.role
        member.role = new_role
        self.audit.record(
            action="workspace.member_role_updated",
            resource_type="workspace_member",
            resource_id=str(member.id),
            workspace_id=workspace.id,
            actor_user_id=actor.id,
            metadata_json={
                "target_user_id": str(target_user_id),
                "previous_role": previous_role.value,
                "new_role": new_role.value,
            },
        )
        self.db.commit()
        self.db.refresh(member)
        return member

    def list_audit_events(
        self,
        *,
        workspace: Workspace,
        actor_role: WorkspaceRole,
        limit: int = 50,
    ) -> list[AuditEvent]:
        """List recent audit events for an authorized workspace."""
        require_permission(actor_role, Permission.VIEW_AUDIT_EVENTS)
        return self.audit.list_for_workspace(workspace.id, limit=limit)
