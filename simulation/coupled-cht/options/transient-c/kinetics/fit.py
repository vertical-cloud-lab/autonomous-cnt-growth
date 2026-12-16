#!/usr/bin/env python3
"""Fit the catalyst model (catalyst.py) on in-situ growth curves and summary points from the twin's literature data.

Agent-run (issue 84, option C transients, part 3). Gas at the catalyst for every literature condition is CRECK's
(chem_inputs.py, out/chem_inputs.json). What is fitted, per dataset (out/fit_table.md):

  meshot2008   Fig. 2 height curves, Ts 825 C, Tp 1010/1040/1070/1120 C (SabreTube; the reference reactor)
  bedewy2009   Fig. 2b self-terminating curve, Ts 825 C, Tp 1040 C (SabreTube)
  meshot2009   Fig. 8 summary: rate, terminal height, lifetime at Ts 675-875 C x Tp 900-1120 C (SabreTube)
  plata2009    Ch. 4 Fig. 4a curves (t >= 1 min, H >= 50 um) and Fig. 4b terminal thickness, Tp 860-1200 C
               (platform temperature not stated: 750 C assumed, offsets lv_plata, lt_plata)
  hart2006     thesis Ch. 7 in-situ curves, fresh gas (bx101) and heated-pipe runs (bx106, bx107, bx109, bx116);
               offsets lv_hart, lt_hart. The tube-furnace pretreatment runs (bx115, bx112, bx111, bx110, bx102,
               bx097, bx100) are held out: links.py uses them to test the chemistry-to-growth links.
  li2016       Fig. 8b curves and Fig. 8c rates at 4 moisture levels, 775 C hot-wall tube; offsets lv_li, lt_li
               and a delay t0_li (the coupon heating after rapid insertion)
  byu          BYU's 311/338 sccm C2H4/H2 recipe, 4 nm Fe, 750 C: Syme 2019, Fagergren 2018 (range), Olsen 2024,
               Kane 2018; offsets lv_byu, lt_byu (option C uses these)

Residuals are log heights (10 um floor) or log rates and times. Each curve is thinned to at most 12 points and
weighted so that it counts as 4 independent readings (adjacent points on one digitized curve are not independent).
Priors on every fitted constant enter as extra residuals. Uncertainty: Laplace approximation from the Jacobian of
the weighted residuals at the optimum, cov = s2 (J^T J)^-1, with s2 the data residuals' reduced chi-square
(floored at 1). Written to out/fit.json; per-dataset residuals to out/fit_table.csv and .md.

    OMP_NUM_THREADS=1 nice -n 10 python fit.py
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import catalyst as C  # noqa: E402

TWIN = Path(os.environ.get("TWIN_ROOT", "/home/runner/work/autonomous-cnt-growth/twin-truth")) / "twin"
LIT = TWIN / "data" / "literature"
OUT = HERE / "out"
CHEM = json.loads((OUT / "chem_inputs.json").read_text())

H_FLOOR = 10.0            # um
PTS_PER_CURVE = 12
READINGS_PER_CURVE = 4.0
SIG_CURVE = 0.15          # log units per independent reading on a digitized curve
PPM_UNSTATED = 10.0       # water where the source gives none (assumed)


def X_of(key: str, ppm: float) -> dict:
    c = CHEM[key]
    X = {k: c[k] for k in ("X_C2H4", "X_C2H2", "X_ACT_other", "X_TAR", "X_H2", "X_C3H6")}
    X["X_H2O"] = ppm * 1e-6
    return X


def thin(t, h, n=PTS_PER_CURVE):
    t, h = np.asarray(t, float), np.asarray(h, float)
    if len(t) <= n:
        return t, h
    targets = np.linspace(t.min(), t.max(), n)
    idx = np.unique([int(np.argmin(abs(t - x))) for x in targets])
    return t[idx], h[idx]


# ---------------------------------------------------------------------------------------------- data
def build_items() -> list[dict]:
    """Each item: one condition (one model curve) with its observations."""
    items = []

    def curve(ds, name, key, T, t, h_um, ppm=PPM_UNSTATED, off=None, anneal_min=2.0, anneal_T=None, note=""):
        t, h = thin(t, h_um)
        sig = SIG_CURVE * math.sqrt(len(t) / READINGS_PER_CURVE)
        items.append(dict(ds=ds, name=name, key=key, T=T, ppm=ppm, off=off, anneal_min=anneal_min,
                          anneal_T=anneal_T, obs=[("H", float(a), float(b), sig) for a, b in zip(t, h)], note=note))

    # Meshot 2008, Fig. 2 (SabreTube, Ts 825 C, anneal 2 min)
    d = pd.read_csv(LIT / "growth__meshot2008_fig2_insitu_height.csv", comment="#")
    for (tp, ts), g in d.groupby(["preheat_T_C", "substrate_T_C"]):
        g = g.sort_values("time_s")
        curve("meshot2008", f"Tp{tp}", f"sabre_Tp{tp}", float(ts), g.time_s / 60.0, g.height_mm * 1e3)
    # Bedewy 2009, Fig. 2b self-termination (Ts 825, Tp 1040)
    d = pd.read_csv(LIT / "growth__bedewy2009_fig2b_insitu_height.csv", comment="#")
    g = d[d.curve == "self-termination"].sort_values("time_min")
    g = g[g.time_min >= 0.3]
    curve("bedewy2009", "self-termination", "sabre_Tp1040", 825.0, g.time_min, g.height_mm * 1e3)
    # Meshot 2009 summary (SabreTube; rate um/s, terminal height mm, lifetime min)
    d = pd.read_csv(LIT / "gas-chemistry__Meshot2009_growth_vs_preheat.csv", comment="#")
    for _, r in d.iterrows():
        key = f"sabre_Tp{int(r.Tp_C)}"
        if key not in CHEM:
            continue
        flags = str(r.flags) if isinstance(r.flags, str) else ""
        obs = []
        rate = r.rate_fig8a_um_s if pd.notna(r.rate_fig8a_um_s) else r.rate_fig8d_um_s
        if pd.notna(rate):
            obs.append(("vmax", None, float(rate) * 60.0, 0.3))
        if pd.notna(r.terminal_height_mm):
            sig = 0.5 if "near zero" in flags else 0.3
            if "lower bound" in flags:
                sig = 0.4
            obs.append(("Hterm", None, float(r.terminal_height_mm) * 1e3, sig))
        if pd.notna(r.catalyst_lifetime_min):
            obs.append(("tc", None, float(r.catalyst_lifetime_min), 0.4 if "by hand" in flags else 0.3))
        items.append(dict(ds="meshot2009", name=f"Ts{int(r.Ts_C)}_Tp{int(r.Tp_C)}", key=key, T=float(r.Ts_C),
                          ppm=PPM_UNSTATED, off=None, anneal_min=2.0, anneal_T=None, obs=obs, note=flags))
    # Plata 2009 thesis Ch. 4 (platform temperature not stated: 750 C assumed)
    d = pd.read_csv(LIT / "growth__plata2009_preheat_kinetics.csv", comment="#")
    s = pd.read_csv(LIT / "growth__plata2009_preheat_summary.csv", comment="#")
    for tp, g in d.groupby("preheater_T_C"):
        g = g.sort_values("time_min")
        g = g[(g.time_min >= 1.0) & (g.height_mm >= 0.05)]
        curve("plata2009", f"Tp{tp}", f"plata_Tp{tp}", 750.0, g.time_min, g.height_mm * 1e3, off="plata",
              anneal_min=2.0)
        srow = s[s.preheater_T_C == tp]
        if len(srow):
            items[-1]["obs"].append(("Hterm", None, float(srow.terminal_thickness_mm.iloc[0]) * 1e3, 0.2))
    # Hart 2006 thesis Ch. 7: fresh and heated-pipe runs (tube-furnace runs held out)
    d = pd.read_csv(LIT / "growth__hart2006_insitu_kinetics.csv", comment="#")
    hart = {"bx101": ("hart_fresh_100_500", 810.0), "bx106": ("hart_hp27.4_50_200", 810.0),
            "bx107": ("hart_hp27.4_100_500", 810.0), "bx109": ("hart_hp23_50_200", 810.0),
            "bx116": ("hart_hp27.4_50_200", 775.0)}
    for rid, (key, T) in hart.items():
        g = d[d.run_id == rid].sort_values("time_min")
        g = g[g.thickness_mm >= 0.02]
        curve("hart2006", rid, key, T, g.time_min, g.thickness_mm * 1e3, off="hart", anneal_min=5.0)
    # Li 2016 Fig. 8b curves and Fig. 8c rates (775 C hot-wall tube, anneal 10 min)
    d = pd.read_csv(LIT / "growth__li2016_fig8.csv", comment="#")
    rc = pd.read_csv(LIT / "growth__li2016_fig8c.csv", comment="#")
    for ppm, g in d.groupby("moisture_ppm"):
        g = g.sort_values("time_min")
        ppm_used = 10.0 if ppm == 15 else float(ppm)            # "<15 ppm" in the source; 10 ppm assumed
        curve("li2016", f"{int(ppm)}ppm", "li2016_775", 775.0, g.time_min, g.height_um, ppm=ppm_used, off="li",
              anneal_min=10.0, note="<15 ppm taken as 10 ppm" if ppm == 15 else "")
        items[-1]["delay"] = "t0_li"
        # Fig. 8c: linear-fit rate over the first 20 min (text); compared with the model's H(20) / 20
        r8c = rc.iloc[int(np.argmin(abs(rc.moisture_ppm - ppm)))]
        items[-1]["obs"].append(("Havg20", 20.0, float(r8c.growth_rate_um_per_min), 0.1))
    # BYU (311/338 sccm C2H4/H2, 4 nm Fe, 750 C; anneal 2 min assumed)
    byu = [("Syme2019", 3.0, 190.0, 0.3), ("Fagergren2018 range, geometric mean", 5.5, math.sqrt(224 * 633), 0.5),
           ("Olsen2024", 30.0, 1000.0, 0.4), ("Kane2018", 50.0, 1300.0, 0.3)]
    items.append(dict(ds="byu", name="311/338 at 750 C", key="byu_311_338", T=750.0, ppm=PPM_UNSTATED, off="byu",
                      anneal_min=2.0, anneal_T=None, obs=[("H", t, h, sg) for _, t, h, sg in byu],
                      note="; ".join(f"{n} {h:.0f} um at {t} min" for n, t, h, _ in byu)))
    return items


# ---------------------------------------------------------------------------------------------- model per item
FIT_NAMES = [k for k, v in C.PARAMS.items() if v[3]] + list(C.OFFSETS)


def unpack(z) -> dict:
    P = C.defaults()
    for nm, val in zip(FIT_NAMES, z):
        sp = C.PARAMS[nm][2] if nm in C.PARAMS else "lin"
        P[nm] = math.exp(val) if sp == "log" else float(val)
    return P


def z_prior():
    z0, sd = [], []
    for nm in FIT_NAMES:
        if nm in C.PARAMS:
            v, s, sp, _, _ = C.PARAMS[nm]
            z0.append(math.log(v) if sp == "log" else v)
            sd.append(s)
        else:
            z0.append(0.0)
            sd.append(C.OFFSET_PRIOR_SD)
    return np.array(z0), np.array(sd)


def predict_item(P: dict, it: dict) -> list[float]:
    lv = P.get(f"lv_{it['off']}", 0.0) if it["off"] else 0.0
    lt = P.get(f"lt_{it['off']}", 0.0) if it["off"] else 0.0
    X = X_of(it["key"], it["ppm"])
    t0 = max(P[it["delay"]], 0.0) if it.get("delay") else 0.0
    times = [max(o[1] - t0, 0.0) for o in it["obs"] if o[1] is not None]
    t_end = max(times + [150.0])
    c = C.curve_const(P, it["T"], X, np.array(times or [1.0]), lv, lt, anneal_min=it["anneal_min"],
                      anneal_T_C=it["anneal_T"], phi0=1.0, n_grid=500, t_end=t_end)
    out, j = [], 0
    for kind, t, val, sig in it["obs"]:
        if kind == "H":
            out.append(float(c["H_at"][j]))
            j += 1
        elif kind == "Havg20":
            out.append(float(c["H_at"][j]) / t)          # H(20 min after gas-on) / 20, delay included
            j += 1
        elif kind == "vmax":
            out.append(c["v_max"])
        elif kind == "Hterm":
            out.append(c["H_term"])
        elif kind == "tc":
            out.append(c["t_c"] if math.isfinite(c["t_c"]) else t_end * 2.0)
    return out


def resid_item(kind, pred, val):
    if kind in ("H", "Hterm"):
        return math.log(pred + H_FLOOR) - math.log(val + H_FLOOR)
    return math.log(max(pred, 1e-6)) - math.log(max(val, 1e-6))


def residuals(z, items, z0, sd, data_only=False):
    P = unpack(z)
    r = []
    for it in items:
        pr = predict_item(P, it)
        for (kind, t, val, sig), p in zip(it["obs"], pr):
            r.append(resid_item(kind, p, val) / sig)
    if data_only:
        return np.array(r)
    return np.concatenate([np.array(r), (np.asarray(z) - z0) / sd])


def table(P, items) -> pd.DataFrame:
    rows = []
    for ds in dict.fromkeys(it["ds"] for it in items):
        res, n_obs, n_cond, what = [], 0, 0, set()
        for it in items:
            if it["ds"] != ds:
                continue
            n_cond += 1
            pr = predict_item(P, it)
            for (kind, t, val, sig), p in zip(it["obs"], pr):
                res.append(resid_item(kind, p, val))
                what.add(kind)
                n_obs += 1
        res = np.array(res)
        rows.append(dict(dataset=ds, conditions=n_cond, observations=n_obs, fitted="+".join(sorted(what)),
                         rms_log=float(np.sqrt(np.mean(res ** 2))), bias_log=float(np.mean(res)),
                         rms_factor=float(np.exp(np.sqrt(np.mean(res ** 2))))))
    return pd.DataFrame(rows)


def main():
    t0 = time.time()
    items = build_items()
    z0, sd = z_prior()
    lb, ub = z0 - 6 * sd, z0 + 6 * sd
    n_data = sum(len(it["obs"]) for it in items)
    print(f"{len(items)} conditions, {n_data} observations, {len(FIT_NAMES)} parameters", flush=True)
    f = lambda z: residuals(z, items, z0, sd)          # noqa: E731
    best = None
    for start in (z0, z0 + 0.3 * sd * np.sign(np.sin(np.arange(len(z0)) + 1.0))):
        r = least_squares(f, np.clip(start, lb + 1e-9, ub - 1e-9), bounds=(lb, ub), diff_step=1e-4, x_scale=sd,
                          max_nfev=4000, method="trf")
        print(f"start: cost {r.cost:.2f}, nfev {r.nfev}, status {r.status}, {time.time() - t0:.0f} s", flush=True)
        if best is None or r.cost < best.cost:
            best = r
    r = best
    Jm = r.jac
    rd = residuals(r.x, items, z0, sd, data_only=True)
    s2 = max(1.0, float(np.sum(rd ** 2)) / max(len(rd) - len(r.x), 1))
    cov = s2 * np.linalg.pinv(Jm.T @ Jm)
    se = np.sqrt(np.clip(np.diag(cov), 0, None))
    P = unpack(r.x)
    at_bound = [nm for nm, x, a, b in zip(FIT_NAMES, r.x, lb, ub) if x - a < 1e-3 or b - x < 1e-3]
    tab = table(P, items)
    OUT.mkdir(exist_ok=True)
    tab.to_csv(OUT / "fit_table.csv", index=False, float_format="%.4g")
    with open(OUT / "fit_table.md", "w") as fh:
        fh.write("| dataset | conditions | observations | fitted | RMS log residual | bias (log) | RMS as a factor |\n")
        fh.write("|---|---|---|---|---|---|---|\n")
        for _, q in tab.iterrows():
            fh.write(f"| {q.dataset} | {q.conditions} | {q.observations} | {q.fitted} | {q.rms_log:.2f} | "
                     f"{q.bias_log:+.2f} | {q.rms_factor:.2f} |\n")
    par = {}
    for nm, x, e in zip(FIT_NAMES, r.x, se):
        sp = C.PARAMS[nm][2] if nm in C.PARAMS else "lin"
        par[nm] = dict(value=math.exp(x) if sp == "log" else float(x), space=sp, z=float(x), se_z=float(e),
                       lo68=math.exp(x - e) if sp == "log" else float(x - e),
                       hi68=math.exp(x + e) if sp == "log" else float(x + e),
                       prior=C.PARAMS[nm][0] if nm in C.PARAMS else 0.0,
                       prior_sd=C.PARAMS[nm][1] if nm in C.PARAMS else C.OFFSET_PRIOR_SD)
    per_item = []
    for it in items:
        pr = predict_item(P, it)
        for (kind, t, val, sig), p in zip(it["obs"], pr):
            per_item.append(dict(ds=it["ds"], name=it["name"], kind=kind, t_min=t, obs=val, model=p, sigma=sig))
    pd.DataFrame(per_item).to_csv(OUT / "fit_points.csv", index=False, float_format="%.5g")
    res = dict(method="scipy least_squares (trf), log residuals with priors; Laplace covariance s2 (J^T J)^-1",
               s2=s2, cost=float(r.cost), n_data=len(rd), n_params=len(r.x), status=int(r.status),
               message=str(r.message), at_bound=at_bound, names=FIT_NAMES, z=[float(x) for x in r.x],
               cov=cov.tolist(), params={k: P[k] for k in FIT_NAMES}, table=par,
               settings=dict(H_FLOOR=H_FLOOR, PTS_PER_CURVE=PTS_PER_CURVE, READINGS_PER_CURVE=READINGS_PER_CURVE,
                             SIG_CURVE=SIG_CURVE, PPM_UNSTATED=PPM_UNSTATED),
               seconds=time.time() - t0)
    (OUT / "fit.json").write_text(json.dumps(res, indent=1) + "\n")
    print(tab.to_string(index=False))
    print("s2", round(s2, 2), "at bound", at_bound)
    for nm in FIT_NAMES:
        q = par[nm]
        print(f"{nm:9s} {q['value']:.4g}  (68 %: {q['lo68']:.4g} to {q['hi68']:.4g}); prior {q['prior']}")
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
