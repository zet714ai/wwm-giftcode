import math
import re
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, ttk, messagebox
import threading
import pyautogui
import keyboard
import ttkbootstrap as tb
from ui import (
    COLORS,
    CodePoolViewer,
    DISABLED_TEXT,
    FONT_BODY,
    FONT_MONO,
    PendingCodesTable,
    RunProgress,
    SURFACE,
    apply_app_theme,
    create_ui_icon,
)


class WWMApp:
    def __init__(self, root, data_manager, auto_engine, scraper_service):
        self.root = root
        self.dm = data_manager
        self.engine = auto_engine
        self.scraper = scraper_service

        apply_app_theme(self.root)
        self._icons = {
            "globe": create_ui_icon("globe", COLORS["dark"], self.root),
            "file": create_ui_icon("file", COLORS["primary"], self.root),
            "file_disabled": create_ui_icon("file", DISABLED_TEXT, self.root),
            "link": create_ui_icon("link", COLORS["primary"], self.root),
            "grid": create_ui_icon("grid", COLORS["primary"], self.root),
            "import": create_ui_icon("import", COLORS["primary"], self.root),
            "play": create_ui_icon("play", COLORS["light"], self.root),
            "sliders": create_ui_icon("sliders", COLORS["primary"], self.root),
        }
        self.root.title("WWM Giftcode Manager v3.0 (Multi-URL & Multi-Acc)")
        self.root.geometry("600x900")
        self.root.attributes("-topmost", True)

        self.setup_hotkeys()
        self.build_ui()
        self.load_saved_state()
        self.root.update_idletasks()
        self.root.geometry(f"600x{self.root.winfo_reqheight()}")

    def setup_hotkeys(self):
        keyboard.add_hotkey('f7', lambda: self.root.after(0, self.capture_f7))
        keyboard.add_hotkey('f8', lambda: self.root.after(0, self.capture_f8))
        keyboard.add_hotkey('f9', lambda: self.root.after(0, self.capture_f9))
        keyboard.add_hotkey('esc', self.engine.stop)

    def build_ui(self):
        frame_acc = tb.LabelFrame(
            self.root,
            text="1. Tổng quan kho và tài khoản",
            padding=(10, 8),
            bootstyle="secondary",
        )
        frame_acc.pack(fill=tk.X, padx=12, pady=5)

        row_acc = tb.Frame(frame_acc)
        row_acc.pack(fill=tk.X)

        self.acc_var = tk.StringVar()
        self.combo_acc = tb.Combobox(
            row_acc,
            textvariable=self.acc_var,
            state="readonly",
            width=19,
            font=FONT_BODY,
        )
        self.combo_acc.pack(side=tk.LEFT, padx=(0, 8))
        self.combo_acc.bind("<<ComboboxSelected>>", self.on_account_changed)

        tb.Button(
            row_acc,
            text="+ Account",
            command=self.add_account,
            bootstyle="primary",
        ).pack(side=tk.LEFT, padx=2)
        tb.Button(
            row_acc,
            text="Reset",
            command=self.reset_history,
            bootstyle="secondary-outline",
        ).pack(side=tk.LEFT, padx=2)
        tb.Button(
            row_acc,
            text="Xóa",
            command=self.delete_account,
            bootstyle="danger-outline",
        ).pack(side=tk.LEFT, padx=(14, 2))

        self.stats_container = tb.Frame(frame_acc)
        self.stats_container.pack(fill=tk.X, pady=(6, 0))

        coord_header = tb.Frame(self.root)
        coord_header.pack(fill=tk.X, padx=12, pady=3)
        self.coord_expanded = False
        self.btn_coord_toggle = tb.Button(
            coord_header,
            text="2. Tọa độ click (đã lưu)",
            image=self._icons["sliders"],
            compound=tk.LEFT,
            command=self.toggle_coordinate_details,
            bootstyle="secondary-outline",
        )
        self.btn_coord_toggle.pack(anchor="w")
        self.frame_coord = tb.LabelFrame(
            self.root,
            text="F7 / F8 / F9 — chỉ cần lấy lại nếu đổi vị trí hoặc độ phân giải",
            padding=(10, 6),
            bootstyle="secondary",
        )
        self.lbl_c1 = tb.Label(
            self.frame_coord,
            text="F7 - Nút mở (>>): Chưa lưu",
            bootstyle="danger",
        )
        self.lbl_c1.pack(anchor="w")
        self.lbl_c2 = tb.Label(
            self.frame_coord,
            text="F8 - Ô nhập chữ: Chưa lưu",
            bootstyle="danger",
        )
        self.lbl_c2.pack(anchor="w")
        self.lbl_c3 = tb.Label(
            self.frame_coord,
            text="F9 - Nút Xác nhận: Chưa lưu",
            bootstyle="danger",
        )
        self.lbl_c3.pack(anchor="w")

        frame_pool = tb.LabelFrame(
            self.root,
            text="3. Nguồn code",
            padding=(10, 6),
            bootstyle="secondary",
        )
        frame_pool.pack(fill=tk.X, padx=12, pady=5)

        btn_row = tb.Frame(frame_pool)
        btn_row.pack(fill=tk.X, pady=(0, 4))
        self.btn_scrape = tb.Button(
            btn_row,
            text="Quét URL",
            image=self._icons["globe"],
            compound=tk.LEFT,
            command=self.start_web_scrape,
            bootstyle="primary",
        )
        self.btn_scrape.pack(side=tk.LEFT)
        self.btn_export_csv = tb.Button(
            btn_row,
            text="Xuất CSV",
            image=self._icons["file_disabled"],
            compound=tk.LEFT,
            command=self.export_scrape_csv,
            state=tk.DISABLED,
            bootstyle="secondary-outline",
        )
        self.btn_export_csv.pack(side=tk.LEFT, padx=4)
        tb.Button(
            btn_row,
            text="URL nguồn",
            image=self._icons["link"],
            compound=tk.LEFT,
            command=self.open_url_editor,
            bootstyle="secondary-outline",
        ).pack(side=tk.LEFT, padx=4)
        tb.Button(
            btn_row,
            text="Kho code",
            image=self._icons["grid"],
            compound=tk.LEFT,
            command=self.open_pool_viewer,
            bootstyle="secondary-outline",
        ).pack(side=tk.LEFT)
        tb.Button(
            btn_row,
            text="Nạp tay",
            image=self._icons["import"],
            compound=tk.LEFT,
            command=self.import_manual_codes,
            bootstyle="primary-outline",
        ).pack(side=tk.RIGHT)

        import_text_frame = tb.Frame(frame_pool)
        import_text_frame.pack(fill=tk.X)
        self.txt_import = tk.Text(
            import_text_frame,
            height=5,
            font=FONT_MONO,
            wrap=tk.WORD,
            bg=SURFACE,
            fg=COLORS["fg"],
            insertbackground=COLORS["fg"],
            selectbackground=COLORS["selectbg"],
            selectforeground=COLORS["selectfg"],
            relief=tk.FLAT,
            highlightthickness=1,
            highlightbackground=COLORS["border"],
            highlightcolor=COLORS["primary"],
        )
        import_scrollbar = ttk.Scrollbar(
            import_text_frame,
            orient=tk.VERTICAL,
            command=self.txt_import.yview,
        )
        self.txt_import.configure(yscrollcommand=import_scrollbar.set)
        self.txt_import.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        import_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tb.Label(
            frame_pool,
            text="Dán code cách nhau bằng dòng, khoảng trắng, tab hoặc dấu câu; bấm “Nạp tay”.",
            anchor="w",
            bootstyle="secondary",
        ).pack(fill=tk.X, pady=(2, 0))

        self.frame_run = tb.LabelFrame(
            self.root,
            text="4. Code chờ nhập",
            padding=(10, 6),
            bootstyle="secondary",
        )
        self.frame_run.pack(fill=tk.X, padx=12, pady=5)

        opt_row = tb.Frame(self.frame_run)
        opt_row.pack(fill=tk.X, pady=(0, 4))
        tb.Label(
            opt_row,
            text="Chờ phản hồi tối đa (giây):",
            font=FONT_BODY,
        ).pack(side=tk.LEFT)
        self.entry_delay = tb.Entry(opt_row, width=6, font=FONT_BODY)
        self.entry_delay.pack(side=tk.LEFT, padx=6)

        self.pending_table = PendingCodesTable(
            self.frame_run,
            self.sort_pending_codes,
        )
        self.pending_table.pack(fill=tk.X)
        self.pending_sort = {"column": "first_seen", "reverse": True}

        self.lbl_status = tb.Label(
            self.root,
            text="Sẵn sàng. Nhấn ESC bất cứ lúc nào để dừng.",
            font=FONT_BODY,
            wraplength=560,
            bootstyle="primary",
        )
        self.lbl_status.pack(pady=3)

        self.btn_start = tb.Button(
            self.root,
            text="BẮT ĐẦU NHẬP CHO ACCOUNT NÀY",
            image=self._icons["play"],
            compound=tk.LEFT,
            command=self.start_auto,
            bootstyle="danger",
            width=54,
        )
        self.btn_start.pack(fill=tk.X, padx=12, pady=4)
        self.run_progress = RunProgress(self.root, before=self.btn_start)

        log_frame = tb.Frame(self.root)
        log_frame.pack(fill=tk.X, padx=12, pady=(2, 10))
        self.log_area = tk.Text(
            log_frame,
            height=5,
            font=FONT_MONO,
            state=tk.DISABLED,
            bg=SURFACE,
            fg=COLORS["fg"],
            insertbackground=COLORS["fg"],
            selectbackground=COLORS["selectbg"],
            selectforeground=COLORS["selectfg"],
            relief=tk.FLAT,
            highlightthickness=1,
            highlightbackground=COLORS["border"],
            highlightcolor=COLORS["primary"],
        )
        log_scrollbar = ttk.Scrollbar(
            log_frame,
            orient=tk.VERTICAL,
            command=self.log_area.yview,
        )
        self.log_area.configure(yscrollcommand=log_scrollbar.set)
        self.log_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        log_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def toggle_coordinate_details(self):
        if self.coord_expanded:
            self.frame_coord.pack_forget()
            self._refresh_coordinate_status()
        else:
            self.frame_coord.pack(fill=tk.X, padx=12, pady=3, after=self.btn_coord_toggle.master)
            self.btn_coord_toggle.configure(text="2. Tọa độ click (ẩn bớt)")
        self.coord_expanded = not self.coord_expanded

    # --- LOGIC GIAO DIỆN ---
    def load_saved_state(self):
        # Load tọa độ
        coords = self.dm.get_coords()
        if coords["open_btn"]:
            self.lbl_c1.configure(
                text=f"F7 - Nút mở (>>): {coords['open_btn']} (Đã lưu)",
                bootstyle="success",
            )
        if coords["input_box"]:
            self.lbl_c2.configure(
                text=f"F8 - Ô nhập chữ: {coords['input_box']} (Đã lưu)",
                bootstyle="success",
            )
        if coords["confirm_btn"]:
            self.lbl_c3.configure(
                text=f"F9 - Nút Xác nhận: {coords['confirm_btn']} (Đã lưu)",
                bootstyle="success",
            )
        coordinates_ready = all(
            (coords["open_btn"], coords["input_box"], coords["confirm_btn"], coords.get("modal_color"))
        )
        self.btn_coord_toggle.configure(
            text=(
                "2. Tọa độ click — sẵn sàng"
                if coordinates_ready
                else "2. Tọa độ click — cần thiết lập"
            )
        )

        self.entry_delay.delete(0, tk.END)
        self.entry_delay.insert(0, str(self.dm.data.get("delay", 2.5)))

        # Load danh sách tài khoản
        accs = self.dm.get_account_names()
        self.combo_acc["values"] = accs
        last_acc = self.dm.data.get("last_account", accs[0])
        self.acc_var.set(last_acc if last_acc in accs else accs[0])
        self.refresh_pending_list()

    def refresh_pending_list(self):
        acc = self.acc_var.get()
        pending = self.dm.get_pending_codes_for_account(acc)
        self.frame_run.config(text=f"4. Code chờ nhập cho {acc}  ·  {len(pending)} mã")
        pool = self.dm.data["code_pool"]
        total = len(pool)
        valid = sum(1 for info in pool.values() if info.get("status") == "valid")
        never_tried = sum(
            1
            for info in pool.values()
            if info.get("status") == "new" and not info.get("account_results")
        )
        failed_unverified = sum(
            1
            for info in pool.values()
            if any(result == "failed" for result in info.get("account_results", {}).values())
        )
        uncertain = sum(
            1
            for info in pool.values()
            if any(
                result == "uncertain"
                for result in info.get("account_results", {}).values()
            )
        )
        dead = sum(1 for info in pool.values() if info.get("status") == "dead")

        for child in self.stats_container.winfo_children():
            child.destroy()
        stats_groups = (
            (
                (f"Kho {total}", "secondary"),
                (f"Mới {never_tried}", "warning"),
                (f"Thành công ở ít nhất 1 account {valid}", "success"),
            ),
            (
                (f"Có lần thất bại {failed_unverified}", "danger"),
                (f"Chưa xác nhận {uncertain}", "warning"),
                (f"Hết hạn {dead}", "danger"),
            ),
        )
        for group in stats_groups:
            stats_row = tb.Frame(self.stats_container)
            stats_row.pack(fill=tk.X)
            for index, (text, bootstyle) in enumerate(group):
                if index:
                    tb.Label(
                        stats_row,
                        text="·",
                        bootstyle="secondary",
                    ).pack(side=tk.LEFT, padx=6)
                tb.Label(
                    stats_row,
                    text=text,
                    bootstyle=bootstyle,
                    font=FONT_BODY,
                ).pack(side=tk.LEFT)

        self.pending_rows = []
        for code in pending:
            info = pool[code]
            timestamp = info.get("first_seen_at", "")
            if timestamp:
                first_seen = datetime.fromisoformat(timestamp).astimezone().strftime(
                    "%d/%m/%Y %H:%M"
                )
                timestamp_order = datetime.fromisoformat(timestamp).timestamp()
            else:
                first_seen = "Chưa lưu"
                timestamp_order = None
            sources = ", ".join(info.get("sources", [])) or "Không rõ"
            if len(sources) > 24:
                sources = sources[:21] + "..."
            status = self._pending_code_status(info, acc)
            self.pending_rows.append(
                {
                    "code": code,
                    "first_seen": first_seen,
                    "timestamp_order": timestamp_order,
                    "sources": sources,
                    "status": status,
                }
            )
        self._render_pending_rows()

    @staticmethod
    def _pending_code_status(info, selected_account):
        results = info.get("account_results", {})
        other_results = [
            result
            for account, result in results.items()
            if account != selected_account
        ]
        if "success" in other_results or info.get("status") == "valid":
            return "Acc khác: thành công"
        if "uncertain" in other_results:
            return "Acc khác: chưa rõ"
        if "failed" in other_results:
            return "Acc khác: thất bại"
        if not results:
            return "Chưa thử"
        return "Chưa có kết quả ở account khác"

    def sort_pending_codes(self, column):
        if self.pending_sort["column"] == column:
            self.pending_sort["reverse"] = not self.pending_sort["reverse"]
        else:
            self.pending_sort["column"] = column
            self.pending_sort["reverse"] = column == "first_seen"
        self._render_pending_rows()

    def _render_pending_rows(self):
        rows = list(self.pending_rows)
        column = self.pending_sort["column"]
        reverse = self.pending_sort["reverse"]
        if column == "first_seen":
            dated_rows = [row for row in rows if row["timestamp_order"] is not None]
            undated_rows = [row for row in rows if row["timestamp_order"] is None]
            dated_rows.sort(
                key=lambda row: row["timestamp_order"],
                reverse=reverse,
            )
            undated_rows.sort(key=lambda row: row["code"].casefold())
            rows = dated_rows + undated_rows
        elif column == "number":
            rows.sort(
                key=lambda row: row["timestamp_order"]
                if row["timestamp_order"] is not None
                else float("-inf"),
                reverse=True,
            )
        else:
            rows.sort(
                key=lambda row: row[column].casefold(),
                reverse=reverse,
            )

        self.pending_codes_displayed = self.pending_table.render(rows)

    def on_account_changed(self, event=None):
        acc = self.acc_var.get()
        self.dm.set_last_account(acc)
        self.refresh_pending_list()

    def add_account(self):
        name = self._ask_account_name()
        if name and self.dm.add_account(name):
            self.load_saved_state()
        elif name:
            messagebox.showwarning("Lỗi", "Tên tài khoản không hợp lệ hoặc đã tồn tại!")

    def _ask_account_name(self):
        window = tk.Toplevel(self.root)
        window.title("Thêm tài khoản")
        window.transient(self.root)
        window.resizable(False, False)
        window.attributes("-topmost", True)
        window.configure(background=COLORS["bg"])

        tb.Label(
            window,
            text="Nhập tên gợi nhớ cho tài khoản mới:",
            font=FONT_BODY,
        ).pack(anchor="w", padx=12, pady=(12, 4))
        entry = tb.Entry(window, width=32, font=FONT_BODY)
        entry.pack(padx=12, pady=4)
        result = {"name": None}

        def finish():
            result["name"] = entry.get().strip()
            window.destroy()

        button_row = tb.Frame(window)
        button_row.pack(fill=tk.X, padx=12, pady=10)
        tb.Button(
            button_row,
            text="Hủy",
            command=window.destroy,
            bootstyle="secondary-outline",
        ).pack(side=tk.RIGHT)
        tb.Button(
            button_row,
            text="Thêm",
            command=finish,
            default=tk.ACTIVE,
            bootstyle="primary",
        ).pack(side=tk.RIGHT, padx=5)
        entry.bind("<Return>", lambda _event: finish())
        window.protocol("WM_DELETE_WINDOW", window.destroy)

        window.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - window.winfo_width()) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - window.winfo_height()) // 2
        window.geometry(f"+{max(0, x)}+{max(0, y)}")
        window.lift()
        window.grab_set()
        entry.focus_force()
        self.root.wait_window(window)
        return result["name"]

    def delete_account(self):
        acc = self.acc_var.get()
        if messagebox.askyesno("Xác nhận", f"Bạn có chắc muốn xóa hồ sơ '{acc}'?"):
            if self.dm.delete_account(acc):
                self.load_saved_state()
            else:
                messagebox.showwarning("Không thể xóa", "Phải giữ lại ít nhất 1 tài khoản!")

    def reset_history(self):
        acc = self.acc_var.get()
        if messagebox.askyesno("Reset lịch sử", f"Xóa toàn bộ lịch sử đã nhập của '{acc}' để chạy lại tất cả code từ đầu?"):
            self.dm.reset_account_history(acc)
            self.refresh_pending_list()

    def import_manual_codes(self):
        raw = self.txt_import.get("1.0", tk.END).strip()
        if not raw:
            return

        codes = self._parse_manual_codes(raw)
        if not codes:
            messagebox.showwarning(
                "Không tìm thấy mã",
                "Không nhận diện được code. Hãy nhập mã gồm 4-25 chữ/số.",
            )
            return

        self.txt_import.delete("1.0", tk.END)
        self.txt_import.insert("1.0", "\n".join(codes))
        added = self.dm.add_codes_to_pool(codes, source="Nhập tay")
        self.refresh_pending_list()
        messagebox.showinfo(
            "Đã nạp vào kho",
            f"Đã nhận diện {len(codes)} mã, thêm mới {added} mã "
            f"(bỏ qua {len(codes) - added} mã đã có).",
        )

    @staticmethod
    def _parse_manual_codes(raw):
        ignored_tokens = {
            "ACTIVE",
            "AVAILABLE",
            "CODE",
            "CODES",
            "EXPIRED",
            "INACTIVE",
            "NEW",
            "STATUS",
        }
        candidates = re.findall(r"[A-Za-z0-9]{4,25}", raw)
        return list(
            dict.fromkeys(
                token.upper()
                for token in candidates
                if token.upper() not in ignored_tokens
                and any(character.isalpha() for character in token)
            )
        )

    def fetch_web_codes(self):
        self.start_web_scrape()

    def open_url_editor(self):
        window = tk.Toplevel(self.root)
        window.title("Danh sách URL nguồn (mỗi URL một dòng)")
        window.geometry("520x360")
        window.transient(self.root)
        window.configure(background=COLORS["bg"])

        tb.Label(
            window,
            text="Nhập các trang có danh sách giftcode; chỉ chấp nhận URL HTTP/HTTPS.",
            font=FONT_BODY,
        ).pack(anchor="w", padx=10, pady=8)
        text = tk.Text(
            window,
            height=12,
            font=FONT_MONO,
            bg=SURFACE,
            fg=COLORS["fg"],
            insertbackground=COLORS["fg"],
            selectbackground=COLORS["selectbg"],
            selectforeground=COLORS["selectfg"],
            relief=tk.FLAT,
            highlightthickness=1,
            highlightbackground=COLORS["border"],
            highlightcolor=COLORS["primary"],
        )
        text.pack(fill=tk.BOTH, expand=True, padx=10)
        text.insert("1.0", "\n".join(self.dm.get_urls()))

        def save_urls():
            try:
                self.dm.save_urls(text.get("1.0", tk.END).splitlines())
            except ValueError as exc:
                messagebox.showwarning("URL không hợp lệ", str(exc), parent=window)
                return
            window.destroy()
            messagebox.showinfo(
                "Đã lưu",
                f"Đã lưu {len(self.dm.get_urls())} URL nguồn.",
                parent=self.root,
            )

        tb.Button(
            window,
            text="Lưu danh sách URL",
            command=save_urls,
            bootstyle="primary",
        ).pack(pady=8)

    def open_pool_viewer(self):
        CodePoolViewer(self).show()

    def start_web_scrape(self):
        urls = self.dm.get_urls()
        if not urls:
            messagebox.showwarning(
                "Chưa có URL",
                "Hãy chọn 'Quản lý URL' và thêm ít nhất một đường dẫn.",
            )
            return
        self.btn_scrape.config(state=tk.DISABLED, text="Đang quét...")
        threading.Thread(
            target=self._run_scrape_thread,
            args=(urls,),
            daemon=True,
        ).start()

    def _run_scrape_thread(self, urls):
        try:
            success, summary = self.scraper.fetch_from_urls(urls)
        except Exception as exc:
            self.root.after(0, self._on_scrape_error, str(exc))
            return
        self.root.after(0, self._on_scrape_done, success, summary)

    def _on_scrape_done(self, success, summary):
        self.btn_scrape.config(state=tk.NORMAL, text="Quét URL")
        self.btn_export_csv.config(
            state=tk.NORMAL if success else tk.DISABLED,
            image=self._icons["file"] if success else self._icons["file_disabled"],
        )
        self.refresh_pending_list()
        dialog = messagebox.showinfo if success else messagebox.showwarning
        dialog("Kết quả quét Web", summary)

    def export_scrape_csv(self):
        file_path = filedialog.asksaveasfilename(
            title="Lưu báo cáo quét code",
            defaultextension=".csv",
            filetypes=[("Tệp CSV", "*.csv"), ("Tất cả tệp", "*.*")],
            initialfile="wwm_code_scrape_report.csv",
        )
        if not file_path:
            return

        try:
            self.scraper.export_csv(file_path)
        except OSError as exc:
            messagebox.showerror("Lỗi xuất CSV", f"Không thể lưu báo cáo:\n{exc}")
            return

        messagebox.showinfo(
            "Đã xuất CSV",
            f"Đã lưu {len(self.scraper.last_scrape_records)} dòng dữ liệu tại:\n{file_path}",
        )

    def _on_scrape_error(self, error):
        self.btn_scrape.config(state=tk.NORMAL, text="Quét URL")
        self.btn_export_csv.config(
            state=tk.DISABLED,
            image=self._icons["file_disabled"],
        )
        messagebox.showerror("Lỗi quét Web", error)

    # --- LẤY TỌA ĐỘ ---
    def capture_f7(self):
        pos = pyautogui.position()
        self.dm.save_coord("open_btn", (pos.x, pos.y))
        self.lbl_c1.configure(
            text=f"F7 - Nút mở (>>): [{pos.x}, {pos.y}] (Đã lưu)",
            bootstyle="success",
        )
        self._refresh_coordinate_status()

    def capture_f8(self):
        pos = pyautogui.position()
        sample_y = max(0, pos.y - 50)
        color = self.engine.get_pixel_color(pos.x, sample_y)
        self.dm.save_coord("input_box", (pos.x, pos.y), color)
        self.lbl_c2.configure(
            text=f"F8 - Ô nhập chữ: [{pos.x}, {pos.y}] (Đã lưu + Màu)",
            bootstyle="success",
        )
        self._refresh_coordinate_status()

    def capture_f9(self):
        pos = pyautogui.position()
        self.dm.save_coord("confirm_btn", (pos.x, pos.y))
        self.lbl_c3.configure(
            text=f"F9 - Nút Xác nhận: [{pos.x}, {pos.y}] (Đã lưu)",
            bootstyle="success",
        )
        self._refresh_coordinate_status()

    def _refresh_coordinate_status(self):
        coords = self.dm.get_coords()
        coordinates_ready = all(
            (coords["open_btn"], coords["input_box"], coords["confirm_btn"], coords.get("modal_color"))
        )
        self.btn_coord_toggle.configure(
            text=(
                "2. Tọa độ click — sẵn sàng"
                if coordinates_ready
                else "2. Tọa độ click — cần thiết lập"
            )
        )

    # --- CHẠY AUTO ---
    def append_log(self, text):
        self.root.after(0, self._append_log, text)

    def _append_log(self, text):
        self.log_area.config(state=tk.NORMAL)
        self.log_area.insert(tk.END, text + "\n")
        self.log_area.see(tk.END)
        self.log_area.config(state=tk.DISABLED)

    def update_status(self, msg):
        self.root.after(0, self.lbl_status.config, {"text": msg})

    def update_progress(self, completed, total):
        self.root.after(0, self.run_progress.update, completed, total)

    def select_active_code(self, code):
        self.root.after(0, self.pending_table.select_code, code)

    def on_run_finished(self, msg):
        self.root.after(0, self._on_run_finished, msg)

    def _on_run_finished(self, msg):
        self.run_progress.hide()
        self.lbl_status.config(text=msg)
        self.btn_start.config(state=tk.NORMAL, text="BẮT ĐẦU NHẬP CHO ACCOUNT NÀY")
        self._append_log(msg)
        self.refresh_pending_list()

    def _run_batch(self, acc_name, codes, wait_time):
        try:
            self.engine.run_batch(
                acc_name,
                codes,
                wait_time,
                self.update_status,
                self.append_log,
                self.on_run_finished,
                self.update_progress,
                on_code_start=self.select_active_code,
            )
        except Exception as exc:
            self.root.after(0, self._handle_run_error, str(exc))

    def _handle_run_error(self, error):
        self.engine.stop()
        self.run_progress.hide()
        self.lbl_status.config(text="Đã xảy ra lỗi khi chạy.")
        self.btn_start.config(state=tk.NORMAL, text="BẮT ĐẦU NHẬP CHO ACCOUNT NÀY")
        messagebox.showerror("Lỗi khi chạy", error)

    def start_auto(self):
        coords = self.dm.get_coords()
        if not all(
            (
                coords["open_btn"],
                coords["input_box"],
                coords["confirm_btn"],
                coords.get("modal_color"),
            )
        ):
            messagebox.showwarning(
                "Thiếu thông tin nhận diện",
                "Vui lòng lấy lại đủ tọa độ F7/F8/F9; F8 cần lưu cả màu cửa sổ nhập.",
            )
            return

        codes = list(self.pending_codes_displayed)
        if not codes:
            messagebox.showinfo("Hoàn tất", "Tài khoản này đã nhập hết tất cả code trong kho rồi!")
            return

        try:
            wait_time = float(self.entry_delay.get())
            if not math.isfinite(wait_time) or wait_time <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning(
                "Thời gian chờ không hợp lệ",
                "Hãy nhập số giây lớn hơn 0.",
            )
            return
        try:
            self.dm.save_delay(wait_time)
        except OSError as exc:
            messagebox.showerror("Không thể lưu dữ liệu", str(exc))
            return

        acc_name = self.acc_var.get()
        self.log_area.config(state=tk.NORMAL)
        self.log_area.delete("1.0", tk.END)
        self.log_area.config(state=tk.DISABLED)

        self.btn_start.config(state=tk.DISABLED, text="ĐANG CHẠY... (NHẤN ESC ĐỂ DỪNG)")
        self.run_progress.start(len(codes))

        # Đẩy tool sang phải màn hình để tránh che game
        screen_w = self.root.winfo_screenwidth()
        window_width = self.root.winfo_width()
        self.root.geometry(f"+{max(0, screen_w - window_width)}+30")

        threading.Thread(
            target=self._run_batch,
            args=(acc_name, codes, wait_time),
            daemon=True
        ).start()