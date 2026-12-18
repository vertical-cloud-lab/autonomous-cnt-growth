#!/usr/bin/env python3
"""Stress of the proposed section (2, inset windows) at PR 89's operating-window corners: 725 and 775 C, 1,000 and
1,700 sccm, each with its own CHT tube temperatures. Same model and load cases as ts_stress.py; results go to
stress/out/corners/dflat_Tf<T>_Q<Q>.json so the center case (stress/out/dflat.json) stays as it is.

Usage: /tmp/cadvenv/bin/python run_corner_cases.py
"""
from __future__ import annotations

import ts_stress as TS

OUT = TS.HERE / "out" / "corners"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    TS.OUT = OUT  # ts_stress.main writes to its module's OUT
    for tf in (725, 775):
        for q in (1000, 1700):
            TS.main("dflat", f"ts_dflat_Tf{tf}_Q{q}_r1.4_poff")
            (OUT / "dflat.json").replace(OUT / f"dflat_Tf{tf}_Q{q}.json")
            for f in OUT.glob("dflat_*_s1.npz"):
                f.replace(OUT / f.name.replace("dflat_", f"dflat_Tf{tf}_Q{q}_", 1))
            print("done", tf, q, flush=True)


if __name__ == "__main__":
    main()
