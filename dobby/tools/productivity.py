"""LangChain adapters for productivity capabilities."""

from __future__ import annotations

from langchain_core.tools import tool


@tool
def take_note() -> str:
    """Take a voice note and save it to a file. Will ask the user what to note down."""
    from dobby.capabilities import productivity

    productivity.take_note()
    return "Note taken and saved."


@tool
def set_reminder() -> str:
    """Set a timed reminder. Will ask the user for the reminder text and time."""
    from dobby.capabilities import productivity

    productivity.set_reminder()
    return "Reminder set."


@tool
def add_task(task_name: str) -> str:
    """Add a task to the to-do list.

    Args:
        task_name: Description of the task to add.
    """
    import dobby.capabilities.todos as todo

    return todo.add_task(task_name)


@tool
def remove_task(task_name: str) -> str:
    """Remove a task from the to-do list.

    Args:
        task_name: Description of the task to remove.
    """
    import dobby.capabilities.todos as todo

    return todo.remove_task(task_name)


@tool
def read_tasks() -> str:
    """Read all pending tasks from the to-do list aloud."""
    import dobby.capabilities.todos as todo

    return todo.read_tasks()


@tool
def complete_task(task_name: str) -> str:
    """Mark an existing task complete without deleting it. task_name is its description."""
    from dobby.capabilities.todos import set_task_completed

    return set_task_completed(task_name)


@tool
def schedule_reminder(reminder_text: str, minutes: int) -> str:
    """Remind the user after 1 to 10080 minutes. Works only while Dobby stays open.

    Provide the reminder text and delay directly; no microphone follow-up is needed.
    """
    from dobby.capabilities.workspace import schedule_reminder

    return schedule_reminder(reminder_text, minutes)


@tool
def clear_tasks() -> str:
    """Clear all tasks from the to-do list."""
    import dobby.capabilities.todos as todo

    todo.clear_tasks()
    return "Cleared the to-do list."


@tool
def daily_briefing() -> str:
    """Deliver a daily briefing with time, weather, tasks, and news headlines."""
    import dobby.capabilities.briefing as briefing
    from dobby.capabilities import windows

    briefing.daily_briefing()
    windows.refresh_pc()
    return "Delivered daily briefing."


@tool
def write_on_notepad() -> str:
    """Open Notepad and start dictating text via voice. The user speaks and text is typed into Notepad."""
    from dobby.capabilities import productivity

    productivity.write_on_notepad()
    return "Finished writing on Notepad."
