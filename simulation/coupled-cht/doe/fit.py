#!/usr/bin/env python3
"""Fit response surfaces over the tuning variables from the finished DOE cases.

    python doe/fit.py                     the runner's 8-run fraction (doe01-doe08): main effects
    python doe/fit.py --results DIR       ORC's 64-run sweep (DIR holds <case>.json from post.py and
                                          <case>_chem.json or out/chem/<case>.json): a quadratic surface

Responses per case (out/cht/<case>.json from cht/post.py, out/chem/<case>.json from chem/loop.py):
  coupon_range_K       hottest minus coldest point of the coupon's top
  zone5_mm             side of the largest centered square within +-5 K of its own mean (and zone10_mm, zone20_mm)
  coupon_center_C      the coupon's center temperature
  heater_W             the heater element's power
  tau_cell_s           gas volume over the volumetric flow (the whole cell, mixing-tank residence)
  tau_hot_s            residence time in gas hotter than 700 C (the gas the catalyst sees), from the volume
                       binned by temperature and the ideal-gas density of each bin
  c2h2_ppm, alkyne_C_ppm   acetylene, and the carbon in the alkynes (C2H2, C4H4, C4H2) at the catalyst (CRECK);
                           alkynes are the decomposition products reported to speed forest growth (Plata 2010)
  c2h6_ppm, ch4_ppm        ethane and methane at the catalyst (the preheater's main products; not counted as active)
  chem_heat_W              heat the gas reactions release (+) or take up (-) in the cell
  glass_max_C, glass_dT_K  the viewport glass's hottest point, and its hottest minus coldest (what sets its stress,
                           about 0.19 MPa per K in run 1's model; the steady single model understates it, see README)
  peek_max_C, kf_ring_max_C, coupling_max_C   the PEEK connector, the hotter KF ring, and the inlet's QF40XVC100
                           coupling around the quartz tube (FKM O-ring, 204 C continuous)
Coded factors are -1 / +1 at doe/design.py's LEVELS. The 8-run fraction is resolution III: each main effect is
aliased with two-factor interactions (D = AB, E = AC, F = BC, G = ABC), so an effect is the factor's or its alias's.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from design import LEVELS, NAMES  # noqa: E402

R = 8.314462618
MW = {"H2": 2.016, "C2H4": 28.054, "AR": 39.948, "HE": 4.0026, "H2O": 18.015, "N2": 28.014}
FACTOR_LABEL = {"T_set_C": "heater set point", "sccm": "total flow", "x_C2H4": "C2H4 fraction", "x_He": "He fraction",
                "ar_share": "Ar share of the rest", "h2o_ppm": "water", "T_inlet": "preheat"}
RESPONSES = ["coupon_range_K", "zone5_mm", "zone10_mm", "zone20_mm", "coupon_center_C", "heater_W", "tau_cell_s",
             "tau_hot_s", "c2h2_ppm", "alkyne_C_ppm", "c2h6_ppm", "ch4_ppm", "chem_heat_W", "glass_max_C",
             "glass_dT_K", "peek_max_C", "kf_ring_max_C", "coupling_max_C"]


def factors_of(spec: dict) -> dict:
    g = spec["gas"]
    tot = sum(g.values())
    X = {k: v / tot for k, v in g.items()}
    rest = X.get("H2", 0) + X.get("AR", 0)
    return {"T_set_C": spec.get("T_set_C", 950.0), "sccm": spec.get("sccm", 1200.0), "x_C2H4": X.get("C2H4", 0.0),
            "x_He": X.get("HE", 0.0), "ar_share": X.get("AR", 0.0) / rest if rest > 0 else 0.0,
            "h2o_ppm": X.get("H2O", 0.0) * 1e6, "T_inlet": spec.get("T_inlet", 315.0)}


def coded(f: dict) -> np.ndarray:
    return np.array([(f[n] - 0.5 * (LEVELS[n][0] + LEVELS[n][1])) / (0.5 * (LEVELS[n][1] - LEVELS[n][0]))
                     for n in NAMES])


def responses(cht: dict, chem: dict | None) -> dict:
    ct, uz, parts = cht["coupon_top"], cht["uniform_zone_coupon"], cht.get("parts", {})
    r = dict(coupon_range_K=ct["range_K"], zone5_mm=uz["square_pm5K_mm"], zone10_mm=uz["square_pm10K_mm"],
             zone20_mm=uz["square_pm20K_mm"], coupon_center_C=ct["center_C"], heater_W=cht["heater_W"],
             glass_max_C=parts.get("VP_GLASS", {}).get("max_C"), peek_max_C=parts.get("CONNECTOR", {}).get("max_C"),
             glass_dT_K=(round(parts["VP_GLASS"]["max_C"] - parts["VP_GLASS"]["min_C"], 2)
                         if "VP_GLASS" in parts else None),
             coupling_max_C=parts.get("IN_COUPLING", {}).get("max_C"),
             kf_ring_max_C=max(parts.get("IN_KFRING", {}).get("max_C", 0), parts.get("EX_KFRING", {}).get("max_C", 0)))
    if chem:
        X = chem.get("X_after_tube") or {}
        M = sum(MW.get(k, 28.0) * v for k, v in X.items()) / max(sum(X.values()), 1e-12) * 1e-3   # kg/mol
        P = 101325.0
        Tb, Vb = np.array(chem["gas_T_bins_K"]), np.array(chem["gas_V_bins_mL"]) * 1e-6
        rho = P * M / (R * Tb)
        hot = Tb > 973.15
        r["tau_cell_s"] = chem["cell_residence_s"]
        r["tau_hot_s"] = round(float((Vb[hot] * rho[hot]).sum() / chem["mdot_kg_s"]), 4)
        cs = chem["carbon_species_ppm"]
        r["c2h2_ppm"] = cs.get("C2H2", 0.0)
        r["alkyne_C_ppm"] = round(2 * cs.get("C2H2", 0.0) + 4 * cs.get("C4H4", 0.0) + 4 * cs.get("C4H2", 0.0), 2)
        r["c2h6_ppm"] = cs.get("C2H6", 0.0)
        r["ch4_ppm"] = cs.get("CH4", 0.0)
        r["chem_heat_W"] = chem.get("chemical_heat_W")
    return r


def load(names: list[str] | None, results: Path | None):
    rows = []
    cdir = results or ROOT / "out" / "cht"
    for f in sorted(cdir.glob("*.json")):
        if f.name.endswith(("_chem.json", "_oneway.json")):
            continue
        d = json.loads(f.read_text())
        if "coupon_top" not in d:
            continue
        name = d["name"]
        if names and name not in names:
            continue
        spec = d.get("spec") or {}
        if "gas" not in spec:
            continue
        chem_f = [p for p in (cdir / f"{name}_chem.json", ROOT / "out" / "chem" / f"{name}.json") if p.exists()]
        chem = json.loads(chem_f[0].read_text()) if chem_f else None
        fac = factors_of(spec)
        rows.append(dict(name=name, factors=fac, x=coded(fac), y=responses(d, chem)))
    return rows


def fit_main_effects(rows):
    X = np.array([r["x"] for r in rows])
    out = {}
    for resp in RESPONSES:
        y = np.array([r["y"].get(resp, np.nan) if r["y"].get(resp) is not None else np.nan for r in rows], float)
        ok = ~np.isnan(y)
        if ok.sum() < len(NAMES) + 1:
            continue
        A = np.c_[np.ones(ok.sum()), X[ok]]
        b, *_ = np.linalg.lstsq(A, y[ok], rcond=None)
        out[resp] = dict(mean=round(float(b[0]), 4),
                         effects={n: round(float(2 * b[i + 1]), 4) for i, n in enumerate(NAMES)},   # high minus low
                         n=int(ok.sum()))
    return out


def quad_terms(x):
    k = len(x)
    t = [1.0, *x, *(x ** 2)]
    t += [x[i] * x[j] for i in range(k) for j in range(i + 1, k)]
    return np.array(t)


def fit_quadratic(rows):
    X = np.array([quad_terms(r["x"]) for r in rows])
    out = {}
    for resp in RESPONSES:
        y = np.array([r["y"].get(resp) if r["y"].get(resp) is not None else np.nan for r in rows], float)
        ok = ~np.isnan(y)
        A, yy = X[ok], y[ok]
        if len(yy) <= A.shape[1]:
            continue
        b, *_ = np.linalg.lstsq(A, yy, rcond=None)
        res = yy - A @ b
        H = A @ np.linalg.pinv(A)
        loo = res / np.clip(1 - np.diag(H), 1e-9, None)
        ss = ((yy - yy.mean()) ** 2).sum()
        out[resp] = dict(coef=[round(float(v), 5) for v in b], r2=round(1 - (res ** 2).sum() / ss, 4),
                         q2_loo=round(1 - (loo ** 2).sum() / ss, 4), n=int(len(yy)),
                         linear_effects={n: round(float(2 * b[i + 1]), 4) for i, n in enumerate(NAMES)})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", type=Path, default=None)
    ap.add_argument("--cases", default="doe01,doe02,doe03,doe04,doe05,doe06,doe07,doe08")
    a = ap.parse_args()
    names = None if a.results else a.cases.split(",")
    rows = load(names, a.results)
    out = ROOT / "out" / "doe"
    out.mkdir(parents=True, exist_ok=True)
    with open(out / ("cases.csv" if not a.results else "cases_orc.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["case", *NAMES, *RESPONSES])
        for r in rows:
            w.writerow([r["name"], *[round(r["factors"][n], 5) for n in NAMES], *[r["y"].get(k) for k in RESPONSES]])
    if len(rows) >= 36 + 8:
        model = dict(kind="quadratic with interactions (36 terms), least squares", fits=fit_quadratic(rows))
    else:
        model = dict(kind="main effects (high minus low), resolution III: each aliased with two-factor interactions",
                     fits=fit_main_effects(rows))
    model.update(cases=[r["name"] for r in rows], factors={n: dict(low=LEVELS[n][0], high=LEVELS[n][1],
                                                                   label=FACTOR_LABEL[n]) for n in NAMES})
    (out / ("effects.json" if not a.results else "surface_orc.json")).write_text(json.dumps(model, indent=1) + "\n")
    print(json.dumps({k: (v.get("effects") or v.get("linear_effects")) for k, v in model["fits"].items()}, indent=1)[:3000])
    print(f"{len(rows)} cases")


if __name__ == "__main__":
    main()
