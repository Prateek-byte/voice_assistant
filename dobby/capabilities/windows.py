"""Windows capabilities."""

import logging
import subprocess
import time

import pyautogui

from dobby.audio.speech import listen_command, speak
from dobby.config import (
    APPLICATION_LAUNCH_DELAY,
    CHROME_PATH,
    DESKTOP_PATH,
    VS_CODE_PATH,
    WINDOW_MENU_DELAY,
)

logger = logging.getLogger(__name__)


def split_screen_setup():
    """
    Sets up a split screen configuration with Chrome and VS Code.
    Opens Chrome with Codeforces profile and VS Code with cp_pract folder.
    """
    try:
        # Open Chrome with codeforces.com
        if not CHROME_PATH.exists():
            logger.error("Chrome not found at %s", CHROME_PATH)
            speak("Chrome not found on this system.")
            return

        subprocess.Popen([str(CHROME_PATH), "https://codeforces.com/profile/Prateek_2005"])
        time.sleep(APPLICATION_LAUNCH_DELAY)
        pyautogui.hotkey("win", "left")
        logger.info("Chrome launched and positioned")

        # Open VS Code with cp_pract folder
        folder_path = DESKTOP_PATH / "cp_pract"
        if not VS_CODE_PATH.exists():
            logger.error("VS Code not found at %s", VS_CODE_PATH)
            speak("VS Code not found on this system.")
            return

        if not folder_path.exists():
            logger.error("cp_pract folder not found at %s", folder_path)
            speak("The folder cp_pract was not found on your desktop.")
            return

        subprocess.Popen([str(VS_CODE_PATH), str(folder_path)])
        time.sleep(APPLICATION_LAUNCH_DELAY)
        pyautogui.hotkey("win", "right")
        logger.info("VS Code launched and positioned")
        speak("Screen has been split successfully.")

    except Exception as e:
        logger.error("Error in split_screen_setup: %s", str(e))
        speak("An error occurred while setting up the split screen.")


def maximize_window():
    """Maximizes the currently focused window using keyboard shortcuts."""
    try:
        pyautogui.hotkey("alt", "space")
        time.sleep(WINDOW_MENU_DELAY)
        pyautogui.press("x")
        logger.info("Window maximized")
    except Exception as e:
        logger.error("Error maximizing window: %s", str(e))
        speak("Failed to maximize the window.")


def minimize_window():
    """Minimizes the currently focused window using keyboard shortcuts."""
    try:
        pyautogui.hotkey("alt", "space")
        time.sleep(WINDOW_MENU_DELAY)
        pyautogui.press("n")
        logger.info("Window minimized")
    except Exception as e:
        logger.error("Error minimizing window: %s", str(e))
        speak("Failed to minimize the window.")


def change_vs_code_folder():
    """Opens VS Code with a specified folder using voice command input."""
    try:
        speak("Please say the folder name you want to open in VS Code.")
        folder_name = listen_command(timeout=10, phrase_time_limit=5)

        if not folder_name:
            logger.warning("No folder name received from voice command")
            speak("I didn't catch the folder name. Please try again.")
            return

        folder_path = DESKTOP_PATH / folder_name

        if not folder_path.exists():
            logger.error("Folder not found: %s", folder_path)
            speak(f"The folder {folder_name} was not found on your desktop.")
            return

        if not VS_CODE_PATH.exists():
            logger.error("VS Code not found at %s", VS_CODE_PATH)
            speak("VS Code was not found at the specified path.")
            return

        subprocess.Popen([str(VS_CODE_PATH), str(folder_path)])
        logger.info("VS Code launched with folder: %s", folder_name)
        speak(f"Opening VS Code with the folder {folder_name}.")

    except Exception as e:
        logger.error("Error in change_vs_code_folder: %s", str(e))
        speak("An error occurred while changing the VS Code folder.")


def switch_tab():
    pyautogui.hotkey("alt", "tab")
    speak("Switching tab.")


def refresh_pc():
    # Simulate pressing the F5 key to refresh the current active window/desktop
    pyautogui.press("f5")
    speak("Refreshing your PC.")


def close_current_window():
    # Simulate Alt+F4 to close the active window
    pyautogui.hotkey("alt", "f4")
    speak("Closing the current window.")
