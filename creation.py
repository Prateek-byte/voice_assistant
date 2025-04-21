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


 #(A) Email - Send & Read (Placeholder functions; configure with your SMTP/IMAP)
import smtplib, imaplib, email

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



# def send_email():
#     speak("Who is the recipient?")
#     recipient = listen_command(timeout=8, phrase_time_limit=5)
#     speak("What is the subject?")
#     subject = listen_command(timeout=8, phrase_time_limit=8)
#     speak("What is the message?")
#     body = listen_command(timeout=15, phrase_time_limit=15)
#     message = f"Subject: {subject}\n\n{body}"
#     try:
#         with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
#             server.starttls()
#             server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
#             server.sendmail(EMAIL_ADDRESS, recipient, message)
#         speak("Email sent successfully.")
#     except Exception as e:
#         speak(f"Error sending email: {e}")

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



# def read_unread_emails():
#     try:
#         mail = imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
#         mail.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
#         mail.select("inbox")
#         status, messages = mail.search(None, '(UNSEEN)')
#         unread_ids = messages[0].split()
#         if not unread_ids:
#             speak("No unread emails.")
#             return
#         speak(f"You have {len(unread_ids)} unread emails.")
#         for i, email_id in enumerate(unread_ids, 1):
#             typ, msg_data = mail.fetch(email_id, '(RFC822)')
#             msg = email.message_from_bytes(msg_data[0][1])
#             subject = msg.get("Subject", "")
#             from_ = msg.get("From", "")
#             speak(f"Email {i} from {from_}, subject: {subject}")
#             if i >= 5:
#                 break
#     except Exception as e:
#         speak(f"Error reading emails: {e}")

# (B) Dictionary & Synonyms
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
    except:
        speak("Error while looking up the word.")

def lookup_synonyms(word):
    speak("Synonym lookup not implemented. Please use an appropriate API.")

# (C) Translation
def translate_text(text, dest_lang="en"):
    if not translator_available:
        speak("Translation feature not available. Install googletrans==4.0.0-rc1.")
        return
    try:
        translator = Translator()
        result = translator.translate(text, dest=dest_lang)
        speak(f"Translated text: {result.text}")
    except Exception as e:
        speak(f"Error translating: {e}")

# (D) Time in Another City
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
    except:
        speak("Error retrieving time.")

# (E) Arithmetic
def evaluate_expression(expr):
    expr = expr.replace("plus", "+").replace("minus", "-").replace("times", "*").replace("divided by", "/")
    try:
        result = eval(expr)
        speak(f"The result is {result}")
    except:
        speak("Sorry, I couldn't evaluate that expression.")

# (F) Local File Search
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


    



def draw_home_in_ms_paint():
    speak("Drawing a home in MS Paint. Please ensure MS Paint is open and the canvas is active.")
    time.sleep(3)  # Give you time to click on the canvas in MS Paint
    
    # Coordinates for the house (adjust these based on your screen and MS Paint window)
    # Drawing the square for the house body
    start_x, start_y = 900, 700  # top-left corner of the house body
    width = 200  # width of the house
    height = 200  # height of the house

    # Draw the square (house body)
    pyautogui.moveTo(start_x, start_y, duration=0.5)
    pyautogui.dragRel(width, 0, duration=0.5, button='left')   # top edge
    pyautogui.dragRel(0, height, duration=0.5, button='left')  # right edge
    pyautogui.dragRel(-width, 0, duration=0.5, button='left')  # bottom edge
    pyautogui.dragRel(0, -height, duration=0.5, button='left') # left edge back to start

    # Draw the roof (triangle on top)
    roof_peak_x = start_x + width/2
    roof_peak_y = start_y - 100  # adjust height of the roof
    pyautogui.moveTo(start_x, start_y, duration=0.5)  # start at the top-left of the square
    pyautogui.dragTo(roof_peak_x, roof_peak_y, duration=0.5, button='left')  # draw left side of roof
    pyautogui.dragTo(start_x + width, start_y, duration=0.5, button='left')  # draw right side of roof
    pyautogui.moveTo(start_x + width, start_y, duration=0.5)
    pyautogui.dragTo(start_x, start_y, duration=0.5, button='left')  # close the roof
    
    speak("Home drawn in MS Paint.")



def who_created_you():
    # You can customize the message as needed
    creator_message = "I was created by Prateek Mishra who is  a computer Science Engineer and ai/ml enthusiast."
    speak(creator_message)

def who_are_you():
    # You can customize the message as needed
    creator_message = "My name is DOBBY, I am a python based desktop assistant and help you automate your tasks."
    speak(creator_message)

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