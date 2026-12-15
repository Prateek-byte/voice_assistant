from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from dobby.agent import approval, graph, nodes
from dobby.agent.executor import ParallelToolNode
from dobby.runtime import runtime


@pytest.mark.parametrize(
    "answer", ["no", "deny", "yesterday", "maybe", "yes, no, cancel", "don't proceed", "not okay"]
)
def test_approval_rejects_denials_and_substrings(answer):
    assert not approval.is_affirmative_response(answer)


@pytest.mark.parametrize("answer", ["yes", "Yes please!", "approve", "okay", "go ahead", "do it"])
def test_approval_accepts_explicit_confirmation(answer):
    assert approval.is_affirmative_response(answer)


@pytest.mark.parametrize("approved", [False, True])
def test_gui_approval_uses_a_separate_channel(monkeypatch, approved):
    runtime.command_queue.put("yes, add a task")

    def respond(event, message):
        if event == "APPROVAL_REQUEST":
            runtime.submit_approval(approved)

    monkeypatch.setattr(runtime, "ui_callback", respond)
    assert approval.request_human_permission("test action", timeout=0.1) is approved
    assert runtime.command_queue.get_nowait() == "yes, add a task"
    assert not runtime.approval_pending.is_set()


def test_approval_timeout_and_shutdown_deny():
    assert not approval.request_human_permission("test action", timeout=0)
    runtime.stop_event.set()
    runtime.command_queue.put("yes")
    assert not approval.request_human_permission("test action", timeout=0.1)


def tool_call(name, call_id):
    return {"name": name, "args": {}, "id": call_id}


def test_executor_orders_results_and_isolates_failures():
    good = SimpleNamespace(name="good", invoke=Mock(return_value="done"))
    bad = SimpleNamespace(name="bad", invoke=Mock(side_effect=ValueError("broken")))
    result = ParallelToolNode([good, bad])(
        {
            "messages": [
                AIMessage(content="", tool_calls=[tool_call("good", "a"), tool_call("bad", "b")])
            ]
        }
    )
    assert [message.tool_call_id for message in result["messages"]] == ["a", "b"]
    assert result["messages"][0].content == "done"
    assert "failed:" in result["messages"][1].content
    good.invoke.assert_called_once()
    bad.invoke.assert_called_once()


def test_partial_scheduling_failure_never_replays_completed_actions(monkeypatch):
    from concurrent.futures import Future

    from dobby.agent import executor

    class FailingPool:
        def __init__(self, **_):
            self.submissions = 0

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

        def submit(self, function, call):
            self.submissions += 1
            if self.submissions == 2:
                raise RuntimeError("cannot schedule second call")
            future = Future()
            future.set_result(function(call))
            return future

    monkeypatch.setattr(executor, "ThreadPoolExecutor", FailingPool)
    first = SimpleNamespace(name="get_cpu_usage", invoke=Mock(return_value="done"))
    second = SimpleNamespace(name="get_memory_usage", invoke=Mock())
    message = AIMessage(
        content="", tool_calls=[tool_call(first.name, "a"), tool_call(second.name, "b")]
    )
    result = ParallelToolNode([first, second])({"messages": [message]})
    first.invoke.assert_called_once()
    second.invoke.assert_not_called()
    assert "Error:" in result["messages"][1].content


@pytest.mark.parametrize("approved", [True, False])
def test_real_graph_mixed_approval_and_followup(monkeypatch, approved):
    safe = SimpleNamespace(name="safe", invoke=Mock(return_value="safe result"))
    sensitive = SimpleNamespace(name="system_shutdown", invoke=Mock(return_value="fake shutdown"))
    monkeypatch.setattr(graph, "ALL_TOOLS", [safe, sensitive])
    monkeypatch.setattr(approval, "request_human_permission", lambda _: approved)
    messages_seen = []
    responses = iter(
        [
            AIMessage(
                content="", tool_calls=[tool_call("safe", "a"), tool_call("system_shutdown", "b")]
            ),
            AIMessage(content="Finished"),
            AIMessage(content="Follow-up"),
        ]
    )

    def invoke(messages):
        messages_seen.append(messages)
        return next(responses)

    monkeypatch.setattr(nodes, "_create_llm", lambda: SimpleNamespace(invoke=invoke))
    compiled = graph.build_graph()
    assert graph.run_agent_turn(compiled, "do both") == "Finished"
    assert graph.run_agent_turn(compiled, "follow up") == "Follow-up"
    safe.invoke.assert_called_once()
    assert sensitive.invoke.call_count == int(approved)
    # Both original tool calls must have one result before another AI message.
    history = messages_seen[1]
    call_index = next(
        i for i, msg in enumerate(history) if isinstance(msg, AIMessage) and msg.tool_calls
    )
    results = history[call_index + 1 :]
    assert all(isinstance(msg, ToolMessage) for msg in results)
    assert [msg.tool_call_id for msg in results] == ["a", "b"]
    if not approved:
        assert "CANCELLED" in results[1].content
    assert sum(isinstance(msg, HumanMessage) for msg in messages_seen[-1]) == 2


def test_rejecting_only_sensitive_tools_ends_without_execution(monkeypatch):
    sensitive = SimpleNamespace(name="system_shutdown", invoke=Mock())
    monkeypatch.setattr(graph, "ALL_TOOLS", [sensitive])
    monkeypatch.setattr(approval, "request_human_permission", lambda _: False)
    response = AIMessage(content="", tool_calls=[tool_call("system_shutdown", "a")])
    monkeypatch.setattr(nodes, "_create_llm", lambda: SimpleNamespace(invoke=lambda _: response))
    assert "cancelled" in graph.run_agent_turn(graph.build_graph(), "shutdown")
    sensitive.invoke.assert_not_called()


def test_stop_music_is_not_an_exit_command(monkeypatch):
    from dobby import app

    monkeypatch.setattr(app, "speak", lambda *_: None)
    run = Mock(return_value="done")
    monkeypatch.setattr(graph, "run_agent_turn", run)
    app.process_command("stop music", object())
    run.assert_called_once()
    assert not runtime.stop_event.is_set()
    app.process_command("quit", object())
    assert runtime.stop_event.is_set()
