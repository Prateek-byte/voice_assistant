"""Supervisor, approval and recovery nodes."""

from functools import lru_cache

from langchain_core.messages import AIMessage, SystemMessage, ToolMessage

from dobby.agent.prompts import _build_system_prompt
from dobby.agent.state import AgentState
from dobby.integrations.llm import get_chat_model
from dobby.runtime import runtime
from dobby.tools import ALL_TOOLS

MAX_ERROR_RETRIES = 2
MAX_TOOL_ROUNDS = 8


@lru_cache(maxsize=1)
def _create_llm():
    return get_chat_model().bind_tools(ALL_TOOLS)


def supervisor_node(state: AgentState) -> dict:
    """The brain of the agent — uses the LLM to decide what to do.

    Enhanced with:
      - Long-term memory injection into system prompt
      - Context summarization for long conversations
      - Error-aware re-planning (knows about previous failures)
    """
    if runtime.cancel_event.is_set() or runtime.stop_event.is_set():
        return {"messages": [AIMessage(content="Stopped. Completed actions have been kept.")]}
    if state.get("tool_rounds", 0) >= MAX_TOOL_ROUNDS:
        return {
            "messages": [
                AIMessage(
                    content="I reached the step limit for this request. "
                    "Completed actions have been kept. Tell me which remaining step to work on next."
                )
            ]
        }
    runtime.emit("STATE", "Thinking through your request")
    llm = _create_llm()

    messages = list(state["messages"])

    # Summarize if conversation is getting too long.
    try:
        from dobby.agent.summarizer import summarize_messages

        messages = summarize_messages(messages)
    except Exception:
        pass  # Summarizer failed, use full history.

    # Build dynamic system prompt with user memory.
    system_prompt = _build_system_prompt()

    # Inject/update system prompt.
    if messages and isinstance(messages[0], SystemMessage):
        messages[0] = SystemMessage(content=system_prompt)
    else:
        messages.insert(0, SystemMessage(content=system_prompt))

    # Retry with exponential backoff on rate-limit errors.
    for _attempt in range(3):
        try:
            response = llm.invoke(messages)
            if runtime.cancel_event.is_set() or runtime.stop_event.is_set():
                return {
                    "messages": [AIMessage(content="Stopped. Completed actions have been kept.")]
                }
            return {
                "messages": [response],
                "tool_rounds": state.get("tool_rounds", 0) + int(bool(response.tool_calls)),
            }
        except Exception as _exc:
            if ("429" in str(_exc) or "RESOURCE_EXHAUSTED" in str(_exc)) and _attempt < 2:
                if "insufficient_quota" in str(_exc):
                    raise
                wait = 2 ** (_attempt + 1)
                runtime.emit("STATE", f"Provider busy. Retrying in {wait}s")
                if runtime.cancel_event.wait(wait) or runtime.stop_event.is_set():
                    return {"messages": [AIMessage(content="Stopped.")]}
            else:
                raise


def error_handler_node(state: AgentState) -> dict:
    """Handles tool execution errors by feeding them back to the supervisor.

    Checks the last tool messages for errors. If found, increments the
    error counter and lets the supervisor know so it can try an alternative.
    """
    messages = state["messages"]
    error_count = state.get("error_count", 0)

    # Check recent ToolMessages for errors.
    errors_found = []
    for msg in reversed(messages):
        if isinstance(msg, ToolMessage):
            if "failed:" in msg.content or "Error:" in msg.content:
                errors_found.append(msg.content)
        elif isinstance(msg, AIMessage):
            break  # Stop at the last AI message.

    if errors_found and error_count < MAX_ERROR_RETRIES:
        # Add a hint message for the supervisor.
        error_summary = "; ".join(errors_found[:2])
        hint = AIMessage(
            content=f"A tool failed: {error_summary}. "
            f"Let me try an alternative approach. (Retry {error_count + 1}/{MAX_ERROR_RETRIES})"
        )
        return {
            "messages": [hint],
            "error_count": error_count + 1,
        }

    if errors_found:
        return {
            "error_count": 0,
            "messages": [
                AIMessage(
                    content="I couldn't finish the action after retrying. "
                    + "; ".join(errors_found[:2])
                )
            ],
        }
    # No errors — reset counter.
    return {"error_count": 0}


def human_approval_node(state: AgentState) -> dict:
    """Intercepts critical/sensitive tool calls and asks the user for confirmation.

    Supports Voice, GUI buttons, GUI text entry, and Terminal confirmation.
    If confirmed, the tool call proceeds to tool_executor.
    If denied or timed out, the sensitive action is cancelled.
    """
    from dobby.agent.approval import (
        SENSITIVE_TOOLS,
        format_critical_decision,
        request_human_permission,
    )
    from dobby.audio.speech import speak

    last_message = state["messages"][-1]
    if not hasattr(last_message, "tool_calls") or not last_message.tool_calls:
        return {"needs_confirmation": False, "pending_tool_call": None}

    # Find the sensitive tool call(s).
    sensitive_calls = [tc for tc in last_message.tool_calls if tc["name"] in SENSITIVE_TOOLS]
    safe_calls = [tc for tc in last_message.tool_calls if tc["name"] not in SENSITIVE_TOOLS]

    if not sensitive_calls:
        return {"needs_confirmation": False, "pending_tool_call": None}

    # Format human-readable descriptions of all pending critical decisions
    descriptions = [format_critical_decision(tc["name"], tc.get("args")) for tc in sensitive_calls]
    action_text = ", and ".join(descriptions)

    # Ask the user for permission across Voice, GUI, and Console
    is_approved = request_human_permission(action_text)

    if is_approved:
        speak("Permission granted. Proceeding with execution.")
        return {
            "needs_confirmation": False,
            "pending_tool_call": None,
            "cancelled_tool_ids": [],
        }
    else:
        speak("Action cancelled. Permission was not granted.")

        # Remove the sensitive tool calls by creating cancellation ToolMessages.
        cancel_messages = []
        for tc in sensitive_calls:
            desc = format_critical_decision(tc["name"], tc.get("args"))
            cancel_messages.append(
                ToolMessage(
                    content=f"Action '{tc['name']}' ({desc}) was CANCELLED by the user. Do not re-attempt.",
                    tool_call_id=tc["id"],
                )
            )

        if safe_calls:
            # Keep the original AI message. The executor returns one result per
            # original call, including cancellations, before the next AI turn.
            return {
                "cancelled_tool_ids": [tc["id"] for tc in sensitive_calls],
                "needs_confirmation": False,
                "pending_tool_call": None,
            }
        else:
            cancel_summary = f"Action cancelled: permission was not granted to {action_text}."
            cancel_messages.append(AIMessage(content=cancel_summary))
            return {
                "messages": cancel_messages,
                "needs_confirmation": False,
                "pending_tool_call": None,
                "response": cancel_summary,
            }
