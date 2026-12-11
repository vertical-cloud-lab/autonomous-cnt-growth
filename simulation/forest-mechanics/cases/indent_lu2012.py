"""Blind check: flat-punch indentation of the Lu et al. (2012) forest, predicted with class L.

Class L was calibrated only to Lu 2012's uniaxial compression (215 um forest, slope 6.8 MPa, peak
0.48 MPa, 75 % dissipated). Here the same parameters indent a 215 um forest with Lu's 100 um
diameter flat punch (a = 50 um) in the axisymmetric explicit model. Published: indentation plateau
0.55 MPa (0.50-0.60), critical pressure P_m = 0.56 MPa, P_m / sigma_y = 1.15 (Lu 2012, Experimental
Mechanics 52, 1551, doi:10.1007/s11340-012-9609-1; literature/calibration-data.csv).

The shear coupling between columns (G_zt) is the least known constant (no open source measures it on
a dry forest; literature/review.md), so it is run at 0.3x, 1x and 3x the calibrated value (G = 0.1 E).
Mesh and loading time are checked on the 1x case. Writes out/indentation/lu2012.json and .csv.
Run from simulation/forest-mechanics: python cases/indent_lu2012.py
"""
from __future__ import annotations

import dataclasses
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "cases"))
from common import class_params, rel_density_fn  # noqa: E402
from forestfe import explicit as X  # noqa: E402
from forestfe import mesh as M  # noqa: E402

OUT = ROOT / "out" / "indentation"
OUT.mkdir(parents=True, exist_ok=True)
H, A = 215e-6, 50e-6
D_MAX = 0.3 * 2 * A           # to d / 2a = 0.3


def indent(p, ratio, h_fine=5e-6, transits=400, R_out=6 * A, G_scale=1.0, n_out=300):
    p = dataclasses.replace(p, GA=p.GA * G_scale, GB=p.GB * G_scale)
    m = M.forest_mesh(R_out, H, A, h_fine, growth=1.2)
    rel = rel_density_fn(H, ratio)
    c = np.sqrt((p.EA_z + p.EB_z) / p.rho_ref)
    path = lambda s: D_MAX * s
    rate = D_MAX / H / (transits * H / c)
    p = dataclasses.replace(p, eta=0.02 * p.g_s[0] / rate)
    t = time.time()
    onset, where = None, None
    try:
        res = X.run(m, p, path, X.Indenter("flat", a=A), rho_of_z=lambda z: p.rho_ref * rel(z), n_out=n_out,
                    T_total=transits * H / c)
    except FloatingPointError as e:
        res = e.partial
        xc = m.x[m.conn].mean(axis=1)[e.bad_elements]
        where = {"r_over_a": xc[:, 0].round(3).tolist() and (xc[:, 0] / A).round(2).tolist(),
                 "depth_below_top_um": ((H - xc[:, 1]) * 1e6).round(1).tolist()}
        onset = float(res.delta[-1]) if res.delta else 0.0
    d = np.array(res.delta)
    pm = np.array(res.F) / (np.pi * A ** 2)
    return d, pm, time.time() - t, m.conn.shape[0], onset, where


def plateau(d, pm):
    """Mean pressure over d / 2a = 0.15-0.30 and its zero-depth extrapolation (Lu's P_m)."""
    x = d / (2 * A)
    sel = (x >= 0.15) & (x <= 0.30)
    k, b = np.polyfit(x[sel], pm[sel], 1)
    return float(pm[sel].mean()), float(b), float(k)


def main():
    p, ratio = class_params("L")
    sigma_y = json.loads((ROOT / "out" / "calibration" / "L.json").read_text())["final_run"]["peak_Pa"]
    out = {"published": {"plateau_MPa": [0.50, 0.55, 0.60], "P_m_MPa": 0.56, "P_m_over_sigma_y": 1.15,
                         "sigma_y_MPa": 0.48},
           "model_sigma_y_MPa": sigma_y / 1e6, "cases": []}
    curves = {}
    for label, kw in [("G x1", {}), ("G x0.3", {"G_scale": 0.3}), ("G x3", {"G_scale": 3.0}),
                      ("G x1, mesh h/2", {"h_fine": 2.5e-6}), ("G x1, 2x loading time", {"transits": 800}),
                      ("G x1, wider domain (10a)", {"R_out": 10 * A}), ("G x3, mesh h/2", {"G_scale": 3.0, "h_fine": 2.5e-6})]:
        d, pm, rt, ne, onset, where = indent(p, ratio, **kw)
        row = {"case": label, "n_elements": ne, "runtime_s": rt, "stable_to_full_depth": onset is None,
               "peak_MPa": float(pm.max() / 1e6) if len(pm) else None,
               "mean_pressure_at_d_over_2a_0.10_MPa": float(np.interp(0.10, d / (2 * A), pm) / 1e6) if len(d) and d.max() >= 0.1 * 2 * A else None}
        if onset is None:
            pl, Pm, slope = plateau(d, pm)
            row.update({"plateau_MPa": pl / 1e6, "P_m_MPa": Pm / 1e6, "P_m_over_model_sigma_y": Pm / sigma_y,
                        "plateau_slope_MPa_per_unit_d_over_2a": slope / 1e6})
        else:
            row.update({"instability_onset_d_over_2a": onset / (2 * A),
                        "instability_elements": where,
                        "note": "the forest shears off at the punch rim (corotational shear instability); the homogenized model stops here"})
        curves[label] = (d, pm)
        out["cases"].append(row)
        print(json.dumps(row), flush=True)
    # convergence over the common stable range of the G x1 cases
    base = curves["G x1"]
    for k in ("G x1, mesh h/2", "G x1, 2x loading time", "G x1, wider domain (10a)"):
        d, pm = curves[k]
        x_end = min(d.max(), base[0].max()) / (2 * A)
        xs = np.linspace(0.02, x_end, 40)
        b0 = np.interp(xs, base[0] / (2 * A), base[1])
        b1 = np.interp(xs, d / (2 * A), pm)
        out.setdefault("convergence_vs_G_x1", {})[k] = {"compared_to_d_over_2a": float(x_end),
                                                       "max_rel_diff": float(np.max(np.abs(b1 - b0) / np.maximum(b0, 1e-9))),
                                                       "rel_diff_at_end": float((b1[-1] - b0[-1]) / b0[-1])}
    print(json.dumps(out.get("convergence_vs_G_x1"), indent=1))
    (OUT / "lu2012.json").write_text(json.dumps(out, indent=1))
    n = max(len(v[0]) for v in curves.values())
    cols, hdr = [], []
    for k, (d, pm) in curves.items():
        cols += [np.pad(d / (2 * A), (0, n - len(d)), constant_values=np.nan), np.pad(pm / 1e6, (0, n - len(d)), constant_values=np.nan)]
        hdr += [f"{k}: d/2a", f"{k}: mean pressure MPa"]
    np.savetxt(OUT / "lu2012_curves.csv", np.column_stack(cols), delimiter=",", header=",".join(hdr), comments="")


if __name__ == "__main__":
    main()
