"""Display capabilities."""

import os
import subprocess

from dobby.audio.speech import speak


def get_current_brightness():
    """Returns the current brightness level (0-100)."""
    cmd = [
        "powershell",
        "(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightness).CurrentBrightness",
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    output = result.stdout.strip()

    if output.isdigit():
        return int(output)
    else:
        speak("Could not retrieve current brightness.")
        return 50  # Default fallback


def set_brightness(level):
    """Sets brightness to a specified level (0-100)."""
    level = max(0, min(100, level))
    cmd = f"powershell (Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1,{level})"
    os.system(cmd)
    speak(f"Setting brightness to {level} percent.")


def increase_brightness(amount=10):
    """Increases the brightness by the specified amount (default 10%)."""
    current = get_current_brightness()
    new_level = current + amount
    set_brightness(new_level)
    speak(f"Increased brightness by {amount} percent.")


def decrease_brightness(amount=10):
    """Decreases the brightness by the specified amount (default 10%)."""
    current = get_current_brightness()
    new_level = current - amount
    set_brightness(new_level)
    speak(f"Decreased brightness by {amount} percent.")


def change_wallpaper(image_path):
    if not os.path.exists(image_path):
        speak("Wallpaper image not found.")
        return
    speak("Changing wallpaper.")
    command = f'powershell.exe -command (Add-Type -MemberDefinition \'[DllImport("user32.dll")]public static extern int SystemParametersInfo(int uAction, int uParam, string lpvParam, int fuWinIni);\' -Name WallpaperChanger -Namespace WinAPI ) | Out-Null;[WinAPI.WallpaperChanger]::SystemParametersInfo(20, 0, "{image_path}", 0)'
    os.system(command)
