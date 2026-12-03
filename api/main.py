
import logging

from fastapi import FastAPI

from api.routes import health, chat
from api.logging_config import configure_logging


# Configure application-wide logging.
configure_logging()

logger = logging.getLogger(__name__)

logger.info("Starting LocalAI FinTech Assistant API")


app = FastAPI(
    title="LocalAI FinTech Assistant API",
    description=(
        "REST API for the Agentic FinTech Assistant "
        "powered by Python, LangGraph, RAG and Ollama."
    ),
    version="1.0.0"
)


# Register API routers.
app.include_router(health.router)
app.include_router(chat.router)

logger.info("API routers registered successfully")
