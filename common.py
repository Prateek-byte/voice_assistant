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

CUSTOM_WORDS = {
    "chat g p t": "chatgpt",
    "chat gpt":   "chatgpt",
    "code forces": "codeforces",
    "code force":  "codeforces",
}

def speak(text):
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()

def listen_command(timeout=5, phrase_time_limit=5):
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
