"""
Creation utilities for Dobby Voice Assistant.
Handles dictionary, translation, math, file search, volume control,
drawing, identity responses, and notepad dictation.
"""

import os
import datetime
import time
import subprocess
import operator

import requests
import pyautogui
import speech_recognition as sr

from ctypes import POINTER, cast
import comtypes
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

from common import speak, listen_command
from config import gemini_client, GEMINI_MODEL


# ------------------- VOLUME (pycaw) -------------------
def _get_volume_interface():
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    volume = cast(interface, POINTER(IAudioEndpointVolume))
    return volume

def volume_full():
    volume = _get_volume_interface()
    volume.SetMasterVolumeLevelScalar(1.0, None)  # 1.0 = 100%
    speak("Volume is now set to maximum.")

def volume_empty():
    volume = _get_volume_interface()
    volume.SetMasterVolumeLevelScalar(0.0, None)  # 0.0 = 0%
    speak("Volume is now set to zero.")


# ------------------- DICTIONARY -------------------
def lookup_word(word):
    if not word:
        speak("No word provided.")
        return
    try:
        url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
        resp = requests.get(url)
        if resp.status_code == 200:
            data = resp.json()
            if data and isinstance(data, list):
                meanings = data[0].get("meanings", [])
                if meanings:
                    definitions = meanings[0].get("definitions", [])
                    if definitions:
                        definition = definitions[0].get("definition", "No definition found.")
                        speak(f"{word} means: {definition}")
                        return
        speak("I couldn't find a definition for that word.")
    except Exception:
        speak("Error while looking up the word.")

def lookup_synonyms(word):
    speak("Synonym lookup not implemented. Please use an appropriate API.")


# ------------------- TRANSLATION (Gemini) -------------------
def translate_text(text, dest_lang="en"):
    """Translates text using Gemini."""
    try:
        print(f"\n[DOBBY] Translating '{text}' to {dest_lang}...")

        response = gemini_client.models.generate_content(
            model=GEMINI_MODEL,
            contents=f"Translate the following text to {dest_lang}. Output ONLY the translated text, no quotes and no extra explanation: {text}"
        )

        result_text = response.text.strip()
        print(f"[DOBBY] Translation: {result_text}")
        speak(result_text)

    except Exception as e:
        print(f"\n[DOBBY ERROR] Translation failed: {e}\n")
        speak("Sorry, I had trouble translating that.")


# ------------------- TIME IN CITY -------------------
def time_in_city(city):
    url = f"http://worldtimeapi.org/api/timezone/{city}"
    try:
        resp = requests.get(url)
        if resp.status_code == 200:
            data = resp.json()
            datetime_str = data.get("datetime", "")
            speak(f"The local time in {city} is {datetime_str}")
        else:
            speak("I couldn't find the time for that city. Use format Region/City.")
    except Exception:
        speak("Error retrieving time.")


# ------------------- SAFE MATH EVALUATOR -------------------
# Supported operators for safe evaluation
_SAFE_OPERATORS = {
    '+': operator.add,
    '-': operator.sub,
    '*': operator.mul,
    '/': operator.truediv,
}

def _safe_eval(expr):
    """
    Safely evaluate a simple arithmetic expression.
    Supports: +, -, *, / with integer and float operands.
    Does NOT use eval() — prevents code injection.
    """
    import ast

    # Parse the expression into an AST
    tree = ast.parse(expr, mode='eval')

    def _eval_node(node):
        if isinstance(node, ast.Expression):
            return _eval_node(node.body)
        elif isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError(f"Unsupported constant: {node.value}")
        elif isinstance(node, ast.BinOp):
            left = _eval_node(node.left)
            right = _eval_node(node.right)
            op_type = type(node.op)
            ops = {
                ast.Add: operator.add,
                ast.Sub: operator.sub,
                ast.Mult: operator.mul,
                ast.Div: operator.truediv,
                ast.FloorDiv: operator.floordiv,
                ast.Mod: operator.mod,
                ast.Pow: operator.pow,
            }
            if op_type not in ops:
                raise ValueError(f"Unsupported operator: {op_type.__name__}")
            return ops[op_type](left, right)
        elif isinstance(node, ast.UnaryOp):
            operand = _eval_node(node.operand)
            if isinstance(node.op, ast.UAdd):
                return +operand
            elif isinstance(node.op, ast.USub):
                return -operand
            raise ValueError(f"Unsupported unary operator")
        else:
            raise ValueError(f"Unsupported expression: {type(node).__name__}")

    return _eval_node(tree)


