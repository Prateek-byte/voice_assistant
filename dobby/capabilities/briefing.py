"""
Daily Briefing module for Dobby Voice Assistant.
Aggregates time, weather, news, and to-do list for a single report.
"""

import datetime
import urllib.parse

import feedparser
import requests

import dobby.capabilities.todos as todo
from dobby.audio.speech import speak
from dobby.config import DEFAULT_CITY, NEWS_RSS_URL


def get_weather(city=DEFAULT_CITY):
    """Fetches plain text weather summary from wttr.in."""
    try:
        url = f"https://wttr.in/{urllib.parse.quote(city)}?format=%C,+%t"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            return response.text.strip()
        return None
    except Exception:
        return None


def get_news(num_articles=3):
    """Fetches top news headlines from Google News RSS."""
    try:
        feed = feedparser.parse(NEWS_RSS_URL)
        headlines = []
        for entry in feed.entries[:num_articles]:
            headlines.append(entry.title)
        return headlines
    except Exception:
        return []


def daily_briefing():
    """Compiles and speaks the daily briefing."""
    speak("Good morning! Here is your daily briefing.")

    # 1. Time and Date
    now = datetime.datetime.now()
    time_str = now.strftime("%I:%M %p")
    date_str = now.strftime("%A, %B %d")

    briefing_text = f"It is currently {time_str} on {date_str}. "

    # 2. Weather
    weather = get_weather()
    if weather:
        briefing_text += f"The weather in {DEFAULT_CITY} is {weather}. "
    else:
        briefing_text += "I couldn't fetch the weather right now. "

    # 3. Tasks
    task_summary = todo.get_task_summary()
    briefing_text += f"{task_summary} "

    # 4. News
    headlines = get_news()
    if headlines:
        briefing_text += "Here are the top news headlines for today. "
        for i, headline in enumerate(headlines, 1):
            # Clean up Google news titles which often have the source at the end (e.g. "... - CNN")
            clean_headline = headline.rsplit(" - ", 1)[0]
            briefing_text += f"Headline {i}: {clean_headline}. "
    else:
        briefing_text += "I couldn't fetch the news right now. "

    briefing_text += "That concludes your briefing. Have a great day!"
    speak(briefing_text)
