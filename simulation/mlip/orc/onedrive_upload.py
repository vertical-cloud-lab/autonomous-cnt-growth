#!/usr/bin/env python3
"""Optional third copy of an encrypted ORC bundle: upload FILE through the upload-only OneDrive "request files" link
in ONEDRIVE_ORC_UPLOAD_LINK, with headless Chromium (Playwright). pack.py fetch calls it for each .age file when
that variable is set; it runs on the runner only.

    ONEDRIVE_ORC_UPLOAD_LINK=... python onedrive_upload.py FILE.age [--name "ORC fetch"] [--timeout-min 60]

The link is read from the environment here and nowhere else: it is never printed, logged, passed as an argument,
screenshotted or sent to ORC, and error messages are reduced to the step that failed and the exception type (a
browser error can quote the URL). Exit 0 when the page confirms the upload, 1 otherwise. Only .age files are
accepted, so nothing unencrypted leaves the runner this way.

The page flow (a OneDrive or SharePoint file request): "Select files" opens a file chooser; the page then asks for
a first and last name, which label the upload in the owner's folder; "Upload" sends it; the page says the files
were uploaded. Selectors are by role and text, with an <input type=file> fallback; tests/mock_onedrive.html is a
page with the same flow for the runner test.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

CHROMIUM = next((p for p in ("/usr/bin/chromium", "/usr/bin/chromium-browser", "/usr/bin/google-chrome")
                 if Path(p).exists()), None)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--name", default="ORC fetch")
    ap.add_argument("--timeout-min", type=float, default=60.0)
    a = ap.parse_args()
    link = os.environ.get("ONEDRIVE_ORC_UPLOAD_LINK", "")
    f = Path(a.file)
    if not link:
        print("ONEDRIVE_ORC_UPLOAD_LINK is not set; no OneDrive copy")
        return 1
    if not f.name.endswith(".age") or not f.is_file():
        print("only an existing .age file is uploaded")
        return 1
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("playwright is not installed (pip install playwright; it uses the runner's Chromium)")
        return 1
    first, _, last = a.name.partition(" ")
    step = "start"
    try:
        with sync_playwright() as pw:
            step = "launch"
            browser = pw.chromium.launch(headless=True, executable_path=CHROMIUM)
            page = browser.new_page()
            page.set_default_timeout(120_000)
            step = "open the request page"
            page.goto(link, wait_until="domcontentloaded")
            step = "choose the file"
            button = page.get_by_role("button", name=re.compile(r"select files|choose files|browse|upload files", re.I))
            if button.count():
                with page.expect_file_chooser() as fc:
                    button.first.click()
                fc.value.set_files(str(f))
            else:
                page.locator("input[type=file]").first.set_input_files(str(f))
            step = "name the upload"
            for label, value in ((r"first name", first or "ORC"), (r"last name", last or "fetch")):
                box = page.get_by_label(re.compile(label, re.I))
                if not box.count():
                    box = page.get_by_placeholder(re.compile(label, re.I))
                if box.count():
                    box.first.fill(value)
            step = "upload"
            go = page.get_by_role("button", name=re.compile(r"^\s*upload\s*$", re.I))
            if go.count():
                go.first.click()
            step = "wait for the confirmation"
            page.get_by_text(re.compile(r"uploaded|upload complete|success|all done", re.I)).first.wait_for(
                timeout=a.timeout_min * 60_000)
            browser.close()
    except Exception as e:  # noqa: BLE001 (report the step only; the message could quote the link)
        print(f"OneDrive upload failed at '{step}' ({type(e).__name__})")
        return 1
    print(f"OneDrive upload of {f.name}: confirmed by the page")
    return 0


if __name__ == "__main__":
    sys.exit(main())
