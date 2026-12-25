#!/usr/bin/env python3
"""Pack the raw decision logs of the issue 72 fix runs (2026-12-25) for a GitHub pre-release asset, kept out of git.

    python twin/out/checks/acqopt/pack_logs.py DECLOG_ROOT OUT_DIR [--rows GRID_DIR ...]

DECLOG_ROOT holds one folder per run set (grid_truth2, grid_virtual, fac_*), each with one folder per campaign
(twin/acqopt.py ``DecisionLog``: d<k>.npz per decision with the candidates, their acquisition values, the starts,
every optimizer evaluation and the picks; decisions.jsonl with seeds, values, iterations, statuses and CPU seconds;
model_d<k>.pt, the fitted model's state every TWIN_DECISION_LOG_MODEL_EVERY decisions). ``--rows`` adds the
campaigns' own row files (one JSON per campaign). Writes OUT_DIR/<name>.tar.zst (zstd -19, at most about 5 GB a
bundle) and OUT_DIR/LOGS_MANIFEST.csv: every file in the bundle with its size and sha256 (of the plain file), and the
bundle's own sha256. Nothing is uploaded here; the upload command is printed.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import os
import subprocess
import sys
from pathlib import Path


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("declog_root")
    ap.add_argument("out_dir")
    ap.add_argument("--rows", nargs="*", default=[])
    ap.add_argument("--name", default="twin-fix-decision-logs-2026-12-25")
    a = ap.parse_args(argv)
    root = Path(a.declog_root).resolve()
    out = Path(a.out_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    stage = out / a.name
    stage.mkdir(exist_ok=True)
    for src, dst in [(root, stage / "declog")] + [(Path(g).resolve(), stage / f"rows_{Path(g).name}")
                                                 for g in a.rows]:
        if dst.is_symlink():
            dst.unlink()
        dst.symlink_to(src)
    files = []
    for dirpath, _, names in sorted(os.walk(stage, followlinks=True)):
        for nm in sorted(names):
            p = Path(dirpath) / nm
            q = p.resolve()
            if q.is_file():
                files.append((str(p.relative_to(out)), q.stat().st_size, sha256(q)))
    man = out / "LOGS_MANIFEST.csv"
    with open(man, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["path", "bytes", "sha256"])
        w.writerows(files)
    tarball = out / f"{a.name}.tar.zst"
    subprocess.run(["tar", "--dereference", "-I", "zstd -19 -T0", "-cf", str(tarball), "-C", str(out), a.name,
                    "LOGS_MANIFEST.csv"], check=True)
    tsum = sha256(tarball)
    with open(man, "a", newline="") as f:
        csv.writer(f).writerow([tarball.name, tarball.stat().st_size, tsum])
    total = sum(s for _, s, _ in files)
    print(f"{len(files)} files, {total / 1e6:.1f} MB plain; {tarball.name}: {tarball.stat().st_size / 1e6:.1f} MB, "
          f"sha256 {tsum}")
    print(f"upload: GH_TOKEN=$(cat /tmp/.ghtok) gh release create {a.name} --prerelease --target <commit> "
          f"--title '...' --notes-file <notes> {tarball} {man}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
