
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

    # Stop immediately if the agent encountered an error.
    if state.get("workflow_status") == "error":
        return "end"

    last_message = state["messages"][-1]

    tool_calls = last_message.get("tool_calls", [])

    if not tool_calls:
        return "end"

    if state.get("tool_calls_count", 0) >= MAX_TOOL_CALLS:
        return "limit"

    return "tools"


# --------------------------------------------------
# TOOL LIMIT NODE
# --------------------------------------------------

def tool_limit_node(state: AgentState):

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


# Register nodes
builder.add_node("agent", agent_node)

builder.add_node("tools", tool_node)

builder.add_node("tool_limit", tool_limit_node)


# Define the starting point
builder.add_edge(START, "agent")


# Conditional routing from agent
builder.add_conditional_edges(
    "agent",
    route_after_agent,
    {
        "tools": "tools",
        "end": END,
        "limit": "tool_limit"
    }
)


# After tool execution, return to agent
builder.add_edge("tools", "agent")


# Stop after tool limit
builder.add_edge("tool_limit", END)


# Compile the graph
fintech_agent = builder.compile()


logger.info("FinTech LangGraph workflow compiled successfully.")
