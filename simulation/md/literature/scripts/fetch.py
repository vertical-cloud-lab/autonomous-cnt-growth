#!/usr/bin/env python3
"""Download one URL into a given directory (default /tmp/run8-lit/dl), no retries on 403/captcha.
If the file is a PDF, also write <name>.txt with page markers (=== page N ===).
Usage: python3 -I fetch.py URL NAME [DESTDIR]
Logs to /tmp/run8-lit/parts/downloads.jsonl
"""
import sys, os, json, datetime
sys.path.insert(0, "/tmp/run8-lit/pylib")
import requests

UA = "run8-lit-survey/0.1 (scholarly literature survey script; python-requests)"
url, name = sys.argv[1], sys.argv[2]
dest = sys.argv[3] if len(sys.argv) > 3 else "/tmp/run8-lit/dl"
assert dest.startswith("/tmp/run8-lit/dl") or dest.startswith("/tmp/run8-ff/"), dest
os.makedirs(dest, exist_ok=True)
path = os.path.join(dest, name)
rec = {"url": url, "path": path, "date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")}
try:
    r = requests.get(url, headers={"User-Agent": UA}, timeout=90, allow_redirects=True)
    rec.update(status=r.status_code, ctype=r.headers.get("content-type", ""), final_url=r.url, size=len(r.content))
    body_head = r.content[:4000].lower()
    blocked = r.status_code in (401, 403, 429) or b"captcha" in body_head or b"are you a robot" in body_head or b"not a robot" in body_head or b"just a moment" in body_head or b"client challenge" in body_head or b"please enable javascript" in body_head or b"javascript is disabled" in body_head
    rec["blocked"] = bool(blocked)
    if r.status_code == 200 and not blocked:
        with open(path, "wb") as f:
            f.write(r.content)
        if r.content[:5] == b"%PDF-":
            try:
                from pypdf import PdfReader
                rd = PdfReader(path)
                with open(path + ".txt", "w") as f:
                    for i, pg in enumerate(rd.pages):
                        try:
                            t = pg.extract_text() or ""
                        except Exception as e:
                            t = f"[extract error {e}]"
                        f.write(f"\n=== page {i+1} ===\n{t}")
                rec["pages"] = len(rd.pages)
            except Exception as e:
                rec["pdf_error"] = str(e)[:200]
except Exception as e:
    rec.update(error=str(e)[:300])
with open("/tmp/run8-lit/parts/downloads.jsonl", "a") as f:
    f.write(json.dumps(rec) + "\n")
print(json.dumps(rec))
