
import logging

import requests
from fastapi import APIRouter
from fastapi.responses import JSONResponse

from config import settings
from database import get_connection


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1",
    tags=["Health"]
)


@router.get("/health")
def health_check():
    """
    Check whether the FastAPI backend process is running.
    This endpoint does not check external dependencies.
    """

    return {
        "application": "LocalAI FinTech Assistant",
        "status": "UP",
        "message": "FastAPI backend is running successfully."
    }


def check_database():
    """
    Check PostgreSQL connectivity using a lightweight query.
    """

    try:
        with get_connection() as connection:
            connection.execute("SELECT 1")

        return "UP"

    except Exception as exc:
        logger.warning(
            "Database readiness check failed | error_type=%s",
            type(exc).__name__
        )
        return "DOWN"


def check_ollama():
    """
    Check Ollama availability without generating a model response.
    """

    try:
        tags_url = settings.ollama_url.rsplit("/", 1)[0] + "/tags"

        response = requests.get(
            tags_url,
            timeout=(2, 3)
        )

        response.raise_for_status()

        return "UP"

    except requests.RequestException as exc:
        logger.warning(
            "Ollama readiness check failed | error_type=%s",
            type(exc).__name__
        )
        return "DOWN"


@router.get("/ready")
def readiness_check():
    """
    Check whether the application and its required dependencies
    are ready to handle requests.
    """

    dependencies = {
        "database": check_database(),
        "ollama": check_ollama()
    }

    all_dependencies_up = all(
        status == "UP"
        for status in dependencies.values()
    )

    status = "READY" if all_dependencies_up else "NOT_READY"

    response = {
        "application": "LocalAI FinTech Assistant",
        "status": status,
        "dependencies": dependencies
    }

    status_code = 200 if all_dependencies_up else 503

    return JSONResponse(
        content=response,
        status_code=status_code
    )
