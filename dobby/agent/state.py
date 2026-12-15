"""
Shared state definition for the Dobby LangGraph agent.
All nodes in the graph read/write to this state.
"""

from __future__ import annotations

from typing import Annotated

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict


class AgentState(TypedDict):
    """State that flows through every node in the Dobby agent graph.

    Attributes:
        messages: Full conversation history (LangChain messages).
                  Uses add_messages reducer so new messages are appended.
        user_input: The raw voice command string from the current turn.
        response: The final text that should be spoken back to the user.
        needs_confirmation: Flag set by the supervisor when a sensitive
                            tool is about to be invoked.
        pending_tool_call: Serialised tool-call dict awaiting human approval.
        cancelled_tool_ids: Calls the user denied in a mixed tool batch.
        error_count: Number of consecutive tool errors (for retry logic).
        plan: The step-by-step plan for complex tasks (set by planner).
    """

    messages: Annotated[list[BaseMessage], add_messages]
    user_input: str
    response: str
    needs_confirmation: bool
    pending_tool_call: dict | None
    cancelled_tool_ids: list[str]
    error_count: int
    plan: str
    tool_rounds: int
