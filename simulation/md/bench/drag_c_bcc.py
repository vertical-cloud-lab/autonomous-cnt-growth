#!/usr/bin/env python3
"""C hop between two neighboring minima in bcc Fe by a straight-line drag (run 8).

In Islam 2016 the octahedral site is unstable: C relaxes about 0.29 A off center
(migration_path.py). This script relaxes C at two such off-center minima on either side of the
tetrahedral site, (1/2, 1/2, 0)a + (-d, -d, 0) and (1/2, 0, 0)a + (0, d, d), then pins C at points on
the straight line between them and relaxes every Fe atom except the one farthest from the path
(which stops the lattice from sliding). The highest point is an upper bound on the hop barrier: the
minimum-energy path can bend away from the line, the drag cannot. migration_path.py's pinned
octahedral-tetrahedral path gives the companion number. (An ASE NEB through LAMMPSlib, neb_c_bcc.py,
did not converge on the runner: its images left the path.)

    python drag_c_bcc.py --ffield PATH --a0 A --out out/islam2016_drag.json [--n 4] [--points 13]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
from ase.build import bulk

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lmp_reax import run  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ffield", required=True)
    ap.add_argument("--a0", type=float, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=4)
    ap.add_argument("--points", type=int, default=13)
    ap.add_argument("--d", type=float, default=0.29)
    a = ap.parse_args()
    t0 = time.time()
    ff = str(Path(a.ffield).resolve())
    els = ["C", "H", "Fe"]
    perf = bulk("Fe", "bcc", a=a.a0, cubic=True).repeat((a.n, a.n, a.n))
    c0 = (a.n // 2) * a.a0
    L = a.n * a.a0
    mid = np.array([0.5, 0.25, 0.0]) * a.a0 + c0
    dd = perf.positions - mid
    dd -= L * np.round(dd / L)
    far = int(np.argmax(np.linalg.norm(dd, axis=1))) + 1  # 1-based id
    ends = []
    for site, disp in ((np.array([0.5, 0.5, 0.0]), np.array([-a.d, -a.d, 0.0])),
                       (np.array([0.5, 0.0, 0.0]), np.array([0.0, a.d, a.d]))):
        at = perf.copy()
        at.append("C")
        at.positions[-1] = site * a.a0 + c0 + disp
        r = run(at, ff, els, relax="pos", fixed_ids=[far], return_atoms=True)
        rel = at.copy()
        x = np.array(r["x"])
        x += L * np.round((at.positions - x) / L)  # undo any wrapping, so positions stay next to the input's
        rel.positions = x
        r["atoms"] = rel
        ends.append(r)
        print("end", round(r["E"], 4), np.round(rel.positions[-1], 3), flush=True)
    p1, p2 = ends[0]["atoms"].positions[-1], ends[1]["atoms"].positions[-1]
    e0 = min(ends[0]["E"], ends[1]["E"])
    prof = []
    for s in np.linspace(0.0, 1.0, a.points):
        at = ends[0]["atoms"].copy() if s <= 0.5 else ends[1]["atoms"].copy()
        at.positions[-1] = p1 + s * (p2 - p1)
        r = run(at, ff, els, relax="pos", fixed_ids=[far, len(at)])
        prof.append({"s": float(s), "C_A": (p1 + s * (p2 - p1)).tolist(), "E_rel_eV": r["E"] - e0})
        print("s", round(s, 3), round(r["E"] - e0, 4), flush=True)
    i = int(np.argmax([p["E_rel_eV"] for p in prof]))
    res = {"ffield": ff, "a0": a.a0, "cell": f"{a.n}x{a.n}x{a.n}", "method": "straight-line drag, C pinned, far Fe pinned",
           "end_positions_A": [p1.tolist(), p2.tolist()], "end_energy_difference_eV": ends[1]["E"] - ends[0]["E"],
           "hop_length_A": float(np.linalg.norm(p2 - p1)), "profile": prof,
           "barrier_upper_bound_eV": prof[i]["E_rel_eV"], "saddle_s": prof[i]["s"], "wall_s": round(time.time() - t0, 1)}
    Path(a.out).write_text(json.dumps(res, indent=1) + "\n")
    print("upper bound", round(res["barrier_upper_bound_eV"], 3), "at s", res["saddle_s"])


if __name__ == "__main__":
    main()
