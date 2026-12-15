"""Documents capabilities."""

import os

try:
    import wikipedia

    wikipedia_available = True
except ImportError:
    wikipedia_available = False
try:
    import PyPDF2

    pdf_available = True
except ImportError:
    pdf_available = False

from dobby.audio.speech import speak


def read_pdf(pdf_path, start_page=1, end_page=None):
    if not pdf_available:
        speak("PDF reading not available. Install PyPDF2.")
        return
    if not os.path.exists(pdf_path):
        speak("PDF file not found.")
        return
    try:
        with open(pdf_path, "rb") as f:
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


def wikipedia_summary(query, sentences=2):
    if not wikipedia_available:
        speak("Wikipedia feature not available. Install the 'wikipedia' library.")
        return
    try:
        result = wikipedia.summary(query, sentences=sentences)
        speak(result)
    except Exception as e:
        speak(f"Error fetching Wikipedia summary: {e}")
