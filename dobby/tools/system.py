"""LangChain adapters for system capabilities."""

from __future__ import annotations

from langchain_core.tools import tool


@tool
def get_battery_level() -> str:
    """Check and report the current battery level."""
    from dobby.capabilities import system

    system.get_battery_level()
    return "Reported battery level."


@tool
def get_cpu_usage() -> str:
    """Check and report current CPU usage percentage."""
    from dobby.capabilities import system

    system.get_cpu_usage()
    return "Reported CPU usage."


@tool
def get_memory_usage() -> str:
    """Check and report current RAM/memory usage."""
    from dobby.capabilities import system

    system.get_memory_usage()
    return "Reported memory usage."


@tool
def get_disk_usage() -> str:
    """Check and report current disk usage."""
    from dobby.capabilities import system

    system.get_disk_usage()
    return "Reported disk usage."


@tool
def get_network_usage() -> str:
    """Check and report network data usage (bytes sent/received)."""
    from dobby.capabilities import system

    system.get_network_usage()
    return "Reported network usage."


@tool
def system_shutdown() -> str:
    """Shut down the computer. THIS IS A DESTRUCTIVE ACTION — requires confirmation."""
    from dobby.capabilities import system

    system.system_shutdown()
    return "System shutdown initiated."


@tool
def system_sleep() -> str:
    """Put the computer to sleep. Requires confirmation."""
    from dobby.capabilities import system

    system.system_sleep()
    return "System put to sleep."


@tool
def close_all_apps() -> str:
    """Force-close ALL running applications. THIS IS DESTRUCTIVE — requires confirmation."""
    from dobby.capabilities import system

    system.close_all_apps()
    return "All apps closed."


@tool
def empty_recycle_bin() -> str:
    """Permanently empty the Recycle Bin. Requires confirmation."""
    from dobby.capabilities import system

    system.empty_recycle_bin()
    return "Recycle Bin emptied."


@tool
def lock_pc() -> str:
    """Lock the computer. Requires confirmation."""
    from dobby.capabilities import system

    system.lock_pc()
    return "PC locked."


@tool
def close_current_window() -> str:
    """Close the currently active window (Alt+F4). Requires confirmation."""
    from dobby.capabilities import windows

    windows.close_current_window()
    return "Current window closed."


@tool
def toggle_wifi_on() -> str:
    """Enable Wi-Fi. Requires confirmation."""
    from dobby.capabilities import system

    system.toggle_wifi(enable=True)
    return "Wi-Fi enabled."


@tool
def toggle_wifi_off() -> str:
    """Disable Wi-Fi. THIS WILL DISCONNECT YOU — requires confirmation."""
    from dobby.capabilities import system

    system.toggle_wifi(enable=False)
    return "Wi-Fi disabled."
