#!/usr/bin/env python3
"""The Box and OneDrive copies of ORC bundles, through the lab's upload-only request pages (CLAUDE.md, "ORC
provenance and data retention"): Box's File Request page for Sterling's folder "VCL ORC data"
(BOX_ORC_UPLOAD_LINK; no quota, 150 GB per file) and OneDrive's "Request files" link (ONEDRIVE_ORC_UPLOAD_LINK,
the second copy). Both folders are private and upload-only, so the bundles go up **plain** (rule of 2026-12-12);
only the Actions artifacts are encrypted (pack.py). pack.py fetch calls this for each bundle and each link that is
set, and `orc_mlip.sh upload-test` sends one small test file. It runs on the runner only.

    python request_upload.py FILE --service box|onedrive [--via auto|direct|pi] [--rate-mbps 16] [--timeout-min M]

FILE must be a fetched bundle (<campaign>_<job>_NN.tar.zst) or an upload test file (ORC_upload-test_<UTC>.txt);
nothing else is sent.

- **direct:** headless Chromium on the runner (Playwright with the runner's Chromium).
- **pi:** the browser of the blocked-site-search rig (`rig.sh start`: Chrome with DevTools on 127.0.0.1:9222,
  its traffic through the SSH SOCKS tunnel to the CubXL Pi), with the upload capped at --rate-mbps (megabits
  per second, default 16, about 2 MB/s) through Chrome's network throttling, so the Pi's link stays usable.
- **auto** (default): direct; if the service refuses the runner (HTTP 403 or 429, a captcha, "unusual
  traffic"), the same upload through the Pi when the rig is running.

The pages' flow: choose the file ("Select files", "Choose files", "Browse", or the page's file input); OneDrive
then asks for a first and last name, which label the upload in the owner's folder (UPLOAD_NAME, default "ORC
fetch"); Box may ask for an email address (filled only from ORC_UPLOAD_EMAIL; nothing personal is made up).
**Box's page keeps Submit disabled until "I agree to Box's Terms of Service" is ticked.** Sterling authorized runs
to tick it for these uploads to his own "VCL ORC data" folder (2026-12-12; CLAUDE.md, PR 69), and nothing else: the
uploader ticks only a checkbox whose label names the Terms of Service, only on the Box page opened from
BOX_ORC_UPLOAD_LINK, and it ticks nothing on OneDrive's page. Then "Upload" or "Submit" sends the file.

The page must say it worked: after sending, a line with a confirmation ("success", "thank you", "have been
uploaded", "submitted" and the like) that was not on the page before, and, if that line is only a word such as
"Uploaded", the send button gone as well. The message names the line, so the report shows what the page said.
Exit 0 when the page confirms the upload, 3 when the service refused the runner and no Pi route was available,
4 for a captcha on the Pi route (stopped; never solved), 1 for any other failure; on a failure it also lists the
form's buttons, checkboxes and text fields (no links, no addresses), for the next fix.

The link is read from the environment here and nowhere else: it is never printed, logged, passed as an argument,
screenshotted or sent to ORC; errors are reduced to the step that failed and the exception type (a browser error
can quote the URL), and any page text printed has the link, web addresses and email addresses taken out.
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
# what may be sent: a bundle from pack.py, or the test file from `orc_mlip.sh upload-test`
SENDABLE = re.compile(r"^(?:[A-Za-z0-9][A-Za-z0-9._-]*_\d{2}\.tar\.zst|ORC_upload-test_[0-9A-Za-z._-]+\.txt)$")
REFUSED = re.compile(r"captcha|unusual traffic|are you a robot|not a robot|verify you are (a )?human|access denied|"
                     r"request blocked", re.I)
CAPTCHA = re.compile(r"captcha|are you a robot|not a robot|verify you are (a )?human", re.I)
DONE = re.compile(r"uploaded|upload complete|success|submitted|thank you|all done|received|(were|was|been) sent", re.I)
# a whole confirmation, as opposed to a file's status word ("Uploaded") that can show while the form still waits
STRONG = re.compile(r"success|thank you|(have|has) been (uploaded|submitted|received|sent)|"
                    r"(were|was) (uploaded|submitted|received|sent)|you('ve| have)? (uploaded|submitted)|"
                    r"uploads? (is |are )?complete|upload complete|submitted", re.I)
# an instruction shown while the upload runs ("Keep window open until you see a success message"), not a
# confirmation: it names "success" and appears only after sending, so it must never count as one
WAITING = re.compile(r"keep (this |the )?(window|page|tab) open|until you see|do not close|don't close", re.I)
TERMS = re.compile(r"terms of service", re.I)
FOLDER = re.compile(r"VCL ORC data", re.I)
SEND = re.compile(r"^\s*(upload|submit|send)\s*$", re.I)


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


def scrub(s: str) -> str:
    """Page text fit for a public log: no link (or long piece of it), web address or email address."""
    link = os.environ.get(LINK, "")
    for part in sorted({link, *re.split(r"[/?&=#:]+", link)}, key=len, reverse=True):
        if len(part) >= 8:
            s = s.replace(part, "<link>")
    s = re.sub(r"https?://\S+|www\.\S+", "<url>", s)
    s = re.sub(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", "<email>", s)
    return re.sub(r"\s+", " ", s).strip()


def page_text(page) -> str:
    try:
        return page.locator("body").inner_text(timeout=10_000)
    except Exception:  # noqa: BLE001 (a page in the middle of navigating)
        return ""


def challenge(page) -> bool:
    """A visible captcha challenge: a reCAPTCHA or hCaptcha challenge frame, or its text on the page."""
    for fr in page.frames:
        if re.search(r"recaptcha/api2/bframe|recaptcha/enterprise/bframe|hcaptcha\.com/.*challenge", fr.url or ""):
            return True
    return bool(CAPTCHA.search(page_text(page)))


def settle(page, seconds: float = 15) -> None:
    """Let the page finish what choosing the file started (a preview, a pre-upload) before reading it."""
    try:
        page.wait_for_load_state("networkidle", timeout=seconds * 1000)
    except Exception:  # noqa: BLE001 (a page that polls never goes idle; the pause below still applies)
        pass
    page.wait_for_timeout(1000)


def done_lines(text: str) -> list[str]:
    return [ln.strip() for ln in text.splitlines() if DONE.search(ln)]


def terms_checkbox(page):
    """The shown checkbox whose label names the Terms of Service (Box's page), or None. A box the page does not
    show (display: none, as an unused part of a form can be) is never ticked."""
    cb = page.get_by_role("checkbox", name=TERMS)   # role queries skip what the page does not show
    if cb.count():
        return cb.first
    boxes = page.locator("input[type=checkbox]")   # a checkbox whose label is not tied to it
    for i in range(boxes.count()):
        el = boxes.nth(i)
        try:
            label = el.evaluate("e => { const l = e.closest('label') || e.parentElement || e;"
                                " return l.getClientRects().length ? (l.innerText || '') : ''; }")
        except Exception:  # noqa: BLE001
            continue
        if TERMS.search(label):
            return el
    return None


def tick_terms(page) -> str:
    """Tick Box's "I agree to Box's Terms of Service" (authorized for this folder's uploads only)."""
    cb = terms_checkbox(page)
    if cb is None:
        return "no Terms of Service box on the page"
    if cb.is_checked():
        return "the Terms of Service box was already ticked"
    for how in ("check", "force", "click"):   # a styled box can hide its input behind a drawn square
        try:
            if how == "check":
                cb.check(timeout=5_000)
            elif how == "force":   # the click lands on the drawn square, which ticks the box through its label
                cb.check(force=True, timeout=10_000)
            else:
                cb.evaluate("e => { if (!e.checked && e.getAttribute('aria-checked') !== 'true') e.click(); }")
        except Exception:  # noqa: BLE001 (try the next way)
            pass
        if cb.is_checked():
            return "ticked the Terms of Service box"
    raise RuntimeError("the Terms of Service box would not tick")


def gone(go) -> bool:
    try:
        return go.count() == 0 or not go.first.is_visible()
    except Exception:  # noqa: BLE001 (detached while the page changed)
        return True


def controls(page) -> list[str]:
    """The form's buttons, checkboxes and text fields, from the page's accessibility tree (for a failure report)."""
    try:
        snap = page.locator("body").aria_snapshot(timeout=10_000)
    except Exception:  # noqa: BLE001
        return []
    keep = re.compile(r"^\s*- (button|checkbox|textbox|radio|combobox)\b")
    return [scrub(ln)[:120] for ln in snap.splitlines() if keep.match(ln)][:20]


def default_timeout_min(size: int) -> float:
    """Three times the upload at the Pi's 16 Mbit/s (2 MB/s), and at least 15 minutes."""
    return max(15.0, 3 * size / 2e6 / 60)


def upload(page, f: Path, a, on_pi: bool, steps: list, info: dict) -> None:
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
        if REFUSED.search(page_text(page)):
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
    first, _, last = a.name.partition(" ")
    for label, value in ((r"first name", first or "ORC"), (r"last name", last or "fetch"),
                         (r"e-?mail", os.environ.get("ORC_UPLOAD_EMAIL", ""))):
        if not value:
            continue
        box = page.get_by_label(re.compile(label, re.I))
        if not box.count():
            box = page.get_by_placeholder(re.compile(label, re.I))
        if box.count():
            box.first.fill(value)
    if a.service == "box":   # the only checkbox this script ever ticks, and only on Box's page
        steps.append("tick the Terms of Service box")
        info["terms"] = tick_terms(page)
        info["folder"] = bool(FOLDER.search(page_text(page)))
    steps.append("find the send button")
    go = page.get_by_role("button", name=SEND)
    if not go.count():
        raise LookupError("no Upload or Submit button")
    settle(page)
    before = set(done_lines(page_text(page)))
    steps.append("send")
    size = f.stat().st_size
    go.first.click(timeout=max(120.0, 1.5 * size / 2e6) * 1000)   # waits while the button is disabled
    steps.append("wait for the confirmation")
    left = (a.timeout_min or default_timeout_min(size)) * 60
    while left > 0:
        new = [ln for ln in done_lines(page_text(page)) if ln not in before and not WAITING.search(ln)]
        strong = [ln for ln in new if STRONG.search(ln)]
        if strong or (new and gone(go)):
            info["said"] = scrub((strong or new)[0])[:100]
            return
        if challenge(page):
            raise Captcha() if on_pi else Refused("a captcha after sending")
        page.wait_for_timeout(2000)
        left -= 2
    raise TimeoutError("no confirmation")


def run(via: str, f: Path, a) -> tuple[int, str]:
    from playwright.sync_api import sync_playwright
    steps, info = ["start"], {}
    page = None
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
            try:
                upload(page, f, a, via == "pi", steps, info)
            except (Refused, Captcha):
                raise
            except Exception:
                info["controls"] = controls(page)
                raise
            finally:
                if via == "pi":
                    page.close()   # the rig's browser stays up for rig.sh stop
                else:
                    browser.close()
    except Refused as e:
        return 3, f"refused the {'Pi' if via == 'pi' else 'runner'} ({e})"
    except Captcha:
        return 4, "a captcha on the Pi route: stopped (never solved)"
    except Exception as e:  # noqa: BLE001 (report the step only; a message could quote the link)
        msg = f"failed at '{steps[-1]}' ({type(e).__name__})"
        if info.get("terms"):
            msg += f"; {info['terms']}"
        if info.get("controls"):
            msg += "\n  the form: " + "\n  the form: ".join(info["controls"])
        return 1, msg
    msg = f'confirmed by the page ("{info.get("said", "")}")'
    if a.service == "box":
        msg += f"; {info.get('terms', '')}" + (" on the \"VCL ORC data\" request page" if info.get("folder")
                                                else " (the page does not show the folder's name)")
    return 0, msg + (f"; through the Pi, at most {a.rate_mbps:g} Mbit/s" if via == "pi" else "")


def main() -> int:
    global LINK
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--service", choices=sorted(LINKS), required=True)
    ap.add_argument("--via", choices=("auto", "direct", "pi"), default=os.environ.get("UPLOAD_VIA", "auto"))
    ap.add_argument("--rate-mbps", type=float, default=float(os.environ.get("PI_UPLOAD_MBPS", 16)))
    ap.add_argument("--name", default=os.environ.get("UPLOAD_NAME", "ORC fetch"))
    ap.add_argument("--timeout-min", type=float, default=float(os.environ.get("UPLOAD_TIMEOUT_MIN", 0)),
                    help="the wait for the page's confirmation (default: 3 times the upload at 2 MB/s, at least 15)")
    a = ap.parse_args()
    LINK = LINKS[a.service]
    f = Path(a.file)
    if not os.environ.get(LINK):
        print(f"{a.service}: {LINK} is not set; no copy")
        return 1
    if not f.is_file() or not SENDABLE.match(f.name):
        print(f"{a.service}: only an existing bundle (<campaign>_<job>_NN.tar.zst) or upload test file "
              f"(ORC_upload-test_<UTC>.txt) is sent")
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
