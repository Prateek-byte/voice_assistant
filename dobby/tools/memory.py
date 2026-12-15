"""LangChain adapters for memory capabilities."""

from __future__ import annotations

from langchain_core.tools import tool


@tool
def save_memory(fact: str, category: str = "general") -> str:
    """Remember a fact or preference about the user for future sessions.
    Use this when the user says things like 'remember that...', 'my favorite... is...',
    'I prefer...', 'I always want...', 'note that...'.

    Args:
        fact: The fact or preference to remember (e.g. 'User's favorite browser is Brave').
        category: Category — 'preference', 'personal', 'habit', or 'general'.
    """
    from dobby.memory.user import user_memory

    result = user_memory.add(fact, category)
    return result


@tool
def recall_memory(query: str) -> str:
    """Search through stored memories/preferences about the user.
    Use this when you need to recall something the user told you to remember,
    or when the user asks 'do you remember...', 'what's my favorite...'.

    Args:
        query: Keyword to search for in stored memories.
    """
    from dobby.memory.user import user_memory

    results = user_memory.search(query)
    if not results:
        return f"I don't have any stored memories matching '{query}'."
    lines = [f"Found {len(results)} memory(ies):"]
    for mem in results:
        lines.append(f"  - [{mem.get('category', 'general')}] {mem['fact']}")
    return "\n".join(lines)


@tool
def list_all_memories() -> str:
    """List all stored memories and preferences about the user."""
    from dobby.memory.user import user_memory

    memories = user_memory.get_all()
    if not memories:
        return "I don't have any stored memories yet."
    lines = [f"You have {len(memories)} stored memory(ies):"]
    for mem in memories:
        lines.append(f"  - [{mem.get('category', 'general')}] {mem['fact']}")
    return "\n".join(lines)


@tool
def forget_memory(fact_substring: str) -> str:
    """Forget/delete a stored memory matching the given text.

    Args:
        fact_substring: Part of the memory text to match for deletion.
    """
    from dobby.memory.user import user_memory

    return user_memory.delete(fact_substring)
