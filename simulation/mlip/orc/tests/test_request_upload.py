#!/usr/bin/env python3
"""request_upload.py against local stand-in pages (mock_request_page.html), for both services and both routes:

- OneDrive's flow and Box's flow upload byte for byte, and neither link (with a fake token in it) is printed;
- a page that never confirms fails (exit 1) without printing the link; a file that is not .age is refused;
- a 403 and a captcha page count as the service refusing the runner (exit 3), with no Pi rig running;
- the Pi route: a stand-in for the rig's browser (a local Chromium with DevTools on a free port; the real rig's
  goes out through the Pi's SOCKS tunnel) uploads with the rate cap, and a captcha there stops it (exit 4).

    python3 tests/test_request_upload.py [PYTHON_WITH_PLAYWRIGHT]
"""
import http.server
import os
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

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        got["body"] = self.rfile.read(n)
        self.send_response(200)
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
    """`serve PORT_FILE LOG`: the stand-in pages for run_fake_campaign.sh; one line per upload in LOG."""
    class L(H):
        def do_POST(self):
            n = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(n)
            with open(log, "a") as fh:
                fh.write(f"{'box' if 'box=1' in self.path else 'onedrive'} {len(body)}\n")
            self.send_response(200)
            self.end_headers()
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
    f = d / "prod1_j1a_01.tar.zst.age"
    data = os.urandom(300_000)
    f.write_bytes(data)
    fails = 0

    def check(name, ok, out=""):
        nonlocal fails
        print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{out.strip()[-200:]}]"))
        fails += not ok

    def private(out):
        return TOKEN in out or "127.0.0.1" in out

    for service, link in (("onedrive", base), ("box", base + "&box=1")):
        got.clear()
        rc, out = run(py, service, link, f)
        check(f"{service}: upload confirmed (exit 0)", rc == 0, out)
        check(f"{service}: the server got the file byte for byte", data in got.get("body", b""))
        check(f"{service}: the link is not printed", not private(out), out)
    rc, out = run(py, "onedrive", base + "&noconfirm=1", f)
    check("no confirmation: exit 1, link not printed", rc == 1 and not private(out), out)
    plain = d / "prod1_j1a_01.tar.zst"
    plain.write_bytes(b"x")
    got.clear()
    rc, out = run(py, "box", base, plain)
    check("a file that is not .age is refused", rc == 1 and not got, out)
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
        check("Pi route: upload confirmed through the rig's browser", rc == 0 and "through the Pi" in out, out)
        check("Pi route: the file arrived byte for byte", data in got.get("body", b""))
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
