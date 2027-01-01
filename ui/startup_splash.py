import tkinter as tk

import ttkbootstrap as tb

from .theme import COLORS, FONT_BODY, FONT_HEADING


def create_startup_splash(root):
    splash = tk.Toplevel(root)
    splash.overrideredirect(True)
    splash.configure(background=COLORS["bg"])
    splash.attributes("-topmost", True)

    card = tb.Frame(splash, padding=(20, 18))
    card.pack(fill=tk.BOTH, expand=True)
    tb.Label(
        card,
        text="WWM Giftcode Manager",
        font=FONT_HEADING,
        bootstyle="primary",
    ).pack(anchor="w")
    status = tb.Label(
        card,
        text="Đang khởi động...",
        font=FONT_BODY,
        bootstyle="secondary",
    )
    status.pack(anchor="w", pady=(12, 8))
    progress = tb.Progressbar(
        card,
        maximum=100,
        mode="determinate",
        bootstyle="primary",
    )
    progress.pack(fill=tk.X)
    percent = tb.Label(
        card,
        text="0%",
        font=FONT_BODY,
        bootstyle="secondary",
    )
    percent.pack(anchor="e", pady=(6, 0))

    splash.update_idletasks()
    width = 400
    height = 150
    x = (splash.winfo_screenwidth() - width) // 2
    y = (splash.winfo_screenheight() - height) // 2
    splash.geometry(f"{width}x{height}+{x}+{y}")
    splash.update()

    def set_progress(value, message):
        status.configure(text=message)
        progress.configure(value=value)
        percent.configure(text=f"{value}%")
        splash.update_idletasks()
        splash.update()

    return splash, set_progress
