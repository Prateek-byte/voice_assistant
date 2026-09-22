"""
LangChain Tool wrappers for all Dobby Voice Assistant capabilities.

Each tool is a thin wrapper around existing module functions.
The original modules (run_system, system_core, output, etc.) are
imported and called directly — no logic is duplicated.
"""

from __future__ import annotations

import sys
import os

# Ensure the project root is on the path so we can import the original modules.
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from langchain_core.tools import tool


# =====================================================================
#  APP LAUNCHERS
# =====================================================================

@tool
def open_chrome() -> str:
    """Open the Google Chrome web browser."""
    import run_system
    run_system.open_chrome()
    return "Opened Google Chrome."


@tool
def open_brave() -> str:
    """Open the Brave web browser."""
    import run_system
    run_system.open_brave()
    return "Opened Brave browser."


@tool
def open_file_manager() -> str:
    """Open Windows File Explorer."""
    import run_system
    run_system.open_file_manager()
    return "Opened File Explorer."


@tool
def open_youtube() -> str:
    """Open YouTube in the default browser."""
    import run_system
    run_system.open_youtube()
    return "Opened YouTube."


@tool
def open_whatsapp() -> str:
    """Open WhatsApp (desktop app or web)."""
    import run_system
    run_system.open_whatsapp()
    return "Opened WhatsApp."


@tool
def open_calculator() -> str:
    """Open the Windows Calculator app."""
    import run_system
    run_system.open_calculator()
    return "Opened Calculator."


@tool
def open_notepad() -> str:
    """Open the Notepad text editor."""
    import run_system
    run_system.open_notepad()
    return "Opened Notepad."


@tool
def open_task_manager() -> str:
    """Open Windows Task Manager."""
    import run_system
    run_system.open_task_manager()
    return "Opened Task Manager."


@tool
def open_settings() -> str:
    """Open Windows Settings."""
    import run_system
    run_system.open_settings()
    return "Opened Windows Settings."


@tool
def open_vs_code() -> str:
    """Open Visual Studio Code (VS Code) editor."""
    import fun
    fun.open_vs_code()
    return "Opened VS Code."


@tool
def open_command_prompt() -> str:
    """Open the Windows Command Prompt (cmd)."""
    import system_core
    system_core.open_command_prompt()
    return "Opened Command Prompt."


@tool
def open_powershell() -> str:
    """Open Windows PowerShell."""
    import system_core
    system_core.open_powershell()
    return "Opened PowerShell."


@tool
def open_control_panel() -> str:
    """Open the Windows Control Panel."""
    import system_core
    system_core.open_control_panel()
    return "Opened Control Panel."


@tool
def open_device_manager() -> str:
    """Open the Windows Device Manager."""
    import system_core
    system_core.open_device_manager()
    return "Opened Device Manager."


@tool
def open_display_settings() -> str:
    """Open Windows Display Settings."""
    import system_core
    system_core.open_display_settings()
    return "Opened Display Settings."


@tool
def open_bluetooth_settings() -> str:
    """Open Windows Bluetooth Settings."""
    import system_core
    system_core.open_bluetooth_settings()
    return "Opened Bluetooth Settings."


@tool
def open_ms_paint() -> str:
    """Open Microsoft Paint."""
    import system_core
    system_core.open_ms_paint()
    return "Opened MS Paint."


@tool
def smart_launch_app(app_name: str) -> str:
    """Search for and launch any Windows application by name.
    Use this when the user asks to open an app that doesn't have a dedicated tool.

    Args:
        app_name: The name of the application to find and launch.
    """
    import run_system
    found = run_system.smart_launch_app(app_name)
    if found:
        return f"Launched {app_name}."
    return f"Could not find an application named '{app_name}'."


# =====================================================================
#  FOLDER / FILE OPERATIONS
# =====================================================================

@tool
def create_folder(folder_name: str) -> str:
    """Create a new folder on the Desktop.

    Args:
        folder_name: Name of the folder to create.
    """
    import run_system
    run_system.create_folder_on_desktop(folder_name)
    return f"Created folder '{folder_name}' on the Desktop."


@tool
def open_folder(folder_name: str) -> str:
    """Open a specific folder that is on the Desktop.

    Args:
        folder_name: Name of the folder to open.
    """
    import system_core
    system_core.open_specific_folder(folder_name)
    return f"Opened folder '{folder_name}'."


