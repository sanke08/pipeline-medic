"""
Repository for append-only AuditEvent persistence and retrieval.

What:
    Provides methods to record audit events and query them scoped to a
    single workspace.
"""

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.audit import AuditEvent


class AuditRepository:
    """Data-access layer for AuditEvent records."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def record(
        self,
        *,
        action: str,
        resource_type: str,
        resource_id: str | None = None,
        workspace_id: uuid.UUID | None = None,
        actor_user_id: uuid.UUID | None = None,
        metadata_json: dict[str, Any] | None = None,
    ) -> AuditEvent:
        """Create and flush an immutable audit event."""
        event = AuditEvent(
            workspace_id=workspace_id,
            actor_user_id=actor_user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            metadata_json=metadata_json,
        )
        self.db.add(event)
        self.db.flush()
        return event

    def list_for_workspace(
        self,
        workspace_id: uuid.UUID,
        *,
        limit: int = 50,
    ) -> list[AuditEvent]:
        """Return recent audit events scoped strictly to the given workspace."""
        stmt = (
            select(AuditEvent)
            .where(AuditEvent.workspace_id == workspace_id)
            .order_by(AuditEvent.created_at.desc())
            .limit(limit)
        )
        return list(self.db.scalars(stmt).all())
