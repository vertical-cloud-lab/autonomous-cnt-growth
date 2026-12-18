#!/usr/bin/env python3
"""Fit a measured thermocouple traverse to the furnace-profile family, so a measurement replaces the assumed profile.

Input: a CSV with one row per reading, columns x_mm (from the furnace's center, along the tube), T_C (thermocouple),
sccm (gas flow during the reading, 0 for gas off), set_C (the controller's set point), and optionally gas ("Ar" or
"recipe", default Ar). The procedure that makes it is in NOTES.md (a 1/16 in. Type K probe slid along the axis).

Model of a reading: the 1D tube model (../../c_gas1d.solve, imported) with the family's channel profile (family.py)
gives the wall and gas temperature along the tube. A bead on the axis does not read the wall beside it: it trades
radiation with the whole bore, so with gas off it reads T_view, the radiative mean of the wall weighted by the view
factor from a point on the axis of a cylinder (sensitivity.view_weights, bore radius 22 mm). In the tapers T_view
runs 30 to 75 K below the local wall, and at the center of a 600 C furnace about twice as far below the set point as
the wall itself (prior.py), so fitting readings as if they were the wall would make the furnace look steeper than it
is. With gas on the bead reads between gas and T_view by its own heat balance, h (T_gas - T_tc) =
eps sigma (T_tc^4 - T_view^4) (a 1.6 mm sphere, Ranz and Marshall, eps 0.8 for an oxidized Inconel sheath). Conduction
along the sheath is left out (immersion of 30 diameters or more except within 50 mm of the entry end).

Fit: for each flat half-length a (20 to 160 mm in 5 mm steps) and taper shape, the channel offset dT is solved by
least squares (the readings are close to linear in dT; one correction step), and each (a, shape) gets a weight
exp(-SSE / (2 sigma^2)) with sigma = 2 K per reading (Type K special limits plus the probe's position). The output
JSON gives the best (a, shape, dT), the weights, and the residuals; a residual above about 3 K means the family
misses the furnace, and the measured profile should then be used as a table instead.

    python options/transient-c/profile/fit_traverse.py traverse.csv [--heated 200 --body 440 --bore 44]   # option C's MTI
    For another furnace (Rob's), give its heated length, body length and tube bore; fit its gas-off rows only, since the
    gas-on model keeps option C's tube and its square section.
    python options/transient-c/profile/fit_traverse.py --demo      # a synthetic traverse (a = 55 mm, linear, dT = -4 K)
"""
from __future__ import annotations

