"""Browser acceptance tests for RUNOFF Index.

From the repository root:
    python -m pip install playwright
    python -m playwright install chromium
    python test/web-test/test_browser.py

Optional: set CHROMIUM_PATH to an existing Chromium executable.
The application itself has no Playwright or server dependency.
"""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import os
import threading
import unittest

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[2]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


class BrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0),
            partial(QuietHandler, directory=str(ROOT / "web")))
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.addClassCleanup(cls.server.server_close)
        cls.addClassCleanup(cls.server.shutdown)
        cls.playwright = sync_playwright().start()
        cls.addClassCleanup(cls.playwright.stop)
        options = {"headless": True}
        if os.environ.get("CHROMIUM_PATH"):
            options["executable_path"] = os.environ["CHROMIUM_PATH"]
        cls.browser = cls.playwright.chromium.launch(**options)
        cls.addClassCleanup(cls.browser.close)
        cls.url = f"http://127.0.0.1:{cls.server.server_port}/index.html"

    def setUp(self):
        self.context = self.browser.new_context(accept_downloads=True)
        self.addCleanup(self.context.close)
        self.page = self.context.new_page()
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.goto(self.url)
        expect(self.page.locator("#generate")).to_be_enabled()

    def tearDown(self):
        self.assertEqual(self.errors, [])

    def plain(self):
        self.page.select_option("#columns", "0")

    def generate(self):
        self.page.click("#generate")

    def text(self):
        return "\f\n".join(self.page.locator(".report-page pre").all_text_contents())

    def download_bytes(self, filename="index.txt"):
        with self.page.expect_download() as event:
            self.page.click("#download")
        download = event.value
        self.assertEqual(download.suggested_filename, filename)
        return Path(download.path()).read_bytes()

    def test_sample_and_plain_output(self):
        self.page.click("#sample-input")
        self.plain()
        self.generate()
        self.assertEqual(self.text(), "APPENDIX A 21\nINTRODUCTION 1 - 3\nMETHOD 4 - 6, 9\nRESULTS 12, 13, 18\n")
        expect(self.page.locator("#download")).to_be_enabled()

    def test_input_file_and_download(self):
        self.plain()
        self.page.locator("#load-input").set_input_files({"name": "INDEX.TEXT",
            "mimeType": "text/plain", "buffer": b"B 2\r\nA 3\r\nA 1\r\nA 2\r\n"})
        expect(self.page.locator("#load-status")).to_contain_text("Loaded INDEX.TEXT")
        self.generate()
        self.page.fill("#output-filename", "my-index.txt")
        self.assertEqual(self.download_bytes("my-index.txt"), b"A 1 - 3\nB 2\n")

    def test_historical_file(self):
        source = ROOT / "test" / "INDEX.TEXT"
        expected = ROOT / "test" / "INDEX_RUNO_entries.txt"
        if not source.is_file() or not expected.is_file():
            self.skipTest("Local historical fixtures unavailable")
        self.plain()
        self.page.locator("#load-input").set_input_files(str(source))
        expect(self.page.locator("#load-status")).to_contain_text("Loaded INDEX.TEXT")
        self.generate()
        self.assertEqual(self.text(), expected.read_text(encoding="utf-8"))
        self.assertEqual(len(self.text().splitlines()), 59)

    def test_layout_controls(self):
        self.plain()
        for name in ("width", "gap", "indent", "paginate", "page-length", "page-numbers", "start-page"):
            expect(self.page.locator("#" + name)).to_be_disabled()
        self.page.select_option("#columns", "1")
        expect(self.page.locator("#width")).to_be_enabled()
        expect(self.page.locator("#gap")).to_be_disabled()
        self.page.check("#paginate")
        expect(self.page.locator("#page-length")).to_be_enabled()
        self.page.check("#page-numbers")
        expect(self.page.locator("#start-page")).to_be_enabled()
        self.page.select_option("#columns", "2")
        expect(self.page.locator("#gap")).to_be_enabled()

    def test_paginated_preview_download_and_print(self):
        self.page.fill("#records", "\n".join(f"TERM {i} 1" for i in range(1, 10)))
        self.page.fill("#width", "12")
        self.page.fill("#gap", "3")
        self.page.fill("#indent", "2")
        self.page.check("#paginate")
        self.page.fill("#page-length", "3")
        self.page.check("#page-numbers")
        self.page.fill("#start-page", "16")
        self.generate()
        expect(self.page.locator(".report-page")).to_have_count(3)
        for i, page in enumerate(self.page.locator(".report-page pre").all_text_contents()):
            self.assertEqual(len(page.splitlines()), 3)
            self.assertEqual(page.splitlines()[-1].strip(), str(16 + i))
        self.assertEqual(self.download_bytes(), self.text().encode("utf-8"))
        self.page.evaluate("window.print = () => { window.printRequested = true; }")
        self.page.click("#print")
        self.assertTrue(self.page.evaluate("window.printRequested"))
        self.page.emulate_media(media="print")
        expect(self.page.locator("#input-heading")).not_to_be_visible()
        expect(self.page.locator("#report")).to_be_visible()
        self.assertEqual(self.page.locator(".report-page").first.evaluate("e => getComputedStyle(e).breakAfter"), "page")

    def test_invalid_input_and_stale_output(self):
        self.page.click("#sample-input")
        self.generate()
        self.page.fill("#records", "GOOD 1\nBAD zero")
        expect(self.page.locator("#download")).to_be_disabled()
        expect(self.page.locator("#report")).not_to_be_visible()
        self.generate()
        expect(self.page.locator("#message")).to_contain_text("line 2")
        expect(self.page.locator("#download")).to_be_disabled()
        expect(self.page.locator("#print")).to_be_disabled()

    def test_layout_change_and_invalid_options(self):
        self.page.click("#sample-input")
        self.generate()
        self.page.fill("#width", "7")
        expect(self.page.locator("#report")).not_to_be_visible()
        self.generate()
        expect(self.page.locator("#message")).to_be_visible()
        expect(self.page.locator("#download")).to_be_disabled()
        self.plain()
        self.generate()
        expect(self.page.locator("#message")).not_to_be_visible()
        expect(self.page.locator("#download")).to_be_enabled()

    def test_clear_and_empty_output(self):
        self.page.click("#sample-input")
        self.generate()
        self.page.click("#clear-input")
        expect(self.page.locator("#records")).to_have_value("")
        expect(self.page.locator("#download")).to_be_disabled()
        self.generate()
        expect(self.page.locator("#report-status")).to_contain_text("Empty index")
        self.assertEqual(self.download_bytes(), b"")
        expect(self.page.locator("#print")).to_be_disabled()

    def test_invalid_utf8_import_retains_records(self):
        self.page.fill("#records", "A 1")
        self.generate()
        self.page.locator("#load-input").set_input_files({"name": "invalid.txt",
            "mimeType": "text/plain", "buffer": b"A \xff"})
        expect(self.page.locator("#message")).to_contain_text("UTF-8")
        expect(self.page.locator("#records")).to_have_value("A 1")
        expect(self.page.locator("#download")).to_be_disabled()
        expect(self.page.locator("#generate")).to_be_enabled()

    def test_literal_text_not_html(self):
        self.plain()
        self.page.fill("#records", "<img src=x onerror=alert(1)> 3")
        self.generate()
        self.assertEqual(self.text(), "<img src=x onerror=alert(1)> 3\n")
        expect(self.page.locator("#report img")).to_have_count(0)

    def test_mobile_layout(self):
        self.page.set_viewport_size({"width": 375, "height": 812})
        self.page.click("#sample-input")
        self.generate()
        self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        self.assertTrue(self.page.locator("#report").evaluate("e => e.scrollWidth > e.clientWidth"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
