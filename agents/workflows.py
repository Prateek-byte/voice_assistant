"""
Workflow Macros for Dobby Voice Assistant.

Allows users to define, save, and replay custom multi-step workflows.
Workflows are stored in a JSON file and can be triggered by name.

Example:
  User: "Create a workflow called morning routine: open Chrome, daily briefing, read tasks"
  User: "Run morning routine"  →  executes all 3 steps sequentially
"""

from __future__ import annotations

import json
import os
import datetime

import sys
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from config import BASE_DIR


WORKFLOWS_FILE = BASE_DIR / "workflows.json"


class WorkflowStore:
    """CRUD operations on user-defined workflow macros."""

    def __init__(self, filepath=WORKFLOWS_FILE):
        self.filepath = filepath
        self.workflows: dict[str, dict] = {}
        self._load()

    def _load(self):
        """Load workflows from disk."""
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    self.workflows = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.workflows = {}
        else:
            self.workflows = {}

    def _save(self):
        """Persist workflows to disk."""
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump(self.workflows, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[WORKFLOW ERROR] Failed to save: {e}")

    def create(self, name: str, steps: list[str]) -> str:
        """Create a new workflow.

        Args:
            name: Name of the workflow (e.g., 'morning routine').
            steps: List of natural language commands to execute in order.

        Returns:
            Confirmation message.
        """
        name_lower = name.lower().strip()
        self.workflows[name_lower] = {
            "name": name,
            "steps": steps,
            "created_at": datetime.datetime.now().isoformat(),
        }
        self._save()
        steps_text = ", ".join(f"'{s}'" for s in steps)
        return f"Created workflow '{name}' with {len(steps)} steps: {steps_text}"

    def get(self, name: str) -> dict | None:
        """Get a workflow by name.

        Args:
            name: Name of the workflow.

        Returns:
            Workflow dict or None if not found.
        """
        return self.workflows.get(name.lower().strip())

    def list_all(self) -> str:
        """List all saved workflows.

        Returns:
            A human-readable list of workflows.
        """
        if not self.workflows:
            return "You don't have any saved workflows yet."

        lines = [f"You have {len(self.workflows)} saved workflow(s):"]
        for key, wf in self.workflows.items():
            steps_preview = ", ".join(wf["steps"][:3])
            if len(wf["steps"]) > 3:
                steps_preview += f" (+{len(wf['steps']) - 3} more)"
            lines.append(f"  • {wf['name']}: {steps_preview}")
        return "\n".join(lines)

    def delete(self, name: str) -> str:
        """Delete a workflow by name.

        Args:
            name: Name of the workflow to delete.

        Returns:
            Confirmation or not-found message.
        """
        name_lower = name.lower().strip()
        if name_lower in self.workflows:
            del self.workflows[name_lower]
            self._save()
            return f"Deleted workflow '{name}'."
        return f"No workflow found named '{name}'."

    def get_steps(self, name: str) -> list[str] | None:
        """Get the steps of a workflow.

        Args:
            name: Name of the workflow.

        Returns:
            List of step commands, or None if not found.
        """
        wf = self.get(name)
        if wf:
            return wf["steps"]
        return None


# Global singleton.
workflow_store = WorkflowStore()
