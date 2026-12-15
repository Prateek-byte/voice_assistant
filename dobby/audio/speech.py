"""
Speech input and output for Dobby.
UI events are delivered through the shared runtime channels.
"""

import threading
from contextlib import contextmanager
from contextvars import ContextVar

from dobby.config import CUSTOM_WORDS, LISTEN_TIMEOUT, PHRASE_TIME_LIMIT
from dobby.runtime import runtime

# Flag: set True when the last listen_command heard audio but couldn't
# understand it.  Callers (e.g. dobby.py) can check this to decide
# whether to prompt the user to type instead of silently sleeping.
last_listen_was_unknown = False


def _emit_ui(event_type: str, message: str):
    runtime.emit(event_type, message)


# Lazy speech-engine access with serialized playback.
_speech_state = threading.local()
_speech_lock = threading.RLock()
_listen_lock = threading.Lock()
_tool_output = ContextVar("dobby_tool_output", default=None)


@contextmanager
def capture_tool_output():
    """Return actual spoken tool results to the model, not just a canned acknowledgement."""
    captured = []
    token = _tool_output.set(captured)
    try:
        yield captured
    finally:
        _tool_output.reset(token)


def _get_engine():
    """Get the calling thread's cached speech-engine reference."""
    if getattr(_speech_state, "engine", None) is None:
        try:
            import pyttsx3

            _speech_state.engine = pyttsx3.init()
        except Exception as e:
            print(f"[TTS WARNING] Failed to initialize pyttsx3: {e}")
            _speech_state.engine = None
    return _speech_state.engine


def speak(text):
    """Emit text and serialize speech playback across callers."""
    captured = _tool_output.get()
    if captured is not None:
        captured.append(str(text))
        _emit_ui("ACTIVITY", str(text))
    else:
        _emit_ui("DOBBY", str(text))
    if not runtime.speech_enabled.is_set() or runtime.stop_event.is_set():
        return
    try:
        with _speech_lock:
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
        import speech_recognition as sr

        _recognizer = sr.Recognizer()
        _recognizer.dynamic_energy_threshold = True
        _recognizer.energy_threshold = 300
        _recognizer.pause_threshold = 0.8
    return _recognizer


def listen_command(timeout=LISTEN_TIMEOUT, phrase_time_limit=PHRASE_TIME_LIMIT):
    """Listen for a voice command and return it as lowercase text."""
    with _listen_lock:
        if runtime.stop_event.is_set():
            return ""
        return _listen_command(timeout, phrase_time_limit)


def _listen_command(timeout, phrase_time_limit):
    import speech_recognition as sr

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
