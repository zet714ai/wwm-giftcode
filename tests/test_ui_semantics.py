import unittest
from unittest.mock import Mock

from ui.pending_codes_table import PendingCodesTable


class PendingTableLayoutTests(unittest.TestCase):
    def test_table_and_container_keep_ten_row_viewport(self):
        for row_count in (0, 6, 11):
            with self.subTest(row_count=row_count):
                table = object.__new__(PendingCodesTable)
                table.tree = Mock()
                table.tree.get_children.return_value = ()
                table.empty_state = Mock()
                table.configure = Mock()
                rows = [
                    {
                        "code": f"CODE{index}",
                        "first_seen": "",
                        "sources": "",
                        "status": "Chưa thử",
                    }
                    for index in range(row_count)
                ]

                table.render(rows)

                table.tree.configure.assert_called_once_with(height=10)
                table.configure.assert_called_once_with(height=330)

    def test_select_code_scrolls_to_and_focuses_only_existing_code(self):
        table = object.__new__(PendingCodesTable)
        table.tree = Mock()
        table.tree.exists.side_effect = lambda code: code == "CODE1"

        table.select_code("CODE1")

        table.tree.selection_set.assert_called_once_with("CODE1")
        table.tree.focus.assert_called_once_with("CODE1")
        table.tree.see.assert_called_once_with("CODE1")

        table.tree.reset_mock()
        table.select_code("MISSING")

        table.tree.selection_set.assert_not_called()
        table.tree.focus.assert_not_called()
        table.tree.see.assert_not_called()


class PendingStatusTagTests(unittest.TestCase):
    def test_statuses_map_to_semantic_colors(self):
        cases = {
            "Acc khác: thành công": "status_success",
            "Chưa thử": "status_pending",
            "Acc khác: thất bại": "status_failed",
            "Acc khác: chưa rõ": "status_uncertain",
        }
        for status, expected_tag in cases.items():
            with self.subTest(status=status):
                self.assertEqual(
                    PendingCodesTable._status_tag(status),
                    expected_tag,
                )

if __name__ == "__main__":
    unittest.main()
