#!/usr/bin/env python3
"""Optional extra copies of an encrypted ORC bundle, through the lab's upload-only request pages (CLAUDE.md, "ORC
provenance and data retention"): Box's File Request page for the folder "VCL ORC data" (BOX_ORC_UPLOAD_LINK; no
quota, 150 GB per file) and OneDrive's "Request files" link (ONEDRIVE_ORC_UPLOAD_LINK, the second copy). pack.py
fetch calls it for each .age file, for each link that is set. It runs on the runner only.

    python request_upload.py FILE.age --service box|onedrive [--via auto|direct|pi] [--rate-mbps 16]

- **direct:** headless Chromium on the runner (Playwright with the runner's Chromium).
- **pi:** the browser of the blocked-site-search rig (`rig.sh start`: Chrome with DevTools on 127.0.0.1:9222,
  its traffic through the SSH SOCKS tunnel to the CubXL Pi), with the upload capped at --rate-mbps (megabits
  per second, default 16, about 2 MB/s) through Chrome's network throttling, so the Pi's link stays usable.
- **auto** (default): direct; if the service refuses the runner (HTTP 403 or 429, a captcha, "unusual
  traffic"), the same upload through the Pi when the rig is running.

A captcha on the Pi route stops the upload (exit 4); it is never solved. Exit 0 when the page confirms the upload,
3 when the service refused the runner and no Pi route was available, 1 for any other failure.

The link is read from the environment here and nowhere else: it is never printed, logged, passed as an argument,
screenshotted or sent to ORC, and errors are reduced to the step that failed and the exception type (a browser
error can quote the URL). Only .age files are accepted, so nothing unencrypted leaves the runner this way.

The pages' flow: choose the file ("Select files", "Choose files", "Browse", or the page's file input); OneDrive
then asks for a first and last name, which label the upload in the owner's folder (UPLOAD_NAME, default "ORC
fetch"); Box may ask for an email address (filled only from ORC_UPLOAD_EMAIL; nothing personal is made up);
"Upload" or "Submit" sends it; the page confirms. tests/mock_request_page.html has the same flow for the test.
"""
from __future__ import annotations

import argparse
import os
import re
import socket
import sys
from pathlib import Path

LINKS = {"box": "BOX_ORC_UPLOAD_LINK", "onedrive": "ONEDRIVE_ORC_UPLOAD_LINK"}
CHROMIUM = next((p for p in ("/usr/bin/chromium", "/usr/bin/chromium-browser", "/usr/bin/google-chrome")
                 if Path(p).exists()), None)
RIG_CDP = os.environ.get("PI_RIG_CDP", "http://127.0.0.1:9222")
REFUSED = re.compile(r"captcha|unusual traffic|are you a robot|not a robot|verify you are (a )?human|access denied|"
                     r"request blocked", re.I)
CAPTCHA = re.compile(r"captcha|are you a robot|not a robot|verify you are (a )?human", re.I)
DONE = re.compile(r"uploaded|upload complete|success|submitted|thank you|all done", re.I)


class Refused(Exception):
    pass


class Captcha(Exception):
    pass


def rig_running() -> bool:
    host, port = RIG_CDP.split("//", 1)[1].rsplit(":", 1)
    try:
        with socket.create_connection((host, int(port)), timeout=3):
            return True
    except OSError:
        return False


def challenge(page) -> bool:
    """A visible captcha challenge: a reCAPTCHA or hCaptcha challenge frame, or its text on the page."""
    for fr in page.frames:
        if re.search(r"recaptcha/api2/bframe|recaptcha/enterprise/bframe|hcaptcha\.com/.*challenge", fr.url or ""):
            return True
    try:
        return bool(CAPTCHA.search(page.locator("body").inner_text(timeout=10_000)))
    except Exception:  # noqa: BLE001
        return False


