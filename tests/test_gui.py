"""Native widget regression checks; no assistant worker, microphone, or API calls."""

from types import SimpleNamespace

import pytest

from dobby.runtime import runtime
from dobby.ui.gui import DobbyGUI


@pytest.fixture(scope="module")
def desktop_window():
    # One Tcl interpreter matches the real application's lifecycle and avoids
    # Windows failures from repeatedly creating/destroying the Tk runtime.
    view = DobbyGUI(start_backend=False)
    view.update_idletasks()
    yield view
    if not view.closing:
        view.on_closing()


@pytest.fixture
def window(desktop_window):
    runtime.ui_callback = desktop_window.on_dobby_event
    while not desktop_window.ui_queue.empty():
        desktop_window.ui_queue.get_nowait()
    desktop_window.new_chat()
    desktop_window._hide_approval()
    desktop_window.set_busy(False)
    yield desktop_window


def test_chat_submission_is_once_only_and_preserves_multiline_input(window):
    window._entry_focus_in()
    window.entry.insert("1.0", "Explain this code:\nprint('hello')")
    assert window.send_text_command() == "break"
    assert runtime.command_queue.get_nowait() == "Explain this code:\nprint('hello')"
    assert window.messages == [("user", "Explain this code:\nprint('hello')")]
    assert not window.submit_prompt("Do it again")
    assert runtime.command_queue.empty()
    assert window.entry.get("1.0", "end-1c") == ""


def test_shift_enter_does_not_submit(window):
    window._entry_focus_in()
    window.entry.insert("1.0", "First line")
    assert window.send_text_command(SimpleNamespace(state=1)) is None
    assert runtime.command_queue.empty()


def test_new_conversation_rotates_context_and_cannot_reset_busy_request(window):
    first_id = runtime.thread_id
    window.append_chat("Previous response")
    window.new_chat()
    assert runtime.thread_id != first_id
    assert window.messages == []
    next_id = runtime.thread_id
    runtime.busy_event.set()
    window.new_chat()
    assert runtime.thread_id == next_id


@pytest.mark.parametrize("view", ["Tasks", "Memory", "Routines", "Chat"])
def test_workspace_navigation_renders_real_views(window, view):
    window.show_view(view)
    window.update_idletasks()
    assert window.active_view == view
    assert window.breadcrumb.cget("text").endswith(view)
    if view != "Chat":
        assert window.detail.grid_info()
        assert not window.composer_panel.grid_info()
        assert len(window.detail.winfo_children()) >= 3
    else:
        assert window.chat.grid_info()
        assert window.composer_panel.grid_info()


def test_approval_and_stop_controls_use_runtime_channels(window):
    runtime.busy_event.set()
    runtime.approval_pending.set()
    window.handle_event("APPROVAL_REQUEST", "remove a task")
    assert window.approval_visible
    assert window.approval_frame.grid_info()
    window.on_deny_click()
    assert runtime.approval_queue.get_nowait() == "no"
    assert runtime.command_queue.empty()
    window.stop_request()
    assert runtime.cancel_event.is_set()


def test_new_message_card_handles_code_and_copy(window):
    response = "Here is an example:\n\n```python\nprint('hello')\n```\n\nUse it in your script."
    window.append_chat(response)
    window.update_idletasks()
    assert window.messages[-1] == ("dobby", response)
    assert len(window.conversation.winfo_children()) == 1
    assert not window.welcome.grid_info()


@pytest.mark.parametrize("size", ["1180x820", "960x680"])
def test_header_and_composer_remain_within_window_at_supported_sizes(window, size):
    window.geometry(size)
    window.update()
    top = window.winfo_rooty()
    bottom = top + window.winfo_height()
    for widget in (window.send_button, window.entry, window.status_label):
        assert widget.winfo_rooty() >= top
        assert widget.winfo_rooty() + widget.winfo_height() <= bottom
        assert (
            widget.winfo_rootx() + widget.winfo_width()
            <= window.winfo_rootx() + window.winfo_width()
        )
    assert window.chat._parent_canvas.winfo_height() > 180


def test_long_answers_wrap_inside_the_card_at_windows_display_scale(window):
    window.geometry("960x680")
    window.append_chat("A practical explanation with enough detail to wrap correctly. " * 30)
    window.update()
    card = window.conversation.winfo_children()[0]
    assert card.winfo_width() <= window.chat._parent_canvas.winfo_width()
    for item in card.wrap_labels:
        assert item._apply_widget_scaling(item.cget("wraplength")) < card.winfo_width()


def test_background_events_are_queued_not_rendered(window):
    window.on_dobby_event("DOBBY", "Worker reply")
    assert window.messages == []
    window.process_ui_queue()
    assert window.messages == [("dobby", "Worker reply")]
