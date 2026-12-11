#!/usr/bin/env python3
"""Gas property tables for the FE model (Cantera 3.2, mixture-averaged transport, gri30.yaml transport data),
and the Raithby-Hollands convection ratio for each mixture and set point (handcalc.py). Run with the Python 3.12
venv (Cantera); writes out/cell/gas_tables.json, which cell/run.py reads.

    /tmp/venv312/bin/python simulation/thermal-fea/cell/gas_tables.py
"""
import json
import sys
from pathlib import Path

import cantera as ct

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import handcalc as H  # noqa: E402

GASES = {"h2ar60": {"H2": 60, "AR": 40}, "byu_a": {"H2": 500, "C2H4": 700},
         "infil": {"AR": 199.5, "C2H4": 189.9}, "ar": {"AR": 1.0}}
T = [300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400]
out = {"cantera": ct.__version__, "T_K": T, "gases": {}}
for name, X in GASES.items():
    rows = [H.props(X, t) for t in T]
    rh = {}
    for tc in (550, 750, 900, 950):
        r = H.stage_loss(X, tc, 0.5)
        rh[str(tc)] = dict(ratio=r["rh_ratio"], Ra_s=r["Ra_s"])
    out["gases"][name] = dict(X=X, k=[r["k"] for r in rows], cp=[r["cp"] for r in rows], rho=[r["rho"] for r in rows],
                              raithby_hollands=rh)
dst = HERE.parent / "out" / "cell" / "gas_tables.json"
dst.write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps({g: v["raithby_hollands"] for g, v in out["gases"].items()}, indent=1))
