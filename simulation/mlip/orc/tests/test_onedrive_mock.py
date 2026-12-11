#!/usr/bin/env python3
"""onedrive_upload.py against a local stand-in page (mock_onedrive.html): the upload arrives byte for byte, the
link (with a fake token in it) is never printed, a page that never confirms fails without printing it either, and
a file that is not .age is refused. Needs Playwright (ONEDRIVE_PYTHON, default this Python) and Chromium.

    python3 tests/test_onedrive_mock.py [PYTHON_WITH_PLAYWRIGHT]
"""
import http.server
import os
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
UPLOADER = HERE.parent / "onedrive_upload.py"
TOKEN = "FAKE-TOKEN-a1b2c3d4e5"
got = {}


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        page = (HERE / "mock_onedrive.html").read_bytes()
        if "noconfirm" in self.path:
            page = page.replace(b"Your files have been uploaded", b"Thanks")
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(page)

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        got["body"] = self.rfile.read(n)
        self.send_response(200)
        self.end_headers()


def run(py, link, f):
    env = dict(os.environ, ONEDRIVE_ORC_UPLOAD_LINK=link)
    r = subprocess.run([py, "-I", str(UPLOADER), str(f), "--timeout-min", "0.2"], capture_output=True, text=True,
                       env=env)
    return r.returncode, r.stdout + r.stderr


def main() -> int:
    py = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("ONEDRIVE_PYTHON", sys.executable)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}/request"
    d = Path(tempfile.mkdtemp())
    f = d / "prod1_j1a_01.tar.zst.age"
    data = os.urandom(300_000)
    f.write_bytes(data)
    fails = 0

    def check(name, ok):
        nonlocal fails
        print(("PASS " if ok else "FAIL ") + name)
        fails += not ok

    rc, out = run(py, f"{base}?token={TOKEN}", f)
    check("upload confirmed (exit 0)", rc == 0)
    check("the server got the file byte for byte", data in got.get("body", b""))
    check("the link is not printed", TOKEN not in out and "127.0.0.1" not in out)
    got.clear()
    rc, out = run(py, f"{base}?token={TOKEN}&noconfirm=1", f)
    check("no confirmation: exit 1", rc == 1)
    check("no confirmation: the link is not printed", TOKEN not in out and "127.0.0.1" not in out)
    plain = d / "prod1_j1a_01.tar.zst"
    plain.write_bytes(b"x")
    got.clear()
    rc, out = run(py, f"{base}?token={TOKEN}", plain)
    check("a file that is not .age is refused", rc == 1 and not got)
    srv.shutdown()
    print(f"onedrive mock: {fails} failed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
