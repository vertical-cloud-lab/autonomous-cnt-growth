#!/usr/bin/env python3
"""Download every library part's vendor CAD into cad/vendor-cache/ (ignored by git) and check its sha256.

    python cad/library/fetch_vendor_cad.py                 # every part.yaml with vendor_cad.files
    python cad/library/fetch_vendor_cad.py edmund-optics/62-932 thorlabs/TR6

Each vendor_cad.files entry in part.yaml gives `url` (a direct download that needs no sign-in),
`file` (the name in the cache), `sha256` of that file, and, for a zip, `member` (the file inside it).
Vendor files are not committed: no vendor's terms found so far grant redistribution, so the repo keeps
the record (URL, hash, terms) and each build.py draws its own reconstruction when the cache is empty.
Plain HTTPS, one file at a time with a pause, a browser user agent, no sign-in (CLAUDE.md, the
blocked-site-search skill). Exit 1 if any file is missing or its hash differs.
"""
from __future__ import annotations

import io
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

import yaml

LIB = Path(__file__).resolve().parent
sys.path.insert(0, str(LIB))
import libcad  # noqa: E402

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def main(argv: list[str]) -> int:
    dirs = [LIB / a for a in argv] if argv else sorted(p.parent for p in LIB.glob("*/*/part.yaml"))
    bad = 0
    for d in dirs:
        meta = yaml.safe_load((d / "part.yaml").read_text()) or {}
        for rec in (meta.get("vendor_cad") or {}).get("files") or []:
            out = libcad.cache_dir(d) / rec["file"]
            if out.exists() and libcad.sha256_matches(out, rec.get("sha256", "")):
                print(f"cached  {libcad.ref_of(d)}/{rec['file']}")
                continue
            if not rec.get("url"):               # saved by hand behind a sign-in (Lesker): the private cache repo has it
                print(f"manual  {libcad.ref_of(d)}/{rec['file']}: no public URL; clone cnt-vendor-cad into cad/vendor-cache/")
                continue
            try:
                data = get(rec["url"])
                if rec.get("member"):
                    data = zipfile.ZipFile(io.BytesIO(data)).read(rec["member"])
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(data)
                h = libcad.sha256(out)
                ok = h == rec.get("sha256")
                print(f"{'ok     ' if ok else 'HASH?  '} {libcad.ref_of(d)}/{rec['file']} ({len(data)} bytes, sha256 {h[:12]})")
                bad += 0 if ok else 1
            except Exception as e:  # network, 403, missing member
                print(f"FAILED  {libcad.ref_of(d)}/{rec['file']}: {e}")
                bad += 1
            time.sleep(3)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
