"""LangChain adapters for capture capabilities."""

from __future__ import annotations

from langchain_core.tools import tool


@tool
def take_screenshot() -> str:
    """Take a screenshot of the current screen and copy it to clipboard."""
    from dobby.capabilities import capture

    capture.take_screenshot()
    return "Screenshot taken and saved."


@tool
def open_camera() -> str:
    """Open the webcam camera. User can say 'take photo' to capture or 'quit camera' to exit."""
    from dobby.capabilities import capture

    capture.open_camera()
    return "Camera session ended."


@tool
def analyze_screen(question: str = "Describe what you see on the screen.") -> str:
    """Take a screenshot and analyze what's on the user's screen using AI vision.
    Use when the user asks 'what's on my screen?', 'what app is open?',
    'read the error message', 'describe my screen'.

    Args:
        question: The specific question to answer about the screen content.
    """
    from dobby.capabilities.vision import analyze_screen as _analyze

    return _analyze(question)


@tool
def read_screen_text() -> str:
    """Take a screenshot and extract all readable text from the screen using AI vision.
    Use when the user asks 'read my screen', 'what text is on screen', 'read the error'."""
    from dobby.capabilities.vision import read_screen_text as _read

    return _read()
