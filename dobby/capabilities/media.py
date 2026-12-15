"""Media capabilities."""

import random
import webbrowser

import pyautogui

from dobby.audio.speech import speak


def play_pause_media():
    pyautogui.press("playpause")
    speak("Toggled media playback.")


def next_track():
    pyautogui.press("nexttrack")
    speak("Skipping to next track.")


def prev_track():
    pyautogui.press("prevtrack")
    speak("Playing previous track.")


def sing_a_song():
    songs = [
        "https://www.youtube.com/watch?v=p_eq98EINOI&list=RDMMp_eq98EINOI&start_radio=1",
        "https://www.youtube.com/watch?v=1-xGerv5FOk&list=RDMMp_eq98EINOI&index=5",
        "https://www.youtube.com/watch?v=QAyfHZ0DeVo&list=RDMMp_eq98EINOI&index=6",
        "https://www.youtube.com/watch?v=nYh-n7EOtMA&list=RDMMp_eq98EINOI&index=8",
        "https://www.youtube.com/watch?v=jADTdg-o8i0&list=RDMMp_eq98EINOI&index=18",
        "https://www.youtube.com/watch?v=TNRO6WISas4&list=RDMMp_eq98EINOI&index=35",
        "https://www.youtube.com/watch?v=wJnBTPUQS5A&list=RDMMp_eq98EINOI&index=38",
        "https://www.youtube.com/watch?v=kyLuzKbgXAs&list=RDMMp_eq98EINOI&index=2",
        "https://www.youtube.com/watch?v=VEZwQvspxtY&list=RDMMp_eq98EINOI&index=5",
    ]
    url = random.choice(songs)
    webbrowser.open(url)
    speak("Here is a song for you. Enjoy!")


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


def _get_volume_interface():
    from ctypes import POINTER, cast

    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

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
