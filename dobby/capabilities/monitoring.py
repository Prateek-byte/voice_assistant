"""Monitoring capabilities."""

import threading

import psutil

from dobby.audio.speech import speak
from dobby.capabilities.display import get_current_brightness
from dobby.runtime import runtime

battery_warned = False
brightness_warned = False


def monitor_system():
    """
    Monitors battery level and brightness. If the battery level falls below 20% or
    brightness reaches 100% for the first time, a warning message is spoken.
    """
    global battery_warned, brightness_warned
    while not runtime.stop_event.is_set():
        # Check battery level
        battery = psutil.sensors_battery()
        if battery:
            battery_percent = battery.percent
            if battery_percent < 20 and not battery_warned:
                speak("Warning: Battery level is below 20 percent. Please connect your charger.")
                battery_warned = True
        else:
            speak("Battery info is not available.")

        # Check brightness level
        brightness = get_current_brightness()
        if brightness >= 100 and not brightness_warned:
            speak("Warning: Brightness is set to maximum. Consider lowering it for better comfort.")
            brightness_warned = True

        # Check every 60 seconds
        runtime.stop_event.wait(60)


def start_monitoring():
    """Start the system monitor in a background thread."""
    monitor_thread = threading.Thread(target=monitor_system, daemon=True)
    monitor_thread.start()
    speak("System monitoring started.")
    return monitor_thread
