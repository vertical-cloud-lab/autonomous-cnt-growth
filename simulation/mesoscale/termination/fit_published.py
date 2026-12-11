#!/usr/bin/env python3
"""Fit the termination hypotheses (models.py) to published growth curves, with parameter uncertainty.

Height-only curves can separate only four classes (models.py): smooth decay (M1), decay or linear
growth then an abrupt stop (M1s; M2 and M3 have the same height curves), a spread of lifetimes (M4,
stretched) and a height-limited supply (M5). Where a source gives height and average density of the
same recipe (Li et al. 2016), the density separates "each tube slows" (constant density: M1, M1s, M5)
from "fewer tubes" (density falling: M2, M3, M4); average density is m(t) / H(t).

Joint fits are held to physical values: initial density rho0 from 0.003 to 0.3 g/cm3 (as-grown forests are
0.01 to 0.1 g/cm3; Li's highest average is 0.07), and the "c" variants add a dense top crust laid down in the
first 5 um (models.with_crust) of at most 250 ug/cm2, which is 0.5 g/cm3 over 5 um. The crust variants test
whether a dense top layer, rather than fewer growing tubes, could explain a falling average density.

Noise: each observable's noise level is unknown and profiled out (Gaussian, constant per observable),
so -2 ln L = sum_obs n_obs ln(RSS_obs / n_obs); AICc ranks the models. Uncertainty: 16th to 84th
percentiles over a residual bootstrap of the AICc-best model (--boot fits per curve).

    python fit_published.py --out ../out/termination        # about 5 min
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

sys.path.insert(0, str(Path(__file__).resolve().parent))
import models as M  # noqa: E402

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data" / "growth_curves"
EIN = HERE.parent.parent / "growth-kinetics" / "data" / "einarsson2008_fig3.csv"

# height-only model variants: (function of t and params -> H, parameter names)
HMODELS = {
    "M1": (lambda t, v0, tau, t0: M.m1(t, v0, tau, 0.03, t0)[0], ["v0", "tau", "t0"]),
    "M1s": (lambda t, v0, tau, ts, t0: M.m1s(t, v0, tau, ts, 0.03, t0)[0], ["v0", "tau", "ts", "t0"]),
    "M4": (lambda t, v0, tau_d, k, t0: M.m4(t, v0, tau_d, k, 0.03, t0)[0], ["v0", "tau_d", "k", "t0"]),
    "M5": (lambda t, v0, LD, t0: M.m5(t, v0, LD, 0.03, t0)[0], ["v0", "LD", "t0"]),
}
BOUNDS = {"v0": (1e-5, 1e3), "tau": (0.1, 1e7), "ts": (0.1, 1e6), "t0": (1e-3, 1e5), "tau_d": (0.1, 1e7),
          "k": (0.15, 8.0), "LD": (1e-3, 1e7), "rho0": (1e-4, 3.0), "fc": (1e-4, 0.9999), "tau_v": (0.1, 1e7),
          "mc": (1e-2, 1e4)}
JBOUNDS = dict(BOUNDS, rho0=(0.003, 0.3), mc=(1e-2, 250.0))  # physical limits for the joint fits (docstring)


def load_sets():
    """Return a list of dicts: name, source, t (s), H (um), and optional rho_avg (g/cm3) on t_rho."""
    sets = []
    d = pd.read_csv(DATA / "puretzky2005_fig12a.csv", comment="#")
    d = pd.concat([d, pd.read_csv(DATA / "puretzky2005_fig12b.csv", comment="#")])
    for T, g in d.groupby("temperature_C"):
        if len(g) >= 6:
            sets.append(dict(name=f"Puretzky2005 {T} C", src="doi:10.1007/s00339-005-3256-7, Fig. 12",
                             t=g.time_s.values, H=g.length_um.values))
    d = pd.read_csv(DATA / "futaba2005_fig1.csv", comment="#")
    sets.append(dict(name="Futaba2005 Fig1", src="doi:10.1103/PhysRevLett.95.056104, Fig. 1",
                     t=np.r_[0.0, d.time_min.values * 60], H=np.r_[0.0, d.height_um.values]))
    d = pd.read_csv(DATA / "meshot2020_fig6b.csv", comment="#")
    for c, g in d.groupby("catalyst"):
        sets.append(dict(name=f"Meshot2020 {c}", src="doi:10.1016/j.carbon.2019.12.023, Fig. 6b",
                         t=g.time_min.values * 60, H=g.height_um.values))
    d = pd.read_csv(DATA / "vinten2010_fig3a.csv", comment="#")
    sets.append(dict(name="Vinten2010 Fig3a 900 C", src="doi:10.1088/0957-4484/21/3/035603, Fig. 3a",
                     t=d.time_s.values, H=d.height_um.values))
    d = pd.read_csv(DATA / "xiang2007_figS1a.csv", comment="#")
    sets.append(dict(name="Xiang2007 S1a ACCVD", src="doi:10.1021/jp710730x, Fig. S1a",
                     t=d.time_min.values * 60, H=d.length_um.values))
    d = pd.read_csv(DATA / "puretzky2008_fig3a.csv", comment="#")
    sets.append(dict(name="Puretzky2008 Fig3a 730 C", src="doi:10.1088/0957-4484/19/05/055605, Fig. 3a",
                     t=d.time_min.values * 60, H=d.length_um.values))
    d = pd.read_csv(DATA / "li2016_fig3a.csv", comment="#")
    d = d[d.panel == "main"]
    sets.append(dict(name="Li2016 Fig3a", src="doi:10.1021/acs.jpcc.6b02878, Fig. 3a",
                     t=d.time_min.values * 60, H=d.height_um.values))
    d = pd.read_csv(DATA / "li2016_fig8bd.csv", comment="#")
    for mo, g in d.groupby("moisture_ppm"):
        h = g[g.panel == "8b"].sort_values("time_min")
        r = g[g.panel == "8d"].sort_values("time_min")
        sets.append(dict(name=f"Li2016 {mo} ppm", src="doi:10.1021/acs.jpcc.6b02878, Fig. 8b and 8d",
                         t=np.r_[0.0, h.time_min.values * 60], H=np.r_[0.0, h.value.values],
                         t_rho=r.time_min.values * 60, rho=r.value.values * 1e-3))
    if EIN.exists():
        d = pd.read_csv(EIN, comment="#")
        for (T, P), g in d.groupby(["temperature_C", "pressure_Pa"]):
            sets.append(dict(name=f"Einarsson2008 {T} C {P} Pa", src="doi:10.1016/j.carbon.2008.02.021, Fig. 3",
                             t=g.time_s.values, H=g.thickness_um.values, group="einarsson"))
    return sets


def starts(names, t, H):
    T = max(t.max(), 1.0)
    Hf = max(np.nanmax(H), 1e-3)
    v = max(np.nanmax(np.diff(H) / np.maximum(np.diff(t), 1e-9)), Hf / T)
    b = dict(v0=v, tau=T / 2, ts=0.8 * T, t0=max(0.01 * T, 1e-2), tau_d=T / 2, k=1.0, LD=Hf, rho0=0.03, fc=0.3,
             tau_v=T, mc=30.0)
    out = [b]
    for f in (0.25, 3.0):
        c = dict(b)
        c.update(tau=T * f, tau_d=T * f, ts=min(0.98 * T, 0.5 * T * (1 + f / 3)), LD=Hf * f, k=0.6 if f < 1 else 2.0,
                 fc=0.6 if f < 1 else 0.1, tau_v=T * f * 2)
        out.append(c)
    return [[s[n] for n in names] for s in out]


def fit_height(model, t, H, x0s=None):
    f, names = HMODELS[model]
    lo = np.log([BOUNDS[n][0] for n in names]); hi = np.log([BOUNDS[n][1] for n in names])
    best = None
    for x0 in (x0s or starts(names, t, H)):
        x0 = np.clip(np.log(x0), lo + 1e-6, hi - 1e-6)
        try:
            r = least_squares(lambda lp: f(t, *np.exp(lp)) - H, x0, bounds=(lo, hi), max_nfev=4000)
        except Exception:  # noqa: BLE001
            continue
        rss = float(np.sum(r.fun ** 2))
        if best is None or rss < best[0]:
            best = (rss, np.exp(r.x))
    return best


def aicc(nll2, k, n):
    return nll2 + 2 * k + 2 * k * (k + 1) / max(n - k - 1, 1)


JMODELS = {  # joint height + average density (Li 2016): the full models with rho0
    "M1": ["v0", "tau", "rho0", "t0"], "M1s": ["v0", "tau", "ts", "rho0", "t0"],
    "M2": ["v0", "tau_d", "k", "fc", "rho0", "t0"], "M3": ["v0", "tau_v", "tau_d", "fc", "rho0", "t0"],
    "M4": ["v0", "tau_d", "k", "rho0", "t0"], "M5": ["v0", "LD", "rho0", "t0"],
}
JMODELS.update({k + "c": v + ["mc"] for k, v in list(JMODELS.items())})


def joint_pred(model, p, t, trho):
    f = M.MODELS[model][0]
    H = f(t, *p)[0]
    Hr, mr = f(trho, *p)
    with np.errstate(divide="ignore", invalid="ignore"):
        rho = np.where(Hr > 0, mr / Hr / M.G_UM_TO_UG_CM2, np.nan)
    return H, rho


def fit_joint(model, t, H, trho, rho, x0s=None):
    names = JMODELS[model]
    lo = np.log([JBOUNDS[n][0] for n in names]); hi = np.log([JBOUNDS[n][1] for n in names])
    # two-stage: weights from a first pass, then the profiled likelihood (iteratively reweighted)
    best = None
    for x0 in (x0s or starts(names, t, H)):
        x = np.clip(np.log(x0), lo + 1e-6, hi - 1e-6)
        wH, wr = 1.0 / max(np.std(H) * 0.05, 1e-6), 1.0 / max(np.std(rho) * 0.05, 1e-9)
        for _ in range(4):
            def res(lp):
                Hp, rp = joint_pred(model, np.exp(lp), t, trho)
                rp = np.nan_to_num(rp, nan=1e3)
                return np.r_[(Hp - H) * wH, (rp - rho) * wr]
            try:
                r = least_squares(res, x, bounds=(lo, hi), max_nfev=3000)
            except Exception:  # noqa: BLE001
                break
            x = r.x
            Hp, rp = joint_pred(model, np.exp(x), t, trho)
            sH = np.sqrt(np.mean((Hp - H) ** 2)) + 1e-9
            sr = np.sqrt(np.mean((np.nan_to_num(rp, nan=1e3) - rho) ** 2)) + 1e-12
            wH, wr = 1 / sH, 1 / sr
        Hp, rp = joint_pred(model, np.exp(x), t, trho)
        nll2 = len(H) * np.log(np.mean((Hp - H) ** 2) + 1e-30) + len(rho) * np.log(np.mean((np.nan_to_num(rp, nan=1e3) - rho) ** 2) + 1e-30)
        if best is None or nll2 < best[0]:
            rr = np.nan_to_num(rp, nan=1e3) - rho
            best = (float(nll2), np.exp(x), float(np.sqrt(np.mean((Hp - H) ** 2))), float(np.sqrt(np.mean(rr ** 2))))
    return best


def at_bound(names, p, tol=1.02):
    """Names of parameters within 2 % (in log) of a joint-fit bound: not identified by these data."""
    out = []
    for n, v in zip(names, p):
        lo, hi = JBOUNDS[n]
        if v < lo * tol or v > hi / tol:
            out.append(n)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(HERE.parent / "out" / "termination"))
    ap.add_argument("--boot", type=int, default=100)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(2026)
    t0 = time.time()
    results = []
    for ds in load_sets():
        t, H = np.asarray(ds["t"], float), np.asarray(ds["H"], float)
        o = np.argsort(t)
        t, H = t[o], H[o]
        n = len(t)
        row = {"name": ds["name"], "source": ds["src"], "n": n, "height_only": {}}
        for m in HMODELS:
            b = fit_height(m, t, H)
            k = len(HMODELS[m][1]) + 1  # + noise level
            row["height_only"][m] = {"rss": b[0], "aicc": aicc(n * np.log(b[0] / n + 1e-30), k, n),
                                     "params": dict(zip(HMODELS[m][1], b[1].tolist())),
                                     "rmse_um": float(np.sqrt(b[0] / n))}
        best = min(row["height_only"], key=lambda m: row["height_only"][m]["aicc"])
        amin = row["height_only"][best]["aicc"]
        for m in row["height_only"]:
            row["height_only"][m]["daicc"] = row["height_only"][m]["aicc"] - amin
        row["best_height_only"] = best
        # residual bootstrap of the best height-only model
        if ds.get("group") != "einarsson" or a.boot > 0:
            f, names = HMODELS[best]
            p = np.array([row["height_only"][best]["params"][nm] for nm in names])
            fitH = f(t, *p)
            resid = H - fitH
            boots = []
            nb = a.boot if ds.get("group") != "einarsson" else max(20, a.boot // 5)
            for _ in range(nb):
                Hb = fitH + rng.choice(resid, n, replace=True)
                bb = fit_height(best, t, Hb, x0s=[p.tolist()])
                if bb is not None:
                    boots.append(bb[1])
            boots = np.array(boots)
            row["best_params_ci"] = {nm: {"fit": float(p[i]), "p16": float(np.percentile(boots[:, i], 16)),
                                          "p84": float(np.percentile(boots[:, i], 84))} for i, nm in enumerate(names)}
        if "rho" in ds:
            trho, rho = np.asarray(ds["t_rho"], float), np.asarray(ds["rho"], float)
            row["joint"] = {}
            for m in JMODELS:
                b = fit_joint(m, t, H, trho, rho)
                k = len(JMODELS[m]) + 2
                row["joint"][m] = {"nll2": b[0], "aicc": aicc(b[0], k, n + len(rho)),
                                   "params": dict(zip(JMODELS[m], b[1].tolist())),
                                   "rmse_H_um": b[2], "rmse_rho_g_cm3": b[3], "at_bound": at_bound(JMODELS[m], b[1])}
            bj = min(row["joint"], key=lambda m: row["joint"][m]["aicc"])
            for m in row["joint"]:
                row["joint"][m]["daicc"] = row["joint"][m]["aicc"] - row["joint"][bj]["aicc"]
            row["best_joint"] = bj
            # residual bootstrap of the best joint model (residuals resampled within each observable)
            pj = np.array([row["joint"][bj]["params"][nm] for nm in JMODELS[bj]])
            Hf, rf = joint_pred(bj, pj, t, trho)
            eH, er = H - Hf, rho - rf
            bootj = []
            for _ in range(max(20, a.boot // 2)):
                bb = fit_joint(bj, t, Hf + rng.choice(eH, n, replace=True), trho,
                               rf + rng.choice(er, len(rho), replace=True), x0s=[pj.tolist()])
                if bb is not None:
                    bootj.append(bb[1])
            bootj = np.array(bootj)
            row["best_joint_ci"] = {nm: {"fit": float(pj[i]), "p16": float(np.percentile(bootj[:, i], 16)),
                                         "p84": float(np.percentile(bootj[:, i], 84))}
                                    for i, nm in enumerate(JMODELS[bj])}
            row["rho_data_g_cm3"] = {"t_s": trho.tolist(), "rho": rho.tolist()}
        row["data"] = {"t_s": t.tolist(), "H_um": H.tolist()}
        results.append(row)
        print(f"{ds['name']:32s} n={n:4d} best(H) {best:4s} " +
              " ".join(f"{m}:{row['height_only'][m]['daicc']:.1f}" for m in HMODELS) +
              (f" | joint best {row['best_joint']} " + " ".join(f"{m}:{row['joint'][m]['daicc']:.1f}" for m in JMODELS) if "joint" in row else ""),
              flush=True)
    summ = {}
    for r in results:
        g = "Einarsson2008 (25 curves)" if r["name"].startswith("Einarsson") else r["name"]
        summ.setdefault(g, {}).setdefault(r["best_height_only"], 0)
        summ[g][r["best_height_only"]] += 1
    (out / "published_fits.json").write_text(json.dumps({"fits": results, "best_counts": summ,
                                                         "wall_s": round(time.time() - t0, 1)}, indent=1, default=float))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
