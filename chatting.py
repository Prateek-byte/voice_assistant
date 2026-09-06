"""
Conversational chat module for Dobby Voice Assistant.
Provides a friendly AI-powered conversation using Gemini.
"""

import os
import json

from common import speak, listen_command
from config import gemini_client, GEMINI_MODEL, PERSONAL_INFO_FILE


# ------------------- PERSONAL INFO -------------------
def load_personal_info():
    if os.path.exists(PERSONAL_INFO_FILE):
        try:
            with open(PERSONAL_INFO_FILE, 'r', encoding='utf-8') as f:
                info = json.load(f)
            return info
        except (json.JSONDecodeError, IOError):
            return {}
    return {}

def save_personal_info(info):
    try:
        with open(PERSONAL_INFO_FILE, 'w', encoding='utf-8') as f:
            json.dump(info, f)
    except Exception:
        speak("Error saving personal info.")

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


# ------------------- CHAT MODE -------------------
def talk_with_me():
    """Interactive conversation mode using Gemini AI."""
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
            # Use the shared Gemini client (new SDK)
            response = gemini_client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt
            )
            reply = response.text.strip()

            # If the reply is empty, provide a natural fallback message.
            if not reply:
                reply = "I'm sorry, I didn't catch that. Could you tell me a bit more?"

            conversation_history.append({"role": "assistant", "content": reply})
            speak(reply)
        except Exception as e:
            speak("Oops, I hit a snag. Could you please repeat that?")
            print(f"Chat error: {e}")
