"""
Smart To-Do List module for Dobby Voice Assistant.
Handles adding, removing, and reading tasks from a local JSON file.
"""

import json
import os
from threading import RLock

from dobby.audio.speech import speak
from dobby.config import TODO_FILE
from dobby.storage import save_json

_tasks_lock = RLock()


def _load_tasks():
    if not os.path.exists(TODO_FILE):
        return []
    try:
        with open(TODO_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def _save_tasks(tasks):
    save_json(TODO_FILE, tasks)


def add_task(task_name):
    task_name = task_name.strip()
    if not task_name:
        raise ValueError("A task needs a description.")
    with _tasks_lock:
        tasks = _load_tasks()
        if any(
            t["task"].casefold() == task_name.casefold() and not t.get("completed") for t in tasks
        ):
            result = f"'{task_name}' is already on your task list."
        else:
            tasks.append({"task": task_name, "completed": False})
            _save_tasks(tasks)
            result = f"Added {task_name} to your to-do list."
    speak(result)
    return result


def set_task_completed(task_name: str, completed: bool = True) -> str:
    with _tasks_lock:
        tasks = _load_tasks()
        for task in tasks:
            if task["task"].casefold() == task_name.strip().casefold():
                task["completed"] = completed
                _save_tasks(tasks)
                result = f"Marked '{task['task']}' as {'complete' if completed else 'pending'}."
                speak(result)
                return result
    return f"No task found named '{task_name}'."


def remove_task(task_name):
    with _tasks_lock:
        tasks = _load_tasks()
        original_count = len(tasks)
        tasks = [t for t in tasks if t["task"].lower() != task_name.lower()]
        if len(tasks) < original_count:
            _save_tasks(tasks)
            result = f"Removed {task_name} from your list."
        else:
            result = f"I couldn't find {task_name} on your list."
    speak(result)
    return result


def read_tasks():
    tasks = _load_tasks()
    pending = [t for t in tasks if not t.get("completed", False)]

    if not pending:
        result = "Your to-do list is empty."
    else:
        result = "\n".join(f"{i}. {t['task']}" for i, t in enumerate(pending, 1))
    speak(result)
    return result


def clear_tasks():
    with _tasks_lock:
        _save_tasks([])
    speak("Your to-do list has been cleared.")


def get_task_summary():
    """Returns a string summary of tasks for the daily briefing or GUI."""
    tasks = _load_tasks()
    pending = [t for t in tasks if not t.get("completed", False)]
    if not pending:
        return "You have no tasks on your list for today."

    summary = f"You have {len(pending)} pending tasks. "
    task_names = [t["task"] for t in pending[:3]]  # Max 3 in briefing
    summary += "They include: " + ", ".join(task_names)

    if len(pending) > 3:
        summary += f", and {len(pending) - 3} more."

    return summary
