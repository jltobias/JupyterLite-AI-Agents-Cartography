"""Open a fresh offline-capable browser, run the notebook and verify its downloads."""

import argparse
import hashlib
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from playwright.sync_api import sync_playwright


class StaticHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def check(browser_type, url):
    # The site is reachable, while external traffic (including Web Worker traffic)
    # uses an unavailable proxy. Each launch starts with an empty browser profile.
    browser = browser_type.launch(proxy={"server": "http://127.0.0.1:9",
                                         "bypass": "localhost,127.0.0.1"})
    try:
        page = browser.new_page(accept_downloads=True)
        page.on("pageerror", lambda exc: print(f"Browser error: {exc}", flush=True))
        page.on("console", lambda message: print(message.text[:400], flush=True)
                if message.type == "error" else None)
        page.set_default_timeout(90000)
        started = time.monotonic()
        page.goto(url)
        page.locator(".jp-NotebookPanel").wait_for()
        page.get_by_role("menuitem", name="Run", exact=True).click()
        page.get_by_role("menuitem", name="Run All Cells", exact=True).click()
        outputs = page.locator(".jp-OutputArea")
        try:
            outputs.get_by_text("To build a revision, supply a reader observation",
                                exact=False).wait_for()
        except Exception:
            print(outputs.all_text_contents(), flush=True)
            raise

        links = page.locator(".jp-OutputArea a[download]")
        paths = {}
        with TemporaryDirectory() as tmp:
            for link in links.all():
                with page.expect_download() as event:
                    link.click()
                item = event.value
                path = Path(tmp) / item.suggested_filename
                item.save_as(path)
                paths[path.suffix] = path
            with ZipFile(paths[".zip"]) as bundle:
                svg_name, = (p for p in bundle.namelist() if p.endswith(".svg"))
                svg = paths[".svg"].read_bytes()
                assert svg == bundle.read(svg_name)
                assert bundle.testzip() is None
            print(f"{browser_type.name} {browser.version}: {time.monotonic() - started:.1f}s; "
                  f"{paths['.svg'].name} ({len(svg)} bytes), ZIP ({paths['.zip'].stat().st_size} "
                  f"bytes); sha256={hashlib.sha256(svg).hexdigest()}", flush=True)
    finally:
        browser.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("browser", choices=("chromium", "firefox"), nargs="+")
    args = parser.parse_args()
    site = Path(__file__).resolve().parents[1] / "_site"
    if not (site / "lab" / "index.html").exists():
        parser.error("Build _site first with python scripts/build_lite.py")
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(StaticHandler, directory=site))
    with server, sync_playwright() as playwright:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            for name in args.browser:
                check(getattr(playwright, name), f"http://127.0.0.1:{server.server_port}/")
        finally:
            server.shutdown()


if __name__ == "__main__":
    main()
