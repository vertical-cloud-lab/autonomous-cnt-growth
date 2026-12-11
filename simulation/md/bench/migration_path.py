#!/usr/bin/env python3
"""C migration path in bcc Fe, octahedral -> tetrahedral -> octahedral (run 8).

The C atom is pinned at points on the straight O-T line (a symmetry line, so the forces across it
vanish and the pinned relaxation follows the minimum-energy path), and the Fe atom farthest from it
is pinned too. Without that second pin the whole Fe lattice slides under the pinned C during the
relaxation and every point relaxes to the nearest local minimum (the first pass, extra_checks.py,
reported 0.394 eV for this reason). 4x4x4 (128 Fe) and 5x5x5 (250 Fe) cells check the cell size.

    python migration_path.py --ffield PATH --label NAME --a0 A --out out/NAME_migration.json
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
from ase.build import bulk
from ase.spacegroup import crystal

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lmp_reax import run  # noqa: E402
from screen_ffields import ffield_elements  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ffield", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--a0", type=float, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--sizes", default="4,5")
    a = ap.parse_args()
    t0 = time.time()
    ff = str(Path(a.ffield).resolve())
    els = [e for e in ("C", "H", "Fe") if e in ffield_elements(ff)]
    g = crystal(["C", "C"], basis=[(0, 0, 0.25), (1 / 3, 2 / 3, 0.25)], spacegroup=194,
                cellpar=[2.464, 2.464, 6.711, 90, 90, 120]).repeat((4, 4, 2))
    egr = run(g, ff, els, relax="aniso")["E"] / len(g)
    res = {"label": a.label, "ffield": ff, "a0": a.a0, "E_graphite_per_atom_eV": egr, "cells": {}}
    ys = [0.5, 0.46875, 0.4375, 0.40625, 0.375, 0.34375, 0.3125, 0.28125, 0.25]
    for n in [int(s) for s in a.sizes.split(",")]:
        perf = bulk("Fe", "bcc", a=a.a0, cubic=True).repeat((n, n, n))
        ep = run(perf, ff, els, relax="pos")["E"]
        L = n * a.a0
        path = []
        for y in ys:
            at = perf.copy()
            at.append("C")
            c = (np.array([0.5, y, 0.0]) + n // 2) * a.a0
            at.positions[-1] = c
            d = perf.positions - c
            d -= L * np.round(d / L)
            far = int(np.argmax(np.linalg.norm(d, axis=1))) + 1  # 1-based id
            r = run(at, ff, els, relax="pos", fixed_ids=[far, len(at)])
            path.append({"y_frac": y, "dist_from_O_A": (0.5 - y) * a.a0, "E_vs_graphite_eV": r["E"] - ep - egr * 1})
            print(n, y, round(path[-1]["E_vs_graphite_eV"], 4), flush=True)
        e0 = path[0]["E_vs_graphite_eV"]
        for p in path:
            p["dE_eV"] = p["E_vs_graphite_eV"] - e0
        imax = int(np.argmax([p["dE_eV"] for p in path]))
        res["cells"][f"{n}x{n}x{n}"] = {"n_fe": len(perf), "path": path,
                                        "barrier_eV": path[imax]["dE_eV"], "saddle_y_frac": path[imax]["y_frac"],
                                        "E_T_minus_E_O_eV": path[-1]["dE_eV"]}
        Path(a.out).write_text(json.dumps(res, indent=1, default=float) + "\n")
    res["wall_s"] = round(time.time() - t0, 1)
    Path(a.out).write_text(json.dumps(res, indent=1, default=float) + "\n")
    for k, v in res["cells"].items():
        print(a.label, k, "barrier", round(v["barrier_eV"], 3), "at y", v["saddle_y_frac"], "T-O", round(v["E_T_minus_E_O_eV"], 3))


if __name__ == "__main__":
    main()
