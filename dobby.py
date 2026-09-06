"""
Dobby Voice Assistant — Main Entry Point.
Listens for voice commands and routes them to the appropriate module.
"""

import threading

import keyboard  # For the Ctrl+Alt+S hotkey

# Module imports (each module handles its own dependencies)

import fun
import faltu
import chatting
import system_core
import searching
import creation
import output
import run_system
import todo
import briefing
from memory import memory

from common import speak, listen_command





# ------------------- MAIN LOOP -------------------
def process_command(command):
    command_lower = command.lower()
    
    # Wake Word Logic
    if not memory.awake:
        if "dobby" in command_lower or "hey dobby" in command_lower:
            memory.awake = True
            speak("I'm listening.")
        return True
        
    # If we are here, Dobby is awake.
    # Check if user wants Dobby to sleep
    if "go to sleep" in command_lower or "stop listening" in command_lower:
        memory.awake = False
        memory.clear()
        speak("Going to sleep. Wake me if you need me.")
        return True

    # Log to memory
    memory.add_interaction(command)

    # Exit conditions
    if any(word in command_lower for word in ["stop", "exit", "goodbye", "quit"]):
        speak("Goodbye! Dobby signing off.")
        return False

    # Conversation mode
    if "talk with me" in command or "chat with me" in command:
        chatting.talk_with_me()

    # CAMERA
    elif "open camera" in command:
        run_system.open_camera()
    elif "take photo" in command:
        speak("Please open the camera first by saying 'open camera'.")

    # FOLDER CREATION
    elif "create folder" in command:
        folder_name = command.split("create folder")[-1].strip()
        if folder_name:
            run_system.create_folder_on_desktop(folder_name)
        else:
            speak("Please specify a folder name.")

    # SING A SONG / MEDIA CONTROLS
    elif "sing a song" in command:
        run_system.sing_a_song()
    elif "play media" in command or "pause media" in command or "play" == command.strip():
        run_system.play_pause_media()
    elif "next track" in command or "skip track" in command:
        run_system.next_track()
    elif "previous track" in command:
        run_system.prev_track()

    # CLOSE APPS
    elif "save me god" in command:
        run_system.close_all_apps()

    elif "good morning" in command or "daily briefing" in command:
        briefing.daily_briefing()
        run_system.refresh_pc()
    elif "write on notepad" in command:
        creation.write_on_notepad()

    # SYSTEM SLEEP / SHUTDOWN
    elif "dobby sleep" in command:
        run_system.system_sleep()
    elif "dobby shutdown" in command:
        run_system.system_shutdown()

    elif "who created you" in command:
        creation.who_created_you()
    elif "who are you" in command:
        creation.who_are_you()

    # OPEN COMMON APPS
    elif "open chrome" in command and "on chrome" not in command:
        run_system.open_chrome()
    elif "open brave" in command:
        run_system.open_brave()
    elif "open file" in command or "open explorer" in command:
        run_system.open_file_manager()
    elif "open youtube" in command:
        run_system.open_youtube()
    elif "open coding" in command or "open vs code" in command or "open vscode" in command:
        fun.open_vs_code()
    elif "open whatsapp" in command:
        run_system.open_whatsapp()
    elif "open calculator" in command:
        run_system.open_calculator()
    elif "open notepad" in command:
        run_system.open_notepad()
    elif "open task manager" in command:
        run_system.open_task_manager()
    elif "open settings" in command:
        run_system.open_settings()
    elif "start coding" in command:
        fun.split_screen_setup()
    elif "maximize screen" in command:
        fun.maximize_window()
    elif "minimise screen" in command:
        fun.minimize_window()

    elif "change tab" in command:
        run_system.switch_tab()

    elif "lock pc" in command or "lock my computer" in command:
        run_system.lock_pc()

    # DATE & TIME
    elif "what time" in command or "tell me the time" in command:
        output.tell_time()
    elif "what date" in command or "what day" in command:
        output.tell_date()

    # JOKES, QUOTES, FACTS
    elif "tell me a joke" in command or "make me laugh" in command:
        output.tell_joke()
    elif "tell me a fact" in command or "random fact" in command:
        output.tell_random_fact()
    elif "tell me a quote" in command or "random quote" in command:
        output.tell_random_quote()

    # SEARCH COMMANDS
    elif "search" in command and "youtube" in command:
        query = command
        for w in ["search", "on", "youtube", "for"]:
            query = query.replace(w, "")
        query = query.strip()
        searching.search_youtube_on_chrome(query)
    elif "search" in command and "chrome" in command:
        query = command
        for w in ["search", "on", "chrome", "for"]:
            query = query.replace(w, "")
        query = query.strip()
        searching.search_on_chrome(query)
    elif "search for" in command:
        query = command.replace("search for", "").strip()
        if query:
            searching.google_search(query)

    # BRIGHTNESS
    elif "decrease brightness" in command:
        output.decrease_brightness()
    elif "increase brightness" in command:
        output.increase_brightness()
    elif "get current brightness" in command:
        output.get_current_brightness()
    elif "set brightness" in command:
        output.set_brightness()

    # SCREENSHOT
    elif "take a screenshot" in command or "screenshot" in command:
        system_core.take_screenshot()



    # SYSTEM INFO
    elif "battery level" in command:
        system_core.get_battery_level()
    elif "cpu usage" in command:
        system_core.get_cpu_usage()
    elif "memory usage" in command:
        system_core.get_memory_usage()
    elif "disk usage" in command:
        system_core.get_disk_usage()
    elif "network usage" in command:
        system_core.get_network_usage()

    # NOTES, REMINDERS, TO-DO
    elif "take a note" in command:
        system_core.take_note()
    elif "set reminder" in command:
        system_core.set_reminder()
    elif "add to list" in command or "add to my list" in command or "add task" in command:
        # Extract task name
        for prefix in ["add to list", "add to my list", "add task"]:
            if prefix in command:
                task = command.split(prefix)[-1].strip()
                if task:
                    todo.add_task(task)
                    break
    elif "read my list" in command or "what is on my list" in command:
        todo.read_tasks()
    elif "remove from list" in command or "remove task" in command:
        for prefix in ["remove from list", "remove task"]:
            if prefix in command:
                task = command.split(prefix)[-1].strip()
                if task:
                    todo.remove_task(task)
                    break
    elif "clear my list" in command or "clear to-do list" in command:
        todo.clear_tasks()

    # VOLUME CONTROL
    elif "increase volume" in command:
        system_core.volume_up()
    elif "decrease volume" in command:
        system_core.volume_down()
    elif "mute volume" in command:
        system_core.mute_volume()
    elif "unmute volume" in command:
        system_core.unmute_volume()
    elif "volume full" in command or "maximize volume" in command:
        creation.volume_full()
    elif "volume empty" in command or "volume zero" in command:
        creation.volume_empty()

    # OPEN SPECIFIC FOLDER
    elif "open folder" in command:
        folder_name = command.split("open folder")[-1].strip()
        if folder_name:
            system_core.open_specific_folder(folder_name)

    elif "close window" in command:
        system_core.close_current_window()

    elif "change folder" in command:
        fun.change_vs_code_folder()

    # MISC. SYSTEM TOOLS
    elif "open command prompt" in command:
        system_core.open_command_prompt()
    elif "open powershell" in command:
        system_core.open_powershell()
    elif "open control panel" in command:
        system_core.open_control_panel()
    elif "open device manager" in command:
        system_core.open_device_manager()
    elif "open display settings" in command:
        system_core.open_display_settings()
    elif "open bluetooth settings" in command:
        system_core.open_bluetooth_settings()
    elif "open paint" in command or "open ms paint" in command:
        system_core.open_ms_paint()

    elif "empty recycle bin" in command:
        system_core.empty_recycle_bin()

    # ADVANCED FEATURES
    elif "define" in command or "dictionary" in command:
        word = command.replace("define", "").replace("dictionary", "").strip()
        creation.lookup_word(word)
    elif "synonym for" in command:
        word = command.replace("synonym for", "").strip()
        creation.lookup_synonyms(word)
    elif "translate" in command:
        text = command.replace("translate", "").strip()
        if "to" in text:
            parts = text.split("to")
            raw_text = parts[0].strip()
            dest_lang = parts[1].strip()
            creation.translate_text(raw_text, dest_lang)
        else:
            speak("Please specify the target language.")
    elif "time in" in command:
        city = command.split("time in")[-1].strip()
        creation.time_in_city(city)
    elif "calculate" in command or "evaluate" in command:
        expr = command.replace("calculate", "").replace("evaluate", "").strip()
        creation.evaluate_expression(expr)
    elif "search file" in command:
        parts = command.split("search file")
        if len(parts) > 1:
            rest = parts[1].strip()
            if " in " in rest:
                filename, root = rest.split(" in ", 1)
                filename = filename.strip()
                root = root.strip()
                root_dir = "C:\\" if "c drive" in root.lower() else root
                creation.search_local_files(filename, root_dir)
            else:
                creation.search_local_files(rest)
        else:
            speak("Please specify a file name.")
    elif "enable wi-fi" in command or "turn on wifi" in command:
        faltu.toggle_wifi(enable=True)
    elif "disable wi-fi" in command or "turn off wifi" in command:
        faltu.toggle_wifi(enable=False)
    elif "change wallpaper" in command:
        path = command.replace("change wallpaper", "").strip().strip('"')
        faltu.change_wallpaper(path)
    elif "read pdf" in command:
        cmd_parts = command.split("read pdf")
        pdf_path = cmd_parts[1].split("from page")[0].strip().strip('"') if "from page" in command else cmd_parts[1].strip().strip('"')
        start_page = 1
        end_page = None
        if "from page" in command:
            try:
                after = command.split("from page")[-1]
                pages = after.split("to")
                start_page = int(pages[0].strip())
                if len(pages) > 1:
                    end_page = int(pages[1].strip())
            except (ValueError, IndexError):
                pass
        faltu.read_pdf(pdf_path, start_page, end_page)
    elif "wikipedia" in command:
        topic = command.replace("wikipedia", "").strip()
        if topic:
            faltu.wikipedia_summary(topic)
    elif "play game" in command or "play games" in command or "play a game" in command:
        searching.open_url_in_chrome("https://smashkarts.io")
        speak("Opening Smashkarts.io for you.")
    elif "make house" in command:
        creation.draw_home_in_ms_paint()

    elif "open " in command:
        # Smart Launcher fallback
        app_name = command.split("open ")[-1].strip()
        if app_name:
            run_system.smart_launch_app(app_name)
    else:
        pass
    return True


# ------------------- MAIN LOOP -------------------
if __name__ == "__main__":
    speak("Dobby is online. Say 'Hey Dobby' to wake me up.")
    output.start_monitoring()

    while True:
        # Depending on awake state, we either listen for the wake word or actual commands
        timeout_val = 5 if memory.awake else 2
        phrase_limit = 5 if memory.awake else 3
        
        command = listen_command(timeout=timeout_val, phrase_time_limit=phrase_limit)
        
        if not command:
            continue
            
        if not process_command(command):
            break
