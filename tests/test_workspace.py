"""Behavior checks for text-first tools, cancellation, and truthful results."""

import threading
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from langchain_core.messages import AIMessage

from dobby import app, config
from dobby.agent import graph, nodes
from dobby.agent.executor import ParallelToolNode
from dobby.audio import speech
from dobby.capabilities import todos, workspace
from dobby.runtime import runtime


def call(name, call_id):
    return {"name": name, "args": {}, "id": call_id}


def test_spoken_tool_results_are_given_to_model(monkeypatch):
    # Restore the real emitter, with speech disabled, for this tool boundary check.
    import importlib

    importlib.reload(speech)
    monkeypatch.setattr(speech, "_get_engine", Mock(side_effect=AssertionError("No audio")))

    def measure(_):
        speech.speak("CPU usage is 23 percent.")
        return "Reported CPU usage."

    tool = SimpleNamespace(name="get_cpu_usage", invoke=measure)
    result = ParallelToolNode([tool])(
        {"messages": [AIMessage(content="", tool_calls=[call(tool.name, "a")])]}
    )
    assert result["messages"][0].content == "CPU usage is 23 percent."
    speech._get_engine.assert_not_called()


def test_desktop_actions_execute_in_order_and_can_stop_between_steps():
    order = []

    def first(_):
        order.append("opened")
        runtime.cancel_event.set()
        return "Opened"

    second = Mock(side_effect=lambda _: order.append("typed"))
    tools = [
        SimpleNamespace(name="open_notepad", invoke=first),
        SimpleNamespace(name="write", invoke=second),
    ]
    results = ParallelToolNode(tools)(
        {
            "messages": [
                AIMessage(content="", tool_calls=[call("open_notepad", "a"), call("write", "b")])
            ]
        }
    )
    assert order == ["opened"]
    second.assert_not_called()
    assert "CANCELLED" in results["messages"][1].content
    assert [item.tool_call_id for item in results["messages"]] == ["a", "b"]


def test_cancel_during_model_request_prevents_tool_execution(monkeypatch):
    tool = SimpleNamespace(name="open_notepad", invoke=Mock())
    monkeypatch.setattr(graph, "ALL_TOOLS", [tool])

    def respond(_):
        runtime.cancel_event.set()
        return AIMessage(content="", tool_calls=[call(tool.name, "a")])

    monkeypatch.setattr(nodes, "_create_llm", lambda: SimpleNamespace(invoke=respond))
    assert "Stopped" in graph.run_agent_turn(graph.build_graph(), "open notepad")
    tool.invoke.assert_not_called()


def test_mutating_tools_do_not_share_worker_threads():
    thread_ids = []

    def execute(_):
        thread_ids.append(threading.get_ident())
        return "done"

    tools = [SimpleNamespace(name=name, invoke=execute) for name in ("open_chrome", "switch_tab")]
    ParallelToolNode(tools)(
        {"messages": [AIMessage(content="", tool_calls=[call(t.name, t.name) for t in tools])]}
    )
    assert thread_ids == [threading.get_ident(), threading.get_ident()]


def test_legacy_voice_tools_never_start_microphone_in_desktop_chat():
    tool = SimpleNamespace(name="take_note", invoke=Mock())
    result = ParallelToolNode([tool])(
        {"messages": [AIMessage(content="", tool_calls=[call("take_note", "a")])]}
    )
    tool.invoke.assert_not_called()
    assert "save_note" in result["messages"][0].content


def test_desktop_loop_processes_typed_requests_without_listening(monkeypatch):
    listen = Mock(side_effect=AssertionError("Should not use microphone"))
    monkeypatch.setattr(app, "listen_command", listen)
    processed = []

    def process(command, _):
        processed.append(command)
        runtime.stop_event.set()

    monkeypatch.setattr(app, "process_command", process)
    runtime.command_queue.put("Help plan my day")
    app._run(object())
    assert processed == ["Help plan my day"]
    listen.assert_not_called()


def test_command_answers_are_never_hidden_by_a_prefix(monkeypatch):
    from dobby.memory.session import memory

    run = Mock(return_value="Created a draft below.\nHere is the full answer.")
    monkeypatch.setattr(graph, "run_agent_turn", run)
    speak = Mock()
    monkeypatch.setattr(app, "speak", speak)
    app.process_command("write a draft", object())
    speak.assert_called_once_with(run.return_value)
    assert memory.history[-1]["response"] == run.return_value
    assert not runtime.busy_event.is_set()


