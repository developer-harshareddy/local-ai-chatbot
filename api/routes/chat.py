
import logging

from fastapi import APIRouter, HTTPException

from api.schemas import ChatRequest, ChatResponse
from api.services.chat_service import process_chat
from api.exceptions import SessionNotFoundError


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1",
    tags=["Chat"]
)


@router.post(
    "/chat",
    response_model=ChatResponse
)
def chat(request: ChatRequest):
    """
    Submit a message to the Agentic FinTech Assistant.
    """

    logger.info("Chat request received")

    try:

        result = process_chat(
            message=request.message,
            session_id=request.session_id
        )

        logger.info(
            "Chat request completed | "
            "session_id=%s | "
            "workflow_status=%s | "
            "tool_calls_count=%s",
            result["session_id"],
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

    except Exception:

        logger.exception(
            "Unexpected error while processing chat request"
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to process the chat request."
        )
