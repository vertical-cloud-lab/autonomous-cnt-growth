"""MANIFEST.csv for the twin report: every file under twin/report/out with its size and sha256, the code that made
it, and where each copy lives (the provenance skill's rule: a result is kept when a copy with a matching sha256 is
somewhere named here).

    python twin/report/manifest.py --youtube <video id>      # writes twin/report/MANIFEST.csv
"""
from __future__ import annotations

import argparse
import csv
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "out"

# The stand-in grids, each run from a frozen worktree at one commit (so a merge during a run never changed its code)
GRIDS = {
    "auto": ("grid 1", "ccf54a7", "36954f0eb06b5ad2fa87193dda1207dcf754a6e3b4424d6a64b4bb3b2713c7d0",
             "standin.py --arms auto --seeds 0-15 --years 10 --workers 3"),
    "conv": ("grid 2", "d75bd2a", "d702bc8f742b338d8894f2d1448d36db8e9a165a3349ce6574a4f6e623b34998",
             "standin.py --arms conv --seeds 0-15 --years 10 --workers 4"),
    "auto_ofat": ("grid 4", "fe67d06", "62f032db8de5eb4be8fb4db94172061e8dbe3b75e2fa2fbf14eda0a0c52630b5",
                  "standin.py --arms auto_ofat --seeds 0-15 --years 5 --workers 4"),   # rerun: the sweeps' replicate fix
    "conv_bo": ("grid 2", "d75bd2a", "d702bc8f742b338d8894f2d1448d36db8e9a165a3349ce6574a4f6e623b34998",
                "standin.py --arms auto_ofat,conv_bo --seeds 0-15 --years 5 --workers 4"),
    "conv_w": ("grid 3", "f128e7c", "028f5706caace88c60302e076ee10e39db107ca4157807b52e21ad282e0ab075",
               "standin.py --arms conv_w --seeds 0-15 --years 10 --workers 2"),
}


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def arm_of(name: str) -> str | None:
    for a in sorted(GRIDS, key=len, reverse=True):
        if name.startswith(a + "_y"):
            return a
    return None


