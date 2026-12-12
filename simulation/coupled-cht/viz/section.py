#!/usr/bin/env python3
"""Cut a converged CHT case at y = 0 (the plane through the gas inlet, the coupon and the exhaust): every region's
cells within a thin slab, with their temperatures, and the gas velocity, for the section figures and clips.

    python viz/section.py byua_950_coarse_bare [--time 3000] [--slab 1.5]

Writes out/viz/<case>_section.npz: for each region, x, y, z (mm) and T (C) of the cells whose centers lie within
--slab mm of y = 0; for the gas also u, w (m/s). The figures sample it at y = 0 by the nearest cell center (3D), so
each pixel shows the cell it falls in, nearly. Cell centers come from OpenFOAM's writeCellCentres (one container
call for all regions).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "cht"))
from case import RUNS, docker  # noqa: E402
from post import _parse_list, latest_time  # noqa: E402


def regions(case: Path):
    return sorted(d.name for d in (case / "constant").iterdir() if (d / "polyMesh").is_dir())


def internal(path: Path, vec=False):
    txt = path.read_text()
    i = txt.index("internalField")
    line = txt[i: txt.index("\n", i)]
    if "nonuniform" not in line:
        return None
    return _parse_list(txt, i, vec=vec)


def cut(case_name: str, t: str | None = None, slab=7.0, out: Path | None = None):
    case = RUNS / case_name
    t = t or latest_time(case)
    regs = regions(case)
    need = [r for r in regs if not (case / t / r / "C").exists()]
    if need:
        loop = "; ".join(f"postProcess -func writeCellCentres -region {r} -time {t} > log.cc_{r} 2>&1" for r in need)
        docker(case, loop, "log.cc_loop", check=False)
    data, info = {}, {}
    for r in regs:
        cf = case / t / r / "C"
        if not cf.exists():
            continue
        C = internal(cf, vec=True) * 1e3
        T = internal(case / t / r / "T")
        if T is None:
            T = np.full(len(C), float((case / t / r / "T").read_text().split("internalField")[1].split(";")[0].split()[-1]))
        m = np.abs(C[:, 1]) <= slab
        data[f"{r}_x"], data[f"{r}_y"], data[f"{r}_z"], data[f"{r}_T"] = C[m, 0], C[m, 1], C[m, 2], T[m] - 273.15
        if r == "gas" and (case / t / r / "U").exists():
            U = internal(case / t / r / "U", vec=True)
            data["gas_u"], data["gas_w"] = U[m, 0], U[m, 2]
        info[r] = int(m.sum())
    out = out or ROOT / "out" / "viz"
    out.mkdir(parents=True, exist_ok=True)
    f = out / f"{case_name}_section.npz"
    np.savez_compressed(f, **{k: v.astype(np.float32) for k, v in data.items()},
                        meta=json.dumps(dict(case=case_name, time=t, slab_mm=slab, cells=info)))
    return f, info


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("case")
    ap.add_argument("--time", default=None)
    ap.add_argument("--slab", type=float, default=7.0)
    a = ap.parse_args()
    f, info = cut(a.case, a.time, a.slab)
    print(f, json.dumps(info))
