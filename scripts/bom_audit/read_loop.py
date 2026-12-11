#!/usr/bin/env python3
"""Read each worklist page in a plain headed Chrome, one at a time at a person's pace (issue 51).

    python scripts/bom_audit/read_loop.py /tmp/audit/worklist.tsv browser-local :98 /tmp/audit/pages
    python scripts/bom_audit/read_loop.py /tmp/audit/worklist.tsv browser-pi :99 /tmp/audit/pages

grab.sh types the URL into the address bar with xdotool, waits, selects all and copies; the page text
lands in <pages>/<id>.txt. No CDP, no Playwright. A page that shows a captcha or an access-denied
notice is logged and skipped, and after two such pages in a row a host is skipped for the rest of the
run (no retry loop). The raw page text stays in /tmp; only the facts read from it are committed.
"""
import csv
import random
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
WAIT = {"mcmaster.com": 8, "thorlabs.com": 11, "lesker.com": 11, "digikey.com": 11,
        "automationdirect.com": 11}
BLOCK = ("captcha", "verify you are human", "access denied", "are you a robot", "unusual traffic",
         "press & hold", "press and hold", "request unsuccessful", "pardon our interruption")


def main():
    wl, meth, disp, outdir = sys.argv[1], sys.argv[2], sys.argv[3], Path(sys.argv[4])
    only = set(sys.argv[5].split(",")) if len(sys.argv) > 5 else None
    outdir.mkdir(parents=True, exist_ok=True)
    rows = [r for r in csv.DictReader(open(wl), delimiter="\t") if r["method"] == meth]
    if only:
        rows = [r for r in rows if r["id"] in only]
    log = open(outdir / f"_{meth}.log", "a")
    blocked, streak = set(), {}
    for r in rows:
        url = r["url"]
        host = urlparse(url).netloc.lower().removeprefix("www.")
        if host in blocked:
            print(f"{r['id']}\tSKIP-host-blocked\t{url}", file=log, flush=True)
            continue
        out = outdir / f"{r['id']}.txt"
        must = (r["pn"].split(";")[0].split()[0] if r["pn"] else "")[:20]
        w = next((v for k, v in WAIT.items() if host.endswith(k)), 10)
        t0 = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        try:
            subprocess.run(["sh", str(HERE / "grab.sh"), url, str(out), str(w), disp, must],
                           capture_output=True, text=True, timeout=120)
        except subprocess.TimeoutExpired:
            pass
        txt = out.read_text(errors="ignore") if out.exists() else ""
        low = txt.lower()
        state = "ok"
        if any(b in low for b in BLOCK) and len(txt) < 6000:
            state = "BLOCKED"
            streak[host] = streak.get(host, 0) + 1
            if streak[host] >= 2:
                blocked.add(host)
        else:
            streak[host] = 0
            if must and must.lower() not in low:
                state = "no-pn"
        print(f"{r['id']}\t{state}\t{len(txt)}\t{t0}\t{url}", file=log, flush=True)
        time.sleep(random.uniform(3, 6))
    print("DONE", file=log, flush=True)


if __name__ == "__main__":
    main()
