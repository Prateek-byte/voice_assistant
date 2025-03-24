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


from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
import pyperclip

import comtypes
from ctypes import POINTER, cast
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

# ------------------- OPTIONAL LIBRARIES -------------------
# For translation (if needed)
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

# ---------------------- API KEYS & CONFIG ----------------------
OPENWEATHER_API_KEY = "YOUR_OPENWEATHERMAP_API_KEY"
NEWS_API_KEY = "YOUR_NEWSAPI_API_KEY"
# Set your OpenAI API key below if you want conversation mode:
OPENAI_API_KEY = "YOUR_OPENAI_API_KEY"
if OPENAI_AVAILABLE:
    openai.api_key = OPENAI_API_KEY

# File to store your personal info (stored on Desktop)
PERSONAL_INFO_FILE = os.path.join(os.environ['USERPROFILE'], 'Desktop', 'personal_info.json')

# Words that often get misrecognized
CUSTOM_WORDS = {
    "chat g p t": "chatgpt",
    "chat gpt":   "chatgpt",
    "code forces": "codeforces",
    "code force":  "codeforces",
}

# ---------------------- UTILITY FUNCTIONS ----------------------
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

# ---------------------- PERSONAL INFO FUNCTIONS ----------------------
def load_personal_info():
    if os.path.exists(PERSONAL_INFO_FILE):
        try:
            with open(PERSONAL_INFO_FILE, 'r', encoding='utf-8') as f:
                info = json.load(f)
            return info
        except:
            return {}
    return {}

def save_personal_info(info):
    try:
        with open(PERSONAL_INFO_FILE, 'w', encoding='utf-8') as f:
            json.dump(info, f)
    except Exception as e:
        speak("Error saving personal info.")

def get_current_brightness():
    """
    Returns the current brightness level (0-100).
    """
    cmd = [
        "powershell",
        "(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightness).CurrentBrightness"
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    output = result.stdout.strip()
    
    if output.isdigit():
        return int(output)
    else:
        # If for some reason the command didn't return an integer
        speak("Could not retrieve current brightness.")
        return 50  # Default fallback
    
def set_brightness(level):
    """
    Sets brightness to a specified level (0-100).
    """
    # Ensure level is within valid range
    level = max(0, min(100, level))
    
    cmd = f'powershell (Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1,{level})'
    os.system(cmd)
    speak(f"Setting brightness to {level} percent.")

def increase_brightness(amount=10):
    """
    Increases the brightness by the specified amount (default 10%).
    """
    current = get_current_brightness()
    new_level = current + amount
    set_brightness(new_level)
    speak(f"Increased brightness by {amount} percent.")

def decrease_brightness(amount=10):
    """
    Decreases the brightness by the specified amount (default 10%).
    """
    current = get_current_brightness()
    new_level = current - amount
    set_brightness(new_level)
    speak(f"Decreased brightness by {amount} percent.")

def ensure_personal_info():
    info = load_personal_info()
    if "name" not in info or not info["name"]:
        speak("I don't know your name yet. What is your name?")
        name = listen_command(timeout=10, phrase_time_limit=5)
        if name:
            info["name"] = name.title()
            save_personal_info(info)
            speak(f"Nice to meet you, {info['name']}.")
        else:
            info["name"] = "Friend"
            save_personal_info(info)
    return info

# ---------------------- CORE FUNCTIONALITIES ----------------------
# 1) CAMERA WITH PHOTO CAPTURE
def open_camera():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        speak("Unable to open camera.")
        return
    speak("Camera is open. Say 'take photo' to capture an image, or 'quit camera' to exit.")
    photo_count = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        cv2.imshow("Camera", frame)
        command = listen_command(timeout=0.5, phrase_time_limit=1)
        if command:
            if "take photo" in command:
                photo_count += 1
                filename = f"photo_{photo_count}.png"
                cv2.imwrite(filename, frame)
                speak(f"Photo saved as {filename}.")
            elif "quit camera" in command:
                break
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    cap.release()
    cv2.destroyAllWindows()
    speak("Camera closed.")

# 2) CREATE FOLDER ON DESKTOP
def create_folder_on_desktop(folder_name):
    desktop_path = os.path.join(os.environ['USERPROFILE'], 'Desktop')
    folder_path = os.path.join(desktop_path, folder_name)
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)
        speak(f"Folder named {folder_name} has been created on your desktop.")
    else:
        speak(f"A folder named {folder_name} already exists on your desktop.")