@pytest.mark.parametrize("command", ["wake up", "go to sleep"])
def test_local_commands_release_desktop_busy_state(command, monkeypatch):
    monkeypatch.setattr(app, "speak", lambda *_: None)
    runtime.busy_event.set()
    app.process_command(command, object())
    assert not runtime.busy_event.is_set()


def test_saved_notes_are_unique_and_stay_in_notes_directory(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "NOTES_FOLDER", tmp_path / "notes")
    workspace.save_note("../../outside", "First content")
    workspace.save_note("../../outside", "Second content")
    notes = list(config.NOTES_FOLDER.glob("*.txt"))
    assert len(notes) == 2
    assert {note.read_text().splitlines()[-1] for note in notes} == {
        "First content",
        "Second content",
    }
    assert all(note.parent == config.NOTES_FOLDER for note in notes)


def test_task_completion_is_persistent_and_reversible(tmp_path, monkeypatch):
    monkeypatch.setattr(todos, "TODO_FILE", tmp_path / "tasks.json")
    monkeypatch.setattr(todos, "speak", lambda *_: None)
    todos.add_task("Review project")
    todos.add_task("review project")
    assert len(todos._load_tasks()) == 1
    todos.set_task_completed("Review project")
    assert todos._load_tasks()[0]["completed"]
    todos.set_task_completed("Review project", False)
    assert todos._load_tasks()[0]["completed"] is False
    assert "Review project" in todos.read_tasks()


def test_failed_task_write_cannot_report_success(monkeypatch):
    monkeypatch.setattr(todos, "_load_tasks", lambda: [])
    monkeypatch.setattr(todos, "save_json", Mock(side_effect=OSError("disk full")))
    speak = Mock()
    monkeypatch.setattr(todos, "speak", speak)
    with pytest.raises(OSError):
        todos.add_task("Important task")
    speak.assert_not_called()


@pytest.mark.parametrize("minutes", [0, -1, 10081])
def test_invalid_reminders_do_not_start_threads(monkeypatch, minutes):
    start = Mock()
    monkeypatch.setattr(workspace.threading, "Thread", start)
    with pytest.raises(ValueError):
        workspace.schedule_reminder("Stand up", minutes)
    start.assert_not_called()


def test_reminder_worker_delivers_or_stops_with_application(monkeypatch):
    worker = Mock()
    constructor = Mock(return_value=worker)
    monkeypatch.setattr(workspace.threading, "Thread", constructor)
    speak = Mock()
    monkeypatch.setattr(workspace, "speak", speak)
    assert "Keep Dobby open" in workspace.schedule_reminder("Stand up", 5)
    worker.start.assert_called_once()
    target = constructor.call_args.kwargs["target"]
    wait = Mock(return_value=False)
    monkeypatch.setattr(runtime.stop_event, "wait", wait)
    target()
    wait.assert_called_once_with(300)
    speak.assert_called_once_with("Reminder: Stand up")
    speak.reset_mock()
    wait.return_value = True
    target()
    speak.assert_not_called()


def test_repeated_tool_calls_hit_a_bounded_step_limit(monkeypatch):
    tool = SimpleNamespace(name="read_tasks", invoke=Mock(return_value="Task A"))
    monkeypatch.setattr(graph, "ALL_TOOLS", [tool])
    model = Mock()
    model.invoke.side_effect = lambda _: AIMessage(
        content="", tool_calls=[call(tool.name, str(model.invoke.call_count))]
    )
    monkeypatch.setattr(nodes, "_create_llm", lambda: model)
    monkeypatch.setattr("dobby.agent.summarizer.summarize_messages", lambda messages: messages)
    answer = graph.run_agent_turn(graph.build_graph(), "keep checking")
    assert "step limit" in answer
    assert tool.invoke.call_count == nodes.MAX_TOOL_ROUNDS


def test_failed_tools_end_with_a_visible_explanation(monkeypatch):
    tool = SimpleNamespace(name="read_tasks", invoke=Mock(side_effect=OSError("file unavailable")))
    monkeypatch.setattr(graph, "ALL_TOOLS", [tool])
    model = Mock()
    model.invoke.side_effect = lambda _: AIMessage(
        content="", tool_calls=[call(tool.name, str(model.invoke.call_count))]
    )
    monkeypatch.setattr(nodes, "_create_llm", lambda: model)
    answer = graph.run_agent_turn(graph.build_graph(), "read tasks")
    assert "couldn't finish" in answer
    assert "file unavailable" in answer
    assert tool.invoke.call_count == nodes.MAX_ERROR_RETRIES + 1
