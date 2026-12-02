"""
Phase 0 tests for health check, configuration, logging, and exception handling.
"""

import json
import logging
from unittest.mock import MagicMock

from fastapi import APIRouter
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.exceptions import NotFoundError
from app.database.session import get_db
from app.logging.logger import JSONLogFormatter
from app.main import create_app


def _build_test_client(db_ok: bool = True) -> TestClient:
    """Create a TestClient with an overridden database dependency."""
    settings = Settings(app_env="test", log_format="text")
    app = create_app(settings=settings)

    mock_session = MagicMock()
    if db_ok:
        mock_session.execute.return_value = 1
    else:
        from sqlalchemy.exc import OperationalError

        mock_session.execute.side_effect = OperationalError("SELECT 1", {}, Exception("down"))

    def _override_get_db():
        yield mock_session

    app.dependency_overrides[get_db] = _override_get_db
    return TestClient(app, raise_server_exceptions=False)


def test_health_check_healthy() -> None:
    """GET /health returns 200 and healthy status when database responds."""
    client = _build_test_client(db_ok=True)
    response = client.get("/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "healthy"
    assert payload["database"] == "connected"
    assert payload["app_name"] == "PipelineMedic"


def test_health_check_degraded_when_db_unavailable() -> None:
    """GET /health returns 503 and degraded status when database is unreachable."""
    client = _build_test_client(db_ok=False)
    response = client.get("/health")

    assert response.status_code == 503
    payload = response.json()
    assert payload["status"] == "degraded"
    assert payload["database"] == "unavailable"


def test_application_exception_handler() -> None:
    """PipelineMedicError subclasses return structured JSON error responses."""
    settings = Settings(app_env="test", log_format="text")
    app = create_app(settings=settings)

    test_router = APIRouter()

    @test_router.get("/_test/not-found")
    def raise_not_found() -> None:
        raise NotFoundError("Incident not found.", details={"incident_id": "inc-123"})

    @test_router.get("/_test/crash")
    def raise_unexpected() -> None:
        raise RuntimeError("secret-db-password-must-not-leak")

    app.include_router(test_router)
    client = TestClient(app, raise_server_exceptions=False)

    not_found_resp = client.get("/_test/not-found")
    assert not_found_resp.status_code == 404
    assert not_found_resp.json() == {
        "error_code": "not_found",
        "message": "Incident not found.",
        "details": {"incident_id": "inc-123"},
    }

    crash_resp = client.get("/_test/crash")
    assert crash_resp.status_code == 500
    crash_body = crash_resp.json()
    assert crash_body["error_code"] == "internal_server_error"
    assert "secret-db-password-must-not-leak" not in crash_resp.text


def test_json_log_formatter_produces_valid_json() -> None:
    """JSONLogFormatter emits parseable JSON with expected fields."""
    formatter = JSONLogFormatter()
    record = logging.LogRecord(
        name="app.test",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="Testing structured log",
        args=(),
        exc_info=None,
    )
    formatted = formatter.format(record)
    parsed = json.loads(formatted)

    assert parsed["level"] == "INFO"
    assert parsed["logger"] == "app.test"
    assert parsed["message"] == "Testing structured log"
    assert "timestamp" in parsed
