"""Shared communication channels; no imports of the GUI or application loop."""

from dataclasses import dataclass, field
from queue import Queue
from threading import Event
from typing import Callable
from uuid import uuid4


def _enabled_event() -> Event:
    event = Event()
    event.set()
    return event


@dataclass
class RuntimeState:
    command_queue: Queue = field(default_factory=Queue)
    approval_queue: Queue = field(default_factory=Queue)
    stop_event: Event = field(default_factory=Event)
    cancel_event: Event = field(default_factory=Event)
    busy_event: Event = field(default_factory=Event)
    approval_pending: Event = field(default_factory=Event)
    voice_enabled: Event = field(default_factory=_enabled_event)
    speech_enabled: Event = field(default_factory=_enabled_event)
    thread_id: str = field(default_factory=lambda: f"dobby-{uuid4().hex}")
    ui_callback: Callable[[str, str], None] | None = None

    def new_conversation(self) -> bool:
        if self.busy_event.is_set() or not self.command_queue.empty():
            return False
        self.thread_id = f"dobby-{uuid4().hex}"
        self.cancel_event.clear()
        return True

    def submit_approval(self, approved: bool) -> None:
        if self.approval_pending.is_set():
            self.approval_queue.put("yes" if approved else "no")

    def emit(self, event_type: str, message: str) -> None:
        if self.ui_callback:
            self.ui_callback(event_type, message)
        elif event_type == "USER":
            print(f"You said: {message}")
        else:
            print(f"[{event_type}] {message}")


runtime = RuntimeState()
