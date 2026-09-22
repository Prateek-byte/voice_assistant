"""
Long-Term Persistent Memory for Dobby Voice Assistant.

Stores user preferences, learned facts, and habits in a local JSON file.
Persists across sessions so Dobby remembers the user over time.

The LLM is given tools to explicitly save and recall facts. All stored
facts are also injected into the system prompt so the LLM always has
background context about the user.
"""

from __future__ import annotations

import json
import os
import datetime
from typing import Optional

import sys
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from config import BASE_DIR


MEMORY_FILE = BASE_DIR / "user_memory.json"


class UserMemoryStore:
    """Persistent key-value store for user facts and preferences."""

    def __init__(self, filepath=MEMORY_FILE):
        self.filepath = filepath
        self.memories: list[dict] = []
        self._load()

    def _load(self):
        """Load memories from disk."""
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    self.memories = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.memories = []
        else:
            self.memories = []

    def _save(self):
        """Persist memories to disk."""
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump(self.memories, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[MEMORY ERROR] Failed to save: {e}")

    def add(self, fact: str, category: str = "general") -> str:
        """Store a new fact/preference.

        Args:
            fact: The fact or preference to remember.
            category: Category for organization (e.g., 'preference', 'personal', 'general').

        Returns:
            Confirmation message.
        """
        entry = {
            "fact": fact,
            "category": category,
            "timestamp": datetime.datetime.now().isoformat(),
        }
        # Avoid exact duplicates.
        for existing in self.memories:
            if existing["fact"].lower() == fact.lower():
                existing["timestamp"] = entry["timestamp"]
                self._save()
                return f"Updated existing memory: '{fact}'"

        self.memories.append(entry)
        self._save()
        return f"Remembered: '{fact}'"

    def search(self, query: str) -> list[dict]:
        """Search memories by keyword.

        Args:
            query: Search term to look for in stored facts.

        Returns:
            List of matching memory entries.
        """
        query_lower = query.lower()
        results = []
        for mem in self.memories:
            if query_lower in mem["fact"].lower() or query_lower in mem.get("category", "").lower():
                results.append(mem)
        return results

    def get_all(self) -> list[dict]:
        """Return all stored memories."""
        return self.memories.copy()

    def delete(self, fact_substring: str) -> str:
        """Delete a memory by matching substring.

        Args:
            fact_substring: Part of the fact to match for deletion.

        Returns:
            Confirmation or not-found message.
        """
        original_count = len(self.memories)
        self.memories = [
            m for m in self.memories
            if fact_substring.lower() not in m["fact"].lower()
        ]
        if len(self.memories) < original_count:
            self._save()
            return f"Forgot memory matching '{fact_substring}'."
        return f"No memory found matching '{fact_substring}'."

    def get_context_string(self) -> str:
        """Format all memories as a string suitable for injection into the system prompt."""
        if not self.memories:
            return ""

        lines = ["USER MEMORIES (things you know about this user):"]
        for mem in self.memories:
            lines.append(f"  - [{mem.get('category', 'general')}] {mem['fact']}")
        return "\n".join(lines)

    def clear(self) -> str:
        """Clear all memories."""
        self.memories = []
        self._save()
        return "All memories cleared."


# Global singleton.
user_memory = UserMemoryStore()
