import ast
import importlib
import os
import pkgutil
import subprocess
import sys
from pathlib import Path

import pytest

import dobby


def test_all_modules_import_without_clients_or_hardware(monkeypatch):
    from dobby.integrations import gemini, llm

    def unexpected_client():
        raise AssertionError("Importing the package must not create a client")

    monkeypatch.setattr(gemini, "get_gemini_client", unexpected_client)
    monkeypatch.setattr(gemini, "get_chat_model", unexpected_client)
    monkeypatch.setattr(llm, "get_chat_model", unexpected_client)
    original_search_path = list(sys.path)
    for module in pkgutil.walk_packages(dobby.__path__, "dobby."):
        importlib.import_module(module.name)
    assert sys.path == original_search_path


def test_package_does_not_import_old_root_modules():
    obsolete = {
        "agents",
        "common",
        "config",
        "memory",
        "todo",
        "briefing",
        "creation",
        "fun",
        "faltu",
        "run_system",
        "system_core",
        "output",
        "searching",
        "chatting",
    }
    for path in Path(dobby.__file__).parent.rglob("*.py"):
        source = path.read_text(encoding="utf-8")
        # Only executable entry points may bootstrap a direct editor launch.
        if path not in {Path(dobby.__file__).parent / name for name in ("app.py", "__main__.py")}:
            assert "sys.path.insert" not in source, path
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.Import):
                assert not obsolete.intersection(
                    alias.name.split(".")[0] for alias in node.names
                ), path
            elif isinstance(node, ast.ImportFrom):
                assert (node.module or "").split(".")[0] not in obsolete, path


def test_module_help_does_not_start_assistant():
    result = subprocess.run(
        [sys.executable, "-m", "dobby", "--help"], capture_output=True, text=True, timeout=15
    )
    assert result.returncode == 0, result.stderr
    assert "--gui" in result.stdout


@pytest.mark.parametrize("entrypoint", ["__main__.py", "app.py"])
@pytest.mark.parametrize("gui", [False, True])
def test_direct_entrypoint_reaches_launch_from_another_directory(tmp_path, entrypoint, gui):
    package_dir = Path(dobby.__file__).resolve().parent
    target = package_dir / ("ui/gui.py" if gui else "app.py")
    # Stop as soon as the real launch function is reached, before hardware,
    # personal data, API clients, or a GUI are started.
    (tmp_path / "sitecustomize.py").write_text(
        "import sys\n"
        "from pathlib import Path\n"
        "def stop_before_launch(frame, event, arg):\n"
        "    if event == 'call' and frame.f_code.co_name == 'main':\n"
        f"        if Path(frame.f_code.co_filename).resolve() == Path({str(target)!r}):\n"
        "            sys.setprofile(None)\n"
        "            print('DOBBY_LAUNCH_REACHED')\n"
        "            raise SystemExit(0)\n"
        "sys.setprofile(stop_before_launch)\n",
        encoding="utf-8",
    )
    env = {**os.environ, "PYTHONPATH": str(tmp_path)}
    command = [sys.executable, "-u", str(package_dir / entrypoint)]
    if gui:
        command.append("--gui")
    result = subprocess.run(
        command, cwd=tmp_path, env=env, capture_output=True, text=True, timeout=20
    )
    assert result.returncode == 0, result.stderr
    assert "DOBBY_LAUNCH_REACHED" in result.stdout


def test_gui_worker_only_queues_events(monkeypatch):
    from queue import Queue
    from types import SimpleNamespace

    from dobby.ui import gui

    monkeypatch.setattr(gui.app, "main", lambda: None)
    # Deliberately provide no widgets: the background worker must not use them.
    window = SimpleNamespace(ui_queue=Queue())
    gui.DobbyGUI.run_dobby(window)
    assert window.ui_queue.get_nowait()[0] == "SYSTEM"