@tool
def search_file(filename: str, root_directory: str = "C:\\") -> str:
    """Search for a file on the local filesystem.

    Args:
        filename: The name of the file to search for.
        root_directory: The directory to start searching from. Defaults to C:\\.
    """
    import creation
    creation.search_local_files(filename, root_directory)
    return f"Searched for '{filename}' starting from '{root_directory}'."


# =====================================================================
#  MEDIA CONTROLS
# =====================================================================

@tool
def play_pause_media() -> str:
    """Toggle play/pause for the currently active media player."""
    import run_system
    run_system.play_pause_media()
    return "Toggled media play/pause."


@tool
def next_track() -> str:
    """Skip to the next track in the media player."""
    import run_system
    run_system.next_track()
    return "Skipped to next track."


@tool
def previous_track() -> str:
    """Go back to the previous track in the media player."""
    import run_system
    run_system.prev_track()
    return "Went back to previous track."


@tool
def sing_a_song() -> str:
    """Play a random song from a curated YouTube playlist."""
    import run_system
    run_system.sing_a_song()
    return "Playing a song on YouTube."


# =====================================================================
#  VOLUME CONTROLS
# =====================================================================

@tool
def volume_up() -> str:
    """Increase the system volume by one step."""
    import system_core
    system_core.volume_up()
    return "Volume increased."


@tool
def volume_down() -> str:
    """Decrease the system volume by one step."""
    import system_core
    system_core.volume_down()
    return "Volume decreased."


@tool
def mute_volume() -> str:
    """Mute the system volume."""
    import system_core
    system_core.mute_volume()
    return "Volume muted."


@tool
def unmute_volume() -> str:
    """Unmute the system volume."""
    import system_core
    system_core.unmute_volume()
    return "Volume unmuted."


@tool
def volume_full() -> str:
    """Set the system volume to maximum (100%)."""
    import creation
    creation.volume_full()
    return "Volume set to maximum."


@tool
def volume_empty() -> str:
    """Set the system volume to zero (0%)."""
    import creation
    creation.volume_empty()
    return "Volume set to zero."


# =====================================================================
#  BRIGHTNESS CONTROLS
# =====================================================================

@tool
def increase_brightness() -> str:
    """Increase screen brightness by 10%."""
    import output
    output.increase_brightness()
    return "Brightness increased."


@tool
def decrease_brightness() -> str:
    """Decrease screen brightness by 10%."""
    import output
    output.decrease_brightness()
    return "Brightness decreased."


@tool
def get_brightness() -> str:
    """Get the current screen brightness level."""
    import output
    level = output.get_current_brightness()
    return f"Current brightness is {level}%."


@tool
def set_brightness_level(level: int) -> str:
    """Set screen brightness to a specific percentage.

    Args:
        level: Brightness percentage (0-100).
    """
    import output
    output.set_brightness(level)
    return f"Brightness set to {level}%."


# =====================================================================
#  SEARCH & WEB
# =====================================================================

@tool
def google_search(query: str) -> str:
    """Search Google for a query in the default browser.

    Args:
        query: The search query.
    """
    import searching
    searching.google_search(query)
    return f"Searched Google for '{query}'."


@tool
def search_on_chrome(query: str) -> str:
    """Search Google using Chrome browser specifically.

    Args:
        query: The search query.
    """
    import searching
    searching.search_on_chrome(query)
    return f"Searched on Chrome for '{query}'."


@tool
def search_youtube(query: str) -> str:
    """Search YouTube for a video using Chrome browser.

    Args:
        query: The search query.
    """
    import searching
    searching.search_youtube_on_chrome(query)
    return f"Searched YouTube for '{query}'."


@tool
def wikipedia_search(topic: str) -> str:
    """Look up a topic on Wikipedia and read a summary.

    Args:
        topic: The topic to look up.
    """
    import faltu
    faltu.wikipedia_summary(topic)
    return f"Read Wikipedia summary for '{topic}'."


# =====================================================================
#  SYSTEM INFORMATION
# =====================================================================

@tool
def get_battery_level() -> str:
    """Check and report the current battery level."""
    import system_core
    system_core.get_battery_level()
    return "Reported battery level."


