#!/usr/bin/env python3
"""Fill against the preheater's gas residence (labeled "Simulation"), for docs/overview.md section 7a, item 1.

Section 7a, item 1: REQ-302 asks for at least 1 s of preheat residence at 1200 sccm, and the MTI furnace as
specified gives 0.71 to 0.99 s. For infiltration the question is the other way round: if the capping precursor
forms in the hot gas (params.x_matured, linear in residence), how much does the residence cost the fill?
Cold-wall cell with the preheater on, central inputs, 300 um and 2 mm forests, 850 and 900 C, residence 0.05 s
(preheater off), 0.71, 0.88, 0.99, 1.5 (this folder's preheater-on case) and 3 s.

    python preheat_residence.py [--out out]

Writes out/preheat_residence.json and out/preheat_residence.md. Run time about a minute.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import replace
from pathlib import Path

import cvi_model as cm
import params as P
import run_cases as rc

HERE = Path(__file__).resolve().parent
TAUS = (0.05, 0.71, 0.88, 0.99, 1.5, 3.0)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    a = ap.parse_args()
    t0 = time.time()
    rows = []
    for T in (900.0, 850.0):
        for H in (300e-6, 2000e-6):
            f = P.forest(H=H)
            for tau in TAUS:
                p = rc.process(T, tau_hot=tau, cold_wall=True)
                r = cm.simulate(f, p, replace(rc.numerics(t_end=12 * 3600.0), stop_at_seal=True))
                s = cm.summarize(f, p, r)
                rows.append({"T_C": T, "H_um": H * 1e6, "residence_s": tau,
                             "fill_at_seal": s.get("fill_fraction_at_seal"),
                             "t_seal_min": r.t_seal / 60.0 if r.t_seal == r.t_seal else None})
    out = {"what": "Simulation: fill when the top seals against the preheater's gas residence (cold-wall cell)",
           "rows": rows, "cpu_s": round(time.time() - t0, 1)}
    (a.out / "preheat_residence.json").write_text(json.dumps(out, indent=1))
    md = ["# Fill against the preheater's gas residence (simulation)", "",
          "Cold-wall cell, central inputs, REQ-312 recipe at 86 kPa. The capping precursor scales linearly with the "
          "residence (`params.x_matured`), which assumes it forms in the hot gas (README item 1). 0.05 s is the "
          "preheater off; 0.71 to 0.99 s is the MTI furnace of docs/overview.md section 7a, item 1; 1.5 s is this "
          "folder's preheater-on case.", "",
          "| T (C) | forest | " + " | ".join(f"{t:g} s" for t in TAUS) + " |",
          "|---|---|" + "---|" * len(TAUS)]
    for T in (900.0, 850.0):
        for H in (300.0, 2000.0):
            cells = []
            for tau in TAUS:
                r_ = next(x for x in rows if x["T_C"] == T and x["H_um"] == H and x["residence_s"] == tau)
                cells.append("not sealed" if r_["fill_at_seal"] is None else f"{r_['fill_at_seal']:.2f}")
            md.append(f"| {T:.0f} | {H:.0f} µm | " + " | ".join(cells) + " |")
    md += ["", "Values are the fill fraction when the top seals (1 is a uniform fill).", "",
           f"Run time {out['cpu_s']} s. Command: `python preheat_residence.py`."]
    (a.out / "preheat_residence.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main())
