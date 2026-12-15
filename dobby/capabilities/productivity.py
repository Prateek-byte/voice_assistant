"""Productivity capabilities."""

import datetime
import os
import subprocess
import threading
import time

import pyautogui
import speech_recognition as sr

from dobby.audio.speech import listen_command, speak


def take_note():
    from dobby.config import NOTES_FOLDER

    speak("What would you like me to note down?")
    note = listen_command(timeout=10, phrase_time_limit=10)
    if note:
        os.makedirs(NOTES_FOLDER, exist_ok=True)
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"note_{timestamp}.txt"
        file_path = os.path.join(NOTES_FOLDER, filename)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(note)
        speak("I've saved your note.")
    else:
        speak("No note was captured.")


def set_reminder():
    speak("What is your reminder?")
    reminder_text = listen_command(timeout=10, phrase_time_limit=10)
    if not reminder_text:
        speak("No reminder text captured.")
        return
    speak("In how many minutes should I remind you?")
    time_text = listen_command(timeout=10, phrase_time_limit=5)
    try:
        minutes = float(time_text)
        seconds = minutes * 60
    except (ValueError, TypeError):
        speak("I didn't catch the time properly.")
        return

    def reminder():
        speak(f"Reminder: {reminder_text}")

    timer = threading.Timer(seconds, reminder)
    timer.start()
    speak(f"Reminder set for {minutes} minutes from now.")


def write_on_notepad():
    # Open Notepad
    subprocess.Popen(["notepad.exe"])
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
