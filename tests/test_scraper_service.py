import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scraper_service import ScraperService


class FakeDataManager:
    def __init__(self):
        self.saved_codes = {}

    @staticmethod
    def validate_url(url):
        return url.startswith("https://")

    def add_codes_with_sources(self, code_sources):
        self.saved_codes = code_sources
        return len(code_sources), 0


class FakeResponse:
    text = """
    <html>
    <head><title>Where Winds Meet codes</title></head>
    <main>
      <h2>Active Codes</h2>
      <p>MARKED CURRENT FILTER INFORMATION</p>
      <ul><li>ABC123</li><li>XYZ987</li></ul>
      <h2>Other Game Codes</h2>
      <ul><li>OTHER123</li></ul>
    </main>
    </html>
    """

    @staticmethod
    def raise_for_status():
        return None


class ScraperCsvTests(unittest.TestCase):
    def test_export_csv_records_codes_and_each_source_url(self):
        service = ScraperService(FakeDataManager())
        urls = [
            "https://example.com/codes",
            "https://mirror.example.com/codes",
        ]

        with patch("scraper_service.requests.get", return_value=FakeResponse()):
            success, _ = service.fetch_from_urls(urls)

        self.assertTrue(success)
        self.assertEqual(len(service.last_scrape_records), 4)
        self.assertEqual(
            service.dm.saved_codes["ABC123"],
            ["example.com", "mirror.example.com"],
        )
        self.assertNotIn("OTHER123", service.dm.saved_codes)

        with tempfile.TemporaryDirectory() as temp_dir:
            report_path = Path(temp_dir) / "report.csv"
            service.export_csv(report_path)

            with report_path.open(encoding="utf-8-sig", newline="") as csv_file:
                rows = list(csv.DictReader(csv_file))

        self.assertEqual(len(rows), 4)
        self.assertEqual(
            set(service.CSV_FIELDNAMES),
            set(rows[0]),
        )
        self.assertEqual(
            {row["URL nguồn"] for row in rows},
            set(urls),
        )
        self.assertEqual(
            {row["Ghi chú"] for row in rows},
            {"Mã tiềm năng - cần xác minh trong game"},
        )

    def test_extract_codes_uses_explicit_markup_not_page_prose(self):
        html = """
        <html>
          <head><title>Where Winds Meet Codes</title></head>
          <main>
            <div data-code="RSHQYRJYNMJ"></div>
            <p>MARKED CURRENT FILTER INFORMATION</p>
            <input class="clipboard-code" value="ABC123">
          </main>
        </html>
        """

        self.assertEqual(
            ScraperService._extract_codes_from_html(html),
            ["RSHQYRJYNMJ", "ABC123"],
        )

    def test_extract_codes_ignores_pages_for_other_games(self):
        html = """
        <html>
          <head><title>Palworld Active Codes</title></head>
          <main><h2>Active Codes</h2><ul><li>PALWORLD123</li></ul></main>
        </html>
        """

        self.assertEqual(ScraperService._extract_codes_from_html(html), [])


if __name__ == "__main__":
    unittest.main()
