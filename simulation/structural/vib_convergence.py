#!/usr/bin/env python3
"""Convergence of vib.py's floor response in the number of modes and the frequency grid (Run 4).

    /tmp/sv/bin/python simulation/structural/vib_convergence.py     # writes out/vib_convergence.{json,md}

The deciding outputs (image motion along Z and X, top port vertical acceleration) for the bench as designed and
the recommended bench, VC-A floor, 0.5 % damping (the sharpest peaks, so the hardest case for the grid), with
40, 60, 80 and 120 modes (each plus the static correction) and with the frequency grid at 3000 (vib.py) and 12000
points. Simulation, not measured.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "fe"))
from bench_model import build, BenchParams  # noqa: E402
import vib  # noqa: E402

FLOOR = "A: upper floor, VC-A envelope"
ZETA = 0.005
KEYS = ("image_z", "image_x", "acc:top_port_z")


def fine_psd(n):
    f = np.geomspace(0.9, 112.0, n)
    S = np.zeros_like(f)
    for c, v in zip(vib.FC, vib.FLOORS[FLOOR]):
        lo, hi = c * 2 ** (-1 / 6), c * 2 ** (1 / 6)
        S[(f >= lo) & (f < hi)] = (2 * np.pi * c * v * 1e-6) ** 2 / (hi - lo)
    return f, S


def worst(m, info, S, f, Sa):
    pts = vib.point_set(info)
    best = {k: 0.0 for k in KEYS}
    for ax in range(3):
        rms, _ = vib.base_response(m, info, S, ax, ZETA, f, Sa, pts)
        for k in KEYS:
            best[k] = max(best[k], rms[k])
    return best


def main():
    t0 = time.time()
    out = dict(script="vib_convergence.py", floor=FLOOR, zeta=ZETA, rows=[])
    for cname, kw in (("as designed", {}), ("recommended", vib.REC)):
        m, info = build(BenchParams(h=30.0, **kw))
        for nm in (40, 60, 80, 120):
            S = vib.modal_setup(m, n_modes=nm)
            for npts in ((3000, 12000) if nm == 80 else (3000,)):
                f, Sa = fine_psd(npts)
                r = worst(m, info, S, f, Sa)
                out["rows"].append(dict(case=cname, n_modes=nm, f_top_mode_hz=float(np.sqrt(S["w2"][-1]) / (2 * np.pi)),
                                        grid=npts, image_z_um=r["image_z"] * 1e6, image_x_um=r["image_x"] * 1e6,
                                        top_port_z_mm_s2=r["acc:top_port_z"] * 1e3))
                print(out["rows"][-1], flush=True)
    for cname in ("as designed", "recommended"):
        ref = next(r for r in out["rows"] if r["case"] == cname and r["n_modes"] == 120)
        for r in out["rows"]:
            if r["case"] == cname:
                r["max_change_vs_120_modes_pct"] = max(abs(r[k] / ref[k] - 1) * 100
                                                       for k in ("image_z_um", "image_x_um", "top_port_z_mm_s2"))
    out["run_s"] = round(time.time() - t0, 1)
    (HERE / "out" / "vib_convergence.json").write_text(json.dumps(out, indent=1))
    L = ["# Convergence of the floor response in modes and frequency grid (vib_convergence.py)", "",
         f"Simulation. {FLOOR}, damping {ZETA}, worst of the three floor axes. vib.py uses 80 modes and 3000 points.",
         "", "| Bench | Modes (highest, Hz) | Grid points | Image Z (um) | Image X (um) | Top port Z (mm/s2) | "
         "Largest change against 120 modes (%) |", "|---|---|---|---|---|---|---|"]
    for r in out["rows"]:
        L.append(f"| {r['case']} | {r['n_modes']} ({r['f_top_mode_hz']:.0f}) | {r['grid']} | {r['image_z_um']:.3f} | "
                 f"{r['image_x_um']:.3f} | {r['top_port_z_mm_s2']:.2f} | {r['max_change_vs_120_modes_pct']:.2f} |")
    L += ["", f"Run time {out['run_s']} s."]
    (HERE / "out" / "vib_convergence.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
