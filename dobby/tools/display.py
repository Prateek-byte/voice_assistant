"""LangChain adapters for display capabilities."""

from __future__ import annotations

from langchain_core.tools import tool


@tool
def increase_brightness() -> str:
    """Increase screen brightness by 10%."""
    from dobby.capabilities import display

    display.increase_brightness()
    return "Brightness increased."


@tool
def decrease_brightness() -> str:
    """Decrease screen brightness by 10%."""
    from dobby.capabilities import display

    display.decrease_brightness()
    return "Brightness decreased."


@tool
def get_brightness() -> str:
    """Get the current screen brightness level."""
    from dobby.capabilities import display

    level = display.get_current_brightness()
    return f"Current brightness is {level}%."


@tool
def set_brightness_level(level: int) -> str:
    """Set screen brightness to a specific percentage.

    Args:
        level: Brightness percentage (0-100).
    """
    from dobby.capabilities import display

    display.set_brightness(level)
    return f"Brightness set to {level}%."


@tool
def change_wallpaper(image_path: str) -> str:
    """Change the desktop wallpaper to a specified image.

    Args:
        image_path: Full file path to the wallpaper image.
    """
    from dobby.capabilities import display

    display.change_wallpaper(image_path)
    return "Wallpaper changed."
