"""Checks of the fast 1-D chain (forestfe/chain1d.py) before it is used for calibration.

C1  linear elastic, quasi-static: nominal stress = E_z ln(1 - strain) (uniaxial strain, zero Poisson)
C2  plastic, softening, fold propagation: chain against the 2-D axisymmetric pillar of explicit.py
    (same material routine, prescribed top displacement), loading to 30 % strain
C3  loading-time convergence (transits of the elastic wave during the test)
C4  element-count (fold length) sensitivity

Writes out/validation/chain_checks.json. Run from simulation/forest-mechanics: python validation/chain_checks.py
"""
from __future__ import annotations

import dataclasses
import json
import time
from pathlib import Path

import numpy as np

from forestfe import chain1d as C1
from forestfe import column as COL
from forestfe import explicit as X

OUT = Path(__file__).resolve().parents[1] / "out" / "validation"
OUT.mkdir(parents=True, exist_ok=True)

# a soft forest with a stress peak, softening and densification (calibration first guess, class S)
P = X.ForestParams(EA_z=10e6, EA_t=1e6, GA=1e6, EB_z=0.3e6, EB_t=0.03e6, GB=0.03e6,
                   g_e=(0.0, 0.003, 0.05, 0.95, 1.25, 1.6), g_s=(0.18e6, 0.2e6, 0.1e6, 0.11e6, 0.6e6, 3.0e6),
                   e_peak=0.003, g_min_post=0.1e6, e_soft_end=0.95, Kd=0.0, rho=110, rho_ref=110, nE=2, nS=2)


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
    # C3 loading time
    rows = []
    for tr in (250, 500, 1000, 2000, 4000):
        r = C1.run(P, 1e-3, 100, tri(0.6), transits=tr, ratio=1.9)
        m = COL.loop_metrics(r["strain"], r["stress"])
        up = r["strain"][: np.argmax(r["strain"]) + 1]
        su = r["stress"][: np.argmax(r["strain"]) + 1]
        rows.append({"transits": tr, "stress_at_0.3_Pa": float(interp_on(up, su, [0.3])[0]),
                     "peak_stress_Pa": float(su[up < 0.1].max()), "dissipated_fraction": m["dissipated_fraction"],
                     "recovery_fraction": m["recovery_fraction"], "max_KE_over_W": float(r["KE"].max() / max(m["W_in_J_per_m3"], 1e-30))})
    res["C3_transits"] = rows
    # C4 element count
    rows = []
    for n in (50, 100, 200, 400):
        r = C1.run(P, 1e-3, n, tri(0.6), transits=1000, ratio=1.9)
        m = COL.loop_metrics(r["strain"], r["stress"])
        up = r["strain"][: np.argmax(r["strain"]) + 1]
        su = r["stress"][: np.argmax(r["strain"]) + 1]
        rows.append({"n_el": n, "stress_at_0.3_Pa": float(interp_on(up, su, [0.3])[0]),
                     "peak_stress_Pa": float(su[up < 0.1].max()), "dissipated_fraction": m["dissipated_fraction"],
                     "recovery_fraction": m["recovery_fraction"]})
    res["C4_elements"] = rows
    res["runtime_s"] = time.time() - t0
    (OUT / "chain_checks.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
