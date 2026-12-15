"""Files capabilities."""

import os

from dobby.audio.speech import speak


def create_folder_on_desktop(folder_name):
    from dobby.config import DESKTOP_PATH

    folder_path = DESKTOP_PATH / folder_name
    if not folder_path.exists():
        folder_path.mkdir(parents=True)
        speak(f"Folder named {folder_name} has been created on your desktop.")
    else:
        speak(f"A folder named {folder_name} already exists on your desktop.")


def open_specific_folder(folder_name):
    from dobby.config import DESKTOP_PATH

    folder_path = DESKTOP_PATH / folder_name
    if folder_path.exists():
        os.startfile(str(folder_path))
        speak(f"Opening folder {folder_name}.")
    else:
        speak(f"Folder {folder_name} not found on your desktop.")


def search_local_files(filename, root_dir=None):
    if not root_dir:
        root_dir = "C:\\"
    speak(f"Searching for {filename} starting at {root_dir}. This may take some time.")
    found_paths = []
    for dirpath, _, filenames in os.walk(root_dir):
        if filename in filenames:
            found_paths.append(os.path.join(dirpath, filename))
    if found_paths:
        speak(f"I found {len(found_paths)} match(es). The first one is {found_paths[0]}")
    else:
        speak("No matching files found.")
