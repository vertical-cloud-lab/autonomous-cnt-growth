#!/usr/bin/env python3
"""Case lists for the option C sweep on ORC (options/sweep-c/orc/), in the parent campaigns' format (one JSON case per
line for the 3D lists, CSV chunks for the 1D grid):

- base_3d.jsonl: one reference case per mixture class (BYU recipe A, C2H4:H2 0.25 and 4, 60 % Ar, 60 % He), each
  at 750 C, 1,200 sccm, preheat 750 C, from a uniform start (3,000 iterations). Every grid case starts from its
  class's reference field.
- grid_3d.jsonl: doe/grid_3d.csv, 300 cases: growth set point 700 to 800 C (5) x flow 300 to 2,000 sccm (6) x
  preheat off or 750 C (2) x the 5 mixture classes, 2,000 iterations each from the class reference.
- mesh_3d.jsonl: the runner's 12 cases (doe/c3d_runner.csv) on the medium mesh (about 0.5 million cells, 3,000
  iterations from a uniform start): do the coarse-mesh corrections the sweep applies hold?
- grid_1d_NN.csv: doe/grid_1d.csv (10,800 cases: flow 6 x growth set point 5 x preheat 4 x C2H4:H2 6 x
  dilution 5 x water 3) in chunks of 1,350, for run1d.py.

    python options/sweep-c/orc/specs.py
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SW = HERE.parent
sys.path.insert(0, str(SW))
import common as C  # noqa: E402

CLASSES = {(1.4, 0.0, "Ar"): "A", (0.25, 0.0, "Ar"): "H2rich", (4.0, 0.0, "Ar"): "C2H4rich",
           (1.4, 0.6, "Ar"): "Ar60", (1.4, 0.6, "He"): "He60"}


def cls(r, d, i):
    return CLASSES[(float(r), float(d), i if float(d) > 0 else "Ar")]


def main():
    out = HERE / "specs"
    out.mkdir(exist_ok=True)
    base = {}
    for (r, d, i), k in CLASSES.items():
        c = dict(Q_sccm=1200.0, r=r, dil=d, inert=i, water_ppm=0.0, Tp_C=750.0, Tf_C=750.0)
        base[k] = dict(c, Tp_C="750.0", name=f"orc_base_{k}_" + C.label(c), iters=3000, init_from="")
    (out / "base_3d.jsonl").write_text("".join(json.dumps(v) + "\n" for v in base.values()))
    rows = []
    for r in csv.DictReader(open(SW / "doe" / "grid_3d.csv")):
        k = cls(r["r"], r["dil"], r["inert"])
        rows.append(dict(r, name="orc_" + r["name"], iters=2000, init_from=base[k]["name"]))
    (out / "grid_3d.jsonl").write_text("".join(json.dumps(v) + "\n" for v in rows))
    mesh = []
    for r in csv.DictReader(open(SW / "doe" / "c3d_runner.csv")):
        mesh.append(dict(r, name="orc_med_" + r["name"], mesh="c_medium", iters=3000, init_from=""))
    (out / "mesh_3d.jsonl").write_text("".join(json.dumps(v) + "\n" for v in mesh))
    g = list(csv.DictReader(open(SW / "doe" / "grid_1d.csv")))
    n = 1350
    for j in range(0, len(g), n):
        with open(out / f"grid_1d_{j // n:02d}.csv", "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(g[0].keys()))
            w.writeheader()
            w.writerows(g[j:j + n])
    print(f"base_3d {len(base)}, grid_3d {len(rows)}, mesh_3d {len(mesh)}, grid_1d {len(g)} in "
          f"{(len(g) + n - 1) // n} chunks")


if __name__ == "__main__":
    main()
