import math
import time
import pyautogui
import pydirectinput
import pyperclip
import keyboard
from PIL import ImageGrab

class AutoEngine:
    MODAL_POLL_INTERVAL = 0.1

    def __init__(self, data_manager):
        self.dm = data_manager
        self.is_running = False

    @staticmethod
    def get_pixel_color(x, y):
        img = ImageGrab.grab(bbox=(x, y, x + 1, y + 1))
        return img.getpixel((0, 0))

    @staticmethod
    def is_same_color(c1, c2, tolerance=15):
        return all(abs(a - b) <= tolerance for a, b in zip(c1, c2))

    def is_modal_still_open(self):
        coords = self.dm.get_coords()
        input_box = coords.get("input_box")
        modal_color = coords.get("modal_color")
        if not input_box or not modal_color:
            return False
        sample_y = max(0, input_box[1] - 50)
        current_color = self.get_pixel_color(input_box[0], sample_y)
        return self.is_same_color(current_color, modal_color)

    def wait_for_modal_state(self, expected_open, timeout):
        deadline = time.monotonic() + timeout
        consecutive_matches = 0
        while self.is_running:
            if self.is_modal_still_open() == expected_open:
                consecutive_matches += 1
                if consecutive_matches == 2:
                    return True
            else:
                consecutive_matches = 0

            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            time.sleep(min(self.MODAL_POLL_INTERVAL, remaining))
        return False

    def stop(self):
        self.is_running = False

    def run_batch(self, account_name, codes, wait_time, on_status, on_log, on_finish):
        if not math.isfinite(wait_time) or wait_time <= 0:
            raise ValueError("Thời gian chờ phải là số lớn hơn 0.")
        self.is_running = True
        try:
            coords = self.dm.get_coords()
            open_btn = coords["open_btn"]
            input_box = coords["input_box"]
            confirm_btn = coords["confirm_btn"]
            if not all((open_btn, input_box, confirm_btn, coords.get("modal_color"))):
                raise ValueError("Thiếu tọa độ hoặc màu nhận diện cửa sổ nhập code.")

            for i in range(3, 0, -1):
                if not self.is_running:
                    break
                on_status(f"[{account_name}] Chuẩn bị sau {i}s... (Nhấn ESC để dừng)")
                time.sleep(1)

            counts = {"success": 0, "failed": 0, "uncertain": 0}
            skipped = 0
            stopped = not self.is_running
            paused_for_check = False
            modal_not_confirmed = False

            for index, code in enumerate(codes):
                if not self.is_running or keyboard.is_pressed('esc'):
                    stopped = True
                    skipped = len(codes) - index
                    break

                on_status(f"[{account_name}] Đang nhập ({index + 1}/{len(codes)}): {code}")

                if not self.is_modal_still_open():
                    pydirectinput.click(open_btn[0], open_btn[1])
                if not self.wait_for_modal_state(True, 1.5):
                    on_log(
                        f"[BỎ QUA] {code} — không xác nhận được cửa sổ nhập đang mở; "
                        "hãy kiểm tra tọa độ F7/F8."
                    )
                    skipped = len(codes) - index
                    stopped = not self.is_running
                    modal_not_confirmed = not stopped
                    break

                pydirectinput.click(input_box[0], input_box[1])
                time.sleep(0.2)
                pyautogui.hotkey('ctrl', 'a')
                time.sleep(0.1)
                pyautogui.press('backspace')
                time.sleep(0.1)

                pyperclip.copy(code)
                pyautogui.hotkey('ctrl', 'v')
                time.sleep(0.3)

                pydirectinput.click(confirm_btn[0], confirm_btn[1])
                if self.wait_for_modal_state(False, wait_time):
                    result = "success"
                    on_log(f"[THÀNH CÔNG] {code}")
                else:
                    result = "uncertain"
                    on_log(
                        f"[CHƯA XÁC NHẬN] {code} — cửa sổ nhập chưa đóng ổn định; "
                        "hãy kiểm tra trong game trước khi thử lại."
                    )

                self.dm.update_code_result(account_name, code, result)
                counts[result] += 1

                if not self.is_running:
                    stopped = True
                    skipped = len(codes) - index - 1
                    break
                if result == "uncertain":
                    paused_for_check = True
                    skipped = len(codes) - index - 1
                    break

            if stopped:
                state = "Đã dừng theo yêu cầu"
            elif paused_for_check:
                state = "Tạm dừng để kiểm tra kết quả"
            elif modal_not_confirmed:
                state = "Kết thúc sớm vì không xác nhận được cửa sổ"
            else:
                state = "Hoàn thành lượt nhập"
            on_finish(
                f"[{account_name}] {state} — Thành công: {counts['success']} | "
                f"Thất bại đã xác nhận: {counts['failed']} | "
                f"Chưa xác nhận: {counts['uncertain']} | Chưa chạy: {skipped}"
            )
        finally:
            self.is_running = False
