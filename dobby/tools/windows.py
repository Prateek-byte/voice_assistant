"""LangChain adapters for windows capabilities."""

from __future__ import annotations

from langchain_core.tools import tool


@tool
def switch_tab() -> str:
    """Switch to the next window/tab using Alt+Tab."""
    from dobby.capabilities import windows

    windows.switch_tab()
    return "Switched tab."


@tool
def maximize_window() -> str:
    """Maximize the currently active window."""
    from dobby.capabilities import windows

    windows.maximize_window()
    return "Window maximized."


@tool
def minimize_window() -> str:
    """Minimize the currently active window."""
    from dobby.capabilities import windows

    windows.minimize_window()
    return "Window minimized."


@tool
def start_coding() -> str:
    """Set up a split screen with Chrome (Codeforces) on the left and VS Code on the right for competitive programming."""
    from dobby.capabilities import windows

    windows.split_screen_setup()
    return "Coding environment set up with split screen."


@tool
def change_vs_code_folder() -> str:
    """Change the folder opened in VS Code. Will ask the user for the folder name."""
    from dobby.capabilities import windows

    windows.change_vs_code_folder()
    return "Changed VS Code folder."
