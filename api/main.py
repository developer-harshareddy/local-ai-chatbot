
import logging

from fastapi import FastAPI

from config import Settings, settings
from api.routes import health, chat
from api.logging_config import configure_logging
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from api.request_size_limit import RequestSizeLimitMiddleware
from api.rate_limiter import limiter

# Configure application-wide logging.
configure_logging(settings)

logger = logging.getLogger(__name__)


def create_app(app_settings: Settings) -> FastAPI:
    """
    Create a FastAPI application using the supplied settings.
    """

    application = FastAPI(
        title="LocalAI FinTech Assistant API",
        description=(
            "REST API for the Agentic FinTech Assistant "
            "powered by Python, LangGraph, RAG and Ollama."
        ),
        version="1.0.0",

        debug=app_settings.debug,

        docs_url=(
            "/docs"
            if app_settings.api_docs_enabled
            else None
        ),

        redoc_url=(
            "/redoc"
            if app_settings.api_docs_enabled
            else None
        ),

        openapi_url=(
            "/openapi.json"
            if app_settings.api_docs_enabled
            else None
        )
    )
    # Enforce the maximum HTTP request body size.
    application.add_middleware(
        RequestSizeLimitMiddleware,
        max_request_body_bytes=app_settings.max_request_body_bytes
    )
    # Register rate limiting.
    application.state.limiter = limiter

    application.add_exception_handler(
        RateLimitExceeded,
        _rate_limit_exceeded_handler
    )

    # Register API routers.
    application.include_router(health.router)
    application.include_router(chat.router)

    logger.info(
        "FastAPI application created | environment=%s",
        app_settings.app_env
    )

    return application


# Create the default application instance.
logger.info(
    "Starting LocalAI FinTech Assistant API | environment=%s",
    settings.app_env
)

app = create_app(settings)
