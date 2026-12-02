# Development Progress

## Phase 0 — Project Foundation
- [x] Initialize Git repository and `.gitignore`
- [x] Finalize modular monolith folder structure (`backend/`, `docs/`)
- [x] Configure Python environment (`uv` + `pyproject.toml` with latest dependencies)
- [x] Configure Pydantic `Settings` (`backend/app/core/config.py`) and `.env.example`
- [x] Configure structured logging (`backend/app/logging/logger.py`)
- [x] Add centralized exception handling (`backend/app/core/exceptions.py`)
- [x] Configure SQLAlchemy `Base` and session management (`backend/app/database/`)
- [x] Configure Alembic (`backend/alembic.ini`, `backend/migrations/env.py`)
- [x] Add `/health` endpoint (`backend/app/api/health.py`)
- [x] Configure Ruff linting/formatting and Pytest (`backend/tests/test_health.py`)
- [ ] Verify live Neon PostgreSQL connection (pending user `.env` `DATABASE_URL`)

## Phase 1 — Database Foundation and Workspace
- [x] Add `User`, `Workspace`, `WorkspaceMember`, `AuditEvent` ORM models and role/permission enums
- [x] Add initial Alembic migration (`backend/migrations/versions/0001_phase1_foundation.py`)
- [x] Implement password hashing and HMAC-SHA256 bearer token auth (`backend/app/core/security.py`)
- [x] Implement centralized RBAC (`Owner`, `Data Engineer`, `Approver`, `Viewer`) in `backend/app/core/permissions.py`
- [x] Implement repositories, services, workspace isolation dependencies, and `/api/v1/auth` + `/api/v1/workspaces` routes
- [x] Add Phase 1 tests (`backend/tests/test_phase1_auth_and_workspaces.py`)

## Next: Phase 2 — Data Environment and Asset Catalog
- Source system models, pipeline registry, dataset registry, lineage relationships, and demonstration data seed.
