
import logging

from langgraph.graph import StateGraph, START, END

from agent.agent_state import AgentState
from agent.fintech_agent import (
    agent_node,
    tool_node
)
from agent.agent_limits import MAX_TOOL_CALLS

logger = logging.getLogger(__name__)


# --------------------------------------------------
# CONDITIONAL ROUTING
# --------------------------------------------------

def route_after_agent(state: AgentState):
    """Decide whether the agent should execute tools or finish."""

    # Stop immediately if the agent encountered an error.
    if state.get("workflow_status") == "error":
        return "end"

    last_message = state["messages"][-1]
    tool_calls = last_message.get("tool_calls", [])

    if not tool_calls:
        return "end"

    # Enforce the maximum tool-call limit.
    if state.get("tool_calls_count", 0) >= MAX_TOOL_CALLS:
        return "limit"

    return "tools"


def route_after_tools(state: AgentState):
    """Route deterministic requests to completion."""

    if state.get("workflow_status") == "error":
        return "end"

    if state.get("deterministic_tool_request", False):
        return "complete"

    # Preserve the existing LLM-driven tool-calling loop.
    return "agent"


# --------------------------------------------------
# COMPLETION NODES
# --------------------------------------------------

def deterministic_completion_node(state: AgentState):
    """Mark successfully executed deterministic requests complete."""

    return {
        "workflow_status": "completed"
    }


def tool_limit_node(state: AgentState):
    """Return a safe message when the tool-call limit is reached."""

    return {
        "messages": [
            {
                "role": "assistant",
                "content": (
                    "I reached the maximum allowed number "
                    "of tool calls for this request. "
                    "Please try a more specific question."
                )
            }
        ],
        "workflow_status": "completed"
    }


# --------------------------------------------------
# GRAPH CONSTRUCTION
# --------------------------------------------------

builder = StateGraph(AgentState)


# Register nodes.
builder.add_node("agent", agent_node)
builder.add_node("tools", tool_node)
builder.add_node("tool_limit", tool_limit_node)
builder.add_node(
    "deterministic_complete",
    deterministic_completion_node
)


# Starting point.
builder.add_edge(START, "agent")


# Routing after the agent node.
builder.add_conditional_edges(
    "agent",
    route_after_agent,
    {
        "tools": "tools",
        "end": END,
        "limit": "tool_limit"
    }
)


# Routing after tool execution.
builder.add_conditional_edges(
    "tools",
    route_after_tools,
    {
        "agent": "agent",
        "complete": "deterministic_complete",
        "end": END
    }
)


# Stop after deterministic completion or tool limit.
builder.add_edge("deterministic_complete", END)
builder.add_edge("tool_limit", END)


# Compile the workflow.
fintech_agent = builder.compile()

logger.info("FinTech LangGraph workflow compiled successfully.")
