
import logging

from fastapi import APIRouter, HTTPException, Request, Security

from api.rate_limiter import limiter
from config import settings

from api.schemas import ChatRequest, ChatResponse
from api.services.chat_service import process_chat
from api.exceptions import SessionNotFoundError
from api.security import verify_api_key

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1",
    tags=["Chat"]
)


@router.post(
    "/chat",
    response_model=ChatResponse
)
@limiter.limit(settings.chat_rate_limit)
def chat(
    request: Request,
    chat_request: ChatRequest,
    authenticated: bool = Security(verify_api_key)
):
    """
    Submit a message to the Agentic FinTech Assistant.
    """

    logger.info("Chat request received")

    try:

        result = process_chat(
            message=chat_request.message,
            session_id=chat_request.session_id
        )

        logger.info(
            "Chat request completed | "
            "workflow_status=%s | "
            "tool_calls_count=%s",
            result["workflow_status"],
            result["tool_calls_count"]
        )

        return ChatResponse(**result)

    except SessionNotFoundError as error:

        logger.warning(
            "Chat request rejected: requested session not found"
        )

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except Exception as error:

        logger.error(
            "Unexpected error while processing chat request | "
            "error_type=%s",
            type(error).__name__
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to process the chat request."
        )
