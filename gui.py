import threading
import queue
import customtkinter as ctk
import time
from PIL import Image

# Import Dobby modules
import common
import dobby
from memory import memory

class DobbyGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Dobby - Agentic AI")
        self.geometry("800x600")
        self.minsize(600, 400)
        
        # Configure appearance
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Grid layout (1 row, 2 columns)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # UI queue for thread-safe updates
        self.ui_queue = queue.Queue()
        
        self.setup_ui()
        
        # Register callback for Dobby's output
        common.ui_callback = self.on_dobby_event
        
        # Start Dobby in a background thread
        self.dobby_thread = threading.Thread(target=self.run_dobby, daemon=True)
        self.dobby_thread.start()
        
        # Start processing the UI queue
        self.process_ui_queue()

    def setup_ui(self):
        # --- Sidebar ---
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(4, weight=1)
        
        self.logo_label = ctk.CTkLabel(self.sidebar, text="DOBBY AI", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))
        
        self.status_label = ctk.CTkLabel(self.sidebar, text="Status: Starting...", text_color="yellow")
        self.status_label.grid(row=1, column=0, padx=20, pady=10)
        
        self.mode_label = ctk.CTkLabel(self.sidebar, text="Mode: Asleep", text_color="gray")
        self.mode_label.grid(row=2, column=0, padx=20, pady=10)
        
        self.wake_button = ctk.CTkButton(self.sidebar, text="Wake Up / Sleep", command=self.toggle_wake)
        self.wake_button.grid(row=3, column=0, padx=20, pady=10)
        
        self.quit_button = ctk.CTkButton(self.sidebar, text="Quit", fg_color="red", hover_color="darkred", command=self.on_closing)
        self.quit_button.grid(row=5, column=0, padx=20, pady=20)
        
        # --- Main Chat Area ---
        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, sticky="nsew")
        self.main_frame.grid_rowconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)
        
        self.chat_textbox = ctk.CTkTextbox(self.main_frame, wrap="word", state="disabled", font=ctk.CTkFont(size=14))
        self.chat_textbox.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="nsew")
        
        # Configure text tags for colors
        self.chat_textbox.tag_config("user", foreground="#00BFFF")  # Deep Sky Blue
        self.chat_textbox.tag_config("dobby", foreground="#32CD32") # Lime Green
        self.chat_textbox.tag_config("error", foreground="#FF4500") # Orange Red
        self.chat_textbox.tag_config("system", foreground="#808080")# Gray
        self.chat_textbox.tag_config("warning", foreground="#FFA500")# Amber / Warning

        # --- Approval Banner / Action Buttons (Hidden by default) ---
        self.approval_frame = ctk.CTkFrame(self.main_frame, fg_color="#2b2005", border_color="#d39e00", border_width=1, corner_radius=8)
        self.approval_frame.grid_columnconfigure(0, weight=1)

        self.approval_label = ctk.CTkLabel(
            self.approval_frame, 
            text="⚠️ Permission Required: Dobby wants to perform a critical action.",
            text_color="#ffc107",
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w",
            wraplength=450
        )
        self.approval_label.grid(row=0, column=0, padx=15, pady=(10, 5), sticky="w")

        self.approval_btn_frame = ctk.CTkFrame(self.approval_frame, fg_color="transparent")
        self.approval_btn_frame.grid(row=1, column=0, padx=15, pady=(0, 10), sticky="w")

        self.approve_button = ctk.CTkButton(
            self.approval_btn_frame, 
            text="✓ Approve", 
            fg_color="#28a745", 
            hover_color="#218838", 
            width=110, 
            command=self.on_approve_click
        )
        self.approve_button.grid(row=0, column=0, padx=(0, 10))

        self.deny_button = ctk.CTkButton(
            self.approval_btn_frame, 
            text="✗ Deny", 
            fg_color="#dc3545", 
            hover_color="#c82333", 
            width=110, 
            command=self.on_deny_click
        )
        self.deny_button.grid(row=0, column=1)

        # --- Input Area ---
        self.input_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.input_frame.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="ew")
        self.input_frame.grid_columnconfigure(0, weight=1)
        
        self.entry = ctk.CTkEntry(self.input_frame, placeholder_text="Type a command...")
        self.entry.grid(row=0, column=0, padx=(0, 10), sticky="ew")
        self.entry.bind("<Return>", self.send_text_command)
        
        self.send_button = ctk.CTkButton(self.input_frame, text="Send", width=80, command=self.send_text_command)
        self.send_button.grid(row=0, column=1)

    def on_dobby_event(self, event_type, message):
        """Called by common.py from the background thread."""
        self.ui_queue.put((event_type, message))

    def process_ui_queue(self):
        """Process messages from the background thread safely in the main thread."""
        try:
            while True:
                event_type, message = self.ui_queue.get_nowait()
                self.handle_event(event_type, message)
        except queue.Empty:
            pass
        finally:
            self.after(100, self.process_ui_queue)

    def handle_event(self, event_type, message):
        """Update UI based on event type."""
        # Update wake mode indicator based on memory
        if memory.awake:
            self.mode_label.configure(text="Mode: Awake", text_color="#32CD32")
        else:
            self.mode_label.configure(text="Mode: Asleep", text_color="gray")

        if event_type == "STATE":
            self.status_label.configure(text=f"Status: {message}")
            if "Listening" in message:
                self.status_label.configure(text_color="#00BFFF")
            elif "Processing" in message:
                self.status_label.configure(text_color="yellow")
            else:
                self.status_label.configure(text_color="white")
                
        elif event_type == "USER":
            self.append_chat("You: " + message, "user")
            
        elif event_type == "DOBBY":
            self.append_chat("Dobby: " + message, "dobby")
            
        elif event_type == "ERROR":
            self.append_chat("Error: " + message, "error")

        elif event_type == "APPROVAL_REQUEST":
            self.approval_label.configure(text=f"⚠️ Permission Required: Dobby wants to {message}.")
            self.approval_frame.grid(row=1, column=0, padx=20, pady=(0, 10), sticky="ew")
            self.input_frame.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="ew")
            self.append_chat(f"⚠️ [PERMISSION REQUIRED] Dobby wants to {message}.\nClick Approve / Deny, or say / type 'yes' or 'no'.", "warning")

        elif event_type == "APPROVAL_RESOLVED":
            self.approval_frame.grid_forget()
            self.input_frame.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="ew")

    def on_approve_click(self):
        dobby.gui_command_queue.put("yes")
        self.append_chat("You: [Clicked Approve]", "user")
        self.approval_frame.grid_forget()
        self.input_frame.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="ew")

    def on_deny_click(self):
        dobby.gui_command_queue.put("no")
        self.append_chat("You: [Clicked Deny]", "user")
        self.approval_frame.grid_forget()
        self.input_frame.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="ew")

    def append_chat(self, text, tag):
        self.chat_textbox.configure(state="normal")
        self.chat_textbox.insert("end", text + "\n\n", tag)
        self.chat_textbox.see("end")
        self.chat_textbox.configure(state="disabled")

    def toggle_wake(self):
        if memory.awake:
            dobby.gui_command_queue.put("go to sleep")
        else:
            dobby.gui_command_queue.put("wake up")

    def send_text_command(self, event=None):
        cmd = self.entry.get().strip()
        if cmd:
            self.append_chat("You (typed): " + cmd, "user")
            dobby.gui_command_queue.put(cmd)
            self.entry.delete(0, "end")

    def run_dobby(self):
        """Run Dobby's main loop."""
        try:
            self.append_chat("System: Initializing Dobby Agent...", "system")
            dobby.main()
        except Exception as e:
            self.ui_queue.put(("ERROR", str(e)))

    def on_closing(self):
        """Handle window close."""
        self.append_chat("System: Shutting down...", "system")
        dobby.stop_event.set()
        self.destroy()

if __name__ == "__main__":
    app = DobbyGUI()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()
