"""Visual primitives for Dobby's desktop workspace."""

import re
import tkinter as tk
from datetime import datetime

import customtkinter as ctk

COLORS = {
    "page": "#F5F7F8",
    "surface": "#FFFFFF",
    "sidebar": "#142122",
    "sidebar_hover": "#253638",
    "sidebar_active": "#2C4543",
    "ink": "#172E30",
    "muted": "#667C7D",
    "line": "#DDE6E5",
    "accent": "#157C6E",
    "accent_hover": "#10675B",
    "mint": "#DDF3E9",
    "mint_ink": "#176A55",
    "danger": "#A23B3B",
    "danger_bg": "#FFF0EE",
    "lavender": "#EDE9F7",
}


def font(size=14, bold=False):
    return ctk.CTkFont(family="Segoe UI", size=size, weight="bold" if bold else "normal")


def button(parent, text, command, *, secondary=False, **kwargs):
    return ctk.CTkButton(
        parent,
        text=text,
        command=command,
        height=38,
        corner_radius=10,
        font=font(13, True),
        fg_color=COLORS["surface"] if secondary else COLORS["accent"],
        hover_color="#E8F0EE" if secondary else COLORS["accent_hover"],
        text_color=COLORS["ink"] if secondary else "#FFFFFF",
        border_width=1 if secondary else 0,
        border_color=COLORS["line"],
        **kwargs,
    )


def label(parent, text, size=14, *, bold=False, color=None, **kwargs):
    return ctk.CTkLabel(
        parent, text=text, font=font(size, bold), text_color=color or COLORS["ink"], **kwargs
    )


class Emblem(tk.Canvas):
    """A small, scalable brand mark drawn natively, with no image dependencies."""

    def __init__(self, parent, size=160, bg=None):
        super().__init__(
            parent, width=size, height=size, bg=bg or COLORS["page"], highlightthickness=0, bd=0
        )
        for inset, color in [(2, "#EBF2EF"), (16, "#DFEEE7"), (31, "#C7E6D8")]:
            pad = size * inset / 160
            self.create_oval(pad, pad, size - pad, size - pad, fill=color, outline="")
        center = size / 2
        radius = size * 0.28
        points = []
        import math

        for index in range(16):
            angle = math.pi * index / 8
            r = radius if index % 4 == 0 else radius * 0.44 if index % 2 == 0 else radius * 0.36
            points.extend([center + math.cos(angle) * r, center + math.sin(angle) * r])
        self.create_polygon(points, fill=COLORS["accent"], smooth=True, splinesteps=28)
        self.create_oval(center - 4, center - 4, center + 4, center + 4, fill="#E8FFF1", outline="")


class MessageCard(ctk.CTkFrame):
    def __init__(self, parent, role, text, copy_command):
        user = role == "user"
        error = role == "error"
        bg = COLORS["danger_bg"] if error else "#EAF4F0" if user else COLORS["surface"]
        super().__init__(
            parent, fg_color=bg, corner_radius=16, border_width=1, border_color=COLORS["line"]
        )
        self.grid_columnconfigure(0, weight=1)
        self.wrap_labels = []
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, padx=20, pady=(14, 8), sticky="ew")
        label(
            header,
            "YOU" if user else "NEEDS ATTENTION" if error else "DOBBY",
            11,
            bold=True,
            color=COLORS["danger"] if error else COLORS["accent"],
        ).pack(side="left")
        label(header, datetime.now().strftime("%H:%M"), 11, color=COLORS["muted"]).pack(
            side="left", padx=10
        )
        ctk.CTkButton(
            header,
            text="Copy",
            width=52,
            height=24,
            fg_color="transparent",
            hover_color=COLORS["line"],
            text_color=COLORS["muted"],
            font=font(11),
            command=lambda: copy_command(text),
        ).pack(side="right")
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.grid(row=1, column=0, padx=20, pady=(0, 18), sticky="ew")
        body.grid_columnconfigure(0, weight=1)
        blocks = re.split(r"(```[\s\S]*?```)", text)
        row = 0
        for block in blocks:
            if not block.strip():
                continue
            if block.startswith("```"):
                code = block[3:-3].split("\n", 1)
                content = code[1].rstrip() if len(code) > 1 else code[0]
                box = ctk.CTkTextbox(
                    body,
                    height=min(300, 24 * (content.count("\n") + 1) + 24),
                    font=("Consolas", 13),
                    fg_color="#182C2E",
                    text_color="#E3F1EC",
                    wrap="word",
                    corner_radius=10,
                )
                box.grid(row=row, column=0, pady=(4, 10), sticky="ew")
                box.insert("1.0", content)
                box.configure(state="disabled")
            else:
                # Preserve lists and paragraphs; strip the common emphasis markers.
                cleaned = re.sub(r"\*\*(.*?)\*\*", r"\1", block.strip())
                cleaned = re.sub(r"(?m)^#{1,6}\s+", "", cleaned)
                cleaned = re.sub(r"`([^`]+)`", r"\1", cleaned)
                item = label(body, cleaned, 15, anchor="w", justify="left", wraplength=650)
                item.grid(row=row, column=0, pady=(0, 6), sticky="ew")
                self.wrap_labels.append(item)
            row += 1
        self.bind("<Configure>", self._resize, add="+")

    def _resize(self, event):
        for item in self.wrap_labels:
            item.configure(wraplength=max(240, self._reverse_widget_scaling(event.width) - 48))
