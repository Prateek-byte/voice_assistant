"""
Smart Context Summarizer for Dobby Voice Assistant.

When conversation history grows beyond a threshold, older messages are
automatically summarized by the LLM into a compact summary. This keeps
the context window efficient while preserving important information.
"""

from __future__ import annotations

from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
)

from dobby.integrations.llm import get_chat_model, response_text

# Maximum messages before triggering summarization.
MAX_MESSAGES_BEFORE_SUMMARY = 20

# How many recent messages to keep verbatim (the rest get summarized).
KEEP_RECENT_COUNT = 6


def summarize_messages(messages: list[BaseMessage]) -> list[BaseMessage]:
    """Summarize older messages if the conversation is too long.

    Keeps the system prompt (first message) and the most recent messages
    intact. Everything in between is replaced with a summary.

    Args:
        messages: Full list of conversation messages.

    Returns:
        Potentially shortened list of messages with older ones summarized.
    """
    # Don't summarize short conversations.
    if len(messages) <= MAX_MESSAGES_BEFORE_SUMMARY:
        return messages

    # Separate: system prompt | old messages | recent messages
    system_msgs = []
    other_msgs = []

    for msg in messages:
        if isinstance(msg, SystemMessage):
            system_msgs.append(msg)
        else:
            other_msgs.append(msg)

    if len(other_msgs) <= KEEP_RECENT_COUNT:
        return messages

    split_at = len(other_msgs) - KEEP_RECENT_COUNT
    # A retained tool result must include its original assistant tool call.
    # Cutting a parallel batch in half produces invalid OpenAI/Claude history.
    while split_at > 0 and isinstance(other_msgs[split_at], ToolMessage):
        split_at -= 1
    if split_at == 0:
        return messages

    old_msgs = other_msgs[:split_at]
    recent_msgs = other_msgs[split_at:]

    # Build a summary of old messages.
    summary_text = _generate_summary(old_msgs)

    # Create a summary message.
    summary_msg = SystemMessage(content=f"CONVERSATION SUMMARY (earlier messages):\n{summary_text}")

    return system_msgs + [summary_msg] + recent_msgs


def _generate_summary(messages: list[BaseMessage]) -> str:
    """Use the LLM to generate a concise summary of messages.

    Args:
        messages: The older messages to summarize.

    Returns:
        A concise summary string.
    """
    # Build a text representation of the messages.
    text_parts = []
    for msg in messages:
        if isinstance(msg, HumanMessage):
            text_parts.append(f"User: {msg.content}")
        elif isinstance(msg, AIMessage):
            if msg.content:
                text_parts.append(f"Dobby: {msg.content}")
            if hasattr(msg, "tool_calls") and msg.tool_calls:
                tool_names = [tc["name"] for tc in msg.tool_calls]
                text_parts.append(f"Dobby used tools: {', '.join(tool_names)}")
        elif isinstance(msg, ToolMessage):
            text_parts.append(f"Tool result: {msg.content[:100]}")

    conversation_text = "\n".join(text_parts)

    try:
        llm = get_chat_model()

        response = llm.invoke(
            [
                HumanMessage(
                    content=(
                        "Summarize the following conversation between a user and their "
                        "voice assistant Dobby. Keep important facts, user preferences, "
                        "and actions taken. Be concise (max 5 sentences).\n\n"
                        f"{conversation_text}"
                    )
                )
            ]
        )

        return response_text(response)

    except Exception as e:
        # Fallback: simple text summary without LLM.
        print(f"[SUMMARIZER] LLM summary failed: {e}")
        actions = []
        for msg in messages:
            if isinstance(msg, HumanMessage) and msg.content:
                actions.append(f"User said: '{msg.content[:50]}'")
        return "Earlier in the conversation: " + "; ".join(actions[-5:])
