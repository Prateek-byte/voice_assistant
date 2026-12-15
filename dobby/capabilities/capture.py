"""Capture capabilities."""

import datetime
import os

import cv2
import pyautogui

from dobby.audio.speech import listen_command, speak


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
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    cap.release()
    cv2.destroyAllWindows()
    speak("Camera closed.")


def take_screenshot():
    from dobby.config import SCREENSHOTS_FOLDER

    os.makedirs(SCREENSHOTS_FOLDER, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"screenshot_{timestamp}.png"
    file_path = os.path.join(SCREENSHOTS_FOLDER, filename)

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
        speak(
            f"Screenshot taken and saved as {file_path}, but failed to copy to clipboard. Error: {e}"
        )
