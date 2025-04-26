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
# def speak(text):
#     engine.say(text)
#     engine.runAndWait()

# # ------------------- OPTIONAL LIBRARIES -------------------
# # For translation (if needed)
# try:
#     from googletrans import Translator
#     translator_available = True
# except ImportError:
#     translator_available = False

# # For Wikipedia summaries (if needed)
# try:
#     import wikipedia
#     wikipedia_available = True
# except ImportError:
#     wikipedia_available = False

# # For reading PDFs (if needed)
# try:
#     import PyPDF2
#     pdf_available = True
# except ImportError:
#     pdf_available = False

# # For Chat (requires OpenAI)
# try:
#     import openai
#     OPENAI_AVAILABLE = True
# except ImportError:
#     OPENAI_AVAILABLE = False



# Set up Gemini API key
genai.configure(api_key="AIzaSyBJ2t5hEXHrSlKXRL9e3-ILDdMdnMNqnTo")

def screenshot_to_gemini():
    # Step 1: Take a Screenshot
    screenshots_folder = os.path.join(os.environ['USERPROFILE'], 'Desktop', 'Screenshots')
    os.makedirs(screenshots_folder, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"screenshot_{timestamp}.png"
    file_path = os.path.join(screenshots_folder, filename)
    
    screenshot = pyautogui.screenshot()
    screenshot.save(file_path)
    print(f"Screenshot taken and saved as {file_path}.")

    time.sleep(1)  # Short delay to ensure the file is saved

    # Step 2: Extract text using OCR (pytesseract)
    try:
        # Ensure Tesseract path is correct
        pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        extracted_text = pytesseract.image_to_string(Image.open(file_path))
        if not extracted_text.strip():
            print("No text found in the screenshot.")
            return
        print("Extracted text from screenshot:")
        print(extracted_text)
    except Exception as e:
        print(f"Error during OCR: {e}")
        return

    # Step 3: Send the extracted text to Gemini API using a model instance
    try:
        model_instance = genai.GenerativeModel(model_name="models/gemini-1.5-pro-latest")
        response = model_instance.generate_content(f"solve this que and give only code in c++, no explanation needed:\n\n{extracted_text}")
        gemini_reply = response.text.strip()
        print("Gemini API response:")
        print(gemini_reply)
    except Exception as e:
        print(f"Error during Gemini API call: {e}")
        return

    # Step 4: Copy Gemini's response to the clipboard
    try:
        pyperclip.copy(gemini_reply)
        print("Gemini's response has been copied to the clipboard.")
        speak("Gemini's response has been copied to the clipboard.")
    except Exception as e:
        print(f"Error copying to clipboard: {e}")
        speak("Error copying to the clipboard:")

#new code applicable only for mcq type que
def mcq_to_gemini():
    # Step 1: Take a Screenshot
    screenshots_folder = os.path.join(os.environ['USERPROFILE'], 'Desktop', 'Screenshots')
    os.makedirs(screenshots_folder, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"screenshot_{timestamp}.png"
    file_path = os.path.join(screenshots_folder, filename)
    
    screenshot = pyautogui.screenshot()
    screenshot.save(file_path)
    print(f"Screenshot taken and saved as {file_path}.")

    time.sleep(1)  # Short delay to ensure the file is saved

    # Step 2: Extract text using OCR (pytesseract)
    try:
        # Ensure Tesseract path is correct
        pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        extracted_text = pytesseract.image_to_string(Image.open(file_path))
        if not extracted_text.strip():
            print("No text found in the screenshot.")
            return
        print("Extracted text from screenshot:")
        print(extracted_text)
    except Exception as e:
        print(f"Error during OCR: {e}")
        return

    # Step 3: Send the extracted text to Gemini API using a model instance
    try:
        model_instance = genai.GenerativeModel(model_name="models/gemini-1.5-pro-latest")
        response = model_instance.generate_content(f"solve this que and give only the correct answer without any explanation and comment:\n\n{extracted_text}")
        gemini_reply = response.text.strip()
        print("Gemini API response:")
        print(gemini_reply)
        speak(gemini_reply)
    except Exception as e:
        print(f"Error during Gemini API call: {e}")
        return

    # Step 4: Copy Gemini's response to the clipboard
    try:
        pyperclip.copy(gemini_reply)
        print("Gemini's response has been copied to the clipboard.")
    except Exception as e:
        print(f"Error copying to clipboard: {e}")

#new code to  generate multiple screenshots
def screenshot_multiple(scrolls=3, pause=1):
    """
    Capture multiple screenshots by scrolling down.
    'scrolls' indicates how many screenshots to take.
    """
    screenshots = []
    screenshots_folder = os.path.join(os.environ['USERPROFILE'], 'Desktop', 'Screenshots')
    os.makedirs(screenshots_folder, exist_ok=True)
    
    for i in range(scrolls):
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshot_{timestamp}_{i+1}.png"
        file_path = os.path.join(screenshots_folder, filename)
        screenshot = pyautogui.screenshot()
        screenshot.save(file_path)
        screenshots.append(file_path)
        print(f"Screenshot {i+1} taken and saved as {file_path}.")
        time.sleep(pause)
        # Scroll down the window by a fixed amount (adjust as needed)
        pyautogui.scroll(-300)  # scrolls down; negative value scrolls down
    
    return screenshots

def ocr_from_screenshots(screenshots):
    """
    Run OCR on a list of screenshots and return combined text.
    """
    all_text = ""
    pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    for image_file in screenshots:
        try:
            text = pytesseract.image_to_string(Image.open(image_file))
            all_text += text + "\n"
        except Exception as e:
            print(f"Error during OCR on {image_file}: {e}")
    return all_text

# 8)get latest message
def get_latest_message(url, username, room):
    options = Options()
    # Enable headless mode to run in the background without a visible window.
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")  # Optional: improves stability in headless mode
    
    driver = webdriver.Chrome(options=options)
    
    try:
        driver.get(url)
        time.sleep(2)  # Allow the page to load

        # Fill in the login form and submit it
        driver.find_element(By.ID, "usernameInput").send_keys(username)
        driver.find_element(By.ID, "roomInput").send_keys(room)
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        time.sleep(3)  # Wait for the chat interface to load

        # Locate the chat box element
        chat_box = driver.find_element(By.ID, "chat-box")
        
        # Wait a bit more if messages are still arriving
        time.sleep(2)
        
        # Find all messages in the chat box (they have the class "chat-message")
        messages = chat_box.find_elements(By.CLASS_NAME, "chat-message")
        if messages:
            # Adjust the index based on your chat's structure; here we take the second last message.
            latest_message = messages[-2].text
        else:
            latest_message = "No messages found."
    finally:
        driver.quit()
    
    return latest_message


def start_writing():
    # Get text from clipboard
    text = pyperclip.paste()
    if not text:
        speak("Clipboard is empty. Please copy some text first.")
        return

    # Split the text into lines
    lines = text.splitlines()
    speak("Starting to type the text from clipboard.")
    
    # Type each line with a small delay between lines
    for line in lines:
        pyautogui.write(line, interval=0.05)  # adjust interval for typing speed
        pyautogui.press('enter')
        time.sleep(0.5)  # adjust delay between lines if needed
        
    speak("Finished typing the text from clipboard.")

def click_on_clipboard_phrase(similarity_threshold=0.8):
    # Get the target text from the clipboard
    target_text = pyperclip.paste().strip()
    if not target_text:
        speak("Clipboard is empty. Please copy some text first.")
        return

    speak(f"Searching for '{target_text}' on screen.")

    # Take a screenshot of the current screen
    screenshot = pyautogui.screenshot()

    # Set Tesseract command path
    pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

    # Extract OCR data including bounding box and line number info.
    data = pytesseract.image_to_data(screenshot, output_type=pytesseract.Output.DICT)

    # Group words by (block_num, par_num, line_num) to reconstruct lines
    lines = defaultdict(list)
    for i, word in enumerate(data["text"]):
        if word.strip():
            key = (data["block_num"][i], data["par_num"][i], data["line_num"][i])
            lines[key].append({
                "text": word,
                "left": data["left"][i],
                "top": data["top"][i],
                "width": data["width"][i],
                "height": data["height"][i]
            })

    best_ratio = 0
    best_line_key = None

    # Compare each reconstructed line with the target phrase
    for key, words in lines.items():
        # Reconstruct the line text (join words with space)
        line_text = " ".join([w["text"] for w in words])
        ratio = SequenceMatcher(None, line_text.lower(), target_text.lower()).ratio()
        # Debug: print the line and its similarity ratio
        # print(f"Line: '{line_text}', Ratio: {ratio:.2f}")
        if ratio > best_ratio:
            best_ratio = ratio
            best_line_key = key

    if best_ratio >= similarity_threshold and best_line_key is not None:
        # For simplicity, click the center of the first word of the best line
        words = lines[best_line_key]
        # You could also compute an average center for the entire line if desired.
        first_word = words[0]
        center_x = first_word["left"] + first_word["width"] // 2
        center_y = first_word["top"] + first_word["height"] // 2

        pyautogui.moveTo(center_x, center_y, duration=0.25)
        pyautogui.click()
        speak(f"Clicked on the phrase '{target_text}'.")
    else:
        speak("Couldn't find the phrase on the screen.")

def press_next():
    # Take a screenshot of the current screen
    screenshot = pyautogui.screenshot()
    
    # Optionally, save the screenshot for debugging
    # screenshot.save("current_screen.png")
    
    # Use pytesseract to extract data including bounding box information.
    pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    data = pytesseract.image_to_data(screenshot, output_type=pytesseract.Output.DICT)
    
    # Initialize a flag to check if we found the word "next"
    found = False
    
    # Iterate over each detected word
    for i, word in enumerate(data["text"]):
        if word.strip().lower() == "submit":
            # Get the bounding box for the detected word
            x = data["left"][i]
            y = data["top"][i]
            w = data["width"][i]
            h = data["height"][i]
            
            # Compute the center coordinates of the bounding box
            center_x = x + w // 2
            center_y = y + h // 2
            
            # Move the mouse to the center and click
            pyautogui.moveTo(center_x, center_y, duration=0.25)
            pyautogui.click()
            
            # Optionally, provide voice feedback or a print statement
            speak("Next button clicked.")
            found = True
            break  # Exit the loop once the first "next" is found
    
    if not found:
        speak("I couldn't find the next button on the screen.")

def screenshot_to_gemini_multiscroll():
    # Capture multiple screenshots by scrolling
    screenshots = screenshot_multiple(scrolls=3, pause=1)
    
    # Combine the OCR results from each screenshot
    extracted_text = ocr_from_screenshots(screenshots)
    if not extracted_text.strip():
        print("No text found in the screenshots.")
        return
    print("Combined extracted text from screenshots:")
    print(extracted_text)
    
    # Send the extracted text to Gemini API using a model instance
    try:
        model_instance = genai.GenerativeModel(model_name="models/gemini-1.5-pro-latest")
        response = model_instance.generate_content(
            f"solve this que and give only code in c++, no explanation needed:\n\n{extracted_text}"
        )
        gemini_reply = response.text.strip()
        print("Gemini API response:")
        print(gemini_reply)
    except Exception as e:
        print(f"Error during Gemini API call: {e}")
        return

    # Copy Gemini's response to the clipboard
    try:
        pyperclip.copy(gemini_reply)
        print("Gemini's response has been copied to the clipboard.")
    except Exception as e:
        print(f"Error copying to clipboard: {e}")