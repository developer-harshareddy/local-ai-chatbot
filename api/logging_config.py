
import json
import logging
from datetime import datetime, timezone


class JSONFormatter(logging.Formatter):
    """
    Format application logs as structured JSON.
    """

    def format(self, record):
        log_entry = {
            "timestamp": datetime.fromtimestamp(
                record.created,
                tz=timezone.utc
            ).isoformat(timespec="milliseconds").replace(
                "+00:00", "Z"
            ),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage()
        }

        if record.exc_info:
            log_entry["exception"] = self.formatException(
                record.exc_info
            )

        return json.dumps(log_entry, ensure_ascii=False)


def configure_logging(app_settings):
    """
    Configure application-wide structured logging.
    """

    log_level = (
        logging.DEBUG
        if app_settings.debug
        else logging.INFO
    )

    root_logger = logging.getLogger()

    # Configure a JSON console handler only when needed.
    if not root_logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(JSONFormatter())
        root_logger.addHandler(handler)

    # Update existing handlers to use the JSON formatter.
    for handler in root_logger.handlers:
        handler.setFormatter(JSONFormatter())

    root_logger.setLevel(log_level)

    # Keep Uvicorn logs consistent with application logs.
    for logger_name in (
        "uvicorn",
        "uvicorn.error",
        "uvicorn.access"
    ):
        uvicorn_logger = logging.getLogger(logger_name)
        uvicorn_logger.handlers.clear()
        uvicorn_logger.propagate = True
        uvicorn_logger.setLevel(log_level)