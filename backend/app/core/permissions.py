"""
Centralized Role-Based Access Control (RBAC) policy for workspaces.

What:
    Maps each WorkspaceRole to its allowed set of Permission values and
    provides centralized permission verification helpers.

Why:
    Permission checks must live in one authoritative backend location so
    API endpoints and services enforce identical authorization boundaries.
"""

from app.core.exceptions import AuthorizationError
from app.models.enums import Permission, WorkspaceRole

ROLE_PERMISSIONS: dict[WorkspaceRole, frozenset[Permission]] = {
    WorkspaceRole.OWNER: frozenset(Permission),
    WorkspaceRole.DATA_ENGINEER: frozenset(
        {
            Permission.VIEW_WORKSPACE,
            Permission.VIEW_PIPELINES,
            Permission.VIEW_INCIDENTS,
            Permission.INVESTIGATE_INCIDENTS,
            Permission.REQUEST_RECOVERY,
            Permission.EXECUTE_RECOVERY,
            Permission.MANAGE_KNOWLEDGE,
        }
    ),
    WorkspaceRole.APPROVER: frozenset(
        {
            Permission.VIEW_WORKSPACE,
            Permission.VIEW_AUDIT_EVENTS,
            Permission.VIEW_PIPELINES,
            Permission.VIEW_INCIDENTS,
            Permission.APPROVE_RECOVERY,
        }
    ),
    WorkspaceRole.VIEWER: frozenset(
        {
            Permission.VIEW_WORKSPACE,
            Permission.VIEW_PIPELINES,
            Permission.VIEW_INCIDENTS,
        }
    ),
}


def get_permissions_for_role(role: WorkspaceRole) -> frozenset[Permission]:
    """Return the immutable permission set granted to a workspace role."""
    return ROLE_PERMISSIONS[role]


def has_permission(role: WorkspaceRole, permission: Permission) -> bool:
    """Return True if the given role grants the requested permission."""
    return permission in ROLE_PERMISSIONS[role]


def require_permission(role: WorkspaceRole, permission: Permission) -> None:
    """
    Assert that a workspace role grants the requested permission.

    Raises:
        AuthorizationError: If the role does not grant the permission.
    """
    if not has_permission(role, permission):
        raise AuthorizationError(
            f"Role '{role.value}' does not have permission '{permission.value}'.",
            details={"role": role.value, "required_permission": permission.value},
        )
