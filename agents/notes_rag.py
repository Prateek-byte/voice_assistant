"""
RAG (Retrieval-Augmented Generation) over User's Notes for Dobby.

Searches through saved notes and to-do items to answer questions
like "What did I note down about the meeting?" or "Find notes from
last week."
"""

from __future__ import annotations

import os
import datetime

import sys
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from config import NOTES_FOLDER, TODO_FILE


def _load_all_notes() -> list[dict]:
    """Load all notes from the Notes folder.

    Returns:
        List of dicts with 'filename', 'content', 'created_at' keys.
    """
    notes = []
    if not os.path.exists(NOTES_FOLDER):
        return notes

    for filename in os.listdir(NOTES_FOLDER):
        filepath = os.path.join(NOTES_FOLDER, filename)
        if os.path.isfile(filepath) and filename.endswith(".txt"):
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read()

                # Extract timestamp from filename (format: note_YYYYMMDD_HHMMSS.txt)
                created_at = None
                try:
                    parts = filename.replace("note_", "").replace(".txt", "")
                    created_at = datetime.datetime.strptime(parts, "%Y%m%d_%H%M%S")
                except (ValueError, IndexError):
                    stat = os.stat(filepath)
                    created_at = datetime.datetime.fromtimestamp(stat.st_ctime)

                notes.append({
                    "filename": filename,
                    "filepath": filepath,
                    "content": content.strip(),
                    "created_at": created_at,
                })
            except Exception as e:
                print(f"[RAG ERROR] Reading {filename}: {e}")

    # Sort by creation date (newest first).
    notes.sort(key=lambda n: n["created_at"] or datetime.datetime.min, reverse=True)
    return notes


def search_notes_by_keyword(query: str) -> str:
    """Search through all saved notes for a keyword/phrase.

    Args:
        query: The keyword or phrase to search for.

    Returns:
        A formatted string of matching notes with content and dates.
    """
    notes = _load_all_notes()

    if not notes:
        return "You don't have any saved notes yet."

    query_lower = query.lower()
    matches = []

    for note in notes:
        if query_lower in note["content"].lower():
            matches.append(note)

    if not matches:
        return f"No notes found matching '{query}'. You have {len(notes)} notes total."

    result_lines = [f"Found {len(matches)} note(s) matching '{query}':"]
    for i, note in enumerate(matches[:5], 1):  # Limit to 5 results
        date_str = note["created_at"].strftime("%B %d, %Y at %I:%M %p") if note["created_at"] else "Unknown date"
        content_preview = note["content"][:200]
        if len(note["content"]) > 200:
            content_preview += "..."
        result_lines.append(f"\nNote {i} ({date_str}):\n{content_preview}")

    return "\n".join(result_lines)


def search_notes_by_date(days_back: int = 7) -> str:
    """Find notes created within a specified number of days.

    Args:
        days_back: How many days back to search (default: 7 = last week).

    Returns:
        A formatted string of recent notes.
    """
    notes = _load_all_notes()

    if not notes:
        return "You don't have any saved notes yet."

    cutoff = datetime.datetime.now() - datetime.timedelta(days=days_back)
    recent = [
        n for n in notes
        if n["created_at"] and n["created_at"] >= cutoff
    ]

    if not recent:
        return f"No notes found from the last {days_back} days. Your most recent note is from {notes[0]['created_at'].strftime('%B %d, %Y') if notes else 'never'}."

    result_lines = [f"Found {len(recent)} note(s) from the last {days_back} days:"]
    for i, note in enumerate(recent[:5], 1):
        date_str = note["created_at"].strftime("%B %d, %Y at %I:%M %p")
        content_preview = note["content"][:200]
        if len(note["content"]) > 200:
            content_preview += "..."
        result_lines.append(f"\nNote {i} ({date_str}):\n{content_preview}")

    return "\n".join(result_lines)


def get_all_notes_summary() -> str:
    """Get a summary of all saved notes (count, date range).

    Returns:
        A summary string.
    """
    notes = _load_all_notes()

    if not notes:
        return "You don't have any saved notes."

    oldest = notes[-1]["created_at"]
    newest = notes[0]["created_at"]

    return (
        f"You have {len(notes)} saved note(s). "
        f"Oldest: {oldest.strftime('%B %d, %Y') if oldest else 'Unknown'}. "
        f"Newest: {newest.strftime('%B %d, %Y') if newest else 'Unknown'}."
    )


def search_todos_by_keyword(query: str) -> str:
    """Search through the to-do list for a keyword.

    Args:
        query: Keyword to search for in tasks.

    Returns:
        Matching tasks.
    """
    import json

    if not os.path.exists(TODO_FILE):
        return "Your to-do list is empty."

    try:
        with open(TODO_FILE, "r", encoding="utf-8") as f:
            tasks = json.load(f)
    except Exception:
        return "Couldn't read the to-do list."

    query_lower = query.lower()
    matches = [t for t in tasks if query_lower in t.get("task", "").lower()]

    if not matches:
        return f"No tasks found matching '{query}'."

    result_lines = [f"Found {len(matches)} task(s) matching '{query}':"]
    for t in matches:
        status = "✓ Done" if t.get("completed") else "○ Pending"
        result_lines.append(f"  {status}: {t['task']}")

    return "\n".join(result_lines)
