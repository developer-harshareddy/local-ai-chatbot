
import logging
from api.metrics import MetricsMiddleware, router as metrics_router
from contextlib import asynccontextmanager
from fastapi import FastAPI

from config import Settings, settings
from api.routes import health, chat
from api.logging_config import configure_logging
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from api.request_size_limit import RequestSizeLimitMiddleware
from api.rate_limiter import limiter
from fastapi.middleware.cors import CORSMiddleware
from api.security_headers import SecurityHeadersMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

# Configure application-wide logging.
configure_logging(settings)

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(application: FastAPI):
    """
    Manage application startup and shutdown events.
    """

    logger.info("Application startup complete")

    yield

    logger.info("Application shutdown complete")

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
        lifespan=lifespan,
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
    # Configure Cross-Origin Resource Sharing (CORS).
    application.add_middleware(
        CORSMiddleware,
        allow_origins=app_settings.cors_allowed_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=[
            "Content-Type",
            "X-API-Key"
        ]
    )
    # Add security headers to HTTP responses.
    application.add_middleware(
        SecurityHeadersMiddleware
    )
    # Validate incoming HTTP Host headers.
    application.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=app_settings.trusted_hosts
    )
    # Collect HTTP request counts and latency metrics.
    application.add_middleware(MetricsMiddleware)
    # Register rate limiting.
    application.state.limiter = limiter

    application.add_exception_handler(
        RateLimitExceeded,
        _rate_limit_exceeded_handler
    )

    # Register API routers.
    application.include_router(health.router)
    application.include_router(chat.router)
    application.include_router(metrics_router)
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
