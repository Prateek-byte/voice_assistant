"""LangChain adapters for notes capabilities."""

from __future__ import annotations

from langchain_core.tools import tool


@tool
def save_note(title: str, content: str) -> str:
    """Save a note from supplied text. Use this in chat instead of microphone-only take_note."""
    from dobby.capabilities.workspace import save_note

    return save_note(title, content)


@tool
def search_notes(query: str) -> str:
    """Search through saved notes for a keyword or phrase.
    Use when the user asks 'what did I note about...', 'find my notes about...',
    'do I have notes on...'.

    Args:
        query: Keyword or phrase to search for in saved notes.
    """
    from dobby.capabilities.notes_search import search_notes_by_keyword

    return search_notes_by_keyword(query)


@tool
def find_recent_notes(days_back: int = 7) -> str:
    """Find notes created within a recent time period.
    Use when the user asks 'notes from last week', 'recent notes', 'notes from yesterday'.

    Args:
        days_back: How many days back to search (default: 7 for last week).
    """
    from dobby.capabilities.notes_search import search_notes_by_date

    return search_notes_by_date(days_back)


@tool
def get_notes_summary() -> str:
    """Get a summary of all saved notes (total count and date range)."""
    from dobby.capabilities.notes_search import get_all_notes_summary

    return get_all_notes_summary()


@tool
def search_todos(query: str) -> str:
    """Search through the to-do list for tasks matching a keyword.

    Args:
        query: Keyword to search for in tasks.
    """
    from dobby.capabilities.notes_search import search_todos_by_keyword

    return search_todos_by_keyword(query)
