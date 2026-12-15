"""Keep all regression checks offline and away from personal data/hardware."""

import os
import tempfile
from pathlib import Path
from queue import Queue
from threading import Event

import pytest

_test_data = tempfile.TemporaryDirectory(prefix="dobby-tests-")
os.environ["DOBBY_ENV_FILE"] = str(Path(_test_data.name) / "absent.env")
os.environ["DOBBY_DATA_DIR"] = _test_data.name
os.environ["GEMINI_API_KEY"] = ""
os.environ["OPENAI_API_KEY"] = ""
os.environ["ANTHROPIC_API_KEY"] = ""
os.environ["CLAUDE_API_KEY"] = ""
os.environ["AI_PROVIDER"] = "openai"
os.environ["OPENAI_MODEL"] = "gpt-4o-mini"
os.environ["AI_MAX_TOKENS"] = "1024"


@pytest.fixture(autouse=True)
def isolate_runtime(monkeypatch):
    from dobby.audio import speech
    from dobby.runtime import runtime

    for name in (
        "stop_event",
        "cancel_event",
        "busy_event",
        "approval_pending",
        "voice_enabled",
        "speech_enabled",
    ):
        monkeypatch.setattr(runtime, name, Event())
    monkeypatch.setattr(runtime, "command_queue", Queue())
    monkeypatch.setattr(runtime, "approval_queue", Queue())
    monkeypatch.setattr(runtime, "ui_callback", lambda *_: None)
    monkeypatch.setattr(speech, "speak", lambda *_: None)
    monkeypatch.setattr(speech, "listen_command", lambda **_: "")
    yield
    runtime.stop_event.clear()
