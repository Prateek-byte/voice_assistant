"""
Sensitive tool definitions and Human-in-the-Loop (HITL) permission gating.

Any tool whose name appears in SENSITIVE_TOOLS represents a critical decision
(destructive, irreversible, or high-impact action) that pauses execution and
asks the user for explicit confirmation (via voice, GUI, or text) before executing.
"""

from __future__ import annotations

import queue
import re
import sys
import threading
import time

from dobby.runtime import runtime

# Human-readable explanations for critical decisions
CRITICAL_ACTIONS_INFO: dict[str, str] = {
    # System Power & Session Management
    "system_shutdown": "shut down your computer",
    "system_sleep": "put your computer to sleep",
    "lock_pc": "lock your Windows workstation",
    # Process & Window Management
    "close_all_apps": "close all open applications (unsaved work may be lost)",
    "close_current_window": "close the active window",
    # Data Deletion & Permanent Loss
    "empty_recycle_bin": "permanently empty the Windows Recycle Bin",
    "clear_tasks": "permanently delete all tasks from your to-do list",
    "delete_workflow": "delete a saved workflow macro",
    "forget_memory": "permanently erase a stored memory fact",
    "remove_task": "remove a task from your to-do list",
    # Network & Connectivity Disruption
    "toggle_wifi_off": "turn off Wi-Fi (this will disconnect network and voice services)",
    "toggle_wifi_on": "turn on the Wi-Fi adapter",
    # System Preferences & Visual Changes
    "change_wallpaper": "change your desktop wallpaper",
}

# Tool names that require explicit human approval before execution.
SENSITIVE_TOOLS: set[str] = set(CRITICAL_ACTIONS_INFO.keys())


def format_critical_decision(tool_name: str, tool_args: dict | None = None) -> str:
    """Format a human-readable, detailed description of a critical decision."""
    args = tool_args or {}

    if tool_name == "delete_workflow":
        wf_name = args.get("name", "")
        return (
            f"delete the workflow macro '{wf_name}'" if wf_name else "delete a saved workflow macro"
        )

    elif tool_name == "forget_memory":
        fact = args.get("fact_substring", "")
        return (
            f"permanently erase the memory containing '{fact}'"
            if fact
            else "permanently erase a stored memory fact"
        )

    elif tool_name == "remove_task":
        target = args.get("task_name", "")
        return (
            f"remove task '{target}' from your to-do list"
            if target
            else "remove a task from your to-do list"
        )

    elif tool_name == "change_wallpaper":
        img = args.get("image_path", "")
        return (
            f"change your desktop wallpaper to '{img}'" if img else "change your desktop wallpaper"
        )

    return CRITICAL_ACTIONS_INFO.get(tool_name, tool_name.replace("_", " "))


def request_human_permission(action_description: str, timeout: float = 60.0) -> bool:
    """Ask the user for explicit confirmation before executing a critical decision.

    Supports:
      1. Voice input (speaking 'yes', 'proceed', 'no', 'cancel')
      2. GUI interaction (clicking Approve/Deny buttons, or typing 'yes'/'no' into chat entry)
      3. Terminal input (typing in console if running without GUI)

    Args:
        action_description: Natural language explanation of the action.
        timeout: Maximum seconds to wait for confirmation before defaulting to abort.

    Returns:
        True if the user confirmed/approved; False if denied or timed out.
    """
    from dobby.audio.speech import _emit_ui, listen_command, speak

    # A separate channel prevents a queued command from being treated as consent.
    while not runtime.approval_queue.empty():
        try:
            runtime.approval_queue.get_nowait()
        except queue.Empty:
            break
    runtime.approval_pending.set()
    # Notify UI of pending approval
    _emit_ui("APPROVAL_REQUEST", action_description)
    _emit_ui("STATE", f"Awaiting Confirmation: {action_description}")

    # Prompt user verbally and visually
    prompt = f"Permission required. I am about to {action_description}. Do you want me to proceed? Say or type yes or no."
    speak(prompt)

    # Terminal prompt if running in console without GUI
    if sys.stdin and sys.stdin.isatty() and runtime.ui_callback is None:
        print(f"\n[HITL CRITICAL DECISION] Permission required to: {action_description}")
        print(
            ">> Type 'yes' / 'confirm' to approve, or 'no' / 'cancel' to deny: ", end="", flush=True
        )

    response_container: list[str] = []
    stop_waiting = threading.Event()

    # 1. Voice Listener Worker Thread
    def voice_listener():
        try:
            heard = listen_command(timeout=min(int(timeout), 6), phrase_time_limit=4)
            if heard and not stop_waiting.is_set():
                response_container.append(heard)
                stop_waiting.set()
        except Exception:
            pass

    # 2. Terminal Stdin Worker Thread (only if interactive console without GUI)
    def stdin_listener():
        try:
            if sys.stdin and sys.stdin.isatty() and runtime.ui_callback is None:
                line = sys.stdin.readline()
                if line and not stop_waiting.is_set():
                    response_container.append(line.strip())
                    stop_waiting.set()
        except Exception:
            pass

    if runtime.voice_enabled.is_set() and runtime.ui_callback is None:
        v_thread = threading.Thread(target=voice_listener, daemon=True)
        v_thread.start()

    if sys.stdin and sys.stdin.isatty() and runtime.ui_callback is None:
        s_thread = threading.Thread(target=stdin_listener, daemon=True)
        s_thread.start()

    # 3. Main checking loop for GUI queue & timeout
    start_time = time.monotonic()
    while (
        (time.monotonic() - start_time) < timeout
        and not stop_waiting.is_set()
        and not runtime.stop_event.is_set()
        and not runtime.cancel_event.is_set()
    ):
        # Check GUI queue
        try:
            channel = runtime.approval_queue if runtime.ui_callback else runtime.command_queue
            gui_msg = channel.get_nowait()
            if gui_msg and str(gui_msg).strip():
                response_container.append(str(gui_msg).strip())
                stop_waiting.set()
                break
        except queue.Empty:
            pass

        stop_waiting.wait(0.1)

    stop_waiting.set()
    runtime.approval_pending.clear()

    # Tell UI that approval mode is resolved
    _emit_ui("APPROVAL_RESOLVED", "")

    if runtime.stop_event.is_set() or runtime.cancel_event.is_set():
        return False
    if response_container:
        return is_affirmative_response(response_container[0])
    return False


def is_affirmative_response(response: str) -> bool:
    """Require an explicit affirmative; denial always takes precedence."""
    answer = re.sub(r"[^a-z' ]", " ", response.lower())
    answer = " ".join(answer.split())
    words = set(answer.split())
    if words & {
        "no",
        "nope",
        "cancel",
        "stop",
        "abort",
        "don't",
        "dont",
        "deny",
        "n",
        "never",
        "halt",
        "not",
    }:
        return False
    if words & {"yes", "yeah", "yep", "sure", "confirm", "proceed", "approve", "ok", "okay", "y"}:
        return True
    return answer in {"go ahead", "do it"}
