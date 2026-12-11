#!/usr/bin/env python3
"""How the C2H4 Thiele modulus grows as the forest fills (labeled "Simulation").

phi = H sqrt(<S_v k_s> / <D_eff>) (cvi_model.thiele: arithmetic mean of the reaction term, harmonic mean
of the diffusivity over the height), at the start and at half and 90 % of the time to seal. It is not
reported at the seal itself: as the top layer closes, its D_eff goes to zero and the harmonic mean takes
phi to infinity by construction. 900 and 850 C, 300 um and 2 mm forests, the three scenarios of
run_cases.py, central inputs.

    python thiele_history.py [--out out]

Writes out/thiele_history.json and out/thiele_history.md. Run time a few seconds.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

import cvi_model as cm
import params as P
import run_cases as rc

HERE = Path(__file__).resolve().parent
SCENS = ["hot-wall furnace (BYU-like)", "cold-wall, preheater on", "cold-wall, preheater off"]
FRACS = (0.0, 0.5, 0.9)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    a = ap.parse_args()
    t0 = time.time()
    rows = []
    for T in (900.0, 850.0):
        for H in (300e-6, 2000e-6):
            f = P.forest(H=H)
            for s in SCENS:
                p = rc.scenario_process(s, T)
                r = cm.simulate(f, p, replace(rc.numerics(t_end=12 * 3600.0, N=100, n_out=241), stop_at_seal=True))
                ts = r.t_seal
                if not np.isfinite(ts):
                    rows.append({"T_C": T, "H_um": H * 1e6, "scenario": s, "t_seal_min": None, "phi": None})
                    continue
                # second pass with outputs every 0.5 % of the time to seal, so the fractions are read closely
                r = cm.simulate(f, p, replace(rc.numerics(t_end=ts * 1.0001, N=100, n_out=201), stop_at_seal=True))
                idx = [int(np.argmin(np.abs(r.t - q * ts))) for q in FRACS]
                rows.append({"T_C": T, "H_um": H * 1e6, "scenario": s, "t_seal_min": ts / 60.0,
                             "phi": {f"{q:g}": float(r.phi[i]) for q, i in zip(FRACS, idx)}})
    out = {"what": "Simulation: C2H4 Thiele modulus of the forest column against the fraction of the time to seal",
           "rows": rows, "cpu_s": round(time.time() - t0, 1)}
    (a.out / "thiele_history.json").write_text(json.dumps(out, indent=1))
    md = ["# C2H4 Thiele modulus through the fill (simulation)", "",
          "phi = H sqrt(<S_v k_s> / <D_eff>) for C2H4, central inputs, REQ-312 recipe at 86 kPa; at 0, 50 and 90 % of "
          "the time to seal. Below about 1 the C2H4 deposit is reaction-limited (uniform); above it, diffusion-limited. "
          "No value at the seal itself: the closing top layer's D_eff goes to zero, so the harmonic mean sends phi to "
          "infinity by construction.", "",
          "| T (C) | forest | scenario | seal (min) | phi at 0 / 50 / 90 % |", "|---|---|---|---|---|"]
    for r_ in rows:
        ph = "not sealed" if r_["phi"] is None else " / ".join(f"{r_['phi'][f'{q:g}']:.2g}" for q in FRACS)
        ts = "-" if r_["t_seal_min"] is None else f"{r_['t_seal_min']:.0f}"
        md.append(f"| {r_['T_C']:.0f} | {r_['H_um']:.0f} µm | {r_['scenario']} | {ts} | {ph} |")
    md += ["", f"Run time {out['cpu_s']} s. Command: `python thiele_history.py`."]
    (a.out / "thiele_history.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main())
