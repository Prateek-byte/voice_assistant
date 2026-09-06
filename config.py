"""
Centralized configuration for Dobby Voice Assistant.
All API keys, paths, and constants are defined here.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env'))

# ------------------- API KEYS -------------------
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# ------------------- GEMINI CLIENT -------------------
# Single shared Gemini client instance (new SDK)
from google import genai
gemini_client = genai.Client(api_key=GEMINI_API_KEY)

# Default Gemini model
GEMINI_MODEL = "gemini-2.0-flash"

# ------------------- PATHS -------------------
BASE_DIR = Path(os.path.dirname(os.path.abspath(__file__)))
DESKTOP_PATH = Path(os.path.join(os.environ.get('USERPROFILE', ''), 'Desktop'))
CHROME_PATH = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
BRAVE_PATH = Path(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe")
VS_CODE_PATH = Path(r"C:\Users\prate\Desktop\VS Code\Code.exe")
TESSERACT_PATH = os.getenv("TESSERACT_PATH", r"C:\Program Files\Tesseract-OCR\tesseract.exe")

# ------------------- FOLDERS -------------------
SCREENSHOTS_FOLDER = DESKTOP_PATH / 'Screenshots'
NOTES_FOLDER = DESKTOP_PATH / 'Notes'
PERSONAL_INFO_FILE = DESKTOP_PATH / 'personal_info.json'

# ------------------- CONSTANTS -------------------
# Voice recognition
LISTEN_TIMEOUT = 5
PHRASE_TIME_LIMIT = 5

# UI automation
WINDOW_MENU_DELAY = 0.2
APPLICATION_LAUNCH_DELAY = 3

# Custom word corrections for speech recognition
CUSTOM_WORDS = {
    "chat g p t": "chatgpt",
    "chat gpt":   "chatgpt",
    "open a i": "openai",
    "vs code": "vscode",
    "v s code": "vscode",
    "code forces": "codeforces",
    "code force":  "codeforces",
}

# New Feature Configurations
TODO_FILE = BASE_DIR / "todo.json"
DEFAULT_CITY = "New York"
NEWS_RSS_URL = "https://news.google.com/rss"