def evaluate_expression(expr):
    """Evaluate a math expression from voice input safely (no eval())."""
    expr = expr.replace("plus", "+").replace("minus", "-").replace("times", "*").replace("divided by", "/")
    try:
        result = _safe_eval(expr)
        speak(f"The result is {result}")
    except Exception:
        speak("Sorry, I couldn't evaluate that expression.")


# ------------------- LOCAL FILE SEARCH -------------------
def search_local_files(filename, root_dir=None):
    if not root_dir:
        root_dir = "C:\\"
    speak(f"Searching for {filename} starting at {root_dir}. This may take some time.")
    found_paths = []
    for dirpath, _, filenames in os.walk(root_dir):
        if filename in filenames:
            found_paths.append(os.path.join(dirpath, filename))
    if found_paths:
        speak(f"I found {len(found_paths)} match(es). The first one is {found_paths[0]}")
    else:
        speak("No matching files found.")


# ------------------- DRAW IN MS PAINT -------------------
def draw_home_in_ms_paint():
    speak("Drawing a home in MS Paint. Please ensure MS Paint is open and the canvas is active.")
    time.sleep(3)  # Give you time to click on the canvas in MS Paint

    # Coordinates for the house (adjust these based on your screen and MS Paint window)
    start_x, start_y = 900, 700  # top-left corner of the house body
    width = 200  # width of the house
    height = 200  # height of the house

    # Draw the square (house body)
    pyautogui.moveTo(start_x, start_y, duration=0.5)
    pyautogui.dragRel(width, 0, duration=0.5, button='left')   # top edge
    pyautogui.dragRel(0, height, duration=0.5, button='left')   # right edge
    pyautogui.dragRel(-width, 0, duration=0.5, button='left')   # bottom edge
    pyautogui.dragRel(0, -height, duration=0.5, button='left')  # left edge back to start

    # Draw the roof (triangle on top)
    roof_peak_x = start_x + width/2
    roof_peak_y = start_y - 100  # adjust height of the roof
    pyautogui.moveTo(start_x, start_y, duration=0.5)
    pyautogui.dragTo(roof_peak_x, roof_peak_y, duration=0.5, button='left')
    pyautogui.dragTo(start_x + width, start_y, duration=0.5, button='left')
    pyautogui.moveTo(start_x + width, start_y, duration=0.5)
    pyautogui.dragTo(start_x, start_y, duration=0.5, button='left')

    speak("Home drawn in MS Paint.")


# ------------------- IDENTITY -------------------
def who_created_you():
    creator_message = "I was created by Prateek Mishra who is a computer Science Engineer and ai/ml enthusiast."
    speak(creator_message)

def who_are_you():
    creator_message = "My name is DOBBY, I am a python based desktop assistant and help you automate your tasks."
    speak(creator_message)


# ------------------- NOTEPAD DICTATION -------------------
def write_on_notepad():
    # Open Notepad
    subprocess.Popen(['notepad.exe'])
    time.sleep(2)  # Wait for Notepad to launch and get focus

    speak("Notepad is open. Please start speaking. Say 'stop writing' when you're finished.")

    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        while True:
            try:
                # Listen for a phrase with a timeout and phrase limit
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
                text = recognizer.recognize_google(audio)
                print("Recognized text:", text)

                # Check for a stop command
                if "stop writing" in text.lower():
                    speak("Stopping writing on Notepad.")
                    break

                # Simulate typing the recognized text in Notepad, then add a newline
                pyautogui.typewrite(text + "\n")
            except sr.WaitTimeoutError:
                continue  # No speech detected within the timeout period
            except sr.UnknownValueError:
                # Speech was unintelligible
                speak("I didn't catch that. Please try again.")
            except sr.RequestError as e:
                speak("Could not request results from the speech recognition service; " + str(e))
                break