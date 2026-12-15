"""LangChain adapters for workflows capabilities."""

from __future__ import annotations

from langchain_core.tools import tool


@tool
def create_workflow(name: str, steps: list[str]) -> str:
    """Create a reusable workflow macro with a name and list of steps.
    Each step is a natural language command that will be executed in order.

    Args:
        name: Name for the workflow (e.g. 'morning routine', 'coding setup').
        steps: List of commands to execute (e.g. ['open Chrome', 'daily briefing', 'read tasks']).
    """
    from dobby.memory.workflows import workflow_store

    return workflow_store.create(name, steps)


@tool
def run_workflow(name: str) -> str:
    """Execute a saved workflow macro by name. Runs all steps sequentially.

    Args:
        name: Name of the workflow to run.
    """
    from dobby.audio.speech import speak
    from dobby.memory.workflows import workflow_store

    steps = workflow_store.get_steps(name)
    if steps is None:
        return f"No workflow found named '{name}'. Use list_workflows to see available ones."
    speak(f"Running workflow '{name}' with {len(steps)} steps.")
    # Return steps as instructions for the supervisor to execute sequentially.
    step_list = "\n".join(f"  Step {i + 1}: {s}" for i, s in enumerate(steps))
    return (
        f"Workflow '{name}' has these steps:\n{step_list}\n\n"
        "Please execute each step now by calling the appropriate tools in order."
    )


@tool
def list_workflows() -> str:
    """List all saved workflow macros."""
    from dobby.memory.workflows import workflow_store

    return workflow_store.list_all()


@tool
def delete_workflow(name: str) -> str:
    """Delete a saved workflow macro.

    Args:
        name: Name of the workflow to delete.
    """
    from dobby.memory.workflows import workflow_store

    return workflow_store.delete(name)
