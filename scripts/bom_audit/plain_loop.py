#!/usr/bin/env python3
"""Plain fetch of the worklist's `plain` pages, one at a time, 2 to 4 s apart (issue 51).

    python scripts/bom_audit/plain_loop.py /tmp/audit/worklist.tsv /tmp/audit/pages

Saves the HTML as <id>.html and its visible text (scripts and styles dropped, JSON-LD kept) as <id>.txt,
in /tmp only. Logs id, HTTP status, bytes and time to _plain.log.
"""
import csv
import html
import json
import random
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def to_text(h: str) -> str:
    ld = re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', h, flags=re.S | re.I)
    t = re.sub(r"<(script|style|noscript)[^>]*>.*?</\1>", " ", h, flags=re.S | re.I)
    t = re.sub(r"<br\s*/?>|</(p|div|li|tr|h\d|td|th|span)>", "\n", t, flags=re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t)
    t = "\n".join(" ".join(x.split()) for x in t.splitlines())
    t = re.sub(r"\n{2,}", "\n", t)
    return t + "\n\n[JSON-LD]\n" + "\n".join(" ".join(x.split())[:4000] for x in ld)


def main():
    wl, outdir = sys.argv[1], Path(sys.argv[2])
    only = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None
    rows = [r for r in csv.DictReader(open(wl), delimiter="\t") if r["method"] == "plain"]
    if only:
        rows = [r for r in rows if r["id"] in only]
    log = open(outdir / "_plain.log", "a")
    for r in rows:
        t0 = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        raw = outdir / f"{r['id']}.html"
        p = subprocess.run(["curl", "-sL", "-A", UA, "--max-time", "30", "-o", str(raw),
                            "-w", "%{http_code} %{size_download} %{url_effective}", r["url"]],
                           capture_output=True, text=True)
        h = raw.read_text(errors="ignore") if raw.exists() else ""
        (outdir / f"{r['id']}.txt").write_text(to_text(h))
        print(f"{r['id']}\t{p.stdout}\t{t0}\t{r['url']}", file=log, flush=True)
        time.sleep(random.uniform(2, 4))
    print("DONE", file=log, flush=True)


if __name__ == "__main__":
    main()
