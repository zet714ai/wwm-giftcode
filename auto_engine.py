import math
import time
import pyautogui
import pydirectinput
import pyperclip
import keyboard
from PIL import ImageChops, ImageGrab

class AutoEngine:
    MODAL_POLL_INTERVAL = 0.02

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

    def capture_input_probe(self):
        x, y = self.dm.get_coords()["input_box"]
        screen_width, screen_height = pyautogui.size()
        left, top = max(0, x - 16), max(0, y - 16)
        right, bottom = min(screen_width, x + 17), min(screen_height, y + 17)
        if left >= right or top >= bottom:
            raise ValueError("Tọa độ ô nhập nằm ngoài màn hình.")
        return ImageGrab.grab(bbox=(left, top, right, bottom)).convert("RGB")

    @staticmethod
    def probe_changed(before, after):
        difference = ImageChops.difference(before, after).convert("L")
        changed_pixels = difference.point(
            lambda pixel: 255 if pixel > 24 else 0
        ).histogram()[255]
        return changed_pixels >= 12

    def wait_for_modal_state(self, expected_open, timeout):
        deadline = time.monotonic() + timeout
        consecutive_matches = 0
        while self.is_running:
            if keyboard.is_pressed("esc"):
                self.stop()
                return False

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

    def wait_for_modal_open(self, before_open, timeout):
        deadline = time.monotonic() + timeout
        popup_changed = False
        consecutive_matches = 0
        while self.is_running:
            if keyboard.is_pressed("esc"):
                self.stop()
                return False

            current_probe = self.capture_input_probe()
            popup_changed = popup_changed or self.probe_changed(
                before_open,
                current_probe,
            )
            if popup_changed and self.is_modal_still_open():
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

    def run_batch(
        self,
        account_name,
        codes,
        wait_time,
        on_status,
        on_log,
        on_finish,
        on_progress=None,
        on_code_start=None,
    ):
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

            counts = {"success": 0, "failed": 0, "uncertain": 0}
            skipped = 0
            stopped = not self.is_running
            modal_not_confirmed = False
            modal_open = False
            if on_progress:
                on_progress(0, len(codes))

            for index, code in enumerate(codes):
                if not self.is_running or keyboard.is_pressed('esc'):
                    stopped = True
                    skipped = len(codes) - index
                    break

                on_status(f"[{account_name}] Đang nhập ({index + 1}/{len(codes)}): {code}")
                if on_code_start:
                    on_code_start(code)

                if not modal_open:
                    before_open = self.capture_input_probe()
                    pydirectinput.click(open_btn[0], open_btn[1])
                    if not self.wait_for_modal_open(before_open, 5.0):
                        on_log(
                            f"[BỎ QUA] {code} — không xác nhận được cửa sổ nhập đang mở; "
                            "hãy kiểm tra tọa độ F7/F8."
                        )
                        skipped = len(codes) - index
                        stopped = not self.is_running
                        modal_not_confirmed = not stopped
                        break
                    modal_open = True

                pydirectinput.click(input_box[0], input_box[1])
                pyautogui.hotkey('ctrl', 'a')
                pyautogui.press('backspace')

                pyperclip.copy(code)
                pyautogui.hotkey('ctrl', 'v')

                pydirectinput.click(confirm_btn[0], confirm_btn[1])
                if self.wait_for_modal_state(False, wait_time):
                    result = "success"
                    modal_open = False
                    on_log(f"[THÀNH CÔNG] {code}")
                elif not self.is_running:
                    result = "uncertain"
                    on_log(
                        f"[CHƯA XÁC NHẬN] {code} — đã dừng trong lúc chờ game phản hồi."
                    )
                elif self.is_modal_still_open():
                    result = "failed"
                    modal_open = True
                    on_log(
                        f"[THẤT BẠI] {code} — popup còn mở; sẽ nhập code kế tiếp tại F8."
                    )
                else:
                    result = "uncertain"
                    modal_open = False
                    on_log(
                        f"[CHƯA XÁC NHẬN] {code} — trạng thái popup không ổn định; "
                        "sẽ tiếp tục với code kế tiếp."
                    )

                self.dm.update_code_result(account_name, code, result)
                counts[result] += 1
                if on_progress:
                    on_progress(index + 1, len(codes))

                if not self.is_running:
                    stopped = True
                    skipped = len(codes) - index - 1
                    break

            if stopped:
                state = "Đã dừng theo yêu cầu"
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