def upload(page, f: Path, name: str, timeout_min: float, on_pi: bool, steps: list) -> None:
    steps.append("open the request page")
    resp = page.goto(os.environ[LINK], wait_until="domcontentloaded")
    if resp is not None and resp.status in (403, 429):
        raise Refused(f"HTTP {resp.status}")
    steps.append("find the upload form")
    form = page.locator("input[type=file]")
    try:
        form.first.wait_for(state="attached", timeout=45_000)
    except Exception:  # noqa: BLE001 (no form: a refusal page, or a layout this script does not know)
        if challenge(page):
            raise Captcha() if on_pi else Refused("a captcha")
        if REFUSED.search(page.locator("body").inner_text(timeout=10_000)):
            raise Refused("a refusal page")
        raise
    steps.append("choose the file")
    button = page.get_by_role("button", name=re.compile(r"select files|choose files|browse|upload files|add files",
                                                        re.I))
    if button.count():
        with page.expect_file_chooser() as fc:
            button.first.click()
        fc.value.set_files(str(f))
    else:
        form.first.set_input_files(str(f))
    steps.append("fill the form")
    first, _, last = name.partition(" ")
    for label, value in ((r"first name", first or "ORC"), (r"last name", last or "fetch"),
                         (r"e-?mail", os.environ.get("ORC_UPLOAD_EMAIL", ""))):
        if not value:
            continue
        box = page.get_by_label(re.compile(label, re.I))
        if not box.count():
            box = page.get_by_placeholder(re.compile(label, re.I))
        if box.count():
            box.first.fill(value)
    steps.append("send")
    before = len(DONE.findall(page.locator("body").inner_text()))
    go = page.get_by_role("button", name=re.compile(r"^\s*(upload|submit|send)\s*$", re.I))
    if go.count():
        go.first.click()
    steps.append("wait for the confirmation")
    left = timeout_min * 60
    while left > 0:
        if len(DONE.findall(page.locator("body").inner_text())) > before:
            return
        if challenge(page):
            raise Captcha() if on_pi else Refused("a captcha after sending")
        page.wait_for_timeout(2000)
        left -= 2
    raise TimeoutError("no confirmation")


def run(via: str, f: Path, a) -> tuple[int, str]:
    from playwright.sync_api import sync_playwright
    steps = ["start"]
    try:
        with sync_playwright() as pw:
            if via == "pi":
                steps.append("attach to the rig's browser")
                browser = pw.chromium.connect_over_cdp(RIG_CDP)
                context = browser.contexts[0] if browser.contexts else browser.new_context()
                page = context.new_page()
                cdp = context.new_cdp_session(page)
                cdp.send("Network.enable")
                bps = a.rate_mbps * 1e6 / 8
                cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 0,
                                                              "downloadThroughput": -1, "uploadThroughput": bps})
            else:
                steps.append("launch")
                browser = pw.chromium.launch(headless=True, executable_path=CHROMIUM)
                page = browser.new_page()
            page.set_default_timeout(120_000)
            upload(page, f, a.name, a.timeout_min, via == "pi", steps)
            if via == "pi":
                page.close()   # the rig's browser stays up for rig.sh stop
            else:
                browser.close()
    except Refused as e:
        return 3, f"refused the {'Pi' if via == 'pi' else 'runner'} ({e})"
    except Captcha:
        return 4, "a captcha on the Pi route: stopped (never solved)"
    except Exception as e:  # noqa: BLE001 (report the step only; a message could quote the link)
        return 1, f"failed at '{steps[-1]}' ({type(e).__name__})"
    return 0, "confirmed by the page" + (f" (through the Pi, at most {a.rate_mbps:g} Mbit/s)" if via == "pi" else "")


def main() -> int:
    global LINK
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--service", choices=sorted(LINKS), required=True)
    ap.add_argument("--via", choices=("auto", "direct", "pi"), default=os.environ.get("UPLOAD_VIA", "auto"))
    ap.add_argument("--rate-mbps", type=float, default=float(os.environ.get("PI_UPLOAD_MBPS", 16)))
    ap.add_argument("--name", default=os.environ.get("UPLOAD_NAME", "ORC fetch"))
    ap.add_argument("--timeout-min", type=float, default=90.0)
    a = ap.parse_args()
    LINK = LINKS[a.service]
    f = Path(a.file)
    if not os.environ.get(LINK):
        print(f"{a.service}: {LINK} is not set; no copy")
        return 1
    if not f.name.endswith(".age") or not f.is_file():
        print(f"{a.service}: only an existing .age file is uploaded")
        return 1
    try:
        import playwright  # noqa: F401
    except ImportError:
        print(f"{a.service}: playwright is not installed (a venv with `pip install playwright`, as UPLOAD_PYTHON)")
        return 1
    if a.via == "pi":
        if not rig_running():
            print(f"{a.service}: the Pi rig is not running (blocked-site-search skill, rig.sh start)")
            return 1
        rc, msg = run("pi", f, a)
    else:
        rc, msg = run("direct", f, a)
        if rc == 3 and a.via == "auto":
            if rig_running():
                print(f"{a.service}: {msg}; trying the Pi route")
                rc, msg = run("pi", f, a)
            else:
                msg += "; the Pi rig is not running, so no second try (blocked-site-search skill)"
    print(f"{a.service} upload of {f.name}: {msg}")
    return rc


LINK = ""

if __name__ == "__main__":
    sys.exit(main())
