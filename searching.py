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

def google_search(query):
    url = "https://www.google.com/search?q=" + query.replace(" ", "+")
    webbrowser.open(url)
    speak(f"Searching Google for {query}")

def open_url_in_chrome(url):
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if os.path.exists(chrome_path):
        subprocess.Popen([chrome_path, url])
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

# 11) WEATHER
# def get_weather_info(city):
#     base_url = "https://api.openweathermap.org/data/2.5/weather"
#     params = {"q": city, "appid": OPENWEATHER_API_KEY, "units": "metric"}
#     try:
#         response = requests.get(base_url, params=params)
#         data = response.json()
#         if data.get("cod") != 200:
#             speak(f"Sorry, I couldn't find weather info for {city}.")
#             return
#         desc = data["weather"][0]["description"]
#         temp = data["main"]["temp"]
#         feels_like = data["main"]["feels_like"]
#         speak(f"The weather in {city} is {desc}, temperature {temp}°C, and it feels like {feels_like}°C.")
#     except:
#         speak("Error while fetching the weather.")

# 12) NEWS
# def read_top_headlines(country_code="us"):
#     url = "https://newsapi.org/v2/top-headlines"
#     params = {"country": country_code, "apiKey": NEWS_API_KEY, "pageSize": 5}
#     try:
#         response = requests.get(url, params=params)
#         data = response.json()
#         if data.get("status") != "ok":
#             speak("I couldn't fetch the news right now.")
#             return
#         articles = data.get("articles", [])
#         if not articles:
#             speak("No news articles found.")
#             return
#         speak("Here are the top headlines:")
#         for idx, article in enumerate(articles, start=1):
#             title = article.get("title", "No title")
#             speak(f"Headline {idx}: {title}")
#     except:
#         speak("Error while fetching the news.")