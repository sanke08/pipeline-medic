"""
Health-check API endpoint.

What:
    Exposes GET /health to report application and database readiness.

Why:
    Provides an immediate verification target for Phase 0 setup, local
    development, and deployment health probes.

How:
    Executes a lightweight database connectivity check via
    check_database_connection() and returns HTTP 200 when healthy or
    HTTP 503 when the database is unreachable.
"""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Response, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.database.session import check_database_connection, get_db

router = APIRouter(tags=["Health"])


class HealthResponse(BaseModel):
    """Structured response payload for GET /health."""

    status: Literal["healthy", "degraded"]
    app_name: str
    environment: str
    database: Literal["connected", "unavailable"]


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Check application and database health",
)
def health_check(
    response: Response,
    db: Annotated[Session, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> HealthResponse:
    """
    Return the current health status of the API and PostgreSQL connection.

    Args:
        response: FastAPI response object used to set status code 503 if degraded.
        db: Database session injected by FastAPI.
        settings: Application configuration.

    Returns:
        HealthResponse: Application and database connectivity status.
    """
    db_ok = check_database_connection(db)
    if not db_ok:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    return HealthResponse(
        status="healthy" if db_ok else "degraded",
        app_name=settings.app_name,
        environment=settings.app_env,
        database="connected" if db_ok else "unavailable",
    )
