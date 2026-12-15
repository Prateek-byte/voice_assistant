import json

import pytest

from dobby.memory.session import DobbyMemory
from dobby.memory.user import UserMemoryStore
from dobby.memory.workflows import WorkflowStore
from dobby.storage import initialize_data, save_json


def test_migration_preserves_originals_and_does_not_overwrite(tmp_path):
    legacy = tmp_path / "legacy"
    data = tmp_path / "data"
    legacy.mkdir()
    original = b'[{"task":"existing task","completed":false}]\r\n'
    (legacy / "todo.json").write_bytes(original)
    initialize_data(legacy, data)
    assert (legacy / "todo.json").read_bytes() == original
    assert (data / "todo.json").read_bytes() == original
    save_json(data / "todo.json", [{"task": "new task"}])
    initialize_data(legacy, data)
    assert json.loads((data / "todo.json").read_text())[0]["task"] == "new task"


def test_atomic_write_preserves_existing_file_on_failure(tmp_path, monkeypatch):
    path = tmp_path / "nested/data.json"
    save_json(path, ["old"])

    def fail(*_, **__):
        raise OSError("simulated disk failure")

    monkeypatch.setattr(json, "dump", fail)
    with pytest.raises(OSError):
        save_json(path, ["new"])
    assert json.loads(path.read_text()) == ["old"]
    assert list(path.parent.iterdir()) == [path]


def test_memory_round_trip_and_deduplication(tmp_path):
    path = tmp_path / "nested/memory.json"
    memory = UserMemoryStore(path)
    memory.add("Favorite browser is Brave", "preference")
    memory.add("favorite browser is brave", "preference")
    restored = UserMemoryStore(path)
    assert len(restored.get_all()) == 1
    assert restored.search("BRAVE")[0]["category"] == "preference"
    restored.delete("browser")
    assert UserMemoryStore(path).get_all() == []


def test_workflow_round_trip(tmp_path):
    path = tmp_path / "nested/workflows.json"
    WorkflowStore(path).create("Morning", ["tell time", "read tasks"])
    restored = WorkflowStore(path)
    assert restored.get_steps(" morning ") == ["tell time", "read tasks"]
    restored.delete("MORNING")
    assert WorkflowStore(path).get_steps("Morning") is None


def test_todo_round_trip_uses_configured_path(tmp_path, monkeypatch):
    from dobby.capabilities import todos

    monkeypatch.setattr(todos, "TODO_FILE", tmp_path / "nested/todo.json")
    monkeypatch.setattr(todos, "speak", lambda *_: None)
    todos.add_task("Review Dobby")
    assert "Review Dobby" in todos.get_task_summary()
    todos.remove_task("review dobby")
    assert todos._load_tasks() == []


def test_session_instances_are_independent_and_bounded():
    first, second = DobbyMemory(max_history=2), DobbyMemory()
    for command in ["one", "two", "three"]:
        first.add_interaction(command)
    assert first.get_last_command() == "three"
    assert len(first.history) == 2
    assert second.history == []