@tool
def get_cpu_usage() -> str:
    """Check and report current CPU usage percentage."""
    import system_core
    system_core.get_cpu_usage()
    return "Reported CPU usage."


@tool
def get_memory_usage() -> str:
    """Check and report current RAM/memory usage."""
    import system_core
    system_core.get_memory_usage()
    return "Reported memory usage."


@tool
def get_disk_usage() -> str:
    """Check and report current disk usage."""
    import system_core
    system_core.get_disk_usage()
    return "Reported disk usage."


@tool
def get_network_usage() -> str:
    """Check and report network data usage (bytes sent/received)."""
    import system_core
    system_core.get_network_usage()
    return "Reported network usage."


# =====================================================================
#  TIME & DATE
# =====================================================================

@tool
def tell_time() -> str:
    """Tell the current time."""
    import output
    output.tell_time()
    return "Told the current time."


@tool
def tell_date() -> str:
    """Tell today's date and day of the week."""
    import output
    output.tell_date()
    return "Told today's date."


@tool
def time_in_city(city: str) -> str:
    """Get the current local time in a specific city/timezone.

    Args:
        city: City or timezone in 'Region/City' format (e.g. 'Asia/Kolkata', 'America/New_York').
    """
    import creation
    creation.time_in_city(city)
    return f"Told time in {city}."


# =====================================================================
#  FUN / ENTERTAINMENT
# =====================================================================

@tool
def tell_joke() -> str:
    """Tell a random joke to make the user laugh."""
    import output
    output.tell_joke()
    return "Told a joke."


@tool
def tell_random_fact() -> str:
    """Share a random interesting fact."""
    import output
    output.tell_random_fact()
    return "Shared a random fact."


@tool
def tell_random_quote() -> str:
    """Share a random inspirational quote."""
    import output
    output.tell_random_quote()
    return "Shared a random quote."


@tool
def play_game() -> str:
    """Open a browser game (Smashkarts.io) for the user to play."""
    import searching
    from common import speak
    searching.open_url_in_chrome("https://smashkarts.io")
    speak("Opening Smashkarts.io for you.")
    return "Opened a browser game."


# =====================================================================
#  PRODUCTIVITY — NOTES, REMINDERS, TO-DO
# =====================================================================

@tool
def take_note() -> str:
    """Take a voice note and save it to a file. Will ask the user what to note down."""
    import system_core
    system_core.take_note()
    return "Note taken and saved."


@tool
def set_reminder() -> str:
    """Set a timed reminder. Will ask the user for the reminder text and time."""
    import system_core
    system_core.set_reminder()
    return "Reminder set."


@tool
def add_task(task_name: str) -> str:
    """Add a task to the to-do list.

    Args:
        task_name: Description of the task to add.
    """
    import todo
    todo.add_task(task_name)
    return f"Added '{task_name}' to the to-do list."


@tool
def remove_task(task_name: str) -> str:
    """Remove a task from the to-do list.

    Args:
        task_name: Description of the task to remove.
    """
    import todo
    todo.remove_task(task_name)
    return f"Removed '{task_name}' from the to-do list."


@tool
def read_tasks() -> str:
    """Read all pending tasks from the to-do list aloud."""
    import todo
    todo.read_tasks()
    return "Read the to-do list."


@tool
def clear_tasks() -> str:
    """Clear all tasks from the to-do list."""
    import todo
    todo.clear_tasks()
    return "Cleared the to-do list."


@tool
def daily_briefing() -> str:
    """Deliver a daily briefing with time, weather, tasks, and news headlines."""
    import briefing
    import run_system
    briefing.daily_briefing()
    run_system.refresh_pc()
    return "Delivered daily briefing."


@tool
def write_on_notepad() -> str:
    """Open Notepad and start dictating text via voice. The user speaks and text is typed into Notepad."""
    import creation
    creation.write_on_notepad()
    return "Finished writing on Notepad."


# =====================================================================
#  SCREENSHOTS & CAMERA
# =====================================================================

@tool
def take_screenshot() -> str:
    """Take a screenshot of the current screen and copy it to clipboard."""
    import system_core
    system_core.take_screenshot()
    return "Screenshot taken and saved."


@tool
def open_camera() -> str:
    """Open the webcam camera. User can say 'take photo' to capture or 'quit camera' to exit."""
    import run_system
    run_system.open_camera()
    return "Camera session ended."


