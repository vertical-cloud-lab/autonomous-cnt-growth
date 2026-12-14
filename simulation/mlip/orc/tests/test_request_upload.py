#!/usr/bin/env python3
"""request_upload.py against local stand-in pages (mock_request_page.html), for both services and both routes:

- OneDrive's flow and Box's flow upload a plain bundle byte for byte, and neither link (with a fake token in it)
  is printed; the upload test file (ORC_upload-test_<UTC>.txt) goes up the same way;
- Box: Submit stays disabled until "I agree to Box's Terms of Service" is ticked; the uploader ticks that box (drawn
  over a hidden input, as component libraries do) and says so, leaves an unrelated checkbox alone, and still
  uploads when the page has no terms box; OneDrive: nothing is ticked, not even a terms box;
- Box's "Keep window open until you see a success message", shown while the upload runs, never counts as the
  confirmation (it names "success"): the uploader waits for the success line, and fails without one;
- a page that never confirms, or shows only a file's "Uploaded" status while its button stays, fails (exit 1) and
  lists the form's controls without the link; an encrypted bundle (.age) or any other file is refused;
- a 403 and a captcha page count as the service refusing the runner (exit 3), with no Pi rig running;
- the Pi route: a stand-in for the rig's browser (a local Chromium with DevTools on a free port; the real rig's
  goes out through the Pi's SOCKS tunnel) uploads to Box with the terms box and the rate cap, and a captcha there
  stops it (exit 4).

    python3 tests/test_request_upload.py [PYTHON_WITH_PLAYWRIGHT]
    python3 tests/test_request_upload.py serve PORT_FILE LOG    (the stand-in pages for the fetch tests)
"""
import hashlib
import http.server
import os
import re
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
UPLOADER = HERE.parent / "request_upload.py"
TOKEN = "FAKE-TOKEN-a1b2c3d4e5"
got = {}


def form_fields(content_type: str, body: bytes) -> dict:
    """{field: (filename or None, bytes)} from a multipart/form-data body."""
    m = re.search(r'boundary="?([^";]+)"?', content_type or "")
    out = {}
    if not m:
        return out
    for chunk in body.split(b"--" + m.group(1).encode())[1:]:
        if chunk.startswith(b"--"):
            break
        head, _, data = chunk.partition(b"\r\n\r\n")
        f = re.search(rb'name="([^"]*)"(?:; filename="([^"]*)")?', head)
        if f:
            out[f.group(1).decode()] = (f.group(2).decode() if f.group(2) is not None else None, data[:-2])
    return out


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        if "forbidden" in self.path:
            self.send_response(403)
            self.end_headers()
            self.wfile.write(b"<html><body>Access denied</body></html>")
            return
        page = (HERE / "mock_request_page.html").read_bytes()
        if "noconfirm" in self.path:
            page = page.replace(b"Your files have been uploaded", b"Thanks")
        if "captcha" in self.path:
            page = b"<html><body><h1>Please verify you are a human</h1><p>captcha</p></body></html>"
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(page)

    def received(self, fields: dict) -> None:
        got["fields"] = fields

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        self.received(form_fields(self.headers.get("Content-Type"), self.rfile.read(n)))
        self.send_response(500 if "fail=1" in self.path else 200)
        self.end_headers()


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def run(py, service, link, f, *extra, rig=None):
    env = dict(os.environ, PI_RIG_CDP=rig or f"http://127.0.0.1:{free_port()}")
    env.pop("BOX_ORC_UPLOAD_LINK", None)
    env.pop("ONEDRIVE_ORC_UPLOAD_LINK", None)
    env["BOX_ORC_UPLOAD_LINK" if service == "box" else "ONEDRIVE_ORC_UPLOAD_LINK"] = link
    r = subprocess.run([py, "-I", str(UPLOADER), str(f), "--service", service, "--timeout-min", "0.3", *extra],
                       capture_output=True, text=True, env=env)
    return r.returncode, r.stdout + r.stderr


