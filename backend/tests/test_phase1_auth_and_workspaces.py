"""
Phase 1 tests for authentication, workspace isolation, RBAC, and audit events.
"""

from collections.abc import Generator
from typing import Any

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401 - ensure all ORM models are registered on Base.metadata
from app.core.config import Settings, get_settings
from app.core.permissions import has_permission
from app.core.security import create_access_token
from app.database.base import Base
from app.database.session import get_db
from app.main import create_app
from app.models.enums import Permission, WorkspaceRole


def _build_test_client() -> tuple[TestClient, Settings]:
    """Create an isolated TestClient backed by an in-memory SQLite database."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )

    settings = Settings(
        app_env="test",
        log_format="text",
        auth_secret_key="test-secret-key",
        auth_token_ttl_minutes=60,
    )
    app = create_app(settings=settings)

    def _override_get_db() -> Generator[Session, None, None]:
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db
    app.dependency_overrides[get_settings] = lambda: settings
    return TestClient(app, raise_server_exceptions=False), settings


def _auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _register_user(
    client: TestClient,
    *,
    email: str,
    full_name: str,
    password: str = "StrongPass123!",
) -> dict[str, Any]:
    resp = client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": full_name, "password": password},
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


def test_register_login_and_me_flow() -> None:
    """Users can register, login, and fetch their profile via Bearer token."""
    client, _ = _build_test_client()

    reg = _register_user(client, email="owner@example.com", full_name="Alice Owner")
    assert reg["user"]["email"] == "owner@example.com"
    assert "password_hash" not in reg["user"]

    # Duplicate email is rejected.
    dup = client.post(
        "/api/v1/auth/register",
        json={"email": "owner@example.com", "full_name": "Dup", "password": "StrongPass123!"},
    )
    assert dup.status_code == 409

    # Wrong password is rejected.
    bad_login = client.post(
        "/api/v1/auth/login",
        json={"email": "owner@example.com", "password": "WrongPassword"},
    )
    assert bad_login.status_code == 401

    # Valid login succeeds.
    login = client.post(
        "/api/v1/auth/login",
        json={"email": "owner@example.com", "password": "StrongPass123!"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]

    me = client.get("/api/v1/auth/me", headers=_auth_headers(token))
    assert me.status_code == 200
    assert me.json()["email"] == "owner@example.com"


def test_missing_or_expired_token_rejected() -> None:
    """Requests without a valid or unexpired Bearer token return 401."""
    client, settings = _build_test_client()
    reg = _register_user(client, email="user@example.com", full_name="User")

    assert client.get("/api/v1/auth/me").status_code == 401
    assert client.get("/api/v1/auth/me", headers=_auth_headers("bad.token")).status_code == 401

    expired_token = create_access_token(
        reg["user"]["id"],
        secret_key=settings.auth_secret_key,
        ttl_minutes=-1,
    )
    expired_resp = client.get("/api/v1/auth/me", headers=_auth_headers(expired_token))
    assert expired_resp.status_code == 401


def test_workspace_creation_and_isolation() -> None:
    """Creators become owners, and non-members cannot access another workspace."""
    client, _ = _build_test_client()
    alice = _register_user(client, email="alice@example.com", full_name="Alice")
    bob = _register_user(client, email="bob@example.com", full_name="Bob")

    ws_resp = client.post(
        "/api/v1/workspaces",
        json={"name": "Prod Analytics", "slug": "prod-analytics", "description": "Core DWH"},
        headers=_auth_headers(alice["access_token"]),
    )
    assert ws_resp.status_code == 201
    ws = ws_resp.json()
    assert ws["role"] == "owner"

    # Duplicate slug is rejected.
    dup_ws = client.post(
        "/api/v1/workspaces",
        json={"name": "Dup", "slug": "prod-analytics"},
        headers=_auth_headers(alice["access_token"]),
    )
    assert dup_ws.status_code == 409

    # Bob sees no workspaces and cannot access Alice's workspace.
    bob_list = client.get("/api/v1/workspaces", headers=_auth_headers(bob["access_token"]))
    assert bob_list.status_code == 200
    assert bob_list.json() == []

    bob_get = client.get(
        f"/api/v1/workspaces/{ws['id']}",
        headers=_auth_headers(bob["access_token"]),
    )
    assert bob_get.status_code == 403

    bob_audit = client.get(
        f"/api/v1/workspaces/{ws['id']}/audit-events",
        headers=_auth_headers(bob["access_token"]),
    )
    assert bob_audit.status_code == 403


def test_rbac_membership_and_audit_events() -> None:
    """RBAC enforces role boundaries, owner protection, and records audit events."""
    client, _ = _build_test_client()
    owner = _register_user(client, email="owner@example.com", full_name="Owner")
    engineer = _register_user(client, email="eng@example.com", full_name="Engineer")
    approver = _register_user(client, email="approver@example.com", full_name="Approver")
    viewer = _register_user(client, email="viewer@example.com", full_name="Viewer")

    ws = client.post(
        "/api/v1/workspaces",
        json={"name": "Data Platform", "slug": "data-platform"},
        headers=_auth_headers(owner["access_token"]),
    ).json()
    ws_id = ws["id"]

    # Add engineer, approver, and viewer.
    for user_email, role in [
        ("eng@example.com", "data_engineer"),
        ("approver@example.com", "approver"),
        ("viewer@example.com", "viewer"),
    ]:
        add_resp = client.post(
            f"/api/v1/workspaces/{ws_id}/members",
            json={"user_email": user_email, "role": role},
            headers=_auth_headers(owner["access_token"]),
        )
        assert add_resp.status_code == 201, add_resp.text

    # Duplicate member add returns 409.
    dup_member = client.post(
        f"/api/v1/workspaces/{ws_id}/members",
        json={"user_email": "eng@example.com", "role": "viewer"},
        headers=_auth_headers(owner["access_token"]),
    )
    assert dup_member.status_code == 409

    # Non-owners cannot add members.
    for token in [engineer["access_token"], approver["access_token"], viewer["access_token"]]:
        resp = client.post(
            f"/api/v1/workspaces/{ws_id}/members",
            json={"user_email": "someone@example.com", "role": "viewer"},
            headers=_auth_headers(token),
        )
        assert resp.status_code == 403

    # Approver and Owner can view audit events; Engineer and Viewer cannot.
    assert (
        client.get(
            f"/api/v1/workspaces/{ws_id}/audit-events",
            headers=_auth_headers(approver["access_token"]),
        ).status_code
        == 200
    )
    assert (
        client.get(
            f"/api/v1/workspaces/{ws_id}/audit-events",
            headers=_auth_headers(engineer["access_token"]),
        ).status_code
        == 403
    )
    assert (
        client.get(
            f"/api/v1/workspaces/{ws_id}/audit-events",
            headers=_auth_headers(viewer["access_token"]),
        ).status_code
        == 403
    )

    # Last owner cannot be demoted.
    demote_last = client.patch(
        f"/api/v1/workspaces/{ws_id}/members/{owner['user']['id']}",
        json={"role": "viewer"},
        headers=_auth_headers(owner["access_token"]),
    )
    assert demote_last.status_code == 422

    # Promote engineer to owner, then demoting the original owner succeeds.
    promote = client.patch(
        f"/api/v1/workspaces/{ws_id}/members/{engineer['user']['id']}",
        json={"role": "owner"},
        headers=_auth_headers(owner["access_token"]),
    )
    assert promote.status_code == 200
    assert promote.json()["role"] == "owner"

    demote_first = client.patch(
        f"/api/v1/workspaces/{ws_id}/members/{owner['user']['id']}",
        json={"role": "viewer"},
        headers=_auth_headers(engineer["access_token"]),
    )
    assert demote_first.status_code == 200
    assert demote_first.json()["role"] == "viewer"

    # Verify audit trail captured workspace creation and membership changes.
    events = client.get(
        f"/api/v1/workspaces/{ws_id}/audit-events",
        headers=_auth_headers(engineer["access_token"]),
    ).json()
    actions = {event["action"] for event in events}
    assert "workspace.created" in actions
    assert "workspace.member_added" in actions
    assert "workspace.member_role_updated" in actions


def test_centralized_role_permission_boundaries() -> None:
    """Central RBAC matrix enforces separation of duties across roles."""
    assert has_permission(WorkspaceRole.DATA_ENGINEER, Permission.REQUEST_RECOVERY)
    assert not has_permission(WorkspaceRole.DATA_ENGINEER, Permission.APPROVE_RECOVERY)

    assert has_permission(WorkspaceRole.APPROVER, Permission.APPROVE_RECOVERY)
    assert not has_permission(WorkspaceRole.APPROVER, Permission.REQUEST_RECOVERY)

    assert has_permission(WorkspaceRole.VIEWER, Permission.VIEW_INCIDENTS)
    assert not has_permission(WorkspaceRole.VIEWER, Permission.INVESTIGATE_INCIDENTS)
