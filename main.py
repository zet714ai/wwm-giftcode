import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as tb
from data_manager import DataManager
from auto_engine import AutoEngine
from scraper_service import ScraperService
from gui_app import WWMApp
from ui import apply_app_theme, create_startup_splash


def main():
    root = tb.Window(themename="darkly")
    root.withdraw()
    splash = None
    try:
        apply_app_theme(root)
        splash, set_progress = create_startup_splash(root)
        set_progress(12, "Đang đọc cấu hình và kho code...")
        dm = DataManager()
        set_progress(42, "Đang khởi tạo bộ nhập tự động...")
        engine = AutoEngine(dm)
        set_progress(62, "Đang chuẩn bị bộ quét code...")
        scraper = ScraperService(dm)
        set_progress(78, "Đang dựng giao diện...")
        app = WWMApp(root, dm, engine, scraper)
        set_progress(100, "Hoàn tất. Đang mở ứng dụng...")
    except (OSError, RuntimeError, ValueError, ImportError, tk.TclError) as exc:
        parent = splash if splash is not None else root
        messagebox.showerror(
            "Không thể khởi động",
            f"Ứng dụng không thể tải xong:\n{exc}",
            parent=parent,
        )
        if splash is not None:
            splash.destroy()
        root.destroy()
        return

    assert splash is not None

    def show_app():
        splash.destroy()
        app.root.deiconify()
        app.root.lift()
        app.root.focus_force()

    root.after(350, show_app)
    root.mainloop()


if __name__ == "__main__":
    main()