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

# ------------------- OPTIONAL LIBRARIES -------------------
# For translation (if needed)
try:
    from googletrans import Translator
    translator_available = True
except ImportError:
    translator_available = False

# For Wikipedia summaries (if needed)
try:
    import wikipedia
    wikipedia_available = True
except ImportError:
    wikipedia_available = False

# For reading PDFs (if needed)
try:
    import PyPDF2
    pdf_available = True
except ImportError:
    pdf_available = False

# For Chat (requires OpenAI)
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False



# Set up Gemini API key
genai.configure(api_key="AIzaSyBJ2t5hEXHrSlKXRL9e3-ILDdMdnMNqnTo")


# (G) Toggle Wi-Fi
def toggle_wifi(enable=True):
    interface = "Wi-Fi"
    if enable:
        speak("Enabling Wi-Fi.")
        os.system(f'netsh interface set interface "{interface}" enabled')
    else:
        speak("Disabling Wi-Fi.")
        os.system(f'netsh interface set interface "{interface}" disabled')

# (H) Change Wallpaper
def change_wallpaper(image_path):
    if not os.path.exists(image_path):
        speak("Wallpaper image not found.")
        return
    speak("Changing wallpaper.")
    command = f'powershell.exe -command (Add-Type -MemberDefinition \'[DllImport("user32.dll")]public static extern int SystemParametersInfo(int uAction, int uParam, string lpvParam, int fuWinIni);\' -Name WallpaperChanger -Namespace WinAPI ) | Out-Null;[WinAPI.WallpaperChanger]::SystemParametersInfo(20, 0, "{image_path}", 0)'
    os.system(command)

# (I) Read PDF
def read_pdf(pdf_path, start_page=1, end_page=None):
    if not pdf_available:
        speak("PDF reading not available. Install PyPDF2.")
        return
    if not os.path.exists(pdf_path):
        speak("PDF file not found.")
        return
    try:
        with open(pdf_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            total_pages = len(reader.pages)
            if not end_page or end_page > total_pages:
                end_page = total_pages
            text = ""
            for page in range(start_page - 1, end_page):
                text += reader.pages[page].extract_text() + "\n"
            speak(text)
    except Exception as e:
        speak(f"Error reading PDF: {e}")

# (J) Wikipedia Summary
def wikipedia_summary(query, sentences=2):
    if not wikipedia_available:
        speak("Wikipedia feature not available. Install the 'wikipedia' library.")
        return
    try:
        result = wikipedia.summary(query, sentences=sentences)
        speak(result)
    except Exception as e:
        speak(f"Error fetching Wikipedia summary: {e}")