import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import copy
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TC = HERE.parent
OPT = TC.parent
for p in (str(OPT / "sweep-c"), str(TC), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
import common as C  # noqa: E402
import c_gas1d as G1  # noqa: E402
import family as F  # noqa: E402
import sensitivity as SV  # noqa: E402

OUT = HERE / "out"
SIGMA_K = 2.0
BEAD_D, BEAD_EPS = 1.6e-3, 0.8
BORE_MM = 44.0                       # option C's tube (50 x 44 mm fused quartz)
A_FINE = np.arange(20.0, 160.1, 5.0)
GASES = {"Ar": {"AR": 1.0}, "recipe": C.mixture(1.4, 0.0, "Ar", 0.0)}


def probe_view(r: dict, x_mm, bore_mm: float = BORE_MM) -> np.ndarray:
    """Radiative mean wall temperature (K) that a small bead on the tube's axis sees at each x (what it reads, gas off)."""
    xs = np.atleast_1d(np.asarray(x_mm, float))
    out = np.empty(len(xs))
    for i, x0 in enumerate(xs):
        w = SV.view_weights(r["x_mm"] - x0, r["edges_mm"] - x0, R=0.5 * bore_mm)
        out[i] = SV.t_eff(r["Tw"], w)
    return out


def readings(prof, x_mm, sccm, set_C, gas="Ar", heated=None, body=None, bore=None):
    """Model thermocouple readings (C) at x_mm for one flow and set point, the growth furnace alone (preheat off)."""
    oc = G1.OC
    saved = copy.deepcopy(oc["growth_furnace"])
    base = G1.furnace_profile
    try:
        if heated:
            oc["growth_furnace"]["heated_length"] = heated
        if body:
            oc["growth_furnace"]["body_length"] = body
        G1.furnace_profile = prof
        X = GASES[gas]
        r = G1.solve(None, set_C, gas=X, sccm=max(sccm, 5.0))
    finally:
        G1.furnace_profile = base
        oc["growth_furnace"].clear()
        oc["growth_furnace"].update(saved)
    bore = bore or BORE_MM
    Tv = probe_view(r, x_mm, bore)
    Tg = np.interp(x_mm, r["edges_mm"], r["Tg_edge"])
    if sccm <= 0:
        return Tv - 273.15
    p, mdot = G1.gas_tables(GASES[gas], sccm)
    Tb = Tv.copy()
    for _ in range(30):                                       # bead balance, fixed point on the film temperature
        Tf = 0.5 * (Tb + Tg)
        k = np.interp(Tf, p["T"], p["k"])
        mu = np.interp(Tf, p["T"], p["mu"])
        rho = np.interp(Tg, p["T"], p["rho"])
        cp = np.interp(Tf, p["T"], p["cp"])
        v = mdot / (rho * np.pi * (0.5e-3 * bore) ** 2)
        Re = rho * v * BEAD_D / mu
        Pr = cp * mu / k
        h = (2.0 + 0.6 * Re ** 0.5 * Pr ** (1 / 3)) * k / BEAD_D
        hr = BEAD_EPS * 5.670374419e-8 * (Tb ** 2 + Tv ** 2) * (Tb + Tv)
        Tb = (h * Tg + hr * Tv) / (h + hr)
    return Tb - 273.15


def fit(data: dict, heated=None, body=None, bore=None) -> dict:
    groups = sorted({(s, t, g) for s, t, g in zip(data["sccm"], data["set_C"], data["gas"])})
    rows = []
    for shape in F.SHAPES:
        for a in A_FINE:
            pred0, pred1 = np.empty(len(data["x_mm"])), np.empty(len(data["x_mm"]))
            for s, t, g in groups:
                m = (data["sccm"] == s) & (data["set_C"] == t) & (data["gas"] == g)
                pred0[m] = readings(F.make(a, shape, 0.0), data["x_mm"][m], s, t, g, heated, body, bore)
                pred1[m] = readings(F.make(a, shape, 10.0), data["x_mm"][m], s, t, g, heated, body, bore)
            slope = (pred1 - pred0) / 10.0
            res0 = data["T_C"] - pred0
            dT = float(np.clip(np.sum(slope * res0) / max(np.sum(slope * slope), 1e-12), -40, 40))
            sse = float(np.sum((res0 - slope * dT) ** 2))
            rows.append(dict(a_mm=float(a), shape=shape, dT=dT, sse=sse,
                             rms_K=float(np.sqrt(sse / len(res0)))))
    smin = min(r["sse"] for r in rows)
    for r in rows:
        r["weight"] = float(np.exp(-(r["sse"] - smin) / (2 * SIGMA_K ** 2)))
    tot = sum(r["weight"] for r in rows)
    for r in rows:
        r["weight"] /= tot
    best = min(rows, key=lambda r: r["sse"])
    # one exact evaluation at the best point (dT from the linear step)
    pred = np.empty(len(data["x_mm"]))
    for s, t, g in groups:
        m = (data["sccm"] == s) & (data["set_C"] == t) & (data["gas"] == g)
        pred[m] = readings(F.make(best["a_mm"], best["shape"], best["dT"]), data["x_mm"][m], s, t, g, heated, body,
                           bore)
    resid = data["T_C"] - pred
    wa = {}
    for r in rows:
        wa[r["shape"]] = wa.get(r["shape"], 0.0) + r["weight"]
    a_mean = sum(r["weight"] * r["a_mm"] for r in rows)
    a_sd = float(np.sqrt(sum(r["weight"] * (r["a_mm"] - a_mean) ** 2 for r in rows)))
    return dict(best=best, best_rms_K=float(np.sqrt(np.mean(resid ** 2))), best_max_abs_K=float(np.max(np.abs(resid))),
                family_fits=bool(np.sqrt(np.mean(resid ** 2)) < 3.0), shape_weights=wa, a_mean_mm=a_mean, a_sd_mm=a_sd,
                residuals_K=resid.tolist(), grid=rows,
                use=f"G1.furnace_profile = family.make({best['a_mm']:.0f}, '{best['shape']}', {best['dT']:.1f})")


def read_csv(path: Path) -> dict:
    import csv
    rows = list(csv.DictReader(open(path)))
    return dict(x_mm=np.array([float(r["x_mm"]) for r in rows]), T_C=np.array([float(r["T_C"]) for r in rows]),
                sccm=np.array([float(r["sccm"]) for r in rows]), set_C=np.array([float(r["set_C"]) for r in rows]),
                gas=np.array([r.get("gas") or "Ar" for r in rows]))


def demo() -> dict:
    """The planned traverse (NOTES.md: 10 mm steps in the tapers, 20 mm in the middle, gas off and 1,000 sccm Ar, at
    750 C) made from a known profile with 1 K of reading noise, then fitted."""
    rng = np.random.default_rng(7)
    x = np.concatenate([np.arange(-220, -59, 10), np.arange(-40, 41, 20), np.arange(60, 221, 10)]).astype(float)
    truth = F.make(55.0, "linear", -4.0)
    parts = []
    for s in (0.0, 1000.0):
        T = readings(truth, x, s, 750.0, "Ar") + rng.normal(0, 1.0, len(x))
        parts.append(dict(x_mm=x, T_C=T, sccm=np.full(len(x), s), set_C=np.full(len(x), 750.0), gas=np.full(len(x), "Ar")))
    data = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    res = fit(data)
    res["truth"] = dict(a_mm=55.0, shape="linear", dT=-4.0, noise_K=1.0)
    res["n_readings"] = int(len(data["x_mm"]))
    res["positions_mm"] = x.tolist()
    res["demo_data"] = dict(x_mm=data["x_mm"].tolist(), T_C=data["T_C"].round(2).tolist(), sccm=data["sccm"].tolist())
    return res


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="?")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--heated", type=float, default=None, help="heated length, mm (option C's MTI: 200)")
    ap.add_argument("--body", type=float, default=None, help="insulated body length, mm (option C's MTI: 440)")
    ap.add_argument("--bore", type=float, default=None, help="tube bore, mm (option C: 44)")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if a.demo:
        res = demo()
        name = "fit_traverse_demo.json"
    else:
        res = fit(read_csv(Path(a.csv)), a.heated, a.body, a.bore)
        name = f"fit_traverse_{Path(a.csv).stem}.json"
    slim = {k: v for k, v in res.items() if k != "grid"}
    slim["grid_top10"] = sorted(res["grid"], key=lambda r: -r["weight"])[:10]
    (OUT / name).write_text(json.dumps(slim, indent=1, default=float) + "\n")
    print(json.dumps({k: slim[k] for k in ("best", "best_rms_K", "family_fits", "shape_weights", "a_mean_mm", "a_sd_mm")
                      if k in slim}, default=float))
    print("wrote", OUT / name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
