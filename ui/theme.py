import tkinter as tk

import ttkbootstrap as tb
from ttkbootstrap.style import ThemeDefinition


THEME_NAME = "wwm_dark"
COLORS = {
    "primary": "#B6976C",
    "secondary": "#9E9589",
    "success": "#3B7A6E",
    "info": "#3B7A6E",
    "warning": "#D4B68A",
    "danger": "#A8382B",
    "light": "#EDE6DA",
    "dark": "#121110",
    "bg": "#121110",
    "fg": "#EDE6DA",
    "selectbg": "#D4B68A",
    "selectfg": "#121110",
    "border": "#3A332A",
    "inputfg": "#EDE6DA",
    "inputbg": "#1E1C1A",
    "active": "#D4B68A",
}
FONT_BODY = ("Segoe UI", 9)
FONT_BUTTON = ("Segoe UI", 9)
FONT_HEADING = ("Segoe UI", 10, "bold")
FONT_PRIMARY_BUTTON = ("Segoe UI", 9, "bold")
FONT_MONO = ("Consolas", 9)
SURFACE = "#1E1C1A"
SUCCESS_TEXT = "#4EA898"
ERROR_TEXT = "#E56B6F"
ROW_ALT = "#26231F"
DISABLED_TEXT = "#5C5852"


def apply_app_theme(root):
    style = tb.Style()
    if THEME_NAME not in style.theme_names():
        style.register_theme(
            ThemeDefinition(THEME_NAME, colors=COLORS, mode="dark")
        )
    style.theme_use(THEME_NAME)
    root.configure(background=COLORS["bg"])

    style.configure("TFrame", background=SURFACE)
    style.configure(
        "TLabel",
        background=SURFACE,
        foreground=COLORS["fg"],
        font=FONT_BODY,
    )
    style.configure(
        "TLabelframe",
        background=SURFACE,
        bordercolor=COLORS["border"],
        borderwidth=1,
        padding=10,
    )
    style.configure(
        "TLabelframe.Label",
        background=SURFACE,
        foreground=COLORS["primary"],
        font=FONT_HEADING,
    )
    style.configure(
        "secondary.TLabelframe",
        background=SURFACE,
        bordercolor=COLORS["border"],
        borderwidth=1,
    )
    style.configure(
        "secondary.TLabelframe.Label",
        background=SURFACE,
        foreground=COLORS["primary"],
        font=FONT_HEADING,
    )
    style.configure(
        "TButton",
        font=FONT_BUTTON,
        padding=(10, 6),
        anchor=tk.CENTER,
    )
    style.configure(
        "danger.TButton",
        font=FONT_PRIMARY_BUTTON,
        padding=(10, 6),
        foreground=COLORS["light"],
    )
    style.configure("primary.TButton", foreground=COLORS["dark"])
    style.configure("danger-outline.TButton", foreground=COLORS["fg"])
    style.configure("success-outline.TButton", foreground=COLORS["fg"])
    style.configure(
        "secondary-outline.TButton",
        foreground=COLORS["secondary"],
        background=SURFACE,
    )
    style.map(
        "secondary-outline.TButton",
        foreground=[("disabled", DISABLED_TEXT)],
        background=[("disabled", SURFACE)],
    )
    style.configure("success.TLabel", foreground=SUCCESS_TEXT)
    style.configure("warning.TLabel", foreground=COLORS["warning"])
    style.configure("danger.TLabel", foreground=ERROR_TEXT)
    style.configure("TEntry", font=FONT_BODY, padding=(6, 5))
    style.configure("TCombobox", font=FONT_BODY, padding=(6, 6))
    style.configure(
        "Treeview",
        background=SURFACE,
        fieldbackground=SURFACE,
        foreground=COLORS["fg"],
        bordercolor=COLORS["border"],
        rowheight=30,
        font=FONT_BODY,
    )
    style.map(
        "Treeview",
        background=[("selected", COLORS["selectbg"])],
        foreground=[("selected", COLORS["selectfg"])],
    )
    style.configure(
        "Treeview.Heading",
        background=SURFACE,
        foreground=COLORS["primary"],
        bordercolor=COLORS["border"],
        font=FONT_BUTTON,
        padding=(7, 7),
    )
    style.map(
        "Treeview.Heading",
        background=[("active", COLORS["border"])],
        foreground=[("active", COLORS["light"])],
    )
    style.configure(
        "primary.Horizontal.TProgressbar",
        thickness=4,
        troughcolor=COLORS["border"],
    )
    _apply_interactive_cursors(root)


def _apply_interactive_cursors(root):
    if getattr(root, "_wwm_hover_cursors_installed", False):
        return

    def set_pointer_cursor(event):
        widget = event.widget
        widget.configure(cursor="" if "disabled" in widget.state() else "hand2")

    def reset_cursor(event):
        event.widget.configure(cursor="")

    for widget_class in ("TButton", "TCombobox"):
        root.bind_class(widget_class, "<Enter>", set_pointer_cursor, add="+")
        root.bind_class(widget_class, "<Leave>", reset_cursor, add="+")
    root._wwm_hover_cursors_installed = True
