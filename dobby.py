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

import sys
import os
import threading
import queue
import time

# Ensure project root is importable.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import common
from common import speak, listen_command
from memory import memory
import output

# For GUI integration
gui_command_queue = queue.Queue()
stop_event = threading.Event()

from agents.graph import build_graph, run_agent_turn

# ── Idle auto-sleep: only sleep after this many seconds of no commands ──
AUTO_SLEEP_SECONDS = 60 * 60  # 1 hour

# Track whether the daily briefing was already delivered this session.
_briefing_given = False

# ── Commands that should bypass the LLM entirely ────────────────────
_WAKE_PHRASES = ["wake up", "good morning", "daily briefing", "briefing"]

def _is_wake_command(text: str) -> bool:
    return any(phrase in text for phrase in _WAKE_PHRASES)

def process_command(command, agent_graph):
    """Process a single command (voice or text)."""
    global _briefing_given
    command_lower = command.lower()

    # ── Direct wake-up / greeting ────────────────────────────────────
    if _is_wake_command(command_lower):
        memory.awake = True
        if not _briefing_given:
            import briefing
            briefing.daily_briefing()
            _briefing_given = True
        else:
            speak("I'm already awake! What can I do for you?")
        return

    if "go to sleep" in command_lower or "stop listening" in command_lower:
        memory.awake = False
        memory.clear()
        speak("Going to sleep. Wake me if you need me.")
        return

    if any(word in command_lower for word in ["stop", "exit", "goodbye", "quit"]):
        speak("Goodbye! Dobby signing off.")
        stop_event.set()
        return

    memory.add_interaction(command)

    print(f"\n[DOBBY] Processing: '{command}'")
    try:
        response = run_agent_turn(agent_graph, command)
        if response:
            print(f"[DOBBY] Agent response: {response}")
            _TOOL_PREFIXES = (
                "Opened", "Toggled", "Searched", "Told", "Shared",
                "Volume", "Brightness", "Screenshot", "Note",
                "Reminder", "Added", "Removed", "Read", "Cleared",
                "Launched", "Created", "Changed", "Drew", "Played",
                "Delivered", "Reported", "Wi-Fi", "System", "PC",
                "Current window", "Recycle", "All apps", "Finished",
                "Looked up", "Calculated", "Translated", "Wallpaper",
                "Action cancelled", "Permission",
            )
            if not response.startswith(_TOOL_PREFIXES):
                speak(response)
        else:
            print("[DOBBY] No response from agent (tools handled output).")
    except Exception as e:
        print(f"[DOBBY ERROR] Agent failed: {e}")
        speak("Sorry, I encountered an error processing that request. Please try again.")

def main():
    """Main loop: listen for voice → route through agent graph → speak response."""
    speak("Dobby is online. Say 'Hey Dobby' to wake me up.")
    output.start_monitoring()

    print("[DOBBY] Building agent graph...")
    agent_graph = build_graph()
    print("[DOBBY] Agent graph ready. Listening for commands.")

    # Tracks the last time the user gave a command (for auto-sleep).
    last_activity = time.time()

    while not stop_event.is_set():
        # Check for injected text commands from GUI
        try:
            text_cmd = gui_command_queue.get_nowait()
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
                wake_words = ["hey dobby", "dobby", "toby", "dauby", "gabi", "darby", "doggy", "dubby", "dummy", "tommy"]
                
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
        elif common.last_listen_was_unknown:
            # Heard noise but couldn't understand → prompt to type.
            speak("I didn't catch that. Please type your command.")
        else:
            # Silence timeout — only auto-sleep after a long idle period.
            idle_seconds = time.time() - last_activity
            if idle_seconds >= AUTO_SLEEP_SECONDS:
                memory.awake = False
                speak("I haven't heard from you in a while. Going to sleep.")

if __name__ == "__main__":
    main()
