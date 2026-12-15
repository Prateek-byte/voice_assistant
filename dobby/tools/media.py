"""LangChain adapters for media capabilities."""

from __future__ import annotations

from langchain_core.tools import tool


@tool
def play_pause_media() -> str:
    """Toggle play/pause for the currently active media player."""
    from dobby.capabilities import media

    media.play_pause_media()
    return "Toggled media play/pause."


@tool
def next_track() -> str:
    """Skip to the next track in the media player."""
    from dobby.capabilities import media

    media.next_track()
    return "Skipped to next track."


@tool
def previous_track() -> str:
    """Go back to the previous track in the media player."""
    from dobby.capabilities import media

    media.prev_track()
    return "Went back to previous track."


@tool
def sing_a_song() -> str:
    """Play a random song from a curated YouTube playlist."""
    from dobby.capabilities import media

    media.sing_a_song()
    return "Playing a song on YouTube."


@tool
def volume_up() -> str:
    """Increase the system volume by one step."""
    from dobby.capabilities import media

    media.volume_up()
    return "Volume increased."


@tool
def volume_down() -> str:
    """Decrease the system volume by one step."""
    from dobby.capabilities import media

    media.volume_down()
    return "Volume decreased."


@tool
def mute_volume() -> str:
    """Mute the system volume."""
    from dobby.capabilities import media

    media.mute_volume()
    return "Volume muted."


@tool
def unmute_volume() -> str:
    """Unmute the system volume."""
    from dobby.capabilities import media

    media.unmute_volume()
    return "Volume unmuted."


@tool
def volume_full() -> str:
    """Set the system volume to maximum (100%)."""
    from dobby.capabilities import media

    media.volume_full()
    return "Volume set to maximum."


@tool
def volume_empty() -> str:
    """Set the system volume to zero (0%)."""
    from dobby.capabilities import media

    media.volume_empty()
    return "Volume set to zero."