def serve(port_file: str, log: str) -> int:
    """`serve PORT_FILE LOG`: the stand-in pages for the fetch tests; one line per upload in LOG:
    SERVICE ok|fail FILENAME SHA256 terms=on|off news=on|off (fail: the link has fail=1 and the server said 500)."""
    class L(H):
        def received(self, fields):
            name, data = fields.get("file", ("-", b""))
            state = "fail" if "fail=1" in self.path else "ok"
            with open(log, "a") as fh:
                fh.write(f"{'box' if 'box=1' in self.path else 'onedrive'} {state} {name} "
                         f"{hashlib.sha256(data).hexdigest()} terms={fields.get('terms', (0, b'-'))[1].decode()} "
                         f"news={fields.get('news', (0, b'-'))[1].decode()}\n")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), L)
    Path(port_file).write_text(str(srv.server_address[1]))
    srv.serve_forever()
    return 0


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "serve":
        return serve(sys.argv[2], sys.argv[3])
    py = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("UPLOAD_PYTHON", sys.executable)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}/request?token={TOKEN}"
    d = Path(tempfile.mkdtemp())
    f = d / "prod1_j1a_01.tar.zst"
    data = os.urandom(300_000)
    f.write_bytes(data)
    note = d / "ORC_upload-test_20261212T080000Z.txt"
    note.write_text("ORC upload test from the GitHub runner (run 11, request_upload.py); safe to delete.\n")
    fails = 0

    def check(name, ok, out=""):
        nonlocal fails
        print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{out.strip()[-300:]}]"))
        fails += not ok

    def private(out):
        return TOKEN in out or "127.0.0.1" in out

    def field(name):
        return got.get("fields", {}).get(name, (None, b""))

    def sent(path, payload):
        return field("file") == (path.name, payload)

    for service, link in (("onedrive", base), ("box", base + "&box=1")):
        got.clear()
        rc, out = run(py, service, link, f)
        check(f"{service}: a plain bundle, upload confirmed (exit 0)", rc == 0 and "confirmed by the page" in out, out)
        check(f"{service}: the server got the file byte for byte, under its name", sent(f, data))
        check(f"{service}: the link is not printed", not private(out), out)
        if service == "box":
            check("box: the Terms of Service box was ticked (Submit is disabled until then), and the message says so",
                  field("terms")[1] == b"on" and
                  'ticked the Terms of Service box on the "VCL ORC data" request page' in out, out)
        else:
            check("onedrive: nothing ticked, nothing said about terms", field("terms")[1] == b"off" and
                  "Terms" not in out, out)
    got.clear()
    rc, out = run(py, "box", base + "&box=1", note)
    check("box: the upload test file goes up the same way", rc == 0 and sent(note, note.read_bytes()), out)
    got.clear()
    rc, out = run(py, "box", base + "&box=1&news=1", f)
    check("box: an unrelated checkbox stays unticked", rc == 0 and field("terms")[1] == b"on" and
          field("news")[1] == b"off", out)
    got.clear()
    rc, out = run(py, "onedrive", base + "&odterms=1", f)
    check("onedrive: a terms box on OneDrive's page stays unticked", rc == 0 and field("terms")[1] == b"off", out)
    got.clear()
    rc, out = run(py, "box", base + "&box=1&noterms=1", f)
    check("box: a page without a shown terms box still uploads, says there was none, and ticks no hidden one",
          rc == 0 and sent(f, data) and "no Terms of Service box on the page" in out and field("terms")[1] == b"off",
          out)
    got.clear()
    rc, out = run(py, "box", base + "&box=1&weak=1", f)
    check("box: only the file's 'Uploaded' status with the button still there is not a confirmation (exit 1)",
          rc == 1 and "wait for the confirmation" in out, out)
    check("box: the failure lists the form's controls, without the link",
          "the form:" in out and "checkbox" in out and not private(out), out)
    got.clear()
    rc, out = run(py, "box", base + "&box=1&keepopen=1", f)
    check("box: 'Keep window open until you see a success message' is not the confirmation; the success line is",
          rc == 0 and sent(f, data) and "Success!" in out and "Keep window" not in out, out)
    rc, out = run(py, "box", base + "&box=1&keepopen=2", f)
    check("box: that line alone, with no success line after it, is not a confirmation (exit 1)",
          rc == 1 and "wait for the confirmation" in out, out)
    rc, out = run(py, "onedrive", base + "&noconfirm=1", f)
    check("no confirmation: exit 1, link not printed", rc == 1 and not private(out), out)
    for name, payload in (("prod1_j1a_01.tar.zst.age", b"x"), ("MANIFEST.csv", b"path,sha256\n"),
                          ("notes.txt", b"x")):
        other = d / name
        other.write_bytes(payload)
        got.clear()
        rc, out = run(py, "box", base + "&box=1", other)
        check(f"{name} is refused (only bundles and the upload test file are sent)", rc == 1 and not got, out)
    rc, out = run(py, "box", base + "&forbidden=1", f)
    check("HTTP 403: refused the runner (exit 3), no rig, link not printed", rc == 3 and not private(out), out)
    rc, out = run(py, "onedrive", base + "&captcha=1", f)
    check("a captcha page: refused the runner (exit 3)", rc == 3 and not private(out), out)
    # the Pi route, against a stand-in for the rig's browser
    port = free_port()
    chrome = subprocess.Popen(["/usr/bin/chromium", "--headless=new", f"--remote-debugging-port={port}",
                               "--no-sandbox", f"--user-data-dir={d / 'chrome'}", "about:blank"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    rig = f"http://127.0.0.1:{port}"
    for _ in range(60):
        try:
            socket.create_connection(("127.0.0.1", port), timeout=1).close()
            break
        except OSError:
            time.sleep(0.5)
    try:
        got.clear()
        t0 = time.time()
        rc, out = run(py, "box", base + "&box=1", f, "--via", "pi", "--rate-mbps", "8", rig=rig)
        dt = time.time() - t0
        check("Pi route: Box upload confirmed through the rig's browser, terms box ticked",
              rc == 0 and "through the Pi" in out and field("terms")[1] == b"on", out)
        check("Pi route: the file arrived byte for byte", sent(f, data))
        check(f"Pi route: rate cap held (300 kB at 8 Mbit/s takes at least 0.3 s; took {dt:.1f} s)", dt >= 0.3)
        rc, out = run(py, "onedrive", base + "&captcha=1", f, "--via", "pi", rig=rig)
        check("Pi route: a captcha stops the upload (exit 4)", rc == 4 and not private(out), out)
        rc, out = run(py, "box", base + "&forbidden=1", f, rig=rig)
        check("auto: refused directly, then through the Pi (still 403 here: exit 3)",
              rc == 3 and "trying the Pi route" in out and not private(out), out)
    finally:
        chrome.terminate()
    srv.shutdown()
    print(f"request upload: {fails} failed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
