#!/usr/bin/env python3
"""Uncertainty sweep of the braced and anchored bench (R0), Run 4.

    /tmp/sv/bin/python simulation/structural/study_recommended.py   # writes out/study_recommended.{json,md}

study.py part 1 swept the uncertain inputs on the bench as designed. This repeats the sweep on R0 (diagonals D1,
floor anchors, gas panel knees, stand rails), adding the inputs that only the braced bench has: the stiffness of
the braces' bolted ends and the anchors' rotational stiffness (both agent-proposed). R0 is the recommended bench
without the pump mounts and the pedestal post, which do not change these numbers (study.md part 2) but would put
the pump's own 4 to 10 Hz modes first in the list. Same outputs and mesh as study.py. Simulation, not measured.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "fe"))
import study  # noqa: E402

R0 = study.R0
SWEEP = [
    ("R0 nominal", {}, "study.R0 at h = 30"),
    ("joint 0.5 kN m/rad", dict(k_joint=0.5e3), "findings_A 4.2: low end"),
    ("joint 20 kN m/rad", dict(k_joint=2.0e4), "findings_A 4.2: high end"),
    ("joint rigid", dict(k_joint=1.0e7, k_joint_other=1.0), "bound"),
    ("joint translation 5e6", dict(k_joint_t=5e6), "agent-proposed bound"),
    ("brace ends 5e6 N/m", dict(k_brace_end=5e6), "agent-proposed bound (nominal 2e7: two M6 screws per end in T-nuts)"),
    ("brace ends 1e8 N/m", dict(k_brace_end=1e8), "agent-proposed bound"),
    ("anchor rotation 5e3 N m/rad", dict(k_anchor_rot=5e3), "agent-proposed bound (nominal 2e4: base plate on two anchors)"),
    ("anchor rotation 1e5 N m/rad", dict(k_anchor_rot=1e5), "agent-proposed bound"),
    ("bearing 2e7", dict(k_bear=2e7), "agent-proposed bound"),
    ("plates composite", dict(conn="composite"), "bound"),
    ("furnace 18 kg", dict(furnace_scale=18.0 / 35.0), "repo part.yaml (S50-LVT manual) instead of MTI's 35 kg"),
]


def main():
    t0 = time.time()
    rows = []
    for name, kw, basis in SWEEP:
        r = study.one(name, dict(R0, **kw), basis)
        r["sweep_overrides"] = {k: v for k, v in kw.items()}
        rows.append(r)
        print(name, r["f_hz"][:3], round(150.0 / r["H2_gate_dy_mm"]), round(r["C1_bore_minus_seal_mm"][1], 3), flush=True)
    meta = dict(script="study_recommended.py", base=dict((k, list(v) if isinstance(v, tuple) else v) for k, v in R0.items()),
                mesh_h_mm=study.H, run_s=round(time.time() - t0, 1))
    (HERE / "out" / "study_recommended.json").write_text(json.dumps(dict(meta=meta, rows=rows), indent=1, default=float))
    kg = [150.0 / r["H2_gate_dy_mm"] for r in rows]
    tube = [abs(r["C1_bore_minus_seal_mm"][1]) for r in rows]
    f1 = [r["f_hz"][0] for r in rows]
    L = ["# Uncertainty sweep of the braced and anchored bench R0 (study_recommended.py)", "",
         "Simulation, not measured. R0 = diagonals D1, floor anchors, gas panel knees, 30 x 60 rails under the cell "
         f"stands; one input changed at a time; plate mesh h = {study.H:g} mm.", ""]
    L += study.table(rows, "Sweep")[2:] + [""]
    L += [f"Range over the sweep: first mode {min(f1):.1f} to {max(f1):.1f} Hz; gate face {min(kg):.0f} to {max(kg):.0f} "
          f"N/mm; cell against the furnace bore under 500 N {min(tube):.3f} to {max(tube):.3f} mm (clearance 0.5 mm).", "",
          "Bases of the bounds:", ""] + [f"- {r['name']}: {r['basis']}" for r in rows]
    L += ["", f"Run time {meta['run_s']:.0f} s."]
    (HERE / "out" / "study_recommended.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
