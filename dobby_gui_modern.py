import customtkinter as ctk
import threading
import sys

# Import Dobby's core logic
import dobby
import output
import config
from memory import memory

# Initialize CustomTkinter settings
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class DobbyGUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Dobby - AI Assistant")
        self.geometry("600x500")
        
        # --- UI Elements ---
        
        # Title Label
        self.title_label = ctk.CTkLabel(self, text="Dobby Voice Assistant", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.pack(pady=(20, 10))
        
        # Status Label
        self.status_var = ctk.StringVar(value="Status: Asleep (Say 'Hey Dobby')")
        self.status_label = ctk.CTkLabel(self, textvariable=self.status_var, font=ctk.CTkFont(size=14), text_color="gray")
        self.status_label.pack(pady=(0, 20))
        
        # Log Text Box
        self.log_box = ctk.CTkTextbox(self, width=500, height=250, font=ctk.CTkFont(size=12))
        self.log_box.pack(padx=20, pady=10)
        self.log_box.insert("0.0", "Welcome to Dobby! System is initializing...\n")
        self.log_box.configure(state="disabled")
        
        # Action Buttons Frame
        self.btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.btn_frame.pack(pady=20)
        
        self.wake_btn = ctk.CTkButton(self.btn_frame, text="Wake Dobby", command=self.manual_wake)
        self.wake_btn.pack(side="left", padx=10)
        
        self.sleep_btn = ctk.CTkButton(self.btn_frame, text="Put to Sleep", command=self.manual_sleep, fg_color="gray")
        self.sleep_btn.pack(side="left", padx=10)
        
        # --- Backend Threading ---
        self.dobby_thread = threading.Thread(target=self.run_dobby_backend, daemon=True)
        self.dobby_thread.start()
        
        # Periodic UI update
        self.update_ui()
        
    def append_log(self, text):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", text + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")
        
    def manual_wake(self):
        memory.awake = True
        self.append_log("[SYSTEM] Manually awoken.")
        
    def manual_sleep(self):
        memory.awake = False
        memory.clear()
        self.append_log("[SYSTEM] Manually put to sleep.")
        
    def update_ui(self):
        """Periodically checks memory state to update UI status."""
        if memory.awake:
            self.status_var.set("Status: Awake & Listening...")
            self.status_label.configure(text_color="#00FF00") # Green
        else:
            self.status_var.set("Status: Asleep (Say 'Hey Dobby')")
            self.status_label.configure(text_color="gray")
            
        # Also check for new messages in memory history that we haven't printed
        # (A more robust way would be a queue or observer pattern, but this works for a simple GUI)
        
        self.after(500, self.update_ui)
        
    def run_dobby_backend(self):
        """Runs the original dobby.py main loop without modifying its file drastically."""
        # Start monitoring in a thread
        output.start_monitoring()
        self.append_log("[DOBBY] Started monitoring system.")
        
        # Replicate dobby.py's main loop here or call a function if we refactor dobby.py
        # Since we just modified dobby.py, we can import and run its logic here, 
        # but to keep it simple and thread-safe, we'll let the user run dobby.py natively 
        # or use this GUI as a wrapper.
        
        # We will redefine the listen loop here so it doesn't block the GUI.
        from common import listen_command, speak
        import chatting, system_core, searching, creation, run_system, fun, faltu, todo, briefing
        
        self.append_log("[DOBBY] Engine ready. Say 'Hey Dobby' to wake me up.")
        
        while True:
            timeout_val = 5 if memory.awake else 2
            phrase_limit = 5 if memory.awake else 3
            
            command = listen_command(timeout=timeout_val, phrase_time_limit=phrase_limit)
            
            if not command:
                continue
                
            self.append_log("[USER] " + command)
            
            if not dobby.process_command(command):
                self.append_log("[DOBBY] Goodbye.")
                sys.exit(0)

if __name__ == "__main__":
    app = DobbyGUI()
    app.mainloop()
