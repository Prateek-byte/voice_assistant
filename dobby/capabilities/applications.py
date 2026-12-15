"""Applications capabilities."""

import logging
import os
import webbrowser

from dobby.audio.speech import speak
from dobby.config import VS_CODE_PATH

logger = logging.getLogger(__name__)


def open_chrome():
    from dobby.config import CHROME_PATH

    if CHROME_PATH.exists():
        os.startfile(str(CHROME_PATH))
        speak("Opening Google Chrome.")
    else:
        speak("Chrome not found.")


def open_brave():
    from dobby.config import BRAVE_PATH

    if BRAVE_PATH.exists():
        os.startfile(str(BRAVE_PATH))
        speak("Opening Brave browser.")
    else:
        speak("Brave browser not found.")


def open_file_manager():
    os.startfile("explorer.exe")
    speak("Opening File Explorer.")


def open_youtube():
    webbrowser.open("https://www.youtube.com")
    speak("Opening YouTube.")


def open_whatsapp():
    possible_paths = [
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "WhatsApp", "WhatsApp.exe"),
        os.path.join(os.environ.get("PROGRAMFILES", ""), "WhatsApp", "WhatsApp.exe"),
        os.path.join(os.environ.get("PROGRAMFILES(X86)", ""), "WhatsApp", "WhatsApp.exe"),
    ]
    for path in possible_paths:
        if os.path.exists(path):
            os.startfile(path)
            speak("Opening WhatsApp Desktop.")
            return
    webbrowser.open("https://web.whatsapp.com")
    speak("Opening WhatsApp Web.")


def open_calculator():
    os.system("calc.exe")
    speak("Opening Calculator.")


def open_notepad():
    os.system("notepad.exe")
    speak("Opening Notepad.")


def open_task_manager():
    os.system("taskmgr.exe")
    speak("Opening Task Manager.")


def open_settings():
    os.system("start ms-settings:")
    speak("Opening Settings.")


def smart_launch_app(app_name):
    """Dynamically search Windows Start Menu for the app and launch it."""
    speak(f"Searching for {app_name}...")

    start_menu_paths = [
        os.path.join(
            os.environ.get("PROGRAMDATA", "C:\\ProgramData"),
            "Microsoft",
            "Windows",
            "Start Menu",
            "Programs",
        ),
        os.path.join(
            os.environ.get("APPDATA", ""), "Microsoft", "Windows", "Start Menu", "Programs"
        ),
    ]

    for base_path in start_menu_paths:
        if not os.path.exists(base_path):
            continue

        for root, _, files in os.walk(base_path):
            for file in files:
                if file.endswith(".lnk") and app_name.lower() in file.lower():
                    filepath = os.path.join(root, file)
                    try:
                        os.startfile(filepath)
                        speak(f"Opening {file.replace('.lnk', '')}.")
                        return True
                    except Exception as e:
                        print(f"[DOBBY] Error launching {filepath}: {e}")

    speak(f"I couldn't find an application named {app_name} installed on your system.")
    return False


def open_command_prompt():
    os.system("start cmd")
    speak("Opening Command Prompt.")


def open_ms_paint():
    try:
        os.startfile("mspaint.exe")
        speak("Opening MS Paint.")
    except Exception:
        speak("I encountered an error opening MS Paint.")


def open_powershell():
    os.system("start powershell")
    speak("Opening PowerShell.")


def open_control_panel():
    os.system("control.exe")
    speak("Opening Control Panel.")


def open_device_manager():
    os.system("devmgmt.msc")
    speak("Opening Device Manager.")


def open_display_settings():
    os.system("start ms-settings:display")
    speak("Opening Display Settings.")


def open_bluetooth_settings():
    os.system("start ms-settings:bluetooth")
    speak("Opening Bluetooth Settings.")


def open_vs_code():
    """Opens VS Code application."""
    try:
        if not VS_CODE_PATH.exists():
            logger.error("VS Code not found at %s", VS_CODE_PATH)
            speak("VS Code not found at the specified path.")
            return

        os.startfile(str(VS_CODE_PATH))
        logger.info("VS Code launched")
        speak("Opening VS Code.")
    except Exception as e:
        logger.error("Error opening VS Code: %s", str(e))
        speak("Failed to open VS Code.")
