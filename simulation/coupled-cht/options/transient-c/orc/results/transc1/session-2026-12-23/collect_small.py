#!/usr/bin/env python3
"""Gather transc1's small files (the brief's step 5) for the repo, on ORC, read-only on their sources.

Issue 84's ORC session 51214969545 (2026-12-23). The brief's step 5 copies into the repo only each case's post.json,
the per-window CSVs (out/coupled/), the stress and unload JSONs and the preCICE convergence logs. run 11's pack.py
commits only records (PROVENANCE.json, segments, env locks), so these come separately:

- out/{coupled,stress,unload}/orc_*: the post steps' outputs, written by tc.sbatch into session 84-49981721876's
  worktree (D-transient/repo, in home), which is not in any bundle; the .meta copies lack the stress JSONs, since
  `cp -f out/{coupled,unload,stress}/<name>*` will not overwrite the coupled <name>.json it has just created with the
  stress one of the same name. For the 8 runs that stopped before their post step, this session's post job
  (array 16646417, shadow campaign transc1partial) wrote them into this session's worktree.
- cases/<case>/post.json: each .meta's post.json (or the partial post's), and cases/<case>/precice/: the preCICE
  iteration and convergence logs from the case's solid/ and fluid/ (in the bundles too).

Copies into A-transc1/small/transc1, scrubs them with run 11's provenance.py, scans them, and writes
SMALL_MANIFEST.csv (origin relative to ~/cnt_hpc/runs, bytes and sha256 of the original and of the copy).
"""
from __future__ import annotations

import csv
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

H = Path.home()
RUNS = H / "cnt_hpc/runs"
A = RUNS / "84-51214969545/A-transc1"
OLD = RUNS / "84-49981721876/D-transient"
C = OLD / "work/campaigns/transc1"
P = A / "work/campaigns/transc1partial"
OO = OLD / "repo/simulation/coupled-cht/options/transient-c/out"
SO = A / "repo/simulation/coupled-cht/options/transient-c/out"
ONEWAY = "--oneway" in sys.argv     # the one-way runs' post step (array 16646567), into small/transc1_ow
D = A / ("small/transc1_ow" if ONEWAY else "small/transc1")
T = A / "run11/provenance.py"
PARTIAL = ["orc_tc_heatup_center", "orc_tc_heatup_low", "orc_tc_heatup_high725", "orc_tc_heatup_high775",
           "orc_tc_load_center_w1", "orc_tc_load_center_w4", "orc_tc_load_center_explicit",
           "orc_tc_s_pre_center_medium"]
OW = [f"orc_tc_load_{p}_ow_{m}" for p in ("center", "low", "high725", "high775") for m in ("frozen", "radiation")]
PRECICE = ["solid/precice-Solid-iterations.log", "solid/precice-Solid-convergence.log",
           "fluid/precice-Fluid-iterations.log", "fluid/precice-Fluid-convergence.log"]


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def origin(p: Path) -> str:
    """The source's path below ~/cnt_hpc/runs (resolving the work link's scratch target back to it)."""
    try:
        return "runs/" + p.relative_to(RUNS).as_posix()
    except ValueError:
        return p.name


rows: list[dict] = []


def add(src: Path, rel: str) -> None:
    dst = D / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    rows.append({"file": rel, "origin": origin(src), "bytes": src.stat().st_size, "sha256_original": sha(src)})


def main() -> int:
    if D.exists() and any(D.iterdir()):
        print(f"{D.name} is not empty; give it a new name")
        return 2
    D.mkdir(parents=True, exist_ok=True)
    if ONEWAY:
        for name in OW:
            for f in sorted((SO / "coupled").glob(f"{name}*")):
                add(f, f"out/coupled/{f.name}")
            add(P / f"{name}.post/post.json", f"cases/{name}/post.json")
        return finish(len(OW))
    for sub in ("coupled", "stress", "unload"):
        for f in sorted((OO / sub).glob("orc_*")):
            add(f, f"out/{sub}/{f.name}")
    for name in PARTIAL:
        for sub in ("coupled", "stress"):
            for f in sorted((SO / sub).glob(f"{name}*")):
                stem = f.name[len(name):]
                # only this case's own files (orc_tc_load_center_w1 is not a prefix of another case's files)
                if stem.startswith((".", "_gasq")) and not (D / f"out/{sub}/{f.name}").exists():
                    add(f, f"out/{sub}/{f.name}")
    cases = sorted(d for d in C.iterdir() if d.is_dir() and not d.is_symlink() and (d / "run.json").exists())
    for d in cases:
        meta = C / f"{d.name}.meta"
        post = P / f"{d.name}.post/post.json" if d.name in PARTIAL else meta / "post.json"
        if post.exists() and post.stat().st_size:
            add(post, f"cases/{d.name}/post.json")
        for rel in PRECICE:
            if (d / rel).is_file():
                add(d / rel, f"cases/{d.name}/precice/{Path(rel).name}")
    return finish(len(cases))


def finish(ncases: int) -> int:
    scrub = subprocess.run([sys.executable, str(T), "scrub", str(D)], capture_output=True, text=True)
    scan = subprocess.run([sys.executable, str(T), "scan", str(D)], capture_output=True, text=True)
    for r in rows:
        p = D / r["file"]
        r["sha256_copy"] = sha(p)
        r["scrubbed"] = "yes" if r["sha256_copy"] != r["sha256_original"] else ""
    with (D / "SMALL_MANIFEST.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, ["file", "origin", "bytes", "sha256_original", "sha256_copy", "scrubbed"])
        w.writeheader()
        w.writerows(rows)
    n_scrub = sum(1 for r in rows if r["scrubbed"])
    print(f"{len(rows)} files, {sum(r['bytes'] for r in rows) / 1e6:.1f} MB, {ncases} case folders, "
          f"{n_scrub} scrubbed; {scrub.stdout.strip()}; {scan.stdout.strip().splitlines()[-1]}")
    return scan.returncode


if __name__ == "__main__":
    sys.exit(main())
