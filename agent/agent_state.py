
from typing import Annotated, Any, TypedDict
import operator


class AgentState(TypedDict):

    # Conversation messages are appended as the graph executes.
    messages: Annotated[list[dict[str, Any]], operator.add]

    # Total tool-call attempts during this workflow,
    # including blocked requests.
    tool_calls_count: int

    # Most recent result returned by a Python tool.
    last_tool_result: dict[str, Any] | list[Any] | None

    # Execution details for every tool request.
    tool_execution_results: Annotated[
        list[dict[str, Any]],
        operator.add
    ]

    # Current workflow status.
    workflow_status: str
