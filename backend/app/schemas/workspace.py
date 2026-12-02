"""
Pydantic request and response schemas for workspace and membership endpoints.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import Permission, WorkspaceRole


class WorkspaceCreateRequest(BaseModel):
    """Payload to create a new workspace."""

    name: str = Field(min_length=2, max_length=120)
    slug: str = Field(min_length=2, max_length=120, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    description: str | None = Field(default=None, max_length=1000)


class WorkspaceResponse(BaseModel):
    """Workspace summary returned to authorized members."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    slug: str
    description: str | None
    is_active: bool
    role: WorkspaceRole
    permissions: list[Permission]
    created_at: datetime


class WorkspaceMemberAddRequest(BaseModel):
    """Payload to add an existing user to a workspace."""

    user_email: str = Field(min_length=3, max_length=320)
    role: WorkspaceRole


class WorkspaceMemberUpdateRequest(BaseModel):
    """Payload to change a workspace member's role."""

    role: WorkspaceRole


class WorkspaceMemberResponse(BaseModel):
    """Representation of a user's membership in a workspace."""

    id: uuid.UUID
    workspace_id: uuid.UUID
    user_id: uuid.UUID
    email: str
    full_name: str
    role: WorkspaceRole
    created_at: datetime
