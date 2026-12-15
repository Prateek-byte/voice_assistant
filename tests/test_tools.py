import ast
import importlib
import inspect
import json
from pathlib import Path
from unittest.mock import Mock

import pytest

from dobby.agent.approval import SENSITIVE_TOOLS
from dobby.tools import ALL_TOOLS


def test_original_tool_contracts_preserved():
    expected = json.loads((Path(__file__).parent / "fixtures/tool_contracts.json").read_text())
    actual = {}
    for tool in ALL_TOOLS:
        signature = inspect.signature(tool.func)
        actual[tool.name] = [
            {
                "name": name,
                "annotation": parameter.annotation,
                "default": None
                if parameter.default is inspect.Parameter.empty
                else repr(parameter.default),
                "required": parameter.default is inspect.Parameter.empty,
            }
            for name, parameter in signature.parameters.items()
        ]
    assert len(ALL_TOOLS) == len(actual) == 99
    assert actual.keys() == expected.keys() | {"complete_task", "save_note", "schedule_reminder"}
    assert {name: actual[name] for name in expected} == expected
    assert SENSITIVE_TOOLS <= actual.keys()


@pytest.mark.parametrize("tool", ALL_TOOLS, ids=lambda tool: tool.name)
def test_tool_delegates_without_missing_imports(tool, monkeypatch):
    # Patch every direct service dependency before invoking the adapter. This
    # exercises all tool imports and argument wiring without touching Windows.
    source = ast.parse(inspect.getsource(tool.func))
    mocks = []
    for node in ast.walk(source):
        if isinstance(node, ast.Import):
            for alias in node.names:
                module = importlib.import_module(alias.name)
                for name, member in inspect.getmembers(module, inspect.isfunction):
                    if member.__module__ == module.__name__:
                        stub = Mock(return_value=None)
                        monkeypatch.setattr(module, name, stub)
                        mocks.append(stub)
        elif isinstance(node, ast.ImportFrom) and (node.module or "").startswith("dobby."):
            module = importlib.import_module(node.module)
            for alias in node.names:
                member = getattr(module, alias.name)
                if inspect.ismodule(member):
                    for name, function in inspect.getmembers(member, inspect.isfunction):
                        if function.__module__ == member.__name__:
                            stub = Mock(return_value=None)
                            monkeypatch.setattr(member, name, stub)
                            mocks.append(stub)
                elif inspect.isfunction(member):
                    stub = Mock(return_value=None)
                    monkeypatch.setattr(module, alias.name, stub)
                    mocks.append(stub)
                elif alias.name in {"user_memory", "workflow_store"}:
                    for name in [
                        "add",
                        "search",
                        "get_all",
                        "delete",
                        "create",
                        "get_steps",
                        "list_all",
                    ]:
                        if hasattr(member, name):
                            stub = Mock(return_value=[] if name in {"search", "get_all"} else None)
                            monkeypatch.setattr(member, name, stub)
                            mocks.append(stub)
    args = {}
    for name, parameter in inspect.signature(tool.func).parameters.items():
        if parameter.default is not inspect.Parameter.empty:
            continue
        args[name] = (
            1
            if parameter.annotation == "int"
            else ["step"]
            if parameter.annotation == "list[str]"
            else "example"
        )
    tool.invoke(args)
    assert any(stub.called for stub in mocks)
