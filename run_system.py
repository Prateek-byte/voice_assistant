import speech_recognition as sr
import pyttsx3
import cv2
import os
import webbrowser
import datetime
import random
import subprocess
import requests
import pyautogui
import psutil
import threading
import time
import json

import pyautogui
import pytesseract
from PIL import Image
import google.generativeai as genai
from collections import defaultdict
from difflib import SequenceMatcher



from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
import pyperclip

import comtypes
from ctypes import POINTER, cast
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
engine = pyttsx3.init()
from common import speak, listen_command, CUSTOM_WORDS

# 1) CAMERA WITH PHOTO CAPTURE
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

# 2) CREATE FOLDER ON DESKTOP
def create_folder_on_desktop(folder_name):
    desktop_path = os.path.join(os.environ['USERPROFILE'], 'Desktop')
    folder_path = os.path.join(desktop_path, folder_name)
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)
        speak(f"Folder named {folder_name} has been created on your desktop.")
    else:
        speak(f"A folder named {folder_name} already exists on your desktop.")

# 3) SING A SONG (Random YouTube link)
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

# 4) CLOSE ALL RUNNING APPS (Destructive)
def close_all_apps():
    speak("Closing all running apps. Please wait.")
    os.system('taskkill /F /FI "STATUS eq RUNNING"')

# 5) SYSTEM SLEEP
def system_sleep():
    speak("Putting the system to sleep.")
    os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")

# 6) SYSTEM SHUTDOWN
def system_shutdown():
    speak("Scheduling shutdown in 5 seconds and closing all running apps.")
    os.system("shutdown /s /t 5")
    os.system('taskkill /F /FI "STATUS eq RUNNING"')

def switch_tab():
    # Simulate Alt+Tab by pressing and releasing the keys
    pyautogui.hotkey('alt', 'tab')
    speak("Switching tab.")

# 7) OPEN COMMON APPS
def open_chrome():
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if os.path.exists(chrome_path):
        os.startfile(chrome_path)
        speak("Opening Google Chrome.")
    else:
        speak("Chrome not found.")

def open_brave():
    brave_path = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
    if os.path.exists(brave_path):
        os.startfile(brave_path)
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

def lock_pc():
    speak("Locking the PC.")
    os.system("rundll32.exe user32.dll,LockWorkStation")

def refresh_pc():
    # Simulate pressing the F5 key to refresh the current active window/desktop
    pyautogui.press('f5')
    speak("Refreshing your PC.")