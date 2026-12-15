"""
Dobby Voice Assistant — Agentic AI Entry Point.

Uses LangGraph + LangChain to route voice commands through an
LLM-powered supervisor agent instead of if-else matching.

The agent:
  - Understands natural language (no exact keyword matching needed)
  - Composes multi-step plans for complex requests
  - Maintains conversation memory across turns
  - Asks for human confirmation on sensitive/destructive operations
"""

import queue
import sys
import time
from pathlib import Path

# Make direct editor launches resolve the package from any working directory.
if __name__ == "__main__" and not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dobby.audio import speech
from dobby.audio.speech import listen_command, speak
from dobby.capabilities import monitoring
from dobby.config import AUTO_SLEEP_SECONDS, ai_configuration_summary
from dobby.memory.session import memory
from dobby.runtime import runtime
from dobby.storage import initialize_data

# Track whether the daily briefing was already delivered this session.
_briefing_given = False

# ── Commands that should bypass the LLM entirely ────────────────────
_WAKE_PHRASES = ["wake up", "good morning", "daily briefing", "briefing"]


def _is_wake_command(text: str) -> bool:
    return any(phrase in text for phrase in _WAKE_PHRASES)


def process_command(command, agent_graph):
    """Run one request and always deliver its answer and final state to the UI."""
    command_lower = command.lower().strip().rstrip(".!?")
    if command_lower in {
        "stop",
        "exit",
        "goodbye",
        "quit",
        "stop dobby",
        "exit dobby",
        "quit dobby",
    }:
        speak("Goodbye! Dobby signing off.")
        runtime.stop_event.set()
        runtime.busy_event.clear()
        runtime.emit("TURN_END", "Stopped")
        runtime.emit("APP_EXIT", "")
        return
    if command_lower in {"go to sleep", "stop listening"}:
        memory.awake = False
        speak("Voice wake mode is asleep. You can still type a request.")
        runtime.busy_event.clear()
        runtime.emit("TURN_END", "Ready")
        return
    if command_lower == "wake up":
        memory.awake = True
        speak("Ready when you are. What would you like to do?")
        runtime.busy_event.clear()
        runtime.emit("TURN_END", "Ready")
        return

    runtime.busy_event.set()
    runtime.emit("TURN_START", command)
    try:
        if runtime.cancel_event.is_set():
            speak("Stopped before starting this request.")
            return
        from dobby.agent.graph import run_agent_turn

        response = run_agent_turn(agent_graph, command, thread_id=runtime.thread_id)
        if response:
            memory.add_interaction(command, response)
            speak(response)
    except Exception as exc:
        if getattr(exc, "status_code", None) == 401:
            print(f"[DOBBY ERROR] {type(exc).__name__}: HTTP 401 authentication rejected.")
            print(f"[DOBBY CONFIG] {ai_configuration_summary()}")
        else:
            print(f"[DOBBY ERROR] {type(exc).__name__}: {exc}")
        runtime.emit("ERROR", _friendly_error(exc))
    finally:
        runtime.busy_event.clear()
        runtime.cancel_event.clear()
        runtime.emit("TURN_END", "Ready")


def _friendly_error(exc):
    """Keep failures actionable without dumping SDK internals into the conversation."""
    detail = str(exc).lower()
    if "api_key" in detail or "401" in detail or "authentication" in detail:
        return "I couldn't connect to the AI provider. Check the selected provider's API key in .env, then restart Dobby."
    if "insufficient_quota" in detail:
        return "The provider account has no available API quota. Check its billing or usage limit, then try again."
    if "429" in detail or "resource_exhausted" in detail:
        return "The AI provider is rate limited right now. Wait a moment and try again."
    if "model" in detail and ("not found" in detail or "404" in detail):
        return "The selected AI model isn't available to this API key. Check the model name and account access."
    if "timeout" in detail or "timed out" in detail or "connection" in detail:
        return "The provider didn't respond in time. Check your connection and try again."
    return "I couldn't complete that request. Try a smaller step or check the terminal for details."


def main():
    """Main loop: listen for voice → route through agent graph → speak response."""
    from dobby.agent.graph import build_graph

    print(f"[DOBBY CONFIG] {ai_configuration_summary()}")
    initialize_data()
    runtime.stop_event.clear()
    runtime.cancel_event.clear()
    try:
        _run(build_graph())
    finally:
        runtime.stop_event.set()


def _run(agent_graph):
    """Run one assistant session with a compiled graph."""
    if runtime.ui_callback is not None:
        runtime.emit("SYSTEM", "Workspace ready")
        runtime.emit("STATE", "Ready")
        while not runtime.stop_event.is_set():
            try:
                command = runtime.command_queue.get(timeout=0.2)
            except queue.Empty:
                continue
            memory.awake = True
            process_command(command, agent_graph)
        return

    speak("Dobby is online. Say 'Hey Dobby' to wake me up.")
    monitoring.start_monitoring()
    print("[DOBBY] Agent graph ready. Listening for commands.")

    # Tracks the last time the user gave a command (for auto-sleep).
    last_activity = time.time()

    while not runtime.stop_event.is_set():
        # Check for injected text commands from GUI
        try:
            text_cmd = runtime.command_queue.get_nowait()
            memory.awake = True  # Wake up if text command received
            last_activity = time.time()
            process_command(text_cmd, agent_graph)
            continue
        except queue.Empty:
            pass

        # ── Wake Word Logic ──────────────────────────────────────────
        if not memory.awake:
            command = listen_command(timeout=5, phrase_time_limit=8)
            if command:
                cmd_lower = command.lower()
                wake_words = [
                    "hey dobby",
                    "dobby",
                    "toby",
                    "dauby",
                    "gabi",
                    "darby",
                    "doggy",
                    "dubby",
                    "dummy",
                    "tommy",
                ]

                matched_wake_word = None
                for w in wake_words:
                    if w in cmd_lower:
                        matched_wake_word = w
                        break

                if matched_wake_word:
                    memory.awake = True
                    last_activity = time.time()

                    # Extract the rest of the command if spoken in one breath
                    rest_of_command = cmd_lower.replace(matched_wake_word, "", 1).strip()
                    if rest_of_command:
                        process_command(rest_of_command, agent_graph)
                    else:
                        speak("I'm listening.")
            continue

        # ── Awake: Listen for Commands ───────────────────────────────
        command = listen_command(timeout=5, phrase_time_limit=8)
        if command:
            last_activity = time.time()
            process_command(command, agent_graph)
        elif speech.last_listen_was_unknown:
            # Heard noise but couldn't understand → prompt to type.
            speak("I didn't catch that. Please type your command.")
        else:
            # Silence timeout — only auto-sleep after a long idle period.
            idle_seconds = time.time() - last_activity
            if idle_seconds >= AUTO_SLEEP_SECONDS:
                memory.awake = False
                speak("I haven't heard from you in a while. Going to sleep.")


if __name__ == "__main__":
    from dobby.__main__ import main as launch

    launch()
