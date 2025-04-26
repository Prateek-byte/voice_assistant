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


battery_warned = False
brightness_warned = False

def get_current_brightness():
    """
    Retrieves the current screen brightness level (0-100) using a PowerShell command.
    """
    cmd = [
        "powershell",
        "(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightness).CurrentBrightness"
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    output = result.stdout.strip()
    if output.isdigit():
        return int(output)
    else:
        speak("Could not retrieve brightness.")
        return 50  # Default fallback

def monitor_system():
    """
    Monitors battery level and brightness. If the battery level falls below 20% or
    brightness reaches 100% (full brightness) for the first time, a warning message is spoken.
    """
    global battery_warned, brightness_warned
    while True:
        # Check battery level
        battery = psutil.sensors_battery()
        if battery:
            battery_percent = battery.percent
            if battery_percent < 20 and not battery_warned:
                speak("Warning: Battery level is below 20 percent. Please connect your charger.")
                battery_warned = True
        else:
            speak("Battery info is not available.")

        # Check brightness level
        brightness = get_current_brightness()
        if brightness >= 100 and not brightness_warned:
            speak("Warning: Brightness is set to maximum. Consider lowering it for better comfort.")
            brightness_warned = True

        # Check every 60 seconds
        time.sleep(60)

# To run this monitor in the background, start it in a separate thread:
def start_monitoring():
    monitor_thread = threading.Thread(target=monitor_system, daemon=True)
    monitor_thread.start()
    speak("System monitoring started.")

def get_current_brightness():
    """
    Returns the current brightness level (0-100).
    """
    cmd = [
        "powershell",
        "(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightness).CurrentBrightness"
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    output = result.stdout.strip()
    
    if output.isdigit():
        return int(output)
    else:
        # If for some reason the command didn't return an integer
        speak("Could not retrieve current brightness.")
        return 50  # Default fallback
    
def set_brightness(level):
    """
    Sets brightness to a specified level (0-100).
    """
    # Ensure level is within valid range
    level = max(0, min(100, level))
    
    cmd = f'powershell (Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1,{level})'
    os.system(cmd)
    speak(f"Setting brightness to {level} percent.")

def increase_brightness(amount=10):
    """
    Increases the brightness by the specified amount (default 10%).
    """
    current = get_current_brightness()
    new_level = current + amount
    set_brightness(new_level)
    speak(f"Increased brightness by {amount} percent.")

def decrease_brightness(amount=10):
    """
    Decreases the brightness by the specified amount (default 10%).
    """
    current = get_current_brightness()
    new_level = current - amount
    set_brightness(new_level)
    speak(f"Decreased brightness by {amount} percent.")

def tell_time():
    now = datetime.datetime.now().strftime("%I:%M %p")
    speak(f"The time is {now}")

def tell_date():
    today = datetime.date.today()
    date_str = today.strftime("%B %d, %Y")
    speak(f"Today's date is {date_str}")

# 9) JOKES, QUOTES, FACTS
def tell_joke():
    jokes = [
        "Why did the scarecrow get promoted? Because he was out standing in his field!",
        "Why don't scientists trust atoms? Because they make up everything!",
        "I tried to catch fog yesterday, but I mist!",
        "I'm reading a book about anti-gravity. It's impossible to put down!"
    ]
    speak(random.choice(jokes))

def tell_random_fact():
    try:
        response = requests.get("https://uselessfacts.jsph.pl/random.json?language=en")
        if response.status_code == 200:
            data = response.json()
            fact = data.get("text", "Couldn't fetch a fact.")
            speak(f"Here's a random fact: {fact}")
        else:
            speak("I couldn't retrieve a fact right now.")
    except:
        speak("There was an error getting a random fact.")

def tell_random_quote():
    try:
        response = requests.get("https://api.quotable.io/random")
        if response.status_code == 200:
            data = response.json()
            quote = data.get("content", "")
            author = data.get("author", "Unknown")
            speak(f"Here's a quote by {author}: {quote}")
        else:
            speak("I couldn't retrieve a quote right now.")
    except:
        speak("There was an error getting a random quote.")