# =====================================================================
#  WINDOW MANAGEMENT
# =====================================================================

@tool
def switch_tab() -> str:
    """Switch to the next window/tab using Alt+Tab."""
    import run_system
    run_system.switch_tab()
    return "Switched tab."


@tool
def maximize_window() -> str:
    """Maximize the currently active window."""
    import fun
    fun.maximize_window()
    return "Window maximized."


@tool
def minimize_window() -> str:
    """Minimize the currently active window."""
    import fun
    fun.minimize_window()
    return "Window minimized."


@tool
def start_coding() -> str:
    """Set up a split screen with Chrome (Codeforces) on the left and VS Code on the right for competitive programming."""
    import fun
    fun.split_screen_setup()
    return "Coding environment set up with split screen."


@tool
def change_vs_code_folder() -> str:
    """Change the folder opened in VS Code. Will ask the user for the folder name."""
    import fun
    fun.change_vs_code_folder()
    return "Changed VS Code folder."


# =====================================================================
#  TRANSLATION, DICTIONARY, MATH
# =====================================================================

@tool
def translate_text(text: str, target_language: str) -> str:
    """Translate text to a target language using AI.

    Args:
        text: The text to translate.
        target_language: The language to translate into (e.g. 'Hindi', 'Spanish', 'French').
    """
    import creation
    creation.translate_text(text, target_language)
    return f"Translated '{text}' to {target_language}."


@tool
def define_word(word: str) -> str:
    """Look up the definition of a word in the dictionary.

    Args:
        word: The word to define.
    """
    import creation
    creation.lookup_word(word)
    return f"Looked up definition of '{word}'."


@tool
def calculate(expression: str) -> str:
    """Evaluate a mathematical expression safely.

    Args:
        expression: The math expression to evaluate (e.g. '2 + 3 * 4', '100 / 5').
    """
    import creation
    creation.evaluate_expression(expression)
    return f"Calculated: {expression}."


# =====================================================================
#  MISCELLANEOUS UTILITIES
# =====================================================================

@tool
def change_wallpaper(image_path: str) -> str:
    """Change the desktop wallpaper to a specified image.

    Args:
        image_path: Full file path to the wallpaper image.
    """
    import faltu
    faltu.change_wallpaper(image_path)
    return "Wallpaper changed."


@tool
def read_pdf(pdf_path: str, start_page: int = 1, end_page: int | None = None) -> str:
    """Read a PDF file aloud.

    Args:
        pdf_path: Full file path to the PDF.
        start_page: Page number to start reading from (default 1).
        end_page: Page number to stop reading at (optional, reads to end if not specified).
    """
    import faltu
    faltu.read_pdf(pdf_path, start_page, end_page)
    return f"Read PDF from page {start_page}."


@tool
def draw_house() -> str:
    """Draw a simple house in MS Paint. MS Paint must be open first."""
    import creation
    creation.draw_home_in_ms_paint()
    return "Drew a house in MS Paint."


@tool
def who_created_you() -> str:
    """Tell the user who created Dobby."""
    import creation
    creation.who_created_you()
    return "Told user about my creator."


@tool
def who_are_you() -> str:
    """Introduce yourself — tell the user who you are."""
    import creation
    creation.who_are_you()
    return "Introduced myself."


# =====================================================================
#  SENSITIVE OPERATIONS (Require Human-in-the-Loop confirmation)
# =====================================================================

@tool
def system_shutdown() -> str:
    """Shut down the computer. THIS IS A DESTRUCTIVE ACTION — requires confirmation."""
    import run_system
    run_system.system_shutdown()
    return "System shutdown initiated."


@tool
def system_sleep() -> str:
    """Put the computer to sleep. Requires confirmation."""
    import run_system
    run_system.system_sleep()
    return "System put to sleep."


@tool
def close_all_apps() -> str:
    """Force-close ALL running applications. THIS IS DESTRUCTIVE — requires confirmation."""
    import run_system
    run_system.close_all_apps()
    return "All apps closed."


@tool
def empty_recycle_bin() -> str:
    """Permanently empty the Recycle Bin. Requires confirmation."""
    import system_core
    system_core.empty_recycle_bin()
    return "Recycle Bin emptied."


@tool
def lock_pc() -> str:
    """Lock the computer. Requires confirmation."""
    import run_system
    run_system.lock_pc()
    return "PC locked."


@tool
def close_current_window() -> str:
    """Close the currently active window (Alt+F4). Requires confirmation."""
    import system_core
    system_core.close_current_window()
    return "Current window closed."


@tool
def toggle_wifi_on() -> str:
    """Enable Wi-Fi. Requires confirmation."""
    import faltu
    faltu.toggle_wifi(enable=True)
    return "Wi-Fi enabled."


@tool
def toggle_wifi_off() -> str:
    """Disable Wi-Fi. THIS WILL DISCONNECT YOU — requires confirmation."""
    import faltu
    faltu.toggle_wifi(enable=False)
    return "Wi-Fi disabled."


# =====================================================================
#  LONG-TERM PERSISTENT MEMORY
# =====================================================================

@tool
def save_memory(fact: str, category: str = "general") -> str:
    """Remember a fact or preference about the user for future sessions.
    Use this when the user says things like 'remember that...', 'my favorite... is...',
    'I prefer...', 'I always want...', 'note that...'.

    Args:
        fact: The fact or preference to remember (e.g. 'User's favorite browser is Brave').
        category: Category — 'preference', 'personal', 'habit', or 'general'.
    """
    from agents.long_term_memory import user_memory
    result = user_memory.add(fact, category)
    return result


@tool
def recall_memory(query: str) -> str:
    """Search through stored memories/preferences about the user.
    Use this when you need to recall something the user told you to remember,
    or when the user asks 'do you remember...', 'what's my favorite...'.

    Args:
        query: Keyword to search for in stored memories.
    """
    from agents.long_term_memory import user_memory
    results = user_memory.search(query)
    if not results:
        return f"I don't have any stored memories matching '{query}'."
    lines = [f"Found {len(results)} memory(ies):"]
    for mem in results:
        lines.append(f"  - [{mem.get('category', 'general')}] {mem['fact']}")
    return "\n".join(lines)


@tool
def list_all_memories() -> str:
    """List all stored memories and preferences about the user."""
    from agents.long_term_memory import user_memory
    memories = user_memory.get_all()
    if not memories:
        return "I don't have any stored memories yet."
    lines = [f"You have {len(memories)} stored memory(ies):"]
    for mem in memories:
        lines.append(f"  - [{mem.get('category', 'general')}] {mem['fact']}")
    return "\n".join(lines)


@tool
def forget_memory(fact_substring: str) -> str:
    """Forget/delete a stored memory matching the given text.

    Args:
        fact_substring: Part of the memory text to match for deletion.
    """
    from agents.long_term_memory import user_memory
    return user_memory.delete(fact_substring)


# =====================================================================
#  SCREEN / IMAGE UNDERSTANDING (Gemini Vision)
# =====================================================================

@tool
def analyze_screen(question: str = "Describe what you see on the screen.") -> str:
    """Take a screenshot and analyze what's on the user's screen using AI vision.
    Use when the user asks 'what's on my screen?', 'what app is open?',
    'read the error message', 'describe my screen'.

    Args:
        question: The specific question to answer about the screen content.
    """
    from agents.vision import analyze_screen as _analyze
    return _analyze(question)


@tool
def read_screen_text() -> str:
    """Take a screenshot and extract all readable text from the screen using AI vision.
    Use when the user asks 'read my screen', 'what text is on screen', 'read the error'."""
    from agents.vision import read_screen_text as _read
    return _read()


# =====================================================================
#  WORKFLOW MACROS
# =====================================================================

@tool
def create_workflow(name: str, steps: list[str]) -> str:
    """Create a reusable workflow macro with a name and list of steps.
    Each step is a natural language command that will be executed in order.

    Args:
        name: Name for the workflow (e.g. 'morning routine', 'coding setup').
        steps: List of commands to execute (e.g. ['open Chrome', 'daily briefing', 'read tasks']).
    """
    from agents.workflows import workflow_store
    return workflow_store.create(name, steps)


@tool
def run_workflow(name: str) -> str:
    """Execute a saved workflow macro by name. Runs all steps sequentially.

    Args:
        name: Name of the workflow to run.
    """
    from agents.workflows import workflow_store
    from common import speak
    steps = workflow_store.get_steps(name)
    if steps is None:
        return f"No workflow found named '{name}'. Use list_workflows to see available ones."
    speak(f"Running workflow '{name}' with {len(steps)} steps.")
    # Return steps as instructions for the supervisor to execute sequentially.
    step_list = "\n".join(f"  Step {i+1}: {s}" for i, s in enumerate(steps))
    return (
        f"Workflow '{name}' has these steps:\n{step_list}\n\n"
        "Please execute each step now by calling the appropriate tools in order."
    )


@tool
def list_workflows() -> str:
    """List all saved workflow macros."""
    from agents.workflows import workflow_store
    return workflow_store.list_all()


@tool
def delete_workflow(name: str) -> str:
    """Delete a saved workflow macro.

    Args:
        name: Name of the workflow to delete.
    """
    from agents.workflows import workflow_store
    return workflow_store.delete(name)


# =====================================================================
#  RAG OVER USER'S NOTES
# =====================================================================

@tool
def search_notes(query: str) -> str:
    """Search through saved notes for a keyword or phrase.
    Use when the user asks 'what did I note about...', 'find my notes about...',
    'do I have notes on...'.

    Args:
        query: Keyword or phrase to search for in saved notes.
    """
    from agents.notes_rag import search_notes_by_keyword
    return search_notes_by_keyword(query)


@tool
def find_recent_notes(days_back: int = 7) -> str:
    """Find notes created within a recent time period.
    Use when the user asks 'notes from last week', 'recent notes', 'notes from yesterday'.

    Args:
        days_back: How many days back to search (default: 7 for last week).
    """
    from agents.notes_rag import search_notes_by_date
    return search_notes_by_date(days_back)


@tool
def get_notes_summary() -> str:
    """Get a summary of all saved notes (total count and date range)."""
    from agents.notes_rag import get_all_notes_summary
    return get_all_notes_summary()


@tool
def search_todos(query: str) -> str:
    """Search through the to-do list for tasks matching a keyword.

    Args:
        query: Keyword to search for in tasks.
    """
    from agents.notes_rag import search_todos_by_keyword
    return search_todos_by_keyword(query)


# =====================================================================
#  TOOL REGISTRY — Collect all tools for the agent
# =====================================================================

ALL_TOOLS: list = [
    # App launchers
    open_chrome, open_brave, open_file_manager, open_youtube,
    open_whatsapp, open_calculator, open_notepad, open_task_manager,
    open_settings, open_vs_code, open_command_prompt, open_powershell,
    open_control_panel, open_device_manager, open_display_settings,
    open_bluetooth_settings, open_ms_paint, smart_launch_app,
    # Folder / file
    create_folder, open_folder, search_file,
    # Media
    play_pause_media, next_track, previous_track, sing_a_song,
    # Volume
    volume_up, volume_down, mute_volume, unmute_volume, volume_full, volume_empty,
    # Brightness
    increase_brightness, decrease_brightness, get_brightness, set_brightness_level,
    # Search
    google_search, search_on_chrome, search_youtube, wikipedia_search,
    # System info
    get_battery_level, get_cpu_usage, get_memory_usage, get_disk_usage, get_network_usage,
    # Time & date
    tell_time, tell_date, time_in_city,
    # Fun
    tell_joke, tell_random_fact, tell_random_quote, play_game,
    # Productivity
    take_note, set_reminder, add_task, remove_task, read_tasks, clear_tasks,
    daily_briefing, write_on_notepad,
    # Screenshots & camera
    take_screenshot, open_camera,
    # Window management
    switch_tab, maximize_window, minimize_window, start_coding, change_vs_code_folder,
    # Translation, dictionary, math
    translate_text, define_word, calculate,
    # Misc
    change_wallpaper, read_pdf, draw_house, who_created_you, who_are_you,
    # Sensitive (human-in-the-loop)
    system_shutdown, system_sleep, close_all_apps, empty_recycle_bin,
    lock_pc, close_current_window, toggle_wifi_on, toggle_wifi_off,
    # === NEW: Advanced Features ===
    # Long-term memory
    save_memory, recall_memory, list_all_memories, forget_memory,
    # Screen vision
    analyze_screen, read_screen_text,
    # Workflow macros
    create_workflow, run_workflow, list_workflows, delete_workflow,
    # Notes RAG
    search_notes, find_recent_notes, get_notes_summary, search_todos,
]

