"""LangChain adapters for web capabilities."""

from __future__ import annotations

from langchain_core.tools import tool


@tool
def google_search(query: str) -> str:
    """Search Google for a query in the default browser.

    Args:
        query: The search query.
    """
    import dobby.capabilities.web as searching

    searching.google_search(query)
    return f"Searched Google for '{query}'."


@tool
def search_on_chrome(query: str) -> str:
    """Search Google using Chrome browser specifically.

    Args:
        query: The search query.
    """
    import dobby.capabilities.web as searching

    searching.search_on_chrome(query)
    return f"Searched on Chrome for '{query}'."


@tool
def search_youtube(query: str) -> str:
    """Search YouTube for a video using Chrome browser.

    Args:
        query: The search query.
    """
    import dobby.capabilities.web as searching

    searching.search_youtube_on_chrome(query)
    return f"Searched YouTube for '{query}'."


@tool
def wikipedia_search(topic: str) -> str:
    """Look up a topic on Wikipedia and read a summary.

    Args:
        topic: The topic to look up.
    """
    from dobby.capabilities import documents

    documents.wikipedia_summary(topic)
    return f"Read Wikipedia summary for '{topic}'."
