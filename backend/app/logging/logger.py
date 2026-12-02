"""
Structured application logging using Python's standard logging module.

What:
    Configures root and application loggers to emit either structured JSON
    lines or readable console text.

Why:
    Software debugging requires consistent, parseable logs with timestamps,
    log levels, logger names, and contextual fields—without introducing
    heavy external observability dependencies in Phase 0.

How:
    Provides a custom JSONFormatter for structured output and a single
    configure_logging() setup function called at application startup.
"""

import json
import logging
import sys
from datetime import UTC, datetime
from typing import Any


class JSONLogFormatter(logging.Formatter):
    """Formats log records as single-line JSON objects."""

    def format(self, record: logging.LogRecord) -> str:
        """
        Serialize a LogRecord into a JSON string.

        Args:
            record: Standard Python logging record.

        Returns:
            str: Single-line JSON representation of the log entry.
        """
        payload: dict[str, Any] = {
            "timestamp": datetime.fromtimestamp(record.created, tz=UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)

        # Include optional extra context if attached to the record.
        extra_context = getattr(record, "context", None)
        if isinstance(extra_context, dict):
            payload["context"] = extra_context

        return json.dumps(payload, default=str)


def configure_logging(log_level: str = "INFO", log_format: str = "json") -> None:
    """
    Configure root logging handlers and formatting for the backend.

    Args:
        log_level: Minimum log level (e.g., "DEBUG", "INFO", "WARNING").
        log_format: Output format, either "json" or "text".
    """
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level.upper())

    # Remove existing handlers to prevent duplicate log lines on reload.
    for handler in list(root_logger.handlers):
        root_logger.removeHandler(handler)

    stream_handler = logging.StreamHandler(sys.stdout)
    if log_format == "json":
        stream_handler.setFormatter(JSONLogFormatter())
    else:
        stream_handler.setFormatter(
            logging.Formatter("%(asctime)s | %(levelname)-8s | %(name)s | %(message)s")
        )

    root_logger.addHandler(stream_handler)

    # Keep third-party framework noise aligned with our configured level.
    logging.getLogger("uvicorn.access").setLevel(log_level.upper())


def get_logger(name: str) -> logging.Logger:
    """
    Return a named logger for a backend module.

    Args:
        name: Module or component name (typically __name__).

    Returns:
        logging.Logger: Configured logger instance.
    """
    return logging.getLogger(name)
