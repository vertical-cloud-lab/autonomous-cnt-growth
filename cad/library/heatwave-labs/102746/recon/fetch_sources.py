#!/usr/bin/env python3
"""Download the sources cited in recon/sources.yaml into /tmp/hw102746/src and check each sha256.

Nothing downloaded here is committed (HeatWave's drawings and photos are theirs; papers belong to their
publishers). Plain HTTPS; the Wayback item needs the lab Pi's SOCKS tunnel (blocked-site-search skill) when
the runner is refused, so pass --socks 127.0.0.1:1080 then.

    python recon/fetch_sources.py [--only P1,D1] [--socks HOST:PORT]
"""
from __future__ import annotations

import argparse
import hashlib
import sys
import time
import urllib.parse
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
DEST = Path("/tmp/hw102746/src")
UA = "Mozilla/5.0 (X11; Linux x86_64)"


def entries():
    y = yaml.safe_load((HERE / "sources.yaml").read_text())
    for group in ("drawings", "photos", "literature"):
        for e in y.get(group, []):
            url = e.get("url") or e.get("full_text")
            if url and e.get("sha256"):
                yield e["id"], url, e["sha256"]


def fetch(url: str, socks: str | None) -> bytes:
    import subprocess
    cmd = ["curl", "-sSL", "-m", "90", "-A", UA, url]
    if socks:
        cmd[1:1] = ["--socks5-hostname", socks]
    return subprocess.run(cmd, check=True, capture_output=True).stdout


def path_for(sid: str, url: str) -> Path:
    name = urllib.parse.unquote(url.rstrip("/").split("/")[-1]) or "file"
    if name in ("view",):
        name = "file.pdf"
    return DEST / f"{sid}__{name.replace(' ', '_')}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="comma-separated ids")
    ap.add_argument("--socks", help="SOCKS5 proxy HOST:PORT (the lab Pi tunnel)")
    a = ap.parse_args()
    want = set(a.only.split(",")) if a.only else None
    DEST.mkdir(parents=True, exist_ok=True)
    bad = 0
    for sid, url, sha in entries():
        if want and sid not in want:
            continue
        p = path_for(sid, url)
        if not (p.exists() and hashlib.sha256(p.read_bytes()).hexdigest() == sha):
            p.write_bytes(fetch(url, a.socks))
            time.sleep(0.5)
        ok = hashlib.sha256(p.read_bytes()).hexdigest() == sha
        bad += not ok
        print(f"{'ok ' if ok else 'BAD'} {sid} {p}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
