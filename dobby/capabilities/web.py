"""
Search utilities for Dobby Voice Assistant.
Handles Google, YouTube, and Chrome-based searches.
"""

import subprocess
import webbrowser

from dobby.audio.speech import speak


def google_search(query):
    url = "https://www.google.com/search?q=" + query.replace(" ", "+")
    webbrowser.open(url)
    speak(f"Searching Google for {query}")


def open_url_in_chrome(url):
    from dobby.config import CHROME_PATH

    if CHROME_PATH.exists():
        subprocess.Popen([str(CHROME_PATH), url])
    else:
        speak("Chrome not found.")


def search_on_chrome(query):
    if not query:
        speak("What would you like me to search for on Chrome?")
        return
    url = "https://www.google.com/search?q=" + query.replace(" ", "+")
    open_url_in_chrome(url)
    speak(f"Searching on Chrome for {query}")


def search_youtube_on_chrome(query):
    if not query:
        speak("What would you like me to search for on YouTube?")
        return
    url = "https://www.youtube.com/results?search_query=" + query.replace(" ", "+")
    open_url_in_chrome(url)
    speak(f"Searching YouTube on Chrome for {query}")
