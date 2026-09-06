"""
Smart To-Do List module for Dobby Voice Assistant.
Handles adding, removing, and reading tasks from a local JSON file.
"""

import json
import os
from config import TODO_FILE
from common import speak

def _load_tasks():
    if not os.path.exists(TODO_FILE):
        return []
    try:
        with open(TODO_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def _save_tasks(tasks):
    try:
        with open(TODO_FILE, "w", encoding="utf-8") as f:
            json.dump(tasks, f, indent=4)
    except Exception as e:
        speak("I had trouble saving your task list.")
        print(f"[DOBBY ERROR] Saving todo: {e}")

def add_task(task_name):
    tasks = _load_tasks()
    tasks.append({"task": task_name, "completed": False})
    _save_tasks(tasks)
    speak(f"Added {task_name} to your to-do list.")

def remove_task(task_name):
    tasks = _load_tasks()
    original_count = len(tasks)
    tasks = [t for t in tasks if t["task"].lower() != task_name.lower()]
    
    if len(tasks) < original_count:
        _save_tasks(tasks)
        speak(f"Removed {task_name} from your list.")
    else:
        speak(f"I couldn't find {task_name} on your list.")

def read_tasks():
    tasks = _load_tasks()
    pending = [t for t in tasks if not t.get("completed", False)]
    
    if not pending:
        speak("Your to-do list is empty. Great job!")
        return
    
    speak(f"You have {len(pending)} tasks on your list.")
    for i, t in enumerate(pending, 1):
        speak(f"Task {i}: {t['task']}")

def clear_tasks():
    _save_tasks([])
    speak("Your to-do list has been cleared.")

def get_task_summary():
    """Returns a string summary of tasks for the daily briefing or GUI."""
    tasks = _load_tasks()
    pending = [t for t in tasks if not t.get("completed", False)]
    if not pending:
        return "You have no tasks on your list for today."
    
    summary = f"You have {len(pending)} pending tasks. "
    task_names = [t["task"] for t in pending[:3]] # Max 3 in briefing
    summary += "They include: " + ", ".join(task_names)
    
    if len(pending) > 3:
        summary += f", and {len(pending) - 3} more."
        
    return summary
