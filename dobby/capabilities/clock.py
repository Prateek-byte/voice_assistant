"""Clock capabilities."""

import datetime

import requests

from dobby.audio.speech import speak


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
    except Exception:
        speak("Error retrieving time.")


def tell_time():
    now = datetime.datetime.now().strftime("%I:%M %p")
    speak(f"The time is {now}")


def tell_date():
    today = datetime.date.today()
    date_str = today.strftime("%B %d, %Y")
    speak(f"Today's date is {date_str}")
