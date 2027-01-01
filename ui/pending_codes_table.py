import tkinter as tk
from tkinter import ttk

import ttkbootstrap as tb

from .theme import COLORS, ERROR_TEXT, ROW_ALT, SUCCESS_TEXT


class PendingCodesTable(tb.Frame):
    ROW_HEIGHT = 30
    MAX_VISIBLE_ROWS = 10

    def __init__(self, master, on_sort):
        super().__init__(master, height=self.ROW_HEIGHT * self.MAX_VISIBLE_ROWS + 30)
        self.pack_propagate(False)
        self.tree = ttk.Treeview(
            self,
            columns=("number", "code", "first_seen", "sources", "status"),
            show="headings",
            height=self.MAX_VISIBLE_ROWS,
            selectmode="browse",
        )
        self.tree.tag_configure("zebra", background=ROW_ALT)
        self.tree.tag_configure("status_success", foreground=SUCCESS_TEXT)
        self.tree.tag_configure("status_pending", foreground=COLORS["warning"])
        self.tree.tag_configure("status_failed", foreground=ERROR_TEXT)
        self.tree.tag_configure("status_uncertain", foreground=COLORS["warning"])

        for column, heading, width, stretch in (
            ("number", "STT", 48, False),
            ("code", "Code", 95, False),
            ("first_seen", "Phát hiện lần đầu", 125, True),
            ("sources", "Nguồn", 110, True),
            ("status", "Trạng thái kho", 135, True),
        ):
            self.tree.heading(
                column,
                text=heading,
                command=lambda col=column: on_sort(col),
                anchor="center" if column == "number" else "w",
            )
            self.tree.column(
                column,
                width=width,
                minwidth=width,
                stretch=stretch,
                anchor="center" if column == "number" else "w",
            )

        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.empty_state = tb.Label(
            self,
            text="Không có code đang chờ nhập",
            bootstyle="secondary",
        )
        self.empty_state.place_forget()

    @staticmethod
    def _status_tag(status):
        status = status.casefold()
        if "thành công" in status:
            return "status_success"
        if "thất bại" in status or "hết hạn" in status:
            return "status_failed"
        if "chưa thử" in status:
            return "status_pending"
        if "chưa rõ" in status or "chưa có kết quả" in status:
            return "status_uncertain"
        return ""

    def render(self, rows):
        self.tree.delete(*self.tree.get_children())
        self.tree.configure(height=self.MAX_VISIBLE_ROWS)
        self.configure(height=self.ROW_HEIGHT * self.MAX_VISIBLE_ROWS + 30)

        codes = []
        for index, row in enumerate(rows, 1):
            code = row["code"]
            codes.append(code)
            tags = ["zebra"] if index % 2 == 0 else []
            status_tag = self._status_tag(row["status"])
            if status_tag:
                tags.append(status_tag)
            self.tree.insert(
                "",
                tk.END,
                iid=code,
                tags=tuple(tags),
                values=(
                    index,
                    code,
                    row["first_seen"],
                    row["sources"],
                    row["status"],
                ),
            )

        if rows:
            self.empty_state.place_forget()
        else:
            self.empty_state.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        return codes

    def select_code(self, code):
        if not self.tree.exists(code):
            return
        self.tree.selection_set(code)
        self.tree.focus(code)
        self.tree.see(code)
