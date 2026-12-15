"""Language capabilities."""

import requests

from dobby.audio.speech import speak
from dobby.integrations.llm import generate_text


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
    except Exception:
        speak("Error while looking up the word.")


def lookup_synonyms(word):
    speak("Synonym lookup not implemented. Please use an appropriate API.")


def translate_text(text, dest_lang="en"):
    """Translate text using the configured AI provider."""
    try:
        print(f"\n[DOBBY] Translating '{text}' to {dest_lang}...")

        result_text = generate_text(
            f"Translate the following text to {dest_lang}. Output ONLY the translated text, "
            f"no quotes and no extra explanation: {text}"
        )
        print(f"[DOBBY] Translation: {result_text}")
        speak(result_text)

    except Exception as e:
        print(f"\n[DOBBY ERROR] Translation failed: {e}\n")
        speak("Sorry, I had trouble translating that.")
