#!/usr/bin/env python3
"""Ph9: rerun the G x1 case of simulation/forest-mechanics/cases/indent_lu2012.py (c0fa957) and read it three ways.

Needs numba (pip install numba). Writes nothing in the repo. About a minute on the runner.

    python ph9_lu_rerun.py <repo>/simulation/forest-mechanics
"""
import sys, json, time
from pathlib import Path
import numpy as np
FM = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(FM)); sys.path.insert(0, str(FM / "cases"))
import indent_lu2012 as C          # its module-level mkdir of out/indentation is a no-op (the folder is committed)
from common import class_params
p, ratio = class_params("L")
t = time.time()
d, pm, rt, ne, onset, where = C.indent(p, ratio)
x = d / (2 * C.A)
pl, Pm, slope = C.plateau(d, pm)
sig = json.loads((FM / "out/calibration/L.json").read_text())["final_run"]["peak_Pa"]
i_pk = int(np.argmax(pm))
print(f"G x1: {ne} elements, {time.time()-t:.0f} s, stable to full depth: {onset is None}")
print(f"  pressure at d/2a = 0.10: {np.interp(0.10, x, pm)/1e6:.4f} MPa (the figure's and video's 0.58)")
print(f"  peak {pm.max()/1e6:.4f} MPa at d/2a = {x[i_pk]:.3f}")
print(f"  plateau, mean over d/2a 0.15-0.30 (the script's definition of Lu's plateau): {pl/1e6:.4f} MPa; Lu 0.55 (0.50-0.60)")
print(f"  P_m, the plateau's zero-depth extrapolation: {Pm/1e6:.4f} MPa; Lu 0.56")
print(f"  P_m / model sigma_y: {Pm/sig:.3f}; Lu 1.15")
for xi in (0.05, 0.10, 0.12, 0.15, 0.20, 0.25, 0.30):
    print(f"    d/2a {xi:.2f}: {np.interp(xi, x, pm)/1e6:.4f} MPa")
