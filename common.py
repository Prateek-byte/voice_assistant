"""
Common utilities for Dobby Voice Assistant.
Provides speak() and listen_command() used by all modules.
"""

import speech_recognition as sr
import pyttsx3

from config import CUSTOM_WORDS, LISTEN_TIMEOUT, PHRASE_TIME_LIMIT

# ------------------- TTS ENGINE SINGLETON -------------------
_engine = None

def _get_engine():
    """Get or create the singleton TTS engine."""
    global _engine
    if _engine is None:
        _engine = pyttsx3.init()
    return _engine

def speak(text):
    """Speak the given text using the singleton TTS engine."""
    engine = _get_engine()
    engine.say(text)
    engine.runAndWait()

def listen_command(timeout=LISTEN_TIMEOUT, phrase_time_limit=PHRASE_TIME_LIMIT):
    """Listen for a voice command and return it as lowercase text."""
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print(f"Listening... (timeout: {timeout}s, phrase time limit: {phrase_time_limit}s)")
        try:
            audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        except sr.WaitTimeoutError:
            return ""
    try:
        command = r.recognize_google(audio).lower()
        print(f"You said: {command}")
        for wrong, correct in CUSTOM_WORDS.items():
            command = command.replace(wrong, correct)
        return command
    except sr.UnknownValueError:
        return ""
    except sr.RequestError as e:
        print(f"Could not request results; {e}")
        return ""
