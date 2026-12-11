#!/usr/bin/env python3
"""What the in-situ mechanical probe at the top port feels from floor vibration (Run 4).

    /tmp/sv/bin/python simulation/structural/probe_vibration.py     # writes out/probe_vibration.{json,md}

Question: does floor vibration, passed through the bench, put an inertial force on the in-situ probe's load cell
that matters against REQ-501's 0.05 mN resolution, and how much of it is left after a low-pass filter suited to a
quasi-static hold? A probe hung from the cell's top port reads m a (m: the moving mass below its load cell; a:
the top port's absolute acceleration along the probe's axis, vertical). The probe's own internal modes are not
modeled: it is taken as rigid on the port, which holds below its first internal mode.

Floor spectra and damping as in vib.py (one-third-octave velocity spectra from 1 to 100 Hz, applied along X, Y and
Z separately and summed as uncorrelated). Results per 10 g of moving mass (agent-proposed reference: the probe's
quartz pushrod, tip and adapter below the load cell; scale linearly). Simulation, not measured.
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

M_REF = 0.010                      # kg of moving mass below the load cell (reference; scale linearly)
REQ501_N = 0.05e-3                 # REQ-501 force resolution
CUTS = (2.0, 5.0, 10.0, 20.0)      # low-pass corners (Hz), ideal brick-wall
CASES = {"as designed": {}, "recommended": vib.REC}
FLOORS = ("A: upper floor, VC-A envelope", "C: slab on grade, VC-D", "D: slab on grade, NIST-A")
ZETAS = (0.02, 0.005)


def main():
    t0 = time.time()
    out = dict(script="probe_vibration.py", m_ref_kg=M_REF, req501_N=REQ501_N, cuts_hz=CUTS, rows=[])
    for cname, kw in CASES.items():
        m, info = build(BenchParams(h=30.0, **kw))
        S = vib.modal_setup(m, n_modes=80)
        pts = {"acc:top_port_z": [(vib.dof(info, "top_port", 2), 1.0)]}
        for fl in FLOORS:
            f, Sa = vib.band_psd(vib.FC, vib.FLOORS[fl])
            for zeta in ZETAS:
                psd = np.zeros_like(f)
                for ax in range(3):
                    _, res = vib.base_response(m, info, S, ax, zeta, f, Sa, pts)
                    w = 2 * np.pi * f
                    Ha = -w ** 2 * res["acc:top_port_z"] + (1.0 if ax == 2 else 0.0)
                    psd += np.abs(Ha) ** 2 * Sa
                tot = float(np.sqrt(np.trapezoid(psd, f)))
                band = {}
                for fc in CUTS:
                    k = f <= fc
                    band[fc] = float(np.sqrt(np.trapezoid(psd[k], f[k]))) if k.sum() > 1 else 0.0
                fpk = float(f[np.argmax(psd)])
                row = dict(case=cname, floor=fl, zeta=zeta, a_rms_mm_s2=tot * 1e3,
                           a_rms_below_mm_s2={str(k): v * 1e3 for k, v in band.items()},
                           F_rms_mN_per_10g=tot * M_REF * 1e3,
                           F_rms_below_mN_per_10g={str(k): v * M_REF * 1e3 for k, v in band.items()},
                           psd_peak_hz=fpk)
                out["rows"].append(row)
                print(cname, fl, zeta, f"{tot * 1e3:.1f} mm/s2, F {tot * M_REF * 1e3:.3f} mN per 10 g, "
                      f"below 5 Hz {band[5.0] * M_REF * 1e3:.4f} mN, peak {fpk:.1f} Hz", flush=True)
    out["run_s"] = round(time.time() - t0, 1)
    (HERE / "out" / "probe_vibration.json").write_text(json.dumps(out, indent=1))
    L = ["# Floor vibration felt by the in-situ probe at the top port (probe_vibration.py)", "",
         "Simulation, not measured. Vertical absolute acceleration of the cell's top port from floor vibration along "
         "X, Y and Z (uncorrelated), and the inertial force it puts on a load cell carrying 10 g of moving mass "
         "below it (scale linearly with the real mass). REQ-501 asks for 0.05 mN resolution, logged at 100 Hz or "
         "faster. Low-pass columns: RMS of the content below the corner (ideal filter). The floor spectra start "
         "at 1 Hz.", "",
         "| Bench | Floor | Damping | Top port accel. RMS (mm/s2) | Force RMS per 10 g (mN) | below 20 Hz | "
         "below 10 Hz | below 5 Hz | below 2 Hz | Peak of the spectrum (Hz) |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in out["rows"]:
        b = r["F_rms_below_mN_per_10g"]
        L.append(f"| {r['case']} | {r['floor']} | {r['zeta']} | {r['a_rms_mm_s2']:.1f} | {r['F_rms_mN_per_10g']:.3f} | "
                 f"{b['20.0']:.3f} | {b['10.0']:.4f} | {b['5.0']:.4f} | {b['2.0']:.5f} | {r['psd_peak_hz']:.1f} |")
    L += ["", f"Run time {out['run_s']} s."]
    (HERE / "out" / "probe_vibration.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
