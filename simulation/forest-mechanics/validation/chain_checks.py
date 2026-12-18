"""Checks of the fast 1-D chain (forestfe/chain1d.py) before it is used for calibration.

C1  linear elastic, quasi-static: nominal stress = E_z ln(1 - strain) (uniaxial strain, zero Poisson)
C2  plastic, softening, fold propagation: chain against the 2-D axisymmetric pillar of explicit.py
    (same material routine, prescribed top displacement), loading to 30 % strain
C3  loading-time convergence (transits of the elastic wave during the test), calibrated classes S and M
C4  fold-count sensitivity (one element per fold: a physical length, so this is a sensitivity, not a
    mesh convergence), classes S and M

Writes out/validation/chain_checks.json. Run from simulation/forest-mechanics: python validation/chain_checks.py
"""
from __future__ import annotations

import dataclasses
import json
import time
from pathlib import Path

import sys

import numpy as np

from forestfe import chain1d as C1
from forestfe import column as COL
from forestfe import explicit as X

OUT = Path(__file__).resolve().parents[1] / "out" / "validation"
OUT.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "cases"))
import calibrate as CAL  # noqa: E402
from common import class_params  # noqa: E402

# calibrated classes (out/calibration): S has a stress peak, softening and a fold front; M has none but
# recovers 90 % through the tension/compression asymmetry
P, RATIO_S = class_params("S")
PM, RATIO_M = class_params("M")


def ramp(a):
    return lambda s: a * s


def tri(a):
    return lambda s: a * (1 - abs(2 * s - 1))


def interp_on(x, y, xs):
    order = np.argsort(x)
    return np.interp(xs, np.asarray(x)[order], np.asarray(y)[order])


def main():
    res = {}
    t0 = time.time()
    # C1
    pl = dataclasses.replace(P, linear=True)
    r = C1.run(pl, 1e-3, 50, ramp(0.02), transits=400, contact=False)
    E = pl.EA_z + pl.EB_z
    exact = -E * np.log(1 - 0.02)
    res["C1_linear_quasistatic"] = {"stress_Pa": float(r["stress"][-1]), "exact_Pa": float(exact),
                                     "rel_error": float(r["stress"][-1] / exact - 1)}
    # C2 chain against the 2-D pillar
    n_el, H, tr = 20, 1e-3, 100
    rc = C1.run(P, H, n_el, ramp(0.3), transits=tr, contact=False)
    t2 = time.time()
    eps2, sig2, res2, _ = COL.compress(P, H, n_el, ramp(0.3), transits=tr, contact=False, n_out=300)
    t2 = time.time() - t2
    grid = np.linspace(0.01, 0.29, 57)
    sc = interp_on(rc["strain"], rc["stress"], grid)
    s2 = interp_on(eps2, sig2, grid)
    plateau = float(np.mean(s2[grid > 0.05]))
    res["C2_chain_vs_2d_pillar"] = {
        "n_el": n_el, "transits": tr, "max_abs_diff_Pa": float(np.max(np.abs(sc - s2))),
        "rms_diff_over_plateau": float(np.sqrt(np.mean((sc - s2) ** 2)) / plateau),
        "plateau_2d_Pa": plateau, "plateau_chain_Pa": float(np.mean(sc[grid > 0.05])),
        "peak_2d_Pa": float(np.max(sig2[eps2 < 0.05])), "peak_chain_Pa": float(np.max(rc["stress"][rc["strain"] < 0.05])),
        "runtime_2d_s": t2}
    np.savetxt(OUT / "c2_chain_vs_2d.csv", np.column_stack([grid, sc, s2]), delimiter=",",
               header="nominal_strain,stress_chain_Pa,stress_2d_pillar_Pa", comments="")
    # C3 loading time and C4 fold count, on the calibrated cycles of S (to 0.84) and M (to 0.8)
    def metrics(p, ratio, eps_max, n, tr):
        try:
            r = C1.run(p, 1e-3, n, CAL.cycle_path(eps_max), ratio=ratio, transits=tr)
        except FloatingPointError as e:
            return {"failed": str(e)}
        m = COL.loop_metrics(r["strain"], r["stress"])
        k = int(np.argmax(r["strain"]))
        up, su = r["strain"][:k + 1], r["stress"][:k + 1]
        return {"stress_at_0.3_Pa": float(interp_on(up, su, [0.3])[0]), "max_stress_below_0.1_Pa": float(su[up < 0.1].max()),
                "dissipated_fraction": m["dissipated_fraction"], "final_strain": r["final_strain"],
                "max_KE_over_W": float(r["KE"].max() / max(m["W_in_J_per_m3"], 1e-30))}
    res["C3_transits"] = {"S (30 folds)": [{"transits": tr, **metrics(P, RATIO_S, 0.84, 30, tr)} for tr in (1000, 2000, 4000, 8000)],
                          "M (100 folds)": [{"transits": tr, **metrics(PM, RATIO_M, 0.8, 100, tr)} for tr in (500, 1000, 2000, 4000)]}
    res["C4_fold_count"] = {"S (4000 transits)": [{"n_folds": n, **metrics(P, RATIO_S, 0.84, n, 4000)} for n in (15, 30, 60, 120)],
                            "M (2000 transits)": [{"n_folds": n, **metrics(PM, RATIO_M, 0.8, n, 2000)} for n in (50, 100, 200)]}
    res["runtime_s"] = time.time() - t0
    (OUT / "chain_checks.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
