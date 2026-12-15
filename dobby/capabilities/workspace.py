"""Text-first workspace tools with explicit results and no microphone prompts."""

import re
import threading
from datetime import datetime
from uuid import uuid4

from dobby import config
from dobby.audio.speech import speak
from dobby.runtime import runtime


def save_note(title: str, content: str) -> str:
    if not title.strip() or not content.strip():
        raise ValueError("Both a title and note content are required.")
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", title).strip("-")[:60] or "note"
    config.NOTES_FOLDER.mkdir(parents=True, exist_ok=True)
    name = f"note_{datetime.now():%Y%m%d_%H%M%S}_{slug}_{uuid4().hex[:8]}.txt"
    path = config.NOTES_FOLDER / name
    # New files only: another note with the same title is never overwritten.
    with path.open("x", encoding="utf-8") as handle:
        handle.write(f"{title.strip()}\n\n{content.strip()}\n")
    return f"Saved note '{title.strip()}' to {path}"


def schedule_reminder(reminder_text: str, minutes: int) -> str:
    if not reminder_text.strip() or not 1 <= minutes <= 10080:
        raise ValueError("Provide reminder text and a delay between 1 and 10080 minutes.")

    def remind():
        if not runtime.stop_event.wait(minutes * 60):
            speak(f"Reminder: {reminder_text.strip()}")

    threading.Thread(target=remind, daemon=True, name="dobby-reminder").start()
    return f"Reminder set for {minutes} minutes: {reminder_text.strip()}. Keep Dobby open."
