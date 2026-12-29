#!/usr/bin/env python3
"""Issue 72, ORC session 52413025014: the archive copies of this session's bundles (CLAUDE.md, "ORC provenance and
data retention"), on the runner.

    python archive.py copy COPIES_CSV BUNDLE[:SRC_SHA256] ...   # each bundle: artifact copy, Box, OneDrive
    python archive.py records COPIES_CSV                         # BUNDLES.csv, MANIFEST.csv, MANIFEST.csv.age a slot

copy: checks each bundle's sha256 against BUNDLE.sha256 when that file sits beside it, encrypts it with age to both
keys (ORC_DATA_AGE_RECIPIENT and CLAUDE_TRANSCRIPT_AGE_RECIPIENT) into the first artifact slot with room
($RUNNER_TEMP/orc-artifacts/slot-NN, 4.9 GB a slot, uploaded by the workflow's "Upload ORC data slot NN" steps),
sends it plain to Box and to OneDrive through simulation/mlip/orc/request_upload.py (the links are read there, from
the environment, and never printed), and appends a line to COPIES_CSV in twin/orc/records.py's format. SRC_SHA256
is the sha256 of the tarball the bundle was repacked from (orc.sh fetch's .tar.gz), when there was one.

records: writes twin/out/bench/orc/BUNDLES.csv and MANIFEST.csv with twin/orc/records.py from every bundle already
recorded (the earlier sessions' lines of BUNDLES.csv) and COPIES_CSV's, then puts an encrypted copy of MANIFEST.csv
in every slot this run filled (orc-data.yml checks the bundles against it).
"""
from __future__ import annotations

import csv
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

TOP = Path(__file__).resolve().parents[3]
OUTBOX = Path(os.environ.get("RUNNER_TEMP", "/tmp")) / "orc-artifacts"
TOOLS = Path(os.environ.get("RUNNER_TEMP", "/tmp")) / "orc-tools"
AGE = str(TOOLS / "age" / "age") if (TOOLS / "age" / "age").exists() else "age"
UPLOAD_PY = str(TOOLS / "pw" / "bin" / "python") if (TOOLS / "pw" / "bin" / "python").exists() else sys.executable
SLOT_BYTES = 4.9e9
RUN = os.environ.get("GITHUB_RUN_ID", "local")
COLS = ["bundle", "bytes", "sha256", "fetched_targz_sha256", "age_sha256", "box", "onedrive", "run", "artifact"]


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def keys() -> list[str]:
    k = [os.environ.get("ORC_DATA_AGE_RECIPIENT", "").strip(), os.environ.get("CLAUDE_TRANSCRIPT_AGE_RECIPIENT", "").strip()]
    if not all(k) or k[0] == k[1]:
        raise SystemExit("the artifact copies need two different age recipients (ORC-data key and transcript key)")
    return k


def encrypt(src: Path, dst: Path) -> None:
    cmd = [AGE]
    for k in keys():
        cmd += ["-r", k]
    subprocess.run(cmd + ["-o", str(dst), str(src)], check=True)


def slot_for(size: int) -> Path:
    use = {s: sum(f.stat().st_size for f in s.iterdir()) for s in sorted(OUTBOX.glob("slot-*"))}
    for s, u in use.items():
        if u + size < SLOT_BYTES:
            return s
    s = OUTBOX / f"slot-{len(use) + 1:02d}"
    if len(use) + 1 > 12:
        raise SystemExit("all 12 artifact slots are full")
    s.mkdir(parents=True, exist_ok=True)
    return s


def upload(f: Path, service: str) -> str:
    var = "BOX_ORC_UPLOAD_LINK" if service == "box" else "ONEDRIVE_ORC_UPLOAD_LINK"
    if not os.environ.get(var):
        return f"{service} not set"
    mins = max(10, int(f.stat().st_size / 2e6 / 60) + 10)          # 2 MB/s at worst, plus the page's own time
    r = subprocess.run([UPLOAD_PY, "-I", str(TOP / "simulation/mlip/orc/request_upload.py"), str(f), "--service",
                        service, "--timeout-min", str(mins)], capture_output=True, text=True)
    tail = (r.stdout + r.stderr).strip().splitlines()[-1:] or [""]
    print(f"  {service}: exit {r.returncode}; {tail[0][:160]}")
    return f"{service} ok" if r.returncode == 0 else f"{service} failed ({r.returncode})"


def copy(copies: Path, specs: list[str]) -> None:
    new = not copies.exists()
    with open(copies, "a", newline="") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(COLS)
        for spec in specs:
            path, _, src = spec.partition(":")
            f = Path(path)
            sha = sha256(f)
            side = f.with_name(f.name + ".sha256")
            if side.exists() and side.read_text().split()[0] != sha:
                raise SystemExit(f"{f.name}: sha256 differs from {side.name}")
            slot = slot_for(f.stat().st_size)
            enc = slot / (f.name + ".age")
            encrypt(f, enc)
            age_sha = sha256(enc)
            print(f"{f.name}: {f.stat().st_size:,} bytes, sha256 {sha[:16]}..., artifact orc-data-{slot.name[-2:]} "
                  f"({enc.stat().st_size:,} bytes encrypted)")
            box, od = upload(f, "box"), upload(f, "onedrive")
            w.writerow([f.name, f.stat().st_size, sha, src or sha, age_sha, box, od, RUN, f"orc-data-{slot.name[-2:]}"])
            fh.flush()


def records(copies: Path) -> None:
    orc = TOP / "twin/out/bench/orc"
    merged = TOP / "twin/orc/session-2026-12-29/copies-all.csv"
    lines = []
    for r in csv.DictReader(open(orc / "BUNDLES.csv")):
        m = re.search(r"run (\d+), (orc-data-\d+)", r["artifact"])
        lines.append([r["bundle"], r["bytes"], r["sha256"], r["fetched_targz_sha256"], r["age_sha256"],
                      "box ok" if r["box"] == "yes" else "box no", "onedrive ok" if r["onedrive"] == "yes" else "onedrive no",
                      m.group(1) if m else "", m.group(2) if m else ""])
    seen = {x[0] for x in lines}
    for r in csv.DictReader(open(copies)):
        if r["bundle"] in seen:      # a bundle copied again: the newest line wins
            lines = [x for x in lines if x[0] != r["bundle"]]
        lines.append([r[c] for c in COLS])
        seen.add(r["bundle"])
    with open(merged, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(COLS)
        w.writerows(lines)
    subprocess.run([sys.executable, str(TOP / "twin/orc/records.py"), str(merged), str(TOP), "orc-data-01", RUN],
                   check=True)
    for s in sorted(OUTBOX.glob("slot-*")):
        if any(s.glob("*.tar.zst.age")):
            encrypt(orc / "MANIFEST.csv", s / "MANIFEST.csv.age")
            print(f"{s.name}: {len(list(s.glob('*.tar.zst.age')))} bundle(s) and MANIFEST.csv.age "
                  f"(MANIFEST.csv sha256 {sha256(orc / 'MANIFEST.csv')})")


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("copy", "records"):
        raise SystemExit(__doc__)
    if sys.argv[1] == "copy":
        copy(Path(sys.argv[2]), sys.argv[3:])
    else:
        records(Path(sys.argv[2]))
