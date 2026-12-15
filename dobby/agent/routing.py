"""Conditional graph transitions."""

from langchain_core.messages import AIMessage, ToolMessage

from dobby.agent.approval import SENSITIVE_TOOLS
from dobby.agent.nodes import MAX_ERROR_RETRIES
from dobby.agent.state import AgentState


def _has_tool_calls(state: AgentState) -> str:
    """Route after the supervisor: does the LLM want to call tools?"""
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        # Check if any are sensitive.
        tool_names = {tc["name"] for tc in last_message.tool_calls}
        if tool_names & SENSITIVE_TOOLS:
            return "needs_approval"
        return "call_tools"
    return "done"


def _after_approval(state: AgentState) -> str:
    """Route after human approval: should we still call tools?"""
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "call_tools"
    return "done"


def _after_tools(state: AgentState) -> str:
    """After tool execution, check for errors then route to supervisor."""
    messages = state["messages"]

    # Check if any tool messages indicate errors.
    for msg in reversed(messages):
        if isinstance(msg, ToolMessage):
            if "failed:" in msg.content or "Error:" in msg.content:
                return "handle_error"
        elif isinstance(msg, AIMessage):
            break

    return "supervisor"


def _after_error(state: AgentState) -> str:
    """After error handling, route back to supervisor for retry or end."""
    error_count = state.get("error_count", 0)
    if error_count > 0 and error_count <= MAX_ERROR_RETRIES:
        return "supervisor"  # Try again.
    return "done"  # Max retries exceeded.
