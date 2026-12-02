"""
FastAPI application entrypoint and factory.

What:
    Creates and configures the FastAPI application instance.

Why:
    Using a create_app() factory keeps startup configuration, middleware,
    exception handlers, and routers cleanly assembled and easy to test.

How:
    Loads Settings, configures structured logging, registers CORS and
    centralized exception handlers, and includes API routers.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth import router as auth_router
from app.api.health import router as health_router
from app.api.workspaces import router as workspaces_router
from app.core.config import Settings, get_settings
from app.core.exceptions import register_exception_handlers
from app.logging.logger import configure_logging, get_logger


def create_app(settings: Settings | None = None) -> FastAPI:
    """
    Build and configure the FastAPI application.

    Args:
        settings: Optional Settings override (primarily for tests).

    Returns:
        FastAPI: Configured FastAPI application instance.
    """
    app_settings = settings or get_settings()
    configure_logging(log_level=app_settings.log_level, log_format=app_settings.log_format)

    logger = get_logger(__name__)
    logger.info(
        "Initializing %s in %s environment",
        app_settings.app_name,
        app_settings.app_env,
    )

    application = FastAPI(
        title=app_settings.app_name,
        version="0.1.0",
        description="AI data pipeline investigation and controlled recovery platform.",
        debug=app_settings.debug,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=app_settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(application)
    application.include_router(health_router)
    application.include_router(auth_router)
    application.include_router(workspaces_router)

    return application


app = create_app()
