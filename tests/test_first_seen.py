import json
import os
import tempfile
import unittest
from datetime import datetime
from unittest import mock

import data_manager
from scraper_service import ScraperService


class FirstSeenTests(unittest.TestCase):
    def test_legacy_codes_sort_after_dated_codes_and_newest_comes_first(self):
        with tempfile.TemporaryDirectory() as directory:
            database_path = os.path.join(directory, "wwm_database.json")
            with open(database_path, "w", encoding="utf-8") as database_file:
                json.dump(
                    {
                        "code_pool": {
                            "LEGACY": {"status": "new", "sources": [], "account_results": {}},
                            "OLDER": {
                                "status": "new",
                                "first_seen_at": "2026-12-31T08:00:00+07:00",
                                "sources": [],
                                "account_results": {},
                            },
                            "NEWER": {
                                "status": "new",
                                "first_seen_at": "2027-01-01T08:00:00+07:00",
                                "sources": [],
                                "account_results": {},
                            },
                        },
                        "accounts": {"Test": {"used_codes": []}},
                    },
                    database_file,
                )

            with mock.patch.object(data_manager, "DB_FILE", database_path):
                manager = data_manager.DataManager()

            self.assertEqual(
                manager.get_pending_codes_for_account("Test"),
                ["NEWER", "OLDER", "LEGACY"],
            )
            self.assertEqual(
                manager.data["code_pool"]["LEGACY"]["first_seen_at"],
                "",
            )

    def test_rescrape_preserves_first_seen_and_adds_source(self):
        with tempfile.TemporaryDirectory() as directory:
            database_path = os.path.join(directory, "wwm_database.json")
            first_seen = "2026-12-30T10:00:00+07:00"
            later_scan = "2027-01-01T10:00:00+07:00"
            with mock.patch.object(data_manager, "DB_FILE", database_path):
                manager = data_manager.DataManager()
                manager.add_codes_with_sources(
                    {"DUPLICATE": ["first.example"]},
                    first_seen_at=first_seen,
                )
                manager.add_codes_with_sources(
                    {"DUPLICATE": ["second.example"]},
                    first_seen_at=later_scan,
                )

            code_info = manager.data["code_pool"]["DUPLICATE"]
            self.assertEqual(code_info["first_seen_at"], first_seen)
            self.assertEqual(
                code_info["sources"],
                ["first.example", "second.example"],
            )

    def test_scraper_stores_first_seen_when_adding_new_code(self):
        with tempfile.TemporaryDirectory() as directory:
            database_path = os.path.join(directory, "wwm_database.json")
            with mock.patch.object(data_manager, "DB_FILE", database_path):
                manager = data_manager.DataManager()
                scraper = ScraperService(manager)
                response = mock.Mock(text="<html></html>")
                response.raise_for_status.return_value = None
                with mock.patch(
                    "scraper_service.requests.get",
                    return_value=response,
                ), mock.patch.object(
                    scraper,
                    "_extract_codes_from_html",
                    return_value=["NEWCODE"],
                ):
                    success, summary = scraper.fetch_from_urls(
                        ["https://example.test/codes"]
                    )

            self.assertTrue(success)
            self.assertIn("Mã mới thêm: 1.", summary)
            self.assertIsNotNone(
                datetime.fromisoformat(
                    manager.data["code_pool"]["NEWCODE"]["first_seen_at"]
                )
            )


if __name__ == "__main__":
    unittest.main()
