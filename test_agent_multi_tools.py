
from agent.agent_runner import run_fintech_agent


def test_agent_executes_multiple_financial_tools():
    question = (
        "Get account details and show recent "
        "transactions for ACC1001"
    )

    result = run_fintech_agent(question)

    execution_results = result["tool_execution_results"]

    expected_tools = {
        "get_account_summary",
        "get_recent_transactions"
    }

    actual_tools = {
        record["tool_name"]
        for record in execution_results
    }

    all_successful = all(
        record["status"] == "success"
        for record in execution_results
    )

    correct_account_ids = all(
        record["arguments"].get("account_id") == "ACC1001"
        for record in execution_results
    )

    assert len(execution_results) == 2
    assert actual_tools == expected_tools
    assert all_successful
    assert correct_account_ids
    assert result["workflow_status"] == "completed"
