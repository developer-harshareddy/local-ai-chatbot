
from database import (
    create_session,
    save_message,
    get_messages,
    list_sessions,
    delete_session
)


def test_database_session_crud():
    session_id = create_session()

    try:
        # Create and save messages.
        save_message(
            session_id,
            "user",
            "Hello, remember this test."
        )

        save_message(
            session_id,
            "assistant",
            "I can retrieve this from PostgreSQL."
        )

        # Retrieve conversation history.
        history = get_messages(session_id)

        assert len(history) == 2
        assert history[0]["role"] == "user"
        assert history[1]["role"] == "assistant"
        assert history[0]["content"] == "Hello, remember this test."

        # Verify that the session exists.
        sessions = list_sessions()

        assert any(
            str(row["id"]) == session_id
            for row in sessions
        )

    finally:
        # Clean up the test session.
        delete_session(session_id)

    # Verify deletion.
    sessions_after_delete = list_sessions()

    assert all(
        str(row["id"]) != session_id
        for row in sessions_after_delete
    )
