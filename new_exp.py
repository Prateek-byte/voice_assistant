import time
import base64
import pyperclip
import speech_recognition as sr
import pyautogui
import google.generativeai as genai
from io import BytesIO
from PIL import Image

# Set your Gemini API key
genai.configure(api_key="AIzaSyCcH8jUHGITw7NEHqGwsjJhNR3OB5FnlxU")

# Config
SCROLL_PAUSE = 1
NUM_SCROLLS = 5

def capture_screenshots(num_scrolls=NUM_SCROLLS):
    screenshots = []
    for _ in range(num_scrolls):
        img = pyautogui.screenshot()
        screenshots.append(img)
        pyautogui.scroll(-pyautogui.size().height + 100)
        time.sleep(SCROLL_PAUSE)
    return screenshots

def prepare_image_parts(images):
    parts = []
    for img in images:
        buffer = BytesIO()
        img.save(buffer, format="PNG")
        b64_data = base64.b64encode(buffer.getvalue()).decode("utf-8")
        parts.append({
            "mime_type": "image/png",
            "data": b64_data
        })
    return parts

def extract_question_from_gemini(image_parts):
    model = genai.GenerativeModel("gemini-1.5-flash")
    prompt = "Extract the full coding question from these screenshots. Preserve all formatting and include the entire problem description."
    response = model.generate_content(
        [prompt] + image_parts,
        stream=False
    )
    return response.text.strip()

def listen_and_copy():
    recognizer = sr.Recognizer()
    mic = sr.Microphone()
    print("🟢 Say 'copy question' to begin…")

    while True:
        with mic as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.3)
            print("🎙 Listening…")
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
        try:
            phrase = recognizer.recognize_google(audio).lower().strip()
            print("Heard:", phrase)
            if phrase == "copy question":
                print("📸 Capturing screenshots…")
                images = capture_screenshots()
                print("🔄 Preparing for Gemini…")
                parts = prepare_image_parts(images)
                print("🤖 Sending to Gemini for extraction…")
                result = extract_question_from_gemini(parts)
                pyperclip.copy(result)
                print("✅ Question copied to clipboard!")
        except sr.WaitTimeoutError:
            continue
        except sr.UnknownValueError:
            continue
        except Exception as e:
            print("❌ Error:", e)
            time.sleep(1)

if __name__ == "__main__":
    listen_and_copy()