# 3) SING A SONG (Random YouTube link)
def sing_a_song():
    songs = [
        "https://www.youtube.com/watch?v=p_eq98EINOI&list=RDMMp_eq98EINOI&start_radio=1",
        "https://www.youtube.com/watch?v=1-xGerv5FOk&list=RDMMp_eq98EINOI&index=5",
        "https://www.youtube.com/watch?v=QAyfHZ0DeVo&list=RDMMp_eq98EINOI&index=6",
        "https://www.youtube.com/watch?v=nYh-n7EOtMA&list=RDMMp_eq98EINOI&index=8",
        "https://www.youtube.com/watch?v=jADTdg-o8i0&list=RDMMp_eq98EINOI&index=18",
        "https://www.youtube.com/watch?v=TNRO6WISas4&list=RDMMp_eq98EINOI&index=35",
        "https://www.youtube.com/watch?v=wJnBTPUQS5A&list=RDMMp_eq98EINOI&index=38",
    ]
    url = random.choice(songs)
    webbrowser.open(url)
    speak("Here is a song for you. Enjoy!")

# 4) CLOSE ALL RUNNING APPS (Destructive)
def close_all_apps():
    speak("Closing all running apps. Please wait.")
    os.system('taskkill /F /FI "STATUS eq RUNNING"')

# 5) SYSTEM SLEEP
def system_sleep():
    speak("Putting the system to sleep.")
    os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")

# 6) SYSTEM SHUTDOWN
def system_shutdown():
    speak("Scheduling shutdown in 5 seconds and closing all running apps.")
    os.system("shutdown /s /t 5")
    os.system('taskkill /F /FI "STATUS eq RUNNING"')

# 7) OPEN COMMON APPS
def open_chrome():
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if os.path.exists(chrome_path):
        os.startfile(chrome_path)
        speak("Opening Google Chrome.")
    else:
        speak("Chrome not found.")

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

def open_brave():
    brave_path = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
    if os.path.exists(brave_path):
        os.startfile(brave_path)
        speak("Opening Brave browser.")
    else:
        speak("Brave browser not found.")

def open_file_manager():
    os.startfile("explorer.exe")
    speak("Opening File Explorer.")

def open_youtube():
    webbrowser.open("https://www.youtube.com")
    speak("Opening YouTube.")

def open_whatsapp():
    possible_paths = [
        os.path.join(os.environ.get('LOCALAPPDATA', ''), 'WhatsApp', 'WhatsApp.exe'),
        os.path.join(os.environ.get('PROGRAMFILES', ''), 'WhatsApp', 'WhatsApp.exe'),
        os.path.join(os.environ.get('PROGRAMFILES(X86)', ''), 'WhatsApp', 'WhatsApp.exe'),
    ]
    for path in possible_paths:
        if os.path.exists(path):
            os.startfile(path)
            speak("Opening WhatsApp Desktop.")
            return
    webbrowser.open("https://web.whatsapp.com")
    speak("Opening WhatsApp Web.")

def open_calculator():
    os.system("calc.exe")
    speak("Opening Calculator.")

def open_notepad():
    os.system("notepad.exe")
    speak("Opening Notepad.")

def open_task_manager():
    os.system("taskmgr.exe")
    speak("Opening Task Manager.")

def open_settings():
    os.system("start ms-settings:")
    speak("Opening Settings.")

def lock_pc():
    speak("Locking the PC.")
    os.system("rundll32.exe user32.dll,LockWorkStation")

# 8) DATE & TIME
def tell_time():
    now = datetime.datetime.now().strftime("%I:%M %p")
    speak(f"The time is {now}")

def tell_date():
    today = datetime.date.today()
    date_str = today.strftime("%B %d, %Y")
    speak(f"Today's date is {date_str}")

# 9) JOKES, QUOTES, FACTS
def tell_joke():
    jokes = [
        "Why did the scarecrow get promoted? Because he was out standing in his field!",
        "Why don't scientists trust atoms? Because they make up everything!",
        "I tried to catch fog yesterday, but I mist!",
        "I'm reading a book about anti-gravity. It's impossible to put down!"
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
    except:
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
    except:
        speak("There was an error getting a random quote.")

# 10) SEARCH & INTERNET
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
def get_weather_info(city):
    base_url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "appid": OPENWEATHER_API_KEY, "units": "metric"}
    try:
        response = requests.get(base_url, params=params)
        data = response.json()
        if data.get("cod") != 200:
            speak(f"Sorry, I couldn't find weather info for {city}.")
            return
        desc = data["weather"][0]["description"]
        temp = data["main"]["temp"]
        feels_like = data["main"]["feels_like"]
        speak(f"The weather in {city} is {desc}, temperature {temp}°C, and it feels like {feels_like}°C.")
    except:
        speak("Error while fetching the weather.")

# 12) NEWS
def read_top_headlines(country_code="us"):
    url = "https://newsapi.org/v2/top-headlines"
    params = {"country": country_code, "apiKey": NEWS_API_KEY, "pageSize": 5}
    try:
        response = requests.get(url, params=params)
        data = response.json()
        if data.get("status") != "ok":
            speak("I couldn't fetch the news right now.")
            return
        articles = data.get("articles", [])
        if not articles:
            speak("No news articles found.")
            return
        speak("Here are the top headlines:")
        for idx, article in enumerate(articles, start=1):
            title = article.get("title", "No title")
            speak(f"Headline {idx}: {title}")
    except:
        speak("Error while fetching the news.")

# 13) SCREENSHOT
def take_screenshot():
    screenshots_folder = os.path.join(os.environ['USERPROFILE'], 'Desktop', 'Screenshots')
    os.makedirs(screenshots_folder, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"screenshot_{timestamp}.png"
    file_path = os.path.join(screenshots_folder, filename)
    
    # Capture the screenshot using pyautogui and save it
    screenshot = pyautogui.screenshot()
    screenshot.save(file_path)
    
    # Attempt to copy the screenshot to the clipboard
    try:
        from io import BytesIO
        import win32clipboard
        
        # Convert the screenshot to BMP format in memory
        output = BytesIO()
        screenshot.convert("RGB").save(output, "BMP")
        data = output.getvalue()[14:]  # BMP header must be stripped
        output.close()
        
        # Open the clipboard, clear it, and set the image data
        win32clipboard.OpenClipboard()
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
        win32clipboard.CloseClipboard()
        
        speak(f"Screenshot taken, saved as {file_path}, and copied to clipboard.")
    except Exception as e:
        speak(f"Screenshot taken and saved as {file_path}, but failed to copy to clipboard. Error: {e}")

# 14) SYSTEM INFO (Battery, CPU, Memory, Disk, Network)
def get_battery_level():
    try:
        battery = psutil.sensors_battery()
        if battery:
            speak(f"Your battery level is {battery.percent} percent.")
        else:
            speak("Couldn't retrieve battery info.")
    except:
        speak("Error retrieving battery info.")

def get_cpu_usage():
    usage = psutil.cpu_percent(interval=1)
    speak(f"Your CPU usage is at {usage} percent.")

def get_memory_usage():
    mem = psutil.virtual_memory()
    used_gb = round(mem.used / (1024**3), 2)
    total_gb = round(mem.total / (1024**3), 2)
    speak(f"Memory usage is {used_gb}GB out of {total_gb}GB, which is {mem.percent} percent.")

def get_disk_usage():
    disk = psutil.disk_usage('/')
    used_gb = round(disk.used / (1024**3), 2)
    total_gb = round(disk.total / (1024**3), 2)
    speak(f"Disk usage is {used_gb}GB out of {total_gb}GB, which is {disk.percent} percent used.")

def get_network_usage():
    counters = psutil.net_io_counters()
    sent_mb = round(counters.bytes_sent / (1024**2), 2)
    recv_mb = round(counters.bytes_recv / (1024**2), 2)
    speak(f"You have sent {sent_mb}MB and received {recv_mb}MB of data.")

# 15) NOTES & REMINDERS
def take_note():
    speak("What would you like me to note down?")
    note = listen_command(timeout=10, phrase_time_limit=10)
    if note:
        notes_folder = os.path.join(os.environ['USERPROFILE'], 'Desktop', 'Notes')
        os.makedirs(notes_folder, exist_ok=True)
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"note_{timestamp}.txt"
        file_path = os.path.join(notes_folder, filename)
        with open(file_path, 'w', encoding='utf-8') as f:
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
    except:
        speak("I didn't catch the time properly.")
        return

    def reminder():
        speak(f"Reminder: {reminder_text}")

    timer = threading.Timer(seconds, reminder)
    timer.start()
    speak(f"Reminder set for {minutes} minutes from now.")

# 16) VOLUME CONTROL
def volume_up():
    pyautogui.press("volumeup")
    speak("Increasing volume.")

def volume_down():
    pyautogui.press("volumedown")
    speak("Decreasing volume.")

def mute_volume():
    pyautogui.press("volumemute")
    speak("Volume muted.")

def unmute_volume():
    pyautogui.press("volumemute")
    speak("Volume unmuted.")

# 17) OPEN SPECIFIC FOLDER ON DESKTOP
def open_specific_folder(folder_name):
    folder_path = os.path.join(os.environ['USERPROFILE'], 'Desktop', folder_name)
    if os.path.exists(folder_path):
        os.startfile(folder_path)
        speak(f"Opening folder {folder_name}.")
    else:
        speak(f"Folder {folder_name} not found on your desktop.")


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
    except Exception as e:
        print(f"Error copying to clipboard: {e}")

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

# 18) MISC. SYSTEM TOOLS
def open_command_prompt():
    os.system("start cmd")
    speak("Opening Command Prompt.")

def open_powershell():
    os.system("start powershell")
    speak("Opening PowerShell.")

# def open_vscode():
#     os.system(vscode.exe)
#     speak("opening vs code.")

def open_control_panel():
    os.system("control.exe")
    speak("Opening Control Panel.")

def open_device_manager():
    os.system("devmgmt.msc")
    speak("Opening Device Manager.")

def open_display_settings():
    os.system("start ms-settings:display")
    speak("Opening Display Settings.")

def open_bluetooth_settings():
    os.system("start ms-settings:bluetooth")
    speak("Opening Bluetooth Settings.")

def empty_recycle_bin():
    speak("Emptying the Recycle Bin.")
    os.system("powershell.exe -command Clear-RecycleBin -Confirm:$false")

# ---------------------- ADVANCED FEATURES ----------------------
# (A) Email - Send & Read (Placeholder functions; configure with your SMTP/IMAP)
import smtplib, imaplib, email

def send_email():
    speak("Who is the recipient?")
    recipient = listen_command(timeout=8, phrase_time_limit=5)
    speak("What is the subject?")
    subject = listen_command(timeout=8, phrase_time_limit=8)
    speak("What is the message?")
    body = listen_command(timeout=15, phrase_time_limit=15)
    message = f"Subject: {subject}\n\n{body}"
    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.sendmail(EMAIL_ADDRESS, recipient, message)
        speak("Email sent successfully.")
    except Exception as e:
        speak(f"Error sending email: {e}")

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


def read_unread_emails():
    try:
        mail = imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
        mail.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        mail.select("inbox")
        status, messages = mail.search(None, '(UNSEEN)')
        unread_ids = messages[0].split()
        if not unread_ids:
            speak("No unread emails.")
            return
        speak(f"You have {len(unread_ids)} unread emails.")
        for i, email_id in enumerate(unread_ids, 1):
            typ, msg_data = mail.fetch(email_id, '(RFC822)')
            msg = email.message_from_bytes(msg_data[0][1])
            subject = msg.get("Subject", "")
            from_ = msg.get("From", "")
            speak(f"Email {i} from {from_}, subject: {subject}")
            if i >= 5:
                break
    except Exception as e:
        speak(f"Error reading emails: {e}")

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

# (G) Toggle Wi-Fi
def toggle_wifi(enable=True):
    interface = "Wi-Fi"
    if enable:
        speak("Enabling Wi-Fi.")
        os.system(f'netsh interface set interface "{interface}" enabled')
    else:
        speak("Disabling Wi-Fi.")
        os.system(f'netsh interface set interface "{interface}" disabled')

# (H) Change Wallpaper
def change_wallpaper(image_path):
    if not os.path.exists(image_path):
        speak("Wallpaper image not found.")
        return
    speak("Changing wallpaper.")
    command = f'powershell.exe -command (Add-Type -MemberDefinition \'[DllImport("user32.dll")]public static extern int SystemParametersInfo(int uAction, int uParam, string lpvParam, int fuWinIni);\' -Name WallpaperChanger -Namespace WinAPI ) | Out-Null;[WinAPI.WallpaperChanger]::SystemParametersInfo(20, 0, "{image_path}", 0)'
    os.system(command)

# (I) Read PDF
def read_pdf(pdf_path, start_page=1, end_page=None):
    if not pdf_available:
        speak("PDF reading not available. Install PyPDF2.")
        return
    if not os.path.exists(pdf_path):
        speak("PDF file not found.")
        return
    try:
        with open(pdf_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            total_pages = len(reader.pages)
            if not end_page or end_page > total_pages:
                end_page = total_pages
            text = ""
            for page in range(start_page - 1, end_page):
                text += reader.pages[page].extract_text() + "\n"
            speak(text)
    except Exception as e:
        speak(f"Error reading PDF: {e}")

# (J) Wikipedia Summary
def wikipedia_summary(query, sentences=2):
    if not wikipedia_available:
        speak("Wikipedia feature not available. Install the 'wikipedia' library.")
        return
    try:
        result = wikipedia.summary(query, sentences=sentences)
        speak(result)
    except Exception as e:
        speak(f"Error fetching Wikipedia summary: {e}")

# ---------------------- PERSONAL CONVERSATION FEATURES ----------------------
def talk_with_me():
    # Use Gemini API instead of OpenAI ChatCompletion
    info = ensure_personal_info()
    name = info.get("name", "friend")
    
    # Friendly and human-like system greeting
    system_message = (
        f"Hi {name}, I'm here to chat with you as a friendly companion. "
        "Let's talk naturally—feel free to share what's on your mind. "
        "If you ever want to end our conversation, just say 'exit chat'."
    )
    speak(system_message)
    
    # Start with an initial system message in the conversation history
    conversation_history = [
        {"role": "system", "content": system_message}
    ]
    
    while True:
        # Reduced timeout and phrase limit to 8 seconds for a snappier conversation
        user_input = listen_command(timeout=8, phrase_time_limit=8)
        
        if not user_input:
            speak("I didn't quite catch that. Could you say it again?")
            continue
        
        if user_input.lower() in ["exit chat", "quit chat", "stop chatting"]:
            speak("Alright, it was great talking with you. Take care!")
            break
        
        conversation_history.append({"role": "user", "content": user_input})
        
        # Build a conversation prompt with a focus on a natural, human-like tone.
        prompt = (
            "You are a warm, empathetic, and down-to-earth conversational partner. "
            "Engage in a natural conversation as if you are talking with a friend. "
            "Keep your responses friendly, casual, and genuine.\n\n"
        )
        for message in conversation_history:
            if message["role"] == "system":
                prompt += "System: " + message["content"] + "\n"
            elif message["role"] == "user":
                prompt += "User: " + message["content"] + "\n"
            elif message["role"] == "assistant":
                prompt += "Assistant: " + message["content"] + "\n"
        prompt += "Assistant:"  # Signal for the assistant's reply
        
        try:
            # Create a Gemini model instance
            model_instance = genai.GenerativeModel(model_name="models/gemini-1.5-pro-latest")
            # Pass the prompt as a positional argument
            response = model_instance.generate_content(prompt)
            reply = response.text.strip()
            
            # If the reply is empty, provide a natural fallback message.
            if not reply:
                reply = "I'm sorry, I didn't catch that. Could you tell me a bit more?"
            
            conversation_history.append({"role": "assistant", "content": reply})
            speak(reply)
        except Exception as e:
            speak("Oops, I hit a snag. Could you please repeat that?")
            print(f"Chat error: {e}")



# ---------------------- MAIN LOOP ----------------------
if __name__ == "__main__":
    speak("Dobby is online. How can I help you today?")
    while True:
        command = listen_command()
        if not command:
            continue

        # Exit conditions
        if any(word in command for word in ["stop", "exit", "goodbye", "quit"]):
            speak("Goodbye! Dobby signing off.")
            break

        # Conversation mode
        if "talk with me" in command or "chat with me" in command:
            talk_with_me()

        # CAMERA
        elif "open camera" in command:
            open_camera()
        elif "take photo" in command:
            speak("Please open the camera first by saying 'open camera'.")

        # FOLDER CREATION
        elif "create folder" in command:
            folder_name = command.split("create folder")[-1].strip()
            if folder_name:
                create_folder_on_desktop(folder_name)
            else:
                speak("Please specify a folder name.")

        # SING A SONG
        elif "sing a song" in command:
            sing_a_song()

        # CLOSE APPS
        elif "save me god" in command:
            close_all_apps()

        # SYSTEM SLEEP / SHUTDOWN
        elif "dobby sleep" in command:
            system_sleep()
        elif "dobby shutdown" in command:
            system_shutdown()

        # OPEN COMMON APPS
        elif "open chrome" in command and "on chrome" not in command:
            open_chrome()
        elif "open brave" in command:
            open_brave()
        elif "open file" in command or "open explorer" in command:
            open_file_manager()
        elif "open youtube" in command:
            open_youtube()
        # elif "open coding" in command:
        #     open_vscode()
        elif "open whatsapp" in command:
            open_whatsapp()
        elif "open calculator" in command:
            open_calculator()
        elif "open notepad" in command:
            open_notepad()
        elif "open task manager" in command:
            open_task_manager()
        elif "open settings" in command:
            open_settings()
        elif "lock pc" in command or "lock my computer" in command:
            lock_pc()

        # DATE & TIME
        elif "what time" in command or "tell me the time" in command:
            tell_time()
        elif "what date" in command or "what day" in command:
            tell_date()

        # JOKES, QUOTES, FACTS
        elif "tell me a joke" in command or "make me laugh" in command:
            tell_joke()
        elif "tell me a fact" in command or "random fact" in command:
            tell_random_fact()
        elif "tell me a quote" in command or "random quote" in command:
            tell_random_quote()

        # SEARCH COMMANDS
        elif "search" in command and "youtube" in command:
            query = command
            for w in ["search", "on", "youtube", "for"]:
                query = query.replace(w, "")
            query = query.strip()
            search_youtube_on_chrome(query)
        elif "search" in command and "chrome" in command:
            query = command
            for w in ["search", "on", "chrome", "for"]:
                query = query.replace(w, "")
            query = query.strip()
            search_on_chrome(query)
        elif "search for" in command:
            query = command.replace("search for", "").strip()
            if query:
                google_search(query)

        # WEATHER
        elif "weather in" in command:
            city = command.split("weather in")[-1].strip()
            if city:
                get_weather_info(city)
        elif "what is the weather in" in command:
            city = command.split("what is the weather in")[-1].strip()
            if city:
                get_weather_info(city)
        elif "decrease brightness" in command:
            decrease_brightness()
        elif "increase brightness" in command:
            increase_brightness()
        elif "get current brightness" in command:
            get_current_brightness()
        elif "set brightness" in command:
            set_brightness()

        # NEWS
        elif "read the news" in command or "top headlines" in command:
            read_top_headlines()

        # SCREENSHOT
        elif "take a screenshot" in command or "screenshot" in command:
            take_screenshot()
        
        #copying message from chatbox
        elif "copy that" in command or "give code" in command:
            url = "https://chatbot-s4de.onrender.com"
            room = 501
            username = "bot"
            latest = get_latest_message(url, username, room)
            pyperclip.copy(latest)
            speak("Message copied successfully")
        
        #search photo on gemini
        elif "search photo" in command:
            screenshot_to_gemini()

        # SYSTEM INFO
        elif "battery level" in command:
            get_battery_level()
        elif "cpu usage" in command:
            get_cpu_usage()
        elif "memory usage" in command:
            get_memory_usage()
        elif "disk usage" in command:
            get_disk_usage()
        elif "network usage" in command:
            get_network_usage()

        # NOTES & REMINDERS
        elif "take a note" in command:
            take_note()
        elif "set reminder" in command:
            set_reminder()

        # VOLUME CONTROL
        elif "increase volume" in command:
            volume_up()
        elif "decrease volume" in command:
            volume_down()
        elif "mute volume" in command:
            mute_volume()
        elif "unmute volume" in command:
            unmute_volume()
        elif "volume full" in command or "maximize volume" in command:
            volume_full()
        elif "volume empty" in command or "volume zero" in command:
            volume_empty()


        # OPEN SPECIFIC FOLDER
        elif "open folder" in command:
            folder_name = command.split("open folder")[-1].strip()
            if folder_name:
                open_specific_folder(folder_name)

        # MISC. SYSTEM TOOLS
        elif "open command prompt" in command:
            open_command_prompt()
        elif "open powershell" in command:
            open_powershell()
        elif "open control panel" in command:
            open_control_panel()
        elif "open device manager" in command:
            open_device_manager()
        elif "open display settings" in command:
            open_display_settings()
        elif "open bluetooth settings" in command:
            open_bluetooth_settings()
        elif "empty recycle bin" in command:
            empty_recycle_bin()

        # ADVANCED FEATURES
        elif "send email" in command:
            send_email()
        elif "read unread emails" in command:
            read_unread_emails()
        elif "define" in command or "dictionary" in command:
            word = command.replace("define", "").replace("dictionary", "").strip()
            lookup_word(word)
        elif "synonym for" in command:
            word = command.replace("synonym for", "").strip()
            lookup_synonyms(word)
        elif "translate" in command:
            text = command.replace("translate", "").strip()
            if "to" in text:
                parts = text.split("to")
                raw_text = parts[0].strip()
                dest_lang = parts[1].strip()
                translate_text(raw_text, dest_lang)
            else:
                speak("Please specify the target language, e.g., 'translate hello to french'.")
        elif "time in" in command:
            city = command.split("time in")[-1].strip()
            time_in_city(city)
        elif "calculate" in command or "evaluate" in command:
            expr = command.replace("calculate", "").replace("evaluate", "").strip()
            evaluate_expression(expr)
        elif "search file" in command:
            parts = command.split("search file")
            if len(parts) > 1:
                rest = parts[1].strip()
                if " in " in rest:
                    filename, root = rest.split(" in ", 1)
                    filename = filename.strip()
                    root = root.strip()
                    if "c drive" in root.lower():
                        root_dir = "C:\\"
                    else:
                        root_dir = root
                    search_local_files(filename, root_dir)
                else:
                    search_local_files(rest)
            else:
                speak("Please specify a file name.")
        elif "enable wifi" in command or "turn on wifi" in command:
            toggle_wifi(enable=True)
        elif "disable wifi" in command or "turn off wifi" in command:
            toggle_wifi(enable=False)
        elif "change wallpaper" in command:
            path = command.replace("change wallpaper", "").strip().strip('"')
            change_wallpaper(path)
        elif "read pdf" in command:
            cmd_parts = command.split("read pdf")
            pdf_path = cmd_parts[1].split("from page")[0].strip().strip('"') if "from page" in command else cmd_parts[1].strip().strip('"')
            start_page = 1
            end_page = None
            if "from page" in command:
                try:
                    after = command.split("from page")[-1]
                    pages = after.split("to")
                    start_page = int(pages[0].strip())
                    if len(pages) > 1:
                        end_page = int(pages[1].strip())
                except:
                    pass
            read_pdf(pdf_path, start_page, end_page)
        elif "wikipedia" in command:
            topic = command.replace("wikipedia", "").strip()
            if topic:
                wikipedia_summary(topic)
        elif "play game" in command:
            open_url_in_chrome("https://smashkarts.io")
            speak("Opening Smashkarts.io for you.")
        elif "complete search" in command:
            screenshot_to_gemini_multiscroll()
        elif "small search" in command:
            mcq_to_gemini()

        # Unrecognized command: remain silent
        else:
            pass
