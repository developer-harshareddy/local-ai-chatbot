
from agent.intent_detector import detect_financial_intents


print("\n========== MULTI-INTENT DETECTOR TESTS ==========")

question = (
    "Get account details and show recent "
    "transactions for ACC1001"
)

intents = detect_financial_intents(question)

print("Question:", question)
print("Detected intents:", intents)

expected_tools = {
    "get_account_summary",
    "get_recent_transactions"
}

actual_tools = {
    intent["tool_name"]
    for intent in intents
}

assert actual_tools == expected_tools
assert len(intents) == 2

print("PASS: Both financial intents detected")

print("\nOVERALL RESULT: PASS")