"""
System core utilities for Dobby Voice Assistant.
Handles screenshots, system info, notes, reminders, volume, and misc system tools.
"""

import os
import datetime
import subprocess
import threading

import pyautogui
import psutil

from common import speak, listen_command


# ------------------- SCREENSHOT -------------------
def take_screenshot():
    from config import SCREENSHOTS_FOLDER
    os.makedirs(SCREENSHOTS_FOLDER, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"screenshot_{timestamp}.png"
    file_path = os.path.join(SCREENSHOTS_FOLDER, filename)

    # Capture the screenshot using pyautogui and save it
    screenshot = pyautogui.screenshot()
    screenshot.save(file_path)

    # Attempt to copy the screenshot to the clipboard
    try:
        from io import BytesIO
        import win32clipboard

        # Convert the screenshot to BMP format in memory
        output = BytesIO()
        screenshot.convert("RGB").save(output, "BMP")
        data = output.getvalue()[14:]  # BMP header must be stripped
        output.close()

        # Open the clipboard, clear it, and set the image data
        win32clipboard.OpenClipboard()
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
        win32clipboard.CloseClipboard()

        speak(f"Screenshot taken, saved as {file_path}, and copied to clipboard.")
    except Exception as e:
        speak(f"Screenshot taken and saved as {file_path}, but failed to copy to clipboard. Error: {e}")


# ------------------- SYSTEM INFO -------------------
def get_battery_level():
    try:
        battery = psutil.sensors_battery()
        if battery:
            speak(f"Your battery level is {battery.percent} percent.")
        else:
            speak("Couldn't retrieve battery info.")
    except Exception:
        speak("Error retrieving battery info.")

def get_cpu_usage():
    usage = psutil.cpu_percent(interval=1)
    speak(f"Your CPU usage is at {usage} percent.")

def get_memory_usage():
    mem = psutil.virtual_memory()
    used_gb = round(mem.used / (1024**3), 2)
    total_gb = round(mem.total / (1024**3), 2)
    speak(f"Memory usage is {used_gb}GB out of {total_gb}GB, which is {mem.percent} percent.")

def get_disk_usage():
    disk = psutil.disk_usage('/')
    used_gb = round(disk.used / (1024**3), 2)
    total_gb = round(disk.total / (1024**3), 2)
    speak(f"Disk usage is {used_gb}GB out of {total_gb}GB, which is {disk.percent} percent used.")

def get_network_usage():
    counters = psutil.net_io_counters()
    sent_mb = round(counters.bytes_sent / (1024**2), 2)
    recv_mb = round(counters.bytes_recv / (1024**2), 2)
    speak(f"You have sent {sent_mb}MB and received {recv_mb}MB of data.")


# ------------------- NOTES & REMINDERS -------------------
def take_note():
    from config import NOTES_FOLDER
    speak("What would you like me to note down?")
    note = listen_command(timeout=10, phrase_time_limit=10)
    if note:
        os.makedirs(NOTES_FOLDER, exist_ok=True)
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"note_{timestamp}.txt"
        file_path = os.path.join(NOTES_FOLDER, filename)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(note)
        speak("I've saved your note.")
    else:
        speak("No note was captured.")

def set_reminder():
    speak("What is your reminder?")
    reminder_text = listen_command(timeout=10, phrase_time_limit=10)
    if not reminder_text:
        speak("No reminder text captured.")
        return
    speak("In how many minutes should I remind you?")
    time_text = listen_command(timeout=10, phrase_time_limit=5)
    try:
        minutes = float(time_text)
        seconds = minutes * 60
    except (ValueError, TypeError):
        speak("I didn't catch the time properly.")
        return

    def reminder():
        speak(f"Reminder: {reminder_text}")

    timer = threading.Timer(seconds, reminder)
    timer.start()
    speak(f"Reminder set for {minutes} minutes from now.")


# ------------------- VOLUME CONTROL -------------------
def volume_up():
    pyautogui.press("volumeup")
    speak("Increasing volume.")

def volume_down():
    pyautogui.press("volumedown")
    speak("Decreasing volume.")

def mute_volume():
    pyautogui.press("volumemute")
    speak("Volume muted.")

def unmute_volume():
    pyautogui.press("volumemute")
    speak("Volume unmuted.")


# ------------------- FOLDER OPERATIONS -------------------
def open_specific_folder(folder_name):
    from config import DESKTOP_PATH
    folder_path = DESKTOP_PATH / folder_name
    if folder_path.exists():
        os.startfile(str(folder_path))
        speak(f"Opening folder {folder_name}.")
    else:
        speak(f"Folder {folder_name} not found on your desktop.")


# ------------------- MISC SYSTEM TOOLS -------------------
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

def close_current_window():
    # Simulate Alt+F4 to close the active window
    pyautogui.hotkey('alt', 'f4')
    speak("Closing the current window.")

def open_device_manager():
    os.system("devmgmt.msc")
    speak("Opening Device Manager.")

def open_display_settings():
    os.system("start ms-settings:display")
    speak("Opening Display Settings.")

def open_bluetooth_settings():
    os.system("start ms-settings:bluetooth")
    speak("Opening Bluetooth Settings.")

def empty_recycle_bin():
    speak("Emptying the Recycle Bin.")
    os.system("powershell.exe -command Clear-RecycleBin -Confirm:$false")