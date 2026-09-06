"""
System runner utilities for Dobby Voice Assistant.
Handles app launching, camera, power management, and basic system operations.
"""

import os
import random
import subprocess
import time
import webbrowser

import cv2
import pyautogui

from common import speak, listen_command

# ------------------- MEDIA CONTROLS -------------------
def play_pause_media():
    pyautogui.press('playpause')
    speak("Toggled media playback.")

def next_track():
    pyautogui.press('nexttrack')
    speak("Skipping to next track.")

def prev_track():
    pyautogui.press('prevtrack')
    speak("Playing previous track.")


# ------------------- CAMERA -------------------
def open_camera():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        speak("Unable to open camera.")
        return
    speak("Camera is open. Say 'take photo' to capture an image, or 'quit camera' to exit.")
    photo_count = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        cv2.imshow("Camera", frame)
        command = listen_command(timeout=0.5, phrase_time_limit=1)
        if command:
            if "take photo" in command:
                photo_count += 1
                filename = f"photo_{photo_count}.png"
                cv2.imwrite(filename, frame)
                speak(f"Photo saved as {filename}.")
            elif "quit camera" in command:
                break
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    cap.release()
    cv2.destroyAllWindows()
    speak("Camera closed.")


# ------------------- FOLDER CREATION -------------------
def create_folder_on_desktop(folder_name):
    from config import DESKTOP_PATH
    folder_path = DESKTOP_PATH / folder_name
    if not folder_path.exists():
        folder_path.mkdir(parents=True)
        speak(f"Folder named {folder_name} has been created on your desktop.")
    else:
        speak(f"A folder named {folder_name} already exists on your desktop.")


# ------------------- SONGS -------------------
def sing_a_song():
    songs = [
        "https://www.youtube.com/watch?v=p_eq98EINOI&list=RDMMp_eq98EINOI&start_radio=1",
        "https://www.youtube.com/watch?v=1-xGerv5FOk&list=RDMMp_eq98EINOI&index=5",
        "https://www.youtube.com/watch?v=QAyfHZ0DeVo&list=RDMMp_eq98EINOI&index=6",
        "https://www.youtube.com/watch?v=nYh-n7EOtMA&list=RDMMp_eq98EINOI&index=8",
        "https://www.youtube.com/watch?v=jADTdg-o8i0&list=RDMMp_eq98EINOI&index=18",
        "https://www.youtube.com/watch?v=TNRO6WISas4&list=RDMMp_eq98EINOI&index=35",
        "https://www.youtube.com/watch?v=wJnBTPUQS5A&list=RDMMp_eq98EINOI&index=38",
        "https://www.youtube.com/watch?v=kyLuzKbgXAs&list=RDMMp_eq98EINOI&index=2",
        "https://www.youtube.com/watch?v=VEZwQvspxtY&list=RDMMp_eq98EINOI&index=5",
    ]
    url = random.choice(songs)
    webbrowser.open(url)
    speak("Here is a song for you. Enjoy!")


# ------------------- SYSTEM POWER -------------------
def close_all_apps():
    speak("Closing all running apps. Please wait.")
    os.system('taskkill /F /FI "STATUS eq RUNNING"')

def system_sleep():
    speak("Putting the system to sleep.")
    os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")

def system_shutdown():
    speak("Scheduling shutdown in 5 seconds and closing all running apps.")
    os.system("shutdown /s /t 5")
    os.system('taskkill /F /FI "STATUS eq RUNNING"')

def refresh_pc():
    # Simulate pressing the F5 key to refresh the current active window/desktop
    pyautogui.press('f5')
    speak("Refreshing your PC.")


# ------------------- TAB/WINDOW -------------------
def switch_tab():
    pyautogui.hotkey('alt', 'tab')
    speak("Switching tab.")

def lock_pc():
    speak("Locking the PC.")
    os.system("rundll32.exe user32.dll,LockWorkStation")


# ------------------- APP LAUNCHERS -------------------
def open_chrome():
    from config import CHROME_PATH
    if CHROME_PATH.exists():
        os.startfile(str(CHROME_PATH))
        speak("Opening Google Chrome.")
    else:
        speak("Chrome not found.")

def open_brave():
    from config import BRAVE_PATH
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
        os.path.join(os.environ.get('LOCALAPPDATA', ''), 'WhatsApp', 'WhatsApp.exe'),
        os.path.join(os.environ.get('PROGRAMFILES', ''), 'WhatsApp', 'WhatsApp.exe'),
        os.path.join(os.environ.get('PROGRAMFILES(X86)', ''), 'WhatsApp', 'WhatsApp.exe'),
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
        os.path.join(os.environ.get('PROGRAMDATA', 'C:\\ProgramData'), 'Microsoft', 'Windows', 'Start Menu', 'Programs'),
        os.path.join(os.environ.get('APPDATA', ''), 'Microsoft', 'Windows', 'Start Menu', 'Programs')
    ]
    
    for base_path in start_menu_paths:
        if not os.path.exists(base_path):
            continue
            
        for root, _, files in os.walk(base_path):
            for file in files:
                if file.endswith('.lnk') and app_name.lower() in file.lower():
                    filepath = os.path.join(root, file)
                    try:
                        os.startfile(filepath)
                        speak(f"Opening {file.replace('.lnk', '')}.")
                        return True
                    except Exception as e:
                        print(f"[DOBBY] Error launching {filepath}: {e}")
    
    speak(f"I couldn't find an application named {app_name} installed on your system.")
    return False