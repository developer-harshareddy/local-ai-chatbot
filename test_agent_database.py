
import pytest

from database import (
    create_session,
    save_agent_message,
    get_agent_messages,
    delete_session
)


def test_agent_messages_persist_and_validate_roles():
    # Create a temporary conversation.
    session_id = create_session()

    try:
        # Save user and assistant messages.
        save_agent_message(
            session_id,
            "user",
            "Get account details for ACC1001"
        )

        save_agent_message(
            session_id,
            "assistant",
            "Account type: SAVINGS. Available balance: INR 45000."
        )

        # Retrieve conversation.
        messages = get_agent_messages(session_id)

        # Verify persistence.
        assert len(messages) == 2

        assert messages[0]["role"] == "user"
        assert messages[1]["role"] == "assistant"

        assert "ACC1001" in messages[0]["content"]
        assert "45000" in messages[1]["content"]

        # Verify invalid roles are rejected.
        with pytest.raises(ValueError):
            save_agent_message(
                session_id,
                "system",
                "Invalid message"
            )

    finally:
        # Always remove the temporary conversation.
        delete_session(session_id)
