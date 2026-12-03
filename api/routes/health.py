

from fastapi import APIRouter

router = APIRouter(
    prefix="/api/v1",
    tags=["Health"]
)


@router.get("/health")
def health_check():
    """
    Check whether the FastAPI backend is running.
    """

    return {
        "application": "LocalAI FinTech Assistant",
        "status": "UP",
        "message": "FastAPI backend is running successfully."
    }
