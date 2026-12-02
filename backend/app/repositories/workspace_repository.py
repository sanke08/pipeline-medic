"""
Repository for Workspace and WorkspaceMember database operations.

What:
    Encapsulates SQLAlchemy queries for workspaces and memberships,
    always scoping queries to authorized user memberships where applicable.
"""

import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.enums import WorkspaceRole
from app.models.workspace import Workspace, WorkspaceMember


class WorkspaceRepository:
    """Data-access layer for Workspace and WorkspaceMember entities."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, workspace_id: uuid.UUID) -> Workspace | None:
        """Fetch a workspace by UUID."""
        return self.db.get(Workspace, workspace_id)

    def get_by_slug(self, slug: str) -> Workspace | None:
        """Fetch a workspace by unique slug."""
        stmt = select(Workspace).where(Workspace.slug == slug.strip().lower())
        return self.db.scalar(stmt)

    def create(
        self,
        *,
        name: str,
        slug: str,
        description: str | None,
        created_by_id: uuid.UUID,
    ) -> Workspace:
        """Create and flush a new Workspace record."""
        workspace = Workspace(
            name=name.strip(),
            slug=slug.strip().lower(),
            description=description,
            created_by_id=created_by_id,
        )
        self.db.add(workspace)
        self.db.flush()
        return workspace

    def list_for_user(self, user_id: uuid.UUID) -> list[tuple[Workspace, WorkspaceRole]]:
        """Return all active workspaces the user belongs to, along with their role."""
        stmt = (
            select(Workspace, WorkspaceMember.role)
            .join(WorkspaceMember, WorkspaceMember.workspace_id == Workspace.id)
            .where(WorkspaceMember.user_id == user_id, Workspace.is_active.is_(True))
            .order_by(Workspace.created_at.asc())
        )
        rows = self.db.execute(stmt).all()
        return [(row[0], row[1]) for row in rows]

    def get_membership(
        self,
        workspace_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> WorkspaceMember | None:
        """Fetch a specific user's membership in a workspace."""
        stmt = select(WorkspaceMember).where(
            WorkspaceMember.workspace_id == workspace_id,
            WorkspaceMember.user_id == user_id,
        )
        return self.db.scalar(stmt)

    def add_member(
        self,
        *,
        workspace_id: uuid.UUID,
        user_id: uuid.UUID,
        role: WorkspaceRole,
    ) -> WorkspaceMember:
        """Add a user to a workspace with the given role."""
        member = WorkspaceMember(
            workspace_id=workspace_id,
            user_id=user_id,
            role=role,
        )
        self.db.add(member)
        self.db.flush()
        return member

    def list_members(self, workspace_id: uuid.UUID) -> list[WorkspaceMember]:
        """List all members of a workspace with their User records loaded."""
        stmt = (
            select(WorkspaceMember)
            .options(joinedload(WorkspaceMember.user))
            .where(WorkspaceMember.workspace_id == workspace_id)
            .order_by(WorkspaceMember.created_at.asc())
        )
        return list(self.db.scalars(stmt).all())

    def count_owners(self, workspace_id: uuid.UUID) -> int:
        """Count how many owners a workspace currently has."""
        stmt = select(func.count(WorkspaceMember.id)).where(
            WorkspaceMember.workspace_id == workspace_id,
            WorkspaceMember.role == WorkspaceRole.OWNER,
        )
        return int(self.db.scalar(stmt) or 0)

    def delete_member(self, member: WorkspaceMember) -> None:
        """Remove a membership row."""
        self.db.delete(member)
        self.db.flush()
