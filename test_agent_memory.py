
from agent.agent_runner import run_fintech_agent


def test_agent_remembers_previous_account_context():
    conversation_history = []

    # Turn 1: Identify the account.
    first_result = run_fintech_agent(
        question="Get account details for ACC1001",
        conversation_history=conversation_history
    )

    conversation_history = first_result["history"]

    assert first_result["tool_calls_count"] == 1
    assert "ACC1001" in first_result["answer"]

    # Turn 2: Follow-up without repeating the account ID.
    second_result = run_fintech_agent(
        question="What is its available balance?",
        conversation_history=conversation_history
    )

    conversation_history = second_result["history"]

    assert "45,000.00" in second_result["answer"]
    assert second_result["workflow_status"] == "completed"

    # Turn 3: Ask another follow-up using the same context.
    third_result = run_fintech_agent(
        question="What type of account is it?",
        conversation_history=conversation_history
    )

    conversation_history = third_result["history"]

    assert "SAVINGS" in third_result["answer"].upper()
    assert third_result["workflow_status"] == "completed"

    # Verify conversation history.
    assert len(conversation_history) == 6
    assert conversation_history[-1]["role"] == "assistant"
    assert conversation_history[-2]["role"] == "user"
