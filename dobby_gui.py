import tkinter as tk
from tkinter import ttk
import subprocess

# Global variable to hold the Dobby process
dobby_process = None

def start_dobby():
    global dobby_process
    log_text.configure(state="normal")
    log_text.insert(tk.END, "Starting Dobby...\n")
    log_text.see(tk.END)
    log_text.configure(state="disabled")
    
    # Start Dobby using Popen (non-blocking) and store the process handle
    if dobby_process is None or dobby_process.poll() is not None:
        dobby_process = subprocess.Popen(["python", "dobby.py"])
    else:
        log_text.configure(state="normal")
        log_text.insert(tk.END, "Dobby is already running!\n")
        log_text.see(tk.END)
        log_text.configure(state="disabled")

def open_settings():
    log_text.configure(state="normal")
    log_text.insert(tk.END, "Settings window not implemented yet.\n")
    log_text.see(tk.END)
    log_text.configure(state="disabled")

def exit_app():
    global dobby_process
    # If the Dobby process is running, terminate it gracefully
    if dobby_process is not None and dobby_process.poll() is None:
        log_text.configure(state="normal")
        log_text.insert(tk.END, "Terminating Dobby...\n")
        log_text.see(tk.END)
        log_text.configure(state="disabled")
        dobby_process.terminate()  # Sends SIGTERM on Unix / terminates on Windows
    root.destroy()

def create_gradient(canvas, width, height, start_color, end_color):
    """Draw a vertical gradient on the canvas."""
    r1, g1, b1 = canvas.winfo_rgb(start_color)
    r2, g2, b2 = canvas.winfo_rgb(end_color)
    r_ratio = (r2 - r1) / height
    g_ratio = (g2 - g1) / height
    b_ratio = (b2 - b1) / height
    for i in range(height):
        nr = int(r1 + (r_ratio * i))
        ng = int(g1 + (g_ratio * i))
        nb = int(b1 + (b_ratio * i))
        color = "#%04x%04x%04x" % (nr, ng, nb)
        canvas.create_line(0, i, width, i, fill=color)

# Create main window
root = tk.Tk()
root.title("Dobby Voice Assistant")
root.geometry("900x650")
root.resizable(False, False)

# Create a canvas for the gradient background with new modern colors
canvas = tk.Canvas(root, width=900, height=650, highlightthickness=0)
canvas.pack(fill="both", expand=True)
# Gradient from a deep slate blue to a muted navy
create_gradient(canvas, 900, 650, "#2c3e50", "#34495e")

# Configure ttk styles for a modern, flat design
style = ttk.Style(root)
style.theme_use("clam")

# Set background for frames and labels to be transparent over the canvas
style.configure("TFrame", background="#2c3e50")
style.configure("TLabel", background="#2c3e50", foreground="white")
style.configure("Header.TLabel", font=("Helvetica", 48, "bold"), foreground="#ecf0f1")
style.configure("SubHeader.TLabel", font=("Helvetica", 20), foreground="#bdc3c7")
style.configure("TButton",
                font=("Helvetica", 16, "bold"),
                foreground="white",
                background="#3498db",
                borderwidth=0,
                focusthickness=3,
                padding=10)
style.map("TButton",
          background=[("active", "#2980b9")],
          relief=[("pressed", "sunken"), ("!pressed", "flat")])

# Create a main frame for the UI elements, with some padding and a slight border
main_frame = ttk.Frame(canvas, style="TFrame")
main_frame.place(relx=0.5, rely=0.5, anchor="center")

# Header label with modern styling
header = ttk.Label(main_frame, text="Dobby Voice Assistant", style="Header.TLabel")
header.pack(pady=(0, 20))

# Tagline with refined typography and spacing
tagline = ttk.Label(main_frame,
                    text="Your personal assistant is ready to help.\nAsk, command, or just chat!",
                    style="SubHeader.TLabel",
                    justify="center")
tagline.pack(pady=(0, 40))

# Button frame with consistent spacing
button_frame = ttk.Frame(main_frame, style="TFrame")
button_frame.pack(pady=10)

start_button = ttk.Button(button_frame, text="Start Dobby", command=start_dobby)
start_button.grid(row=0, column=0, padx=15, ipadx=10, ipady=5)

settings_button = ttk.Button(button_frame, text="Settings", command=open_settings)
settings_button.grid(row=0, column=1, padx=15, ipadx=10, ipady=5)

exit_button = ttk.Button(button_frame, text="Exit", command=exit_app)
exit_button.grid(row=0, column=2, padx=15, ipadx=10, ipady=5)

# Log text area with improved styling and rounded corners illusion using padding
log_text = tk.Text(main_frame,
                   width=80,
                   height=10,
                   font=("Helvetica", 14),
                   bg="#3b4a59",
                   fg="white",
                   bd=0,
                   relief="flat",
                   wrap="word",
                   padx=10,
                   pady=10)
log_text.pack(pady=(40, 20))
log_text.insert(tk.END, "Welcome to Dobby! Awaiting your command...\n")
log_text.configure(state="disabled")

# Scrollbar for the log text area with matching colors
scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=log_text.yview)
log_text.configure(yscrollcommand=scrollbar.set)
scrollbar.pack(side="right", fill="y", padx=(0, 5))

root.mainloop()
