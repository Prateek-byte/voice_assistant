"""
Screen/Image Understanding for Dobby Voice Assistant.

Uses the configured AI provider's vision capabilities to analyze screenshots
of the user's screen. Can describe what's visible, read text, identify
apps, and answer questions about visual content.
"""

from __future__ import annotations

import base64
import datetime
import os
from io import BytesIO

import pyautogui

from dobby.config import SCREENSHOTS_FOLDER
from dobby.integrations.llm import generate_text


def capture_screen_base64() -> str:
    """Take a screenshot and return it as a base64-encoded PNG string."""
    screenshot = pyautogui.screenshot()
    buffer = BytesIO()
    screenshot.save(buffer, format="PNG")
    buffer.seek(0)
    return base64.b64encode(buffer.getvalue()).decode("utf-8")


def capture_and_save_screenshot() -> str:
    """Take a screenshot, save it, and return the file path."""
    os.makedirs(SCREENSHOTS_FOLDER, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"vision_capture_{timestamp}.png"
    filepath = os.path.join(SCREENSHOTS_FOLDER, filename)

    screenshot = pyautogui.screenshot()
    screenshot.save(filepath)
    return filepath


def analyze_screen(question: str = "Describe what you see on the screen in detail.") -> str:
    """Capture a screenshot and analyze it using the configured AI provider.

    Args:
        question: The question to answer about the screen content.

    Returns:
        The LLM's analysis of the screen.
    """
    try:
        # Capture screenshot as base64.
        img_b64 = capture_screen_base64()

        return generate_text(
            f"You are Dobby, a desktop voice assistant. The user asked: '{question}'. "
            "Analyze this screenshot of their screen and answer their question. "
            "Be concise and conversational — your response will be read aloud.",
            image_base64=img_b64,
        )

    except Exception as e:
        print(f"[VISION ERROR] {e}")
        return f"Sorry, I couldn't analyze the screen right now. Error: {e}"


def read_screen_text() -> str:
    """Capture a screenshot and extract text using the configured AI provider.

    Returns:
        The extracted text from the screen.
    """
    return analyze_screen(
        question="Extract and read all the text visible on the screen. "
        "Focus on the main content area, ignoring taskbar and decorations."
    )