def main(youtube: str | None = None, out_csv: Path = HERE / "MANIFEST.csv"):
    rows = []
    for p in sorted(OUT.rglob("*")):
        if not p.is_file() or p.name == "MANIFEST.json":     # the provenance skill's manifest lists these files
            continue
        rel = p.relative_to(ROOT).as_posix()
        a = arm_of(p.name)
        twin = "twin" in p.relative_to(OUT).parts[:1]          # out/twin/: child 5's twin engine, run here
        if twin and p.parent.name == "rows":
            made = ("python -m twin.bench ids <run ids> --slice child6 (child6b: sparse-GP seed 12; child6c: Sobol; "
                    "child6d to child6f: conventional+sparse_hybrid seeds 0 to 14), workers 1 to 3, portable pin, "
                    "GitHub runner")
            code = "claude/twin-repro db56787 (child 5's engine with children 1, 2 and 4's modules)"
        elif twin and p.name.startswith("diag_sparse"):
            seed, mode = p.stem.split("_")[2][1:], p.stem.rsplit("_", 1)[-1]
            made = (f"PYTHONHASHSEED=0 python twin/report/diag_sparse.py --repro <claude/twin-repro db56787> --mode {mode} "
                    f"--seed {seed} (a diagnostic of the sparse-GP cell's fits, not a result)")
            code = "this commit; claude/twin-repro db56787"
        elif twin and "diag_sweeps" in p.relative_to(OUT).parts:
            if p.parent.name == "fig":
                made = ("python twin/report/figures.py --summary out/twin/diag_sweeps/compare/summary.json "
                        "--fig out/twin/diag_sweeps/fig --diag-sweeps (a diagnostic, not a result)")
                code = "this commit"
            elif p.parent.name == "compare":
                made = ("python twin/report/compare.py --bench out/twin/diag_sweeps/rows.jsonl <the six row files> "
                        "(the tagged sweep rows first, so they replace the comparison's; a diagnostic, not a result)")
                code = "this commit; claude/twin-econ b96507d"
            else:
                made = ("PYTHONHASHSEED=0 python twin/report/diag_sweeps.py --repro <claude/twin-repro db56787> "
                        "--seeds 0-11 (child 4's sweeps with each sweep's runs found by a tag; a diagnostic, not a result)")
                code = "this commit; claude/twin-repro db56787"
        elif twin and p.parent.name == "whatif":
            made = ("PYTHONHASHSEED=0 python twin/report/whatif_remote_reset.py run --repro <claude/twin-repro db56787> "
                    "--seeds 0-11 --check 0 (a what-if: child 1's remote_reset on, the Sobol policy; not a result)")
            code = "this commit; claude/twin-repro db56787"
        elif twin and p.name.startswith("whatif_"):
            made = ("python twin/report/whatif_remote_reset.py summary --rows out/twin/whatif/remote_reset.jsonl "
                    "--baseline out/twin/rows/initial_twin.slice-child6c.jsonl (a what-if, not a result)")
            code = "this commit"
        elif twin and p.parent.name == "fig":
            made, code = ("python twin/report/figures.py --summary twin/report/out/twin/summary.json "
                          "--fig twin/report/out/twin/fig", "this commit")
        elif twin:
            made, code = ("python twin/report/compare.py --bench <the six row files> --drop proposed+conventional=... "
                          "(child 3's econ.annual via TWIN_ECON_ROOT)", "this commit; claude/twin-econ b96507d")
        elif a:
            grid, commit, code_sha, cmd = GRIDS[a]
            made = f"python twin/report/{cmd} ({grid}, GitHub runner, Python 3.12, torch CPU)"
            code = f"{commit}; twin/report/standin.py sha256 {code_sha}"
        elif p.parent.name == "fig":
            made, code = "python twin/report/figures.py", "this commit"
        elif p.name == "SOURCES.md":
            made, code = "written by hand (media tags: Simulation, Render)", "this commit"
        elif p.name == "youtube_description.txt":
            made, code = "written for the upload (cringe-filter, context any: 0 findings)", "this commit"
        elif p.parent.name == "anim":
            made, code = "python twin/report/animate.py", "this commit"
        elif p.name in ("summary.json", "tables.md", "headline.md"):
            made, code = ("python twin/report/compare.py (child 3's econ.annual via TWIN_ECON_ROOT)",
                          "this commit; claude/twin-econ b96507d")
        elif p.name.startswith("child5_initial"):
            made, code = ("python twin/report/child5_initial.py --rows initial.jsonl --code 2a6d898",
                          "this commit; claude/twin-repro 2a6d898 twin/out/bench/runs/initial.jsonl")
        elif p.parent.name == "twin_truth":
            made, code = ("python twin/report/furnace_ceiling_twin.py --seeds 16 (child 2's truth via TWIN_TRUTH_ROOT)",
                          "this commit; claude/twin-truth 787867a")
        elif p.name == "furnace_ceilings.json":
            made, code = "python twin/report/furnace_ceiling.py", "this commit"
        elif p.name == "furnace_max.json":
            made, code = "standin.furnace_max() (multi-start L-BFGS-B on the campaign run's truth)", "ccf54a7"
        else:
            made, code = "", ""
        where = "repo"
        if p.suffix == ".mp4" and youtube:
            where = f"repo; YouTube https://youtu.be/{youtube} (unlisted)"
        rows.append(dict(path=rel, bytes=p.stat().st_size, sha256=sha256(p), made_by=made, code=code, where=where))
    with out_csv.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{out_csv.relative_to(ROOT)}: {len(rows)} files, {sum(r['bytes'] for r in rows) / 1e6:.1f} MB")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--youtube", default=None)
    a = ap.parse_args()
    main(a.youtube)
