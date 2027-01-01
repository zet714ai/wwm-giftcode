import tkinter as tk
from tkinter import messagebox, ttk

import ttkbootstrap as tb

from .theme import COLORS, FONT_BODY


class CodePoolViewer:
    def __init__(self, app):
        self.app = app
        self.root = app.root
        self.dm = app.dm

    def show(self):
        window = tk.Toplevel(self.root)
        window.title("Kho code, nguồn và kết quả thử")
        window.geometry("1020x480")
        window.transient(self.root)
        window.attributes("-topmost", True)
        window.configure(background=COLORS["bg"])

        controls = tb.Frame(window)
        controls.pack(fill=tk.X, padx=10, pady=(10, 4))

        tb.Label(controls, text="Tìm:", font=FONT_BODY).grid(row=0, column=0, sticky="w")
        search_var = tk.StringVar()
        search_entry = ttk.Entry(controls, textvariable=search_var)
        search_entry.grid(row=0, column=1, sticky="ew", padx=(4, 10))

        tb.Label(controls, text="Trạng thái:", font=FONT_BODY).grid(
            row=0,
            column=2,
            sticky="w",
        )
        status_var = tk.StringVar(value="Tất cả")
        status_filter = ttk.Combobox(
            controls,
            textvariable=status_var,
            state="readonly",
            width=24,
            values=(
                "Tất cả",
                "Chưa thử",
                "Thử thất bại (chưa rõ hạn)",
                "Chưa xác nhận kết quả",
                "Đã nhập thành công",
                "Đã đánh dấu hết hạn",
            ),
        )
        status_filter.grid(row=0, column=3, sticky="ew", padx=(4, 0))

        tb.Label(controls, text="Nguồn:", font=FONT_BODY).grid(
            row=1,
            column=0,
            sticky="w",
            pady=(6, 0),
        )
        source_var = tk.StringVar(value="Tất cả")
        sources = sorted(
            {
                source
                for info in self.dm.data["code_pool"].values()
                for source in info.get("sources", [])
            },
            key=str.casefold,
        )
        source_filter = ttk.Combobox(
            controls,
            textvariable=source_var,
            state="readonly",
            values=["Tất cả", *sources],
        )
        source_filter.grid(row=1, column=1, sticky="ew", padx=(4, 10), pady=(6, 0))

        tb.Label(controls, text="Tài khoản:", font=FONT_BODY).grid(
            row=1,
            column=2,
            sticky="w",
            pady=(6, 0),
        )
        account_var = tk.StringVar(value="Tất cả")
        account_filter = ttk.Combobox(
            controls,
            textvariable=account_var,
            state="readonly",
            values=["Tất cả", *self.dm.get_account_names()],
        )
        account_filter.grid(row=1, column=3, sticky="ew", padx=(4, 0), pady=(6, 0))
        controls.grid_columnconfigure(1, weight=1)
        controls.grid_columnconfigure(3, weight=1)

        table_frame = tb.Frame(window)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=4)
        columns = ("code", "status", "sources", "results", "attempted_at")
        table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="extended",
        )
        sort_state = {"column": "code", "reverse": False}
        render_timer = {"id": None}

        def sort_by(column):
            if render_timer["id"] is not None:
                window.after_cancel(render_timer["id"])
                render_timer["id"] = None
            if sort_state["column"] == column:
                sort_state["reverse"] = not sort_state["reverse"]
            else:
                sort_state["column"] = column
                sort_state["reverse"] = False
            render_rows()

        table.heading("code", text="Code", command=lambda: sort_by("code"))
        table.heading("status", text="Trạng thái", command=lambda: sort_by("status"))
        table.heading("sources", text="Nguồn", command=lambda: sort_by("sources"))
        table.heading("results", text="Kết quả", command=lambda: sort_by("results"))
        table.heading(
            "attempted_at",
            text="Lần thử gần nhất",
            command=lambda: sort_by("attempted_at"),
        )
        table.column("code", width=110, stretch=False)
        table.column("status", width=155, stretch=False)
        table.column("sources", width=200, stretch=True)
        table.column("results", width=210, stretch=True)
        table.column("attempted_at", width=230, stretch=True)
        vertical_scrollbar = ttk.Scrollbar(
            table_frame,
            orient=tk.VERTICAL,
            command=table.yview,
        )
        table.configure(yscrollcommand=vertical_scrollbar.set)
        table.grid(row=0, column=0, sticky="nsew")
        vertical_scrollbar.grid(row=0, column=1, sticky="ns")
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        def render_rows(*_args):
            query = search_var.get().strip().casefold()
            selected_status = status_var.get()
            selected_source = source_var.get()
            selected_account = account_var.get()
            filtered_rows = []

            for code, info in self.dm.data["code_pool"].items():
                status = self._code_status_label(
                    info,
                    selected_account if selected_account != "Tất cả" else None,
                )
                sources_text = ", ".join(info.get("sources", [])) or "Không rõ"
                account_results = info.get("account_results", {})
                account_attempted_at = info.get("account_attempted_at", {})

                if selected_status != "Tất cả" and status != selected_status:
                    continue
                if selected_source != "Tất cả" and selected_source not in info.get("sources", []):
                    continue
                if selected_account != "Tất cả" and (
                    selected_account not in account_results
                    and selected_account not in account_attempted_at
                ):
                    continue

                if selected_account == "Tất cả":
                    results = ", ".join(
                        f"{account}: {self._account_result_label(result)}"
                        for account, result in account_results.items()
                    ) or "Chưa thử"
                    attempted_at = ", ".join(
                        f"{account}: {timestamp.replace('T', ' ')}"
                        for account, timestamp in account_attempted_at.items()
                    ) or "Chưa lưu"
                else:
                    result = account_results.get(selected_account)
                    results = (
                        self._account_result_label(result)
                        if result
                        else "Chưa thử"
                    )
                    timestamp = account_attempted_at.get(selected_account)
                    attempted_at = (
                        timestamp.replace("T", " ")
                        if timestamp
                        else "Chưa lưu"
                    )

                if query and query not in " ".join(
                    (code, status, sources_text, results, attempted_at)
                ).casefold():
                    continue

                filtered_rows.append(
                    (code, status, sources_text, results, attempted_at)
                )

            column_index = {
                "code": 0,
                "status": 1,
                "sources": 2,
                "results": 3,
                "attempted_at": 4,
            }
            column = sort_state["column"]
            if column == "status":
                status_order = {
                    "Chưa thử": 0,
                    "Thử thất bại (chưa rõ hạn)": 1,
                    "Chưa xác nhận kết quả": 2,
                    "Đã nhập thành công": 3,
                    "Đã đánh dấu hết hạn": 4,
                }
                filtered_rows.sort(
                    key=lambda row: status_order.get(row[1], 99),
                    reverse=sort_state["reverse"],
                )
            else:
                index = column_index[column]
                filtered_rows.sort(
                    key=lambda row: row[index].casefold(),
                    reverse=sort_state["reverse"],
                )

            table.delete(*table.get_children())
            for code, status, sources_text, results, attempted_at in filtered_rows:
                table.insert(
                    "",
                    tk.END,
                    iid=code,
                    values=(code, status, sources_text, results, attempted_at),
                )
            count_label.config(
                text=f"Hiển thị {len(filtered_rows)} / {len(self.dm.data['code_pool'])} mã"
            )

        def schedule_render(*_args):
            if render_timer["id"] is not None:
                window.after_cancel(render_timer["id"])
            render_timer["id"] = window.after(120, run_scheduled_render)

        def run_scheduled_render():
            render_timer["id"] = None
            render_rows()

        search_var.trace_add("write", schedule_render)
        status_filter.bind("<<ComboboxSelected>>", schedule_render)
        source_filter.bind("<<ComboboxSelected>>", schedule_render)
        account_filter.bind("<<ComboboxSelected>>", schedule_render)

        for column, title in (
            ("code", "Code"),
            ("status", "Trạng thái"),
            ("sources", "Nguồn"),
            ("results", "Kết quả"),
            ("attempted_at", "Lần thử gần nhất"),
        ):
            table.heading(column, text=title, command=lambda col=column: sort_by(col))

        count_label = tb.Label(window, anchor="w", font=FONT_BODY)
        count_label.pack(fill=tk.X, padx=12)
        render_rows()

        button_row = tb.Frame(window)
        button_row.pack(fill=tk.X, padx=10, pady=(4, 10))
        tb.Label(
            button_row,
            text="Bấm tiêu đề cột để sắp xếp; chọn nhiều dòng bằng Ctrl/Shift.",
            font=FONT_BODY,
        ).pack(side=tk.LEFT)
        tb.Button(
            button_row,
            text="Copy code",
            command=lambda: self._copy_selected_codes(table, window),
            bootstyle="secondary-outline",
        ).pack(side=tk.RIGHT, padx=(5, 0))
        table.bind(
            "<Control-c>",
            lambda _event: self._copy_selected_codes(table, window),
        )
        tb.Button(
            button_row,
            text="Đánh dấu hết hạn",
            command=lambda: self._set_selected_code_status(
                table,
                "dead",
                render_rows,
            ),
            bootstyle="danger-outline",
        ).pack(side=tk.RIGHT, padx=(5, 0))
        tb.Button(
            button_row,
            text="Đánh dấu thất bại",
            command=lambda: self._set_selected_account_result(
                table,
                account_var,
                "failed",
                render_rows,
            ),
            bootstyle="warning-outline",
        ).pack(side=tk.RIGHT, padx=(5, 0))
        tb.Button(
            button_row,
            text="Đánh dấu thành công",
            command=lambda: self._set_selected_account_result(
                table,
                account_var,
                "success",
                render_rows,
            ),
            bootstyle="success-outline",
        ).pack(side=tk.RIGHT, padx=(5, 0))
        tb.Button(
            button_row,
            text="Cho nhập lại cho account",
            command=lambda: self._return_selected_codes_to_pending(
                table,
                account_var,
                render_rows,
            ),
            bootstyle="primary",
        ).pack(side=tk.RIGHT)
        window.lift()
        window.focus_force()

    @staticmethod
    def _account_result_label(result):
        return {
            "success": "Thành công",
            "failed": "Thất bại",
            "uncertain": "Chưa xác nhận",
        }.get(result, "Không rõ")

    def _copy_selected_codes(self, table, window):
        selection = table.selection()
        if not selection:
            messagebox.showwarning(
                "Chưa chọn code",
                "Hãy chọn một hoặc nhiều code trong bảng.",
                parent=window,
            )
            return "break"
        window.clipboard_clear()
        window.clipboard_append("\n".join(selection))
        window.update_idletasks()
        return "break"

    def _return_selected_codes_to_pending(self, table, account_var, refresh_table):
        selection = table.selection()
        if not selection:
            messagebox.showwarning(
                "Chưa chọn code",
                "Hãy chọn một hoặc nhiều code trong bảng.",
                parent=self.root,
            )
            return
        account_name = account_var.get()
        if account_name == "Tất cả":
            messagebox.showwarning(
                "Chọn tài khoản",
                "Hãy chọn một tài khoản cụ thể trong bộ lọc để đưa code về mục 4.",
                parent=self.root,
            )
            return
        if not messagebox.askyesno(
            "Đưa code về mục 4",
            f"Đưa {len(selection)} code về danh sách chờ của {account_name}?\n"
            "Kết quả hiện tại sẽ được xóa; thời điểm thử gần nhất vẫn được giữ.",
            parent=self.root,
        ):
            return
        try:
            count = self.dm.return_codes_to_pending(account_name, selection)
        except (KeyError, ValueError) as exc:
            messagebox.showerror(
                "Không thể đưa code về mục 4",
                str(exc),
                parent=self.root,
            )
            return

        self.app.combo_acc["values"] = self.dm.get_account_names()
        self.app.acc_var.set(account_name)
        self.app.on_account_changed()
        refresh_table()
        messagebox.showinfo(
            "Đã đưa code về mục 4",
            f"Đã đưa {count} code vào danh sách chờ của {account_name}.",
            parent=self.root,
        )

    def _set_selected_account_result(self, table, account_var, result, refresh_table):
        selection = table.selection()
        if not selection:
            messagebox.showwarning(
                "Chưa chọn code",
                "Hãy chọn một hoặc nhiều code trong bảng.",
                parent=self.root,
            )
            return
        account_name = account_var.get()
        if account_name == "Tất cả":
            messagebox.showwarning(
                "Chọn tài khoản",
                "Hãy chọn một tài khoản cụ thể để sửa kết quả.",
                parent=self.root,
            )
            return
        result_label = self._account_result_label(result).casefold()
        if not messagebox.askyesno(
            "Sửa kết quả thử",
            f"Đánh dấu {len(selection)} code là “{result_label}” cho {account_name}?",
            parent=self.root,
        ):
            return
        try:
            count = self.dm.set_account_code_results(
                account_name,
                selection,
                result,
            )
        except (KeyError, ValueError) as exc:
            messagebox.showerror(
                "Không thể sửa kết quả",
                str(exc),
                parent=self.root,
            )
            return
        refresh_table()
        self.app.refresh_pending_list()
        messagebox.showinfo(
            "Đã cập nhật kết quả",
            f"Đã cập nhật {count} code cho {account_name}.",
            parent=self.root,
        )

    @staticmethod
    def _code_status_label(info, account_name=None):
        status = info.get("status", "new")
        if status == "dead":
            return "Đã đánh dấu hết hạn"
        results = info.get("account_results", {})
        if account_name is not None:
            result = results.get(account_name)
            if result == "success":
                return "Đã nhập thành công"
            if result == "failed":
                return "Thử thất bại (chưa rõ hạn)"
            if result == "uncertain":
                return "Chưa xác nhận kết quả"
            return "Chưa thử"
        if status == "valid":
            return "Đã nhập thành công"
        if any(result == "uncertain" for result in results.values()):
            return "Chưa xác nhận kết quả"
        if any(result == "failed" for result in results.values()):
            return "Thử thất bại (chưa rõ hạn)"
        return "Chưa thử"

    def _set_selected_code_status(self, table, status, refresh_table=None):
        selection = table.selection()
        if not selection:
            messagebox.showwarning(
                "Chưa chọn code",
                "Hãy chọn một hoặc nhiều code trong bảng.",
                parent=self.root,
            )
            return
        count = len(selection)
        if status == "dead" and not messagebox.askyesno(
            "Đánh dấu hết hạn",
            f"Đánh dấu {count} code đã chọn hết hạn để ẩn khỏi danh sách của tất cả tài khoản?",
            parent=self.root,
        ):
            return
        for code in selection:
            self.dm.set_code_status(code, status)
        if refresh_table:
            refresh_table()
        else:
            for code in selection:
                info = self.dm.data["code_pool"][code]
                values = list(table.item(code, "values"))
                values[1] = self._code_status_label(info)
                table.item(code, values=values)
        self.app.refresh_pending_list()
