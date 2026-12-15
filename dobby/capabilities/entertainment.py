"""Entertainment capabilities."""

import random
import time

import pyautogui
import requests

from dobby.audio.speech import speak


def draw_home_in_ms_paint():
    speak("Drawing a home in MS Paint. Please ensure MS Paint is open and the canvas is active.")
    time.sleep(3)  # Give you time to click on the canvas in MS Paint

    # Coordinates for the house (adjust these based on your screen and MS Paint window)
    start_x, start_y = 900, 700  # top-left corner of the house body
    width = 200  # width of the house
    height = 200  # height of the house

    # Draw the square (house body)
    pyautogui.moveTo(start_x, start_y, duration=0.5)
    pyautogui.dragRel(width, 0, duration=0.5, button="left")  # top edge
    pyautogui.dragRel(0, height, duration=0.5, button="left")  # right edge
    pyautogui.dragRel(-width, 0, duration=0.5, button="left")  # bottom edge
    pyautogui.dragRel(0, -height, duration=0.5, button="left")  # left edge back to start

    # Draw the roof (triangle on top)
    roof_peak_x = start_x + width / 2
    roof_peak_y = start_y - 100  # adjust height of the roof
    pyautogui.moveTo(start_x, start_y, duration=0.5)
    pyautogui.dragTo(roof_peak_x, roof_peak_y, duration=0.5, button="left")
    pyautogui.dragTo(start_x + width, start_y, duration=0.5, button="left")
    pyautogui.moveTo(start_x + width, start_y, duration=0.5)
    pyautogui.dragTo(start_x, start_y, duration=0.5, button="left")

    speak("Home drawn in MS Paint.")


def who_created_you():
    creator_message = (
        "I was created by Prateek Mishra who is a computer Science Engineer and ai/ml enthusiast."
    )
    speak(creator_message)


def who_are_you():
    creator_message = (
        "My name is DOBBY, I am a python based desktop assistant and help you automate your tasks."
    )
    speak(creator_message)


def tell_joke():
    jokes = [
        "Why did the scarecrow get promoted? Because he was out standing in his field!",
        "Why don't scientists trust atoms? Because they make up everything!",
        "I tried to catch fog yesterday, but I mist!",
        "I'm reading a book about anti-gravity. It's impossible to put down!",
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
    except Exception:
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
    except Exception:
        speak("There was an error getting a random quote.")
