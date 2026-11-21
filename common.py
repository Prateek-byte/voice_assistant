"""
Common utilities for Dobby Voice Assistant.
Provides speak() and listen_command() used by all modules.
"""

import speech_recognition as sr
import pyttsx3

from config import CUSTOM_WORDS, LISTEN_TIMEOUT, PHRASE_TIME_LIMIT

# ------------------- UI CALLBACKS -------------------
# GUI can inject a callback function to receive events:
# ui_callback("STATE", "Listening...")
# ui_callback("USER", "open chrome")
# ui_callback("DOBBY", "Opening chrome.")
ui_callback = None

# Flag: set True when the last listen_command heard audio but couldn't
# understand it.  Callers (e.g. dobby.py) can check this to decide
# whether to prompt the user to type instead of silently sleeping.
last_listen_was_unknown = False

def _emit_ui(event_type: str, message: str):
    if ui_callback:
        ui_callback(event_type, message)
    else:
        # Fallback to standard print if no UI attached
        if event_type == "USER":
            print(f"You said: {message}")
        elif event_type == "DOBBY":
            pass # Usually speak() is called anyway
        elif event_type == "ERROR":
            print(f"[ERROR] {message}")
        else:
            print(f"[{event_type}] {message}")

# ------------------- TTS ENGINE SINGLETON -------------------
_engine = None

def _get_engine():
    """Get or create the singleton TTS engine."""
    global _engine
    if _engine is None:
        try:
            _engine = pyttsx3.init()
        except Exception as e:
            print(f"[TTS WARNING] Failed to initialize pyttsx3: {e}")
            _engine = None
    return _engine

def speak(text):
    """Speak the given text using the singleton TTS engine."""
    _emit_ui("DOBBY", text)
    try:
        engine = _get_engine()
        if engine:
            engine.say(text)
            engine.runAndWait()
    except Exception as e:
        print(f"[TTS WARNING] Speech playback failed: {e}")

# ------------------- SPEECH RECOGNIZER SINGLETON -------------------
# Creating a new Recognizer + recalibrating ambient noise on *every*
# listen call was the root cause of the mic failing to pick up speech.
# The recalibration kept resetting the energy threshold, often pushing
# it too high.  Now we calibrate once and reuse the recognizer.
_recognizer = None
_calibrated = False

def _get_recognizer():
    """Get or create the singleton speech Recognizer."""
    global _recognizer
    if _recognizer is None:
        _recognizer = sr.Recognizer()
        _recognizer.dynamic_energy_threshold = True
        _recognizer.energy_threshold = 300
        _recognizer.pause_threshold = 0.8
    return _recognizer

def listen_command(timeout=LISTEN_TIMEOUT, phrase_time_limit=PHRASE_TIME_LIMIT):
    """Listen for a voice command and return it as lowercase text."""
    global _calibrated, last_listen_was_unknown
    last_listen_was_unknown = False

    r = _get_recognizer()
    with sr.Microphone() as source:
        # Calibrate ambient noise only once (longer duration for accuracy).
        if not _calibrated:
            r.adjust_for_ambient_noise(source, duration=1.0)
            # Cap threshold so a noisy room doesn't make it deaf.
            if r.energy_threshold > 4000:
                r.energy_threshold = 4000
            _calibrated = True

        _emit_ui("STATE", f"Listening... (timeout: {timeout}s)")
        try:
            audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            _emit_ui("STATE", "Processing audio...")
        except sr.WaitTimeoutError:
            _emit_ui("STATE", "Timeout (no speech detected)")
            return ""
    try:
        command = r.recognize_google(audio).lower()
        _emit_ui("USER", command)
        for wrong, correct in CUSTOM_WORDS.items():
            command = command.replace(wrong, correct)
        _emit_ui("STATE", f"Recognized: {command}")
        return command
    except sr.UnknownValueError:
        last_listen_was_unknown = True
        _emit_ui("STATE", "Heard audio, but could not understand")
        return ""
    except sr.RequestError as e:
        _emit_ui("ERROR", f"Could not request results; {e}")
        _emit_ui("STATE", "API Request Error")
        return ""
