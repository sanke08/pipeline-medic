"""
Domain enumerations for workspace roles and centralized permissions.

What:
    Defines the four workspace roles and fine-grained permission identifiers
    used across RBAC and API authorization checks.

Why:
    Keeping role and permission definitions in one module prevents string
    drift and enforces consistent authorization boundaries.
"""

from enum import StrEnum


class WorkspaceRole(StrEnum):
    """Roles a user can hold within a specific workspace."""

    OWNER = "owner"
    DATA_ENGINEER = "data_engineer"
    APPROVER = "approver"
    VIEWER = "viewer"


class Permission(StrEnum):
    """Fine-grained operations gated by workspace RBAC."""

    VIEW_WORKSPACE = "view_workspace"
    MANAGE_WORKSPACE = "manage_workspace"
    MANAGE_MEMBERS = "manage_members"
    VIEW_AUDIT_EVENTS = "view_audit_events"

    VIEW_PIPELINES = "view_pipelines"
    VIEW_INCIDENTS = "view_incidents"
    INVESTIGATE_INCIDENTS = "investigate_incidents"
    REQUEST_RECOVERY = "request_recovery"
    APPROVE_RECOVERY = "approve_recovery"
    EXECUTE_RECOVERY = "execute_recovery"
    MANAGE_KNOWLEDGE = "manage_knowledge"
