"""LangChain adapters for applications capabilities."""

from __future__ import annotations

from langchain_core.tools import tool


@tool
def open_chrome() -> str:
    """Open the Google Chrome web browser."""
    from dobby.capabilities import applications

    applications.open_chrome()
    return "Opened Google Chrome."


@tool
def open_brave() -> str:
    """Open the Brave web browser."""
    from dobby.capabilities import applications

    applications.open_brave()
    return "Opened Brave browser."


@tool
def open_file_manager() -> str:
    """Open Windows File Explorer."""
    from dobby.capabilities import applications

    applications.open_file_manager()
    return "Opened File Explorer."


@tool
def open_youtube() -> str:
    """Open YouTube in the default browser."""
    from dobby.capabilities import applications

    applications.open_youtube()
    return "Opened YouTube."


@tool
def open_whatsapp() -> str:
    """Open WhatsApp (desktop app or web)."""
    from dobby.capabilities import applications

    applications.open_whatsapp()
    return "Opened WhatsApp."


@tool
def open_calculator() -> str:
    """Open the Windows Calculator app."""
    from dobby.capabilities import applications

    applications.open_calculator()
    return "Opened Calculator."


@tool
def open_notepad() -> str:
    """Open the Notepad text editor."""
    from dobby.capabilities import applications

    applications.open_notepad()
    return "Opened Notepad."


@tool
def open_task_manager() -> str:
    """Open Windows Task Manager."""
    from dobby.capabilities import applications

    applications.open_task_manager()
    return "Opened Task Manager."


@tool
def open_settings() -> str:
    """Open Windows Settings."""
    from dobby.capabilities import applications

    applications.open_settings()
    return "Opened Windows Settings."


@tool
def open_vs_code() -> str:
    """Open Visual Studio Code (VS Code) editor."""
    from dobby.capabilities import applications

    applications.open_vs_code()
    return "Opened VS Code."


@tool
def open_command_prompt() -> str:
    """Open the Windows Command Prompt (cmd)."""
    from dobby.capabilities import applications

    applications.open_command_prompt()
    return "Opened Command Prompt."


@tool
def open_powershell() -> str:
    """Open Windows PowerShell."""
    from dobby.capabilities import applications

    applications.open_powershell()
    return "Opened PowerShell."


@tool
def open_control_panel() -> str:
    """Open the Windows Control Panel."""
    from dobby.capabilities import applications

    applications.open_control_panel()
    return "Opened Control Panel."


@tool
def open_device_manager() -> str:
    """Open the Windows Device Manager."""
    from dobby.capabilities import applications

    applications.open_device_manager()
    return "Opened Device Manager."


@tool
def open_display_settings() -> str:
    """Open Windows Display Settings."""
    from dobby.capabilities import applications

    applications.open_display_settings()
    return "Opened Display Settings."


@tool
def open_bluetooth_settings() -> str:
    """Open Windows Bluetooth Settings."""
    from dobby.capabilities import applications

    applications.open_bluetooth_settings()
    return "Opened Bluetooth Settings."


@tool
def open_ms_paint() -> str:
    """Open Microsoft Paint."""
    from dobby.capabilities import applications

    applications.open_ms_paint()
    return "Opened MS Paint."


@tool
def smart_launch_app(app_name: str) -> str:
    """Search for and launch any Windows application by name.
    Use this when the user asks to open an app that doesn't have a dedicated tool.

    Args:
        app_name: The name of the application to find and launch.
    """
    from dobby.capabilities import applications

    found = applications.smart_launch_app(app_name)
    if found:
        return f"Launched {app_name}."
    return f"Could not find an application named '{app_name}'."
