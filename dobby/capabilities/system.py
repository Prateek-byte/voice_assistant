"""System capabilities."""

import os

import psutil

from dobby.audio.speech import speak


def close_all_apps():
    speak("Closing all running apps. Please wait.")
    os.system('taskkill /F /FI "STATUS eq RUNNING"')


def system_sleep():
    speak("Putting the system to sleep.")
    os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")


def system_shutdown():
    speak("Scheduling shutdown in 5 seconds and closing all running apps.")
    os.system("shutdown /s /t 5")
    os.system('taskkill /F /FI "STATUS eq RUNNING"')


def lock_pc():
    speak("Locking the PC.")
    os.system("rundll32.exe user32.dll,LockWorkStation")


def get_battery_level():
    try:
        battery = psutil.sensors_battery()
        if battery:
            speak(f"Your battery level is {battery.percent} percent.")
        else:
            speak("Couldn't retrieve battery info.")
    except Exception:
        speak("Error retrieving battery info.")


def get_cpu_usage():
    usage = psutil.cpu_percent(interval=1)
    speak(f"Your CPU usage is at {usage} percent.")


def get_memory_usage():
    mem = psutil.virtual_memory()
    used_gb = round(mem.used / (1024**3), 2)
    total_gb = round(mem.total / (1024**3), 2)
    speak(f"Memory usage is {used_gb}GB out of {total_gb}GB, which is {mem.percent} percent.")


def get_disk_usage():
    disk = psutil.disk_usage("/")
    used_gb = round(disk.used / (1024**3), 2)
    total_gb = round(disk.total / (1024**3), 2)
    speak(f"Disk usage is {used_gb}GB out of {total_gb}GB, which is {disk.percent} percent used.")


def get_network_usage():
    counters = psutil.net_io_counters()
    sent_mb = round(counters.bytes_sent / (1024**2), 2)
    recv_mb = round(counters.bytes_recv / (1024**2), 2)
    speak(f"You have sent {sent_mb}MB and received {recv_mb}MB of data.")


def empty_recycle_bin():
    speak("Emptying the Recycle Bin.")
    os.system("powershell.exe -command Clear-RecycleBin -Confirm:$false")


def toggle_wifi(enable=True):
    interface = "Wi-Fi"
    if enable:
        speak("Enabling Wi-Fi.")
        os.system(f'netsh interface set interface "{interface}" enabled')
    else:
        speak("Disabling Wi-Fi.")
        os.system(f'netsh interface set interface "{interface}" disabled')
