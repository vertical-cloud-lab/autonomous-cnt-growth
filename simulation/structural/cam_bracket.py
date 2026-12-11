#!/usr/bin/env python3
"""How stiff the bracket must be that carries the camera from the cell (Run 4).

    /tmp/sv/bin/python simulation/structural/cam_bracket.py     # writes out/cam_bracket.{json,md}

vib.py's "carried by the cell" cases tie the camera shelf rigidly to the cell: an upper bound on the benefit. A real
bracket (for example two 30 mm rails cantilevered about 150 mm from the cell stands, carrying the camera shelf,
the Ø1 in. pedestal post and the camera train, about 2.7 kg) is a spring. This sweeps it as one 6-DOF spring
between the cell and the shelf's center (bench_model.BenchParams.cam_bracket_k), from soft to stiff, and reports
the bracket's own mode and the image motion in height and along X. Bounds agent-proposed: two 30 mm rails as
150 mm cantilevers give about 3e6 N/m sideways (2 x 3 E I / L^3); rotation 1e4 N m/rad. Simulation, not measured.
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
from modes import analyze  # noqa: E402
import vib  # noqa: E402

BRACKETS = [("rigid", ()), ("soft: 1e6 N/m, 3e3 N m/rad", (1e6, 3e3)), ("nominal: 3e6 N/m, 1e4 N m/rad", (3e6, 1e4)),
            ("stiff: 1e7 N/m, 3e4 N m/rad", (1e7, 3e4))]
BENCHES = [("as designed bench", dict(camera_post="pedestal", camera_mount="cell")),
           ("recommended bench", dict(vib.REC, camera_mount="cell"))]
FLOORS = ("A: upper floor, VC-A envelope", "C: slab on grade, VC-D")
ZETAS = (0.02, 0.005)


def main():
    t0 = time.time()
    rows = []
    for bname, kw in BENCHES:
        for kname, k in BRACKETS:
            p = BenchParams(h=30.0, cam_bracket_k=k, **kw)
            m, info = build(p)
            f, Phi, mrows, _ = analyze(m, info, n=60)
            cam = [r for r in mrows if r["energy"].get("camera", 0.0) > 0.3]
            f_cam = round(float(cam[0]["f_hz"]), 1) if cam else None
            S = vib.modal_setup(m, n_modes=80)
            pts = vib.point_set(info)
            res = {}
            for fl in FLOORS:
                fq, Sa = vib.band_psd(vib.FC, vib.FLOORS[fl])
                for z in ZETAS:
                    worst = {"image_z": 0.0, "image_x": 0.0}
                    for ax in range(3):
                        rms, _ = vib.base_response(m, info, S, ax, z, fq, Sa, pts)
                        for kk in worst:
                            worst[kk] = max(worst[kk], rms[kk])
                    res[f"{fl} | {z}"] = {kk: v * 1e6 for kk, v in worst.items()}
            rows.append(dict(bench=bname, bracket=kname, k=list(k), first_camera_mode_hz=f_cam, image_um=res))
            a = res[f"{FLOORS[0]} | 0.02"]
            print(bname, kname, f_cam, round(a["image_z"], 3), round(a["image_x"], 3), flush=True)
    out = dict(script="cam_bracket.py", rows=rows, run_s=round(time.time() - t0, 1))
    (HERE / "out" / "cam_bracket.json").write_text(json.dumps(out, indent=1))
    L = ["# Stiffness of the bracket that carries the camera from the cell (cam_bracket.py)", "",
         "Simulation, not measured. Image motion (um RMS, worst floor axis) in height (Z) and along the other image "
         "axis (X); 2 % damping, 0.5 % in parentheses. First camera mode: the lowest mode with at least 30 % of its "
         "kinetic energy in the camera train.", "",
         "| Bench | Bracket | First camera mode (Hz) | VC-A, Z | VC-A, X | VC-D, Z | VC-D, X |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        g = lambda fl, kk: f"{r['image_um'][f'{fl} | 0.02'][kk]:.2f} ({r['image_um'][f'{fl} | 0.005'][kk]:.2f})"
        L.append(f"| {r['bench']} | {r['bracket']} | {r['first_camera_mode_hz']} | {g(FLOORS[0], 'image_z')} | "
                 f"{g(FLOORS[0], 'image_x')} | {g(FLOORS[1], 'image_z')} | {g(FLOORS[1], 'image_x')} |")
    L += ["", f"Run time {out['run_s']} s."]
    (HERE / "out" / "cam_bracket.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
