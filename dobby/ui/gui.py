"""Dobby's native desktop workspace. Widgets are updated only on the UI thread."""

import queue
import threading
import tkinter as tk
from datetime import datetime
from tkinter import filedialog

import customtkinter as ctk

from dobby import app, config
from dobby.memory.session import memory
from dobby.runtime import runtime
from dobby.ui.widgets import COLORS as C
from dobby.ui.widgets import Emblem, MessageCard, button, font, label


class DobbyGUI(ctk.CTk):
    def __init__(self, *, start_backend=True):
        ctk.set_appearance_mode("light")
        super().__init__()
        self.title("Dobby | Your personal workspace")
        self.geometry("1180x820")
        self.minsize(960, 680)
        self.configure(fg_color=C["page"])
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.ui_queue = queue.Queue()
        self.messages = []
        self.activity = []
        self.active_view = "Chat"
        self.listening = False
        self.closing = False
        self.approval_visible = False
        self.nav_buttons = {}
        self._pending_refresh = None
        runtime.stop_event.clear()
        runtime.cancel_event.clear()
        runtime.busy_event.clear()
        runtime.voice_enabled.clear()
        runtime.speech_enabled.clear()
        runtime.ui_callback = self.on_dobby_event
        self.setup_ui()
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.bind("<Control-n>", lambda _: self.new_chat())
        self.bind("<Control-l>", lambda _: self.focus_composer())
        self.bind("<Escape>", lambda _: self.stop_request())
        if start_backend:
            self.dobby_thread = threading.Thread(
                target=self.run_dobby, daemon=True, name="dobby-agent"
            )
            self.dobby_thread.start()
        self._queue_timer = self.after(100, self.process_ui_queue)

    def setup_ui(self):
        self.sidebar = ctk.CTkFrame(self, width=230, corner_radius=0, fg_color=C["sidebar"])
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self.sidebar.grid_columnconfigure(0, weight=1)
        self.sidebar.grid_rowconfigure(6, weight=1)
        brand = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand.grid(row=0, column=0, padx=24, pady=(30, 28), sticky="ew")
        label(
            brand, "d", 27, bold=True, width=38, height=38, fg_color="#C4EAD7", corner_radius=12
        ).pack(side="left")
        label(brand, "dobby", 25, bold=True, color="#F1F8F4").pack(side="left", padx=10)
        self.new_chat_button = ctk.CTkButton(
            self.sidebar,
            text="+   New conversation",
            height=42,
            corner_radius=10,
            fg_color="#D5EDE1",
            hover_color="#BEE1CF",
            text_color=C["sidebar"],
            font=font(13, True),
            command=self.new_chat,
        )
        self.new_chat_button.grid(row=1, column=0, padx=20, sticky="ew")
        label(self.sidebar, "YOUR WORKSPACE", 10, bold=True, color="#8FA8A4", anchor="w").grid(
            row=2, column=0, padx=25, pady=(30, 10), sticky="ew"
        )
        nav = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        nav.grid(row=3, column=0, padx=14, sticky="ew")
        nav.grid_columnconfigure(0, weight=1)
        for index, (name, glyph) in enumerate(
            [("Chat", "✦"), ("Tasks", "✓"), ("Memory", "◇"), ("Routines", "↗")]
        ):
            item = ctk.CTkButton(
                nav,
                text=f"{glyph}    {name}",
                anchor="w",
                height=46,
                corner_radius=10,
                fg_color="transparent",
                hover_color=C["sidebar_hover"],
                text_color="#B9CDCA",
                font=font(14),
                command=lambda key=name: self.show_view(key),
            )
            item.grid(row=index, column=0, sticky="ew", pady=3)
            self.nav_buttons[name] = item
        tip = ctk.CTkFrame(self.sidebar, fg_color="#1D3031", corner_radius=14)
        tip.grid(row=5, column=0, padx=20, pady=26, sticky="ew")
        label(tip, "A little context helps", 12, bold=True, color="#DAEAE4").pack(
            anchor="w", padx=14, pady=(14, 5)
        )
        label(
            tip,
            "Try “remember that I prefer\nshort, practical answers.”",
            12,
            color="#A8C1B9",
            justify="left",
        ).pack(anchor="w", padx=14, pady=(0, 14))
        footer = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        footer.grid(row=7, column=0, padx=22, pady=(8, 24), sticky="ew")
        self.speech_switch = ctk.CTkSwitch(
            footer,
            text="Read replies aloud",
            font=font(12),
            text_color="#C0D3CE",
            progress_color="#75C6A8",
            button_color="#E4F1EB",
            switch_width=32,
            switch_height=18,
            command=self.toggle_speech,
        )
        self.speech_switch.pack(anchor="w", pady=(0, 22))
        label(footer, "CURRENT MODEL", 10, bold=True, color="#8FA8A4").pack(anchor="w")
        model = {
            "openai": config.OPENAI_MODEL,
            "gemini": config.GEMINI_MODEL,
            "claude": config.CLAUDE_MODEL,
            "anthropic": config.CLAUDE_MODEL,
        }.get(config.AI_PROVIDER, "Unknown provider")
        label(footer, model, 13, bold=True, color="#E1F0E9", wraplength=180, justify="left").pack(
            anchor="w", pady=(3, 6)
        )
        self.provider_label = label(
            footer, f"●  {config.AI_PROVIDER.title()} selected", 11, color="#9CCAB6"
        )
        self.provider_label.pack(anchor="w")

        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color=C["page"])
        self.main_frame.grid(row=0, column=1, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(1, weight=1)
        header = ctk.CTkFrame(self.main_frame, height=78, fg_color="transparent")
        header.grid(row=0, column=0, padx=34, pady=(18, 12), sticky="ew")
        header.grid_columnconfigure(0, weight=1)
        self.breadcrumb = label(header, "Workspace  /  Chat", 13, color=C["muted"], anchor="w")
        self.breadcrumb.grid(row=0, column=0, sticky="w")
        self.status_label = label(
            header,
            "●  Ready",
            12,
            bold=True,
            color=C["accent"],
            fg_color=C["mint"],
            corner_radius=14,
            padx=14,
            height=30,
        )
        self.status_label.grid(row=0, column=1, padx=12)
        button(header, "Export chat", self.export_chat, secondary=True, width=100).grid(
            row=0, column=2
        )

        self.content = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.content.grid(row=1, column=0, sticky="nsew")
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)
        self.chat = ctk.CTkScrollableFrame(
            self.content,
            fg_color="transparent",
            scrollbar_button_color="#CFDCD7",
            scrollbar_button_hover_color="#A5BFB4",
        )
        self.chat.grid(row=0, column=0, padx=(25, 16), sticky="nsew")
        self.chat.grid_columnconfigure(0, weight=1)
        self.welcome = ctk.CTkFrame(self.chat, fg_color="transparent")
        self.welcome.grid(row=0, column=0, sticky="ew", padx=10)
        self.welcome.grid_columnconfigure(0, weight=1)
        self._build_welcome()
        self.conversation = ctk.CTkFrame(self.chat, fg_color="transparent")
        self.conversation.grid_columnconfigure(0, weight=1)
        self.detail = ctk.CTkScrollableFrame(self.content, fg_color="transparent")
        self.detail.grid_columnconfigure(0, weight=1)
        self._build_composer()
        self.show_view("Chat")

    def _build_welcome(self):
        hero = ctk.CTkFrame(self.welcome, fg_color="transparent")
        hero.grid(row=0, column=0, sticky="ew", pady=(16, 18))
        hero.grid_columnconfigure(0, weight=1)
        label(hero, "YOUR EVERYDAY COPILOT", 11, bold=True, color=C["accent"], anchor="w").grid(
            row=0, column=0, sticky="w"
        )
        label(
            hero, "Less busywork.\nMore possibility.", 36, bold=True, justify="left", anchor="w"
        ).grid(row=1, column=0, pady=(10, 10), sticky="w")
        label(
            hero,
            "Think it through. Get it done.\nA little help for everything on your plate.",
            15,
            color=C["muted"],
            justify="left",
            anchor="w",
        ).grid(row=2, column=0, sticky="w")
        Emblem(hero, 140).grid(row=0, column=1, rowspan=3, padx=(12, 24))
        section = ctk.CTkFrame(self.welcome, fg_color="transparent")
        section.grid(row=1, column=0, sticky="ew", pady=(8, 12))
        label(section, "Where shall we start?", 15, bold=True).pack(side="left")
        label(section, "A few things I can help with", 12, color=C["muted"]).pack(side="right")
        cards = ctk.CTkFrame(self.welcome, fg_color="transparent")
        cards.grid(row=2, column=0, sticky="ew")
        cards.grid_columnconfigure((0, 1), weight=1, uniform="suggestion")
        suggestions = [
            (
                "01",
                "Make a plan",
                "Turn your actual task list into a clear next step.",
                C["mint"],
                "Read my pending tasks and help me prioritize them into a realistic plan for today.",
            ),
            (
                "02",
                "Understand my screen",
                "Get help with an error, an app, or what is visible.",
                "#E5EDF9",
                "Analyze my screen. Explain what is visible and help me with any error you can see.",
            ),
            (
                "03",
                "Find an idea",
                "Bring your recent notes back into focus.",
                C["lavender"],
                "Find my notes from the last week and summarize the key ideas from the available content.",
            ),
            (
                "04",
                "Build a routine",
                "Make a repeatable workflow for the way you work.",
                "#FCEDD9",
                "Help me create a useful daily workflow. First list my saved workflows, then ask what I want to automate.",
            ),
        ]
        self.suggestion_buttons = []
        for i, (number, title, description, tint, prompt) in enumerate(suggestions):
            card = ctk.CTkFrame(
                cards,
                fg_color=C["surface"],
                corner_radius=16,
                border_width=1,
                border_color=C["line"],
            )
            card.grid(
                row=i // 2,
                column=i % 2,
                sticky="nsew",
                padx=(0, 7) if i % 2 == 0 else (7, 0),
                pady=7,
            )
            label(
                card, number, 12, bold=True, fg_color=tint, width=34, height=30, corner_radius=9
            ).pack(anchor="w", padx=18, pady=(12, 5))
            action = ctk.CTkButton(
                card,
                text=f"{title}   ↗",
                anchor="w",
                font=font(15, True),
                fg_color="transparent",
                hover_color="#F0F5F2",
                text_color=C["ink"],
                height=30,
                command=lambda text=prompt: self.submit_prompt(text),
            )
            action.pack(anchor="w", fill="x", padx=12)
            self.suggestion_buttons.append(action)
            description_label = label(
                card, description, 12, color=C["muted"], anchor="w", justify="left", wraplength=290
            )
            description_label.pack(anchor="w", fill="x", padx=18, pady=(2, 12))
            card.bind(
                "<Configure>",
                lambda event, item=description_label: item.configure(
                    wraplength=max(160, item._reverse_widget_scaling(event.width) - 38)
                ),
            )

    def _build_composer(self):
        self.approval_frame = ctk.CTkFrame(
            self.main_frame,
            fg_color="#FFF3DA",
            corner_radius=12,
            border_width=1,
            border_color="#ECD4A0",
        )
        self.approval_frame.grid_columnconfigure(0, weight=1)
        self.approval_label = label(
            self.approval_frame, "", 13, bold=True, color="#775519", justify="left", wraplength=530
        )
        self.approval_label.grid(row=0, column=0, padx=16, pady=14, sticky="w")
        button(self.approval_frame, "Allow", self.on_approve_click, width=72).grid(
            row=0, column=1, padx=6
        )
        button(self.approval_frame, "Deny", self.on_deny_click, secondary=True, width=72).grid(
            row=0, column=2, padx=(0, 14)
        )
        self.composer_panel = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.composer_panel.grid(row=3, column=0, padx=34, pady=(12, 16), sticky="ew")
        self.composer_panel.grid_columnconfigure(0, weight=1)
        self.activity_label = label(
            self.composer_panel, "Ready when you are", 12, color=C["muted"], anchor="w"
        )
        self.activity_label.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        self.input_frame = ctk.CTkFrame(
            self.composer_panel,
            fg_color=C["surface"],
            border_width=1,
            border_color="#CEDCD6",
            corner_radius=18,
        )
        self.input_frame.grid(row=1, column=0, sticky="ew")
        self.input_frame.grid_columnconfigure(0, weight=1)
        self.entry = ctk.CTkTextbox(
            self.input_frame,
            height=68,
            fg_color="transparent",
            text_color=C["ink"],
            font=font(15),
            wrap="word",
            border_spacing=12,
        )
        self.entry.grid(row=0, column=0, columnspan=3, padx=6, pady=(4, 0), sticky="ew")
        self.entry.bind("<Return>", self.send_text_command)
        self.entry.bind("<Shift-Return>", lambda _: None)
        self.entry.bind("<FocusIn>", self._entry_focus_in)
        self.entry.bind("<FocusOut>", self._entry_focus_out)
        self._placeholder = True
        self.entry.insert("1.0", "Ask Dobby anything, or describe what you want to do...")
        self.entry.configure(text_color=C["muted"])
        self.mic_button = button(
            self.input_frame, "Voice input", self.listen_once, secondary=True, width=110
        )
        self.mic_button.grid(row=1, column=0, padx=16, pady=(2, 12), sticky="w")
        self.stop_button = ctk.CTkButton(
            self.input_frame,
            text="Stop",
            width=70,
            height=36,
            fg_color=C["danger_bg"],
            text_color=C["danger"],
            hover_color="#FADAD6",
            font=font(13, True),
            corner_radius=10,
            command=self.stop_request,
        )
        self.send_button = button(self.input_frame, "Send  ↑", self.send_text_command, width=96)
        self.send_button.grid(row=1, column=2, padx=(8, 14), pady=(2, 12), sticky="e")
        label(
            self.composer_panel,
            "Enter to send   ·   Shift + Enter for a new line   ·   Ctrl + N for a fresh start",
            10,
            color=C["muted"],
        ).grid(row=2, column=0, pady=(10, 0))

    def _entry_focus_in(self, event=None):
        if self._placeholder:
            self.entry.delete("1.0", "end")
            self.entry.configure(text_color=C["ink"])
            self._placeholder = False

    def _entry_focus_out(self, event=None):
        if not self.entry.get("1.0", "end-1c").strip():
            self._placeholder = True
            self.entry.insert("1.0", "Ask Dobby anything, or describe what you want to do...")
            self.entry.configure(text_color=C["muted"])

    def focus_composer(self):
        self.show_view("Chat")
        self.entry.focus_set()
        self._entry_focus_in()

    def show_view(self, view):
        self.active_view = view
        self.breadcrumb.configure(text=f"Workspace  /  {view}")
        for name, item in self.nav_buttons.items():
            item.configure(
                fg_color=C["sidebar_active"] if name == view else "transparent",
                text_color="#E9F5EF" if name == view else "#B9CDCA",
            )
        if view == "Chat":
            self.detail.grid_remove()
            self.chat.grid()
            self.composer_panel.grid()
        else:
            self.chat.grid_remove()
            self.composer_panel.grid_remove()
            self.detail.grid(row=0, column=0, padx=28, sticky="nsew")
            self.refresh_detail()

    def refresh_detail(self):
        for child in self.detail.winfo_children():
            child.destroy()
        descriptions = {
            "Tasks": (
                "A clearer day starts here.",
                "Add tasks, mark progress, or ask Dobby to help prioritize.",
            ),
            "Memory": (
                "A little more you.",
                "Preferences you have asked Dobby to remember, stored locally.",
            ),
            "Routines": (
                "Your good habits, on repeat.",
                "Saved workflows you can run with one request.",
            ),
        }
        title, subtitle = descriptions[self.active_view]
        label(self.detail, title, 28, bold=True, anchor="w").grid(
            row=0, column=0, sticky="ew", pady=(24, 8)
        )
        label(self.detail, subtitle, 14, color=C["muted"], anchor="w").grid(
            row=1, column=0, sticky="ew", pady=(0, 24)
        )
        if self.active_view == "Tasks":
            self._render_tasks()
        elif self.active_view == "Memory":
            self._render_memory()
        else:
            self._render_routines()

    def _empty_card(self, row, title, description):
        card = ctk.CTkFrame(
            self.detail,
            fg_color=C["surface"],
            corner_radius=16,
            border_width=1,
            border_color=C["line"],
        )
        card.grid(row=row, column=0, sticky="ew", pady=8)
        heading = label(card, title, 17, bold=True, justify="left", wraplength=600)
        heading.pack(anchor="w", padx=24, pady=(24, 8))
        body = label(card, description, 14, color=C["muted"], justify="left", wraplength=600)
        body.pack(anchor="w", padx=24, pady=(0, 24))

        def resize(event):
            width = max(240, card._reverse_widget_scaling(event.width) - 48)
            heading.configure(wraplength=width)
            body.configure(wraplength=width)

        card.bind("<Configure>", resize)
        return card

    def _render_tasks(self):
        from dobby.capabilities.todos import _load_tasks

        controls = ctk.CTkFrame(self.detail, fg_color="transparent")
        controls.grid(row=2, column=0, sticky="ew", pady=(0, 20))
        controls.grid_columnconfigure(0, weight=1)
        self.task_entry = ctk.CTkEntry(
            controls,
            placeholder_text="What needs to get done?",
            height=42,
            fg_color=C["surface"],
            text_color=C["ink"],
            border_color=C["line"],
            font=font(14),
        )
        self.task_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.task_entry.bind("<Return>", lambda _: self.add_workspace_task())
        button(controls, "+ Add task", self.add_workspace_task, width=110).grid(row=0, column=1)
        tasks = _load_tasks()
        pending = sum(not task.get("completed", False) for task in tasks)
        label(
            self.detail,
            f"{pending} pending  ·  {len(tasks) - pending} completed",
            12,
            bold=True,
            color=C["accent"],
            anchor="w",
        ).grid(row=3, column=0, sticky="w", pady=(0, 8))
        if not tasks:
            self._empty_card(
                4,
                "A fresh page for your day",
                "Add your first task above. You can also ask Dobby to break a larger goal into manageable steps.",
            )
        for index, task in enumerate(tasks):
            row = ctk.CTkFrame(self.detail, fg_color=C["surface"], corner_radius=12)
            row.grid(row=index + 4, column=0, sticky="ew", pady=5)
            row.grid_columnconfigure(1, weight=1)
            variable = tk.BooleanVar(value=task.get("completed", False))
            check = ctk.CTkCheckBox(
                row,
                text="",
                width=24,
                variable=variable,
                font=font(14),
                text_color=C["muted"] if variable.get() else C["ink"],
                fg_color=C["accent"],
                hover_color=C["accent_hover"],
                border_color="#9CB9AA",
                corner_radius=6,
                command=lambda name=task["task"], state=variable: self.complete_workspace_task(
                    name, state.get()
                ),
            )
            check.grid(row=0, column=0, padx=(18, 12), pady=18)
            task_label = label(
                row,
                task["task"],
                14,
                anchor="w",
                justify="left",
                wraplength=500,
                color=C["muted"] if variable.get() else C["ink"],
            )
            task_label.grid(row=0, column=1, sticky="ew", padx=(0, 18), pady=14)
            row.bind(
                "<Configure>",
                lambda event, item=task_label: item.configure(
                    wraplength=max(240, item._reverse_widget_scaling(event.width) - 80)
                ),
            )
        button(
            self.detail,
            "Help me prioritize  ↗",
            lambda: self.submit_prompt("Read my tasks and help me prioritize what to do next."),
            secondary=True,
        ).grid(row=len(tasks) + 5, column=0, sticky="w", pady=20)

    def _render_memory(self):
        from dobby.memory.user import user_memory

        items = user_memory.get_all()
        button(
            self.detail,
            "+ Remember something",
            lambda: self.draft_prompt("Remember that "),
            secondary=True,
        ).grid(row=2, column=0, sticky="w", pady=(0, 18))
        if not items:
            self._empty_card(
                3,
                "Make Dobby feel more like your assistant",
                "Tell me your preferred tools, how you like answers, or what you are working on. Say 'remember that' to save something.",
            )
        for i, item in enumerate(items):
            self._empty_card(i + 3, item.get("category", "general").title(), item.get("fact", ""))

    def _render_routines(self):
        from dobby.memory.workflows import workflow_store

        items = list(workflow_store.workflows.values())
        button(
            self.detail,
            "+ Create a routine",
            lambda: self.draft_prompt("Create a workflow called "),
            secondary=True,
        ).grid(row=2, column=0, sticky="w", pady=(0, 18))
        if not items:
            self._empty_card(
                3,
                "Build your first routine",
                "Ask Dobby to save a series of steps, such as opening your editor and reading your task list. Each action still follows its normal permission rules.",
            )
        for i, item in enumerate(items):
            card = self._empty_card(
                i + 3,
                item.get("name", "Routine"),
                "\n".join(f"{j}. {step}" for j, step in enumerate(item.get("steps", []), 1)),
            )
            button(
                card,
                "Run routine  ↗",
                lambda name=item["name"]: self.submit_prompt(f'Run my saved workflow "{name}".'),
                secondary=True,
                width=130,
            ).pack(anchor="w", padx=24, pady=(0, 20))

    def workspace_action(self, action):
        def work():
            try:
                from dobby.audio.speech import capture_tool_output

                with capture_tool_output():
                    result = action()
                self.ui_queue.put(("DATA_CHANGED", result or "Updated"))
            except Exception as exc:
                self.ui_queue.put(("ERROR", f"Couldn't save this change: {exc}"))

        threading.Thread(target=work, daemon=True).start()

    def add_workspace_task(self):
        from dobby.capabilities.todos import add_task

        text = self.task_entry.get().strip()
        if text:
            self.task_entry.delete(0, "end")
            self.workspace_action(lambda: add_task(text))

    def complete_workspace_task(self, name, completed):
        from dobby.capabilities.todos import set_task_completed

        self.workspace_action(lambda: set_task_completed(name, completed))

    def draft_prompt(self, text):
        self.focus_composer()
        self.entry.delete("1.0", "end")
        self.entry.insert("1.0", text)
        self.entry.mark_set("insert", "end-1c")

    def submit_prompt(self, text, *, echo=True):
        if self.closing:
            return False
        if runtime.approval_pending.is_set():
            runtime.approval_queue.put(text)
            if echo:
                self.append_chat(text, "user")
            return True
        if runtime.busy_event.is_set():
            self.activity_label.configure(
                text="A request is in progress. Stop it or wait for the result."
            )
            return False
        self.show_view("Chat")
        runtime.cancel_event.clear()
        runtime.busy_event.set()
        if echo:
            self.append_chat(text, "user")
        self.set_busy(True)
        runtime.command_queue.put(text)
        return True

    def send_text_command(self, event=None):
        if event is not None and event.state & 1:
            return None
        text = "" if self._placeholder else self.entry.get("1.0", "end-1c").strip()
        if text and self.submit_prompt(text):
            self.entry.delete("1.0", "end")
        return "break"

    def append_chat(self, text, tag="dobby"):
        self.welcome.grid_remove()
        self.conversation.grid(row=0, column=0, sticky="ew", padx=10, pady=(12, 16))
        role = "user" if tag == "user" else "error" if tag == "error" else "dobby"
        self.messages.append((role, text))
        card = MessageCard(self.conversation, role, text, self.copy_text)
        card.grid(row=len(self.messages) - 1, column=0, sticky="ew", pady=8)
        self.after(70, self.scroll_to_bottom)

    def scroll_to_bottom(self):
        if not self.closing:
            self.chat._parent_canvas.yview_moveto(1.0)

    def copy_text(self, text):
        self.clipboard_clear()
        self.clipboard_append(text)
        self.activity_label.configure(text="Copied to clipboard")

    def export_chat(self):
        if not self.messages:
            self.activity_label.configure(
                text="Your conversation will be ready to export after the first message."
            )
            return
        path = filedialog.asksaveasfilename(
            parent=self,
            title="Export conversation",
            defaultextension=".txt",
            initialfile=f"dobby-chat-{datetime.now():%Y%m%d-%H%M}.txt",
            filetypes=[("Text file", "*.txt")],
        )
        if path:
            try:
                from pathlib import Path

                Path(path).write_text(
                    "\n\n".join(f"{role.upper()}\n{text}" for role, text in self.messages),
                    encoding="utf-8",
                )
                self.activity_label.configure(text="Conversation exported")
            except OSError as exc:
                self.append_chat(f"Couldn't export this conversation: {exc}", "error")

    def new_chat(self):
        if not runtime.new_conversation():
            self.activity_label.configure(
                text="Finish or stop the current request before starting a new conversation."
            )
            return
        memory.clear()
        self.messages.clear()
        self.activity.clear()
        for child in self.conversation.winfo_children():
            child.destroy()
        self.conversation.grid_remove()
        self.welcome.grid()
        self.show_view("Chat")
        self.entry.delete("1.0", "end")
        self._placeholder = False
        self._entry_focus_out()
        self.activity_label.configure(
            text="A fresh conversation. Your tasks and saved memory are still here."
        )

    def toggle_speech(self):
        (runtime.speech_enabled.set if self.speech_switch.get() else runtime.speech_enabled.clear)()

    def listen_once(self):
        if self.listening or (
            runtime.busy_event.is_set() and not runtime.approval_pending.is_set()
        ):
            return
        self.listening = True
        runtime.voice_enabled.set()
        self.mic_button.configure(text="Listening…", state="disabled")

        def listen():
            try:
                from dobby.audio.speech import listen_command

                text = listen_command(timeout=5, phrase_time_limit=8)
                if text and not runtime.stop_event.is_set():
                    self.ui_queue.put(("VOICE_COMMAND", text))
            except Exception:
                self.ui_queue.put(
                    (
                        "ERROR",
                        "Microphone unavailable. Check your input device, or type your request instead.",
                    )
                )
            finally:
                runtime.voice_enabled.clear()
                self.ui_queue.put(("VOICE_DONE", ""))

        threading.Thread(target=listen, daemon=True, name="dobby-voice").start()

    def stop_request(self):
        if runtime.busy_event.is_set():
            runtime.cancel_event.set()
            runtime.submit_approval(False)
            self.activity_label.configure(
                text="Stopping after the current operation. Completed actions are kept."
            )
            self.stop_button.configure(state="disabled")

    def set_busy(self, busy):
        self.send_button.configure(
            state="disabled" if busy and not self.approval_visible else "normal"
        )
        self.new_chat_button.configure(state="disabled" if busy else "normal")
        self.status_label.configure(text="●  Working" if busy else "●  Ready")
        if busy:
            self.stop_button.grid(row=1, column=1, pady=(2, 12), sticky="e")
            self.stop_button.configure(state="normal")
            self.activity_label.configure(text="Thinking through your request…")
        else:
            self.stop_button.grid_remove()
            self.activity_label.configure(text="Ready for your next idea")

    def on_approve_click(self):
        runtime.submit_approval(True)
        self._hide_approval()

    def on_deny_click(self):
        runtime.submit_approval(False)
        self._hide_approval()

    def _hide_approval(self):
        self.approval_visible = False
        self.approval_frame.grid_remove()
        self.send_button.configure(state="disabled" if runtime.busy_event.is_set() else "normal")

    def on_dobby_event(self, event_type, message):
        self.ui_queue.put((event_type, message))

    def process_ui_queue(self):
        if self.closing:
            return
        self.after_cancel(self._queue_timer)
        try:
            for _ in range(100):
                event_type, message = self.ui_queue.get_nowait()
                self.handle_event(event_type, message)
                if self.closing:
                    return
        except queue.Empty:
            pass
        if not self.closing:
            self._queue_timer = self.after(80, self.process_ui_queue)

    def handle_event(self, event_type, message):
        if event_type in {"USER", "DOBBY", "ERROR"}:
            self.append_chat(
                message, {"USER": "user", "DOBBY": "dobby", "ERROR": "error"}[event_type]
            )
            if event_type == "ERROR":
                self.show_view("Chat")
        elif event_type == "TURN_START":
            self.set_busy(True)
        elif event_type == "TURN_END":
            self.set_busy(False)
            if self.active_view != "Chat":
                self.refresh_detail()
        elif event_type in {"STATE", "ACTIVITY", "SYSTEM", "TOOL_START", "TOOL_DONE", "TOOL_ERROR"}:
            text = (
                f"Using {message}…"
                if event_type == "TOOL_START"
                else f"Finished: {message}"
                if event_type == "TOOL_DONE"
                else message
            )
            self.activity.append(text)
            self.activity = self.activity[-50:]
            self.activity_label.configure(text=text.replace("\n", " ")[:115])
        elif event_type == "APPROVAL_REQUEST":
            self.approval_visible = True
            self.show_view("Chat")
            self.approval_label.configure(text=f"Permission needed\nDobby wants to {message}.")
            self.approval_frame.grid(row=2, column=0, padx=34, pady=(10, 0), sticky="ew")
            self.send_button.configure(state="normal")
        elif event_type == "APPROVAL_RESOLVED":
            self._hide_approval()
        elif event_type == "VOICE_COMMAND":
            self.submit_prompt(message, echo=False)
        elif event_type == "VOICE_DONE":
            self.listening = False
            self.mic_button.configure(text="Voice input", state="normal")
        elif event_type == "DATA_CHANGED":
            self.activity_label.configure(text=message[:115])
            if self.active_view != "Chat":
                self.refresh_detail()
        elif event_type == "APP_EXIT":
            self.on_closing()
        elif event_type == "BACKEND_ERROR":
            self.set_busy(False)
            self.send_button.configure(state="disabled")
            self.status_label.configure(text="Needs attention", text_color=C["danger"])
            self.append_chat(message, "error")

    def run_dobby(self):
        try:
            self.ui_queue.put(("SYSTEM", "Preparing your workspace…"))
            app.main()
        except Exception as exc:
            self.ui_queue.put(("BACKEND_ERROR", app._friendly_error(exc)))

    def on_closing(self):
        self.closing = True
        self.after_cancel(self._queue_timer)
        runtime.cancel_event.set()
        runtime.stop_event.set()
        runtime.voice_enabled.clear()
        runtime.ui_callback = None
        self.destroy()


def main():
    window = DobbyGUI()
    window.mainloop()


if __name__ == "__main__":
    main()
