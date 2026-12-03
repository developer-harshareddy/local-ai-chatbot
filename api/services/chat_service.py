
import logging
import time

from uuid import UUID

from agent.agent_runner import run_fintech_agent
from api.exceptions import SessionNotFoundError

from database import (
    create_session,
    save_agent_message,
    get_agent_messages
)

logger = logging.getLogger(__name__)


def process_chat(message: str, session_id: UUID | None = None):
    """
    Process a user message through the LangGraph FinTech agent.
    """

    start_time = time.perf_counter()

    # Create a new session when no session ID is supplied.
    if session_id is None:

        session_id = UUID(create_session())

        logger.info("New conversation session created")

    else:

        # Verify that the requested session exists.
        from database import get_connection

        with get_connection() as conn:

            session = conn.execute(
                """
                SELECT id
                FROM chat_sessions
                WHERE id = %s
                """,
                (session_id,)
            ).fetchone()

        if session is None:
            raise SessionNotFoundError(
                "Conversation session was not found."
            )

        logger.info("Existing conversation session validated")

    # Load previous conversation history.
    conversation_history = get_agent_messages(session_id)

    logger.info(
    "Conversation history loaded | message_count=%s",
    len(conversation_history)
    )

    # Execute LangGraph workflow.
    result = run_fintech_agent(
        question=message,
        conversation_history=conversation_history
    )

    # Persist user and assistant messages.
    save_agent_message(session_id, "user", message)

    save_agent_message(
        session_id,
        "assistant",
        result["answer"]
    )

    elapsed_time = time.perf_counter() - start_time

    logger.info(
        "FinTech workflow completed | "
        "workflow_status=%s | "
        "tool_calls_count=%s | "
        "duration_seconds=%.3f",
        result["workflow_status"],
        result["tool_calls_count"],
        elapsed_time
    )

    return {
        "session_id": session_id,
        "answer": result["answer"],
        "workflow_status": result["workflow_status"],
        "tool_calls_count": result["tool_calls_count"]
    }
