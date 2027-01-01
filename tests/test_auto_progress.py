import unittest
from unittest.mock import patch

from auto_engine import AutoEngine


class ProgressDataManager:
    def __init__(self):
        self.events = []

    def get_coords(self):
        return {
            "open_btn": (1, 1),
            "input_box": (2, 2),
            "confirm_btn": (3, 3),
            "modal_color": (10, 10, 10),
        }

    def update_code_result(self, account_name, code, result):
        self.events.append(("saved", account_name, code, result))


class AutoProgressTests(unittest.TestCase):
    def test_progress_advances_only_after_each_code_result_is_saved(self):
        data_manager = ProgressDataManager()
        engine = AutoEngine(data_manager)
        events = data_manager.events

        def on_progress(completed, total):
            events.append(("progress", completed, total))

        def on_code_start(code):
            events.append(("starting", code))

        callback_messages = []
        with patch("auto_engine.keyboard.is_pressed", return_value=False), \
                patch("auto_engine.pydirectinput.click"), \
                patch("auto_engine.pyautogui.hotkey"), \
                patch("auto_engine.pyautogui.press"), \
                patch("auto_engine.pyperclip.copy"), \
                patch.object(engine, "capture_input_probe", return_value=None), \
                patch.object(engine, "wait_for_modal_open", return_value=True), \
                patch.object(engine, "wait_for_modal_state", return_value=True):
            engine.run_batch(
                "Test",
                ["CODE1", "CODE2"],
                0.1,
                callback_messages.append,
                callback_messages.append,
                callback_messages.append,
                on_progress,
                on_code_start=on_code_start,
            )

        self.assertEqual(
            events,
            [
                ("progress", 0, 2),
                ("starting", "CODE1"),
                ("saved", "Test", "CODE1", "success"),
                ("progress", 1, 2),
                ("starting", "CODE2"),
                ("saved", "Test", "CODE2", "success"),
                ("progress", 2, 2),
            ],
        )


if __name__ == "__main__":
    unittest.main()
