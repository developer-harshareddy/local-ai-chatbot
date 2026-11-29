

from database import (
    create_session,
    save_agent_message,
    get_agent_messages,
    delete_session
)


print("\n========== AGENT DATABASE TEST ==========")

# Create a temporary conversation.
session_id = create_session()

print("Session created:", session_id)

try:

    # Save agent conversation.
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

    print("\nRetrieved agent messages:")

    for message in messages:
        print(message)

    # Validate persistence.
    assert len(messages) == 2

    assert messages[0]["role"] == "user"
    assert messages[1]["role"] == "assistant"

    assert "ACC1001" in messages[0]["content"]
    assert "45000" in messages[1]["content"]

    print("\nPASS: Agent messages saved and retrieved.")

    # Validate role protection.
    try:
        save_agent_message(
            session_id,
            "system",
            "Invalid message"
        )

        raise AssertionError("Invalid role was accepted.")

    except ValueError:
        print("PASS: Invalid message role rejected.")

finally:

    # Delete temporary conversation.
    delete_session(session_id)

print("\n========== TEST COMPLETED ==========")
