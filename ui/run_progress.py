import tkinter as tk

import ttkbootstrap as tb

from .theme import FONT_BODY


class RunProgress:
    def __init__(self, master, before):
        self.master = master
        self.before = before
        self.frame = tb.Frame(master)
        self.label = tb.Label(
            self.frame,
            text="Đã xử lý 0/0 mã",
            font=FONT_BODY,
            bootstyle="secondary",
        )
        self.label.pack(anchor="w", pady=(0, 3))
        self.bar = tb.Progressbar(
            self.frame,
            maximum=100,
            mode="determinate",
            bootstyle="primary",
        )
        self.bar.pack(fill=tk.X)

    def start(self, total):
        self.update(0, total)
        self.frame.pack(
            fill=tk.X,
            padx=12,
            pady=(0, 3),
            before=self.before,
        )

    def update(self, completed, total):
        percentage = completed * 100 / total if total else 0
        self.label.configure(text=f"Đã xử lý {completed}/{total} mã")
        self.bar.configure(value=percentage)

    def hide(self):
        self.frame.pack_forget()
