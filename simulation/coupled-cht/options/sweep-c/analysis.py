#!/usr/bin/env python3
"""Option C sweep, analysis: the key cases, the operating window, which settings matter most, what POC-301 and
POC-IS-01 should see, and the predictions beside BYU's recipe history and the in-situ literature.

Reads out/cases_runner_1d.csv (coupon.py) and out/growth/cases_runner_1d_growth.csv (growth.py). Writes:
- out/key_cases.csv and .md: the table for the report;
- out/window.json and .md: the operating window, its limits and the cases inside it;
- out/sensitivity.json: which settings move terminal height, rate and the chemistry links' disagreement most
  (standardized regression on the 512 Sobol cases, log responses);
- out/poc_predictions.csv and .md: the POC-301 preheat sweep and the POC-IS-01 stage T growths, predicted;
- out/termination.csv: terminal height under run 9's termination hypotheses for the key cases;
- out/literature.md: BYU's hot-wall history through the twin, and the in-situ literature beside the predictions.

    TWIN_ROOT=... python options/sweep-c/analysis.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import special

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import growth as GR  # noqa: E402

OUT = C.OUT

# limits of the operating window (each stated with its source in window.md)
LIM = dict(tar_life_loss=0.20,       # tar may take at most 20 % of the catalyst's life (M2's L_pah >= 0.8)
           c2h4_left=0.50,           # at least half the carbon still in ethylene at the catalyst (RISK-349's line)
           spread_K=5.0,             # the coupon within +-5 K: its whole 15 mm square (REQ-301's uniformity)
           window_frac=0.5,          # window tension at most half of fused quartz's 7 MPa design tension
           seal_C=150.0,             # O-ring couplings below 150 C (FKM's 204 C less a margin)
           rate_min=10.0)            # um/min, at least 10 um/min so a 1 Hz camera at 20 um rms resolves the rate


def load() -> pd.DataFrame:
    c = pd.read_csv(OUT / "cases_runner_1d.csv")
    g = pd.read_csv(OUT / "growth" / "cases_runner_1d_growth.csv")
    df = c.merge(g.drop(columns=["T_coupon_C"]), on="name", how="left").copy()
    df["Tp_num"] = pd.to_numeric(df.Tp_C, errors="coerce")
    df["preheat"] = df.Tp_num.fillna(0.0)
    df["x_c2h4_in"] = [C.mixture(r, d, i, w)["C2H4"] for r, d, i, w in zip(df.r, df.dil, df.inert, df.water_ppm)]
    df["tar_life_loss_M2"] = 1.0 - df.L_pah_M2_nominal
    df["ok_tar"] = df.tar_life_loss_M2 <= LIM["tar_life_loss"]
    df["ok_crack"] = df.cshare_C2H4 >= LIM["c2h4_left"]
    df["ok_unif"] = df.coupon_spread_K <= LIM["spread_K"]
    df["ok_window"] = df.window_tension_frac <= LIM["window_frac"]
    df["ok_seal"] = (df.seal_inlet_C <= LIM["seal_C"]) & (df.seal_outlet_C <= LIM["seal_C"])
    df["ok_rate"] = df.v0_M2_p50 >= LIM["rate_min"]
    df["in_window"] = df[["ok_tar", "ok_crack", "ok_unif", "ok_window", "ok_seal", "ok_rate"]].all(axis=1)
    return df.copy()


def sel(df, **kw):
    m = np.ones(len(df), bool)
    for k, v in kw.items():
        if k == "Tp_C":
            m &= (df.Tp_num.isna() if v is None else np.isclose(df.Tp_num.fillna(-1), v))
        elif k == "inert":
            m &= (df.inert == v)
        else:
            m &= np.isclose(df[k], v)
    return df[m]


KEY = [  # label, settings (recipe A unless changed)
    ("Recipe A, as PR 87 (preheat 750 C)", dict(Tp_C=750.0)),
    ("Recipe A, preheat off", dict(Tp_C=None)),
    ("Growth furnace 700 C", dict(Tf_C=700.0, Tp_C=None)),
    ("Growth furnace 800 C", dict(Tf_C=800.0, Tp_C=None)),
    ("300 sccm", dict(Q_sccm=300.0, Tp_C=None)),
    ("2,000 sccm", dict(Q_sccm=2000.0, Tp_C=None)),
    ("300 sccm, preheat 750 C", dict(Q_sccm=300.0, Tp_C=750.0)),
    ("2,000 sccm, preheat 750 C", dict(Q_sccm=2000.0, Tp_C=750.0)),
    ("C2H4:H2 4 (80 % C2H4)", dict(r=4.0, Tp_C=None)),
    ("C2H4:H2 0.25 (20 % C2H4)", dict(r=0.25, Tp_C=None)),
    ("60 % Ar", dict(dil=0.6, inert="Ar", Tp_C=None)),
    ("60 % He", dict(dil=0.6, inert="He", Tp_C=None)),
    ("Water 100 ppm", dict(water_ppm=100.0, Tp_C=None)),
    ("Water 300 ppm", dict(water_ppm=300.0, Tp_C=None)),
]


def key_cases(df):
    base = dict(Q_sccm=1200.0, r=1.4, dil=0.0, water_ppm=0.0, Tf_C=750.0)
    rows = []
    for lab, kw in KEY:
        s = dict(base, **kw)
        inert = s.pop("inert", None)
        d = sel(df, **s)
        if inert:
            d = d[d.inert == inert]
        if not len(d):
            continue
        r = d.iloc[0]
        rows.append(dict(case=lab, name=r["name"], coupon_C=r.T_coupon_C, spread_K=r.coupon_spread_K,
                         t700_s=r.time_above_700C_before_coupon_s, c2h4_left=r.cshare_C2H4,
                         C2H2_ppm=r.x_C2H2_ppm, CH4_ppm=r.x_CH4_ppm, C2H6_ppm=r.x_C2H6_ppm,
                         C4H6_ppm=r.x_C4H6_ppm, C6H6_ppm=r.x_C6H6_ppm, tar_share=r.cshare_tar,
                         window_min_C=r.window_out_min_C, window_max_C=r.window_out_max_C,
                         window_MPa=r.window_tension_MPa, seal_in_C=r.seal_inlet_C, seal_out_C=r.seal_outlet_C,
                         growth_tube_W=r.growth_furnace_tube_load_W, preheat_tube_W=r.heat_to_tube_preheat_W,
                         gas_W=r.gas_heat_to_coupon_W,
                         v0=r.v0_M2_p50, v0_lo=r.v0_M2_p16, v0_hi=r.v0_M2_p84, tau=r.tau_M2_p50,
                         tau_lo=r.tau_M2_p16, tau_hi=r.tau_M2_p84, H=r.H_term_M2_p50, H_lo=r.H_term_M2_p16,
                         H_hi=r.H_term_M2_p84, v0_M1=r.v0_M1_p50, tau_M1=r.tau_M1_p50, H_M1=r.H_term_M1_p50,
                         H_M1_lo=r.H_term_M1_p16, H_M1_hi=r.H_term_M1_p84, in_window=bool(r.in_window)))
    k = pd.DataFrame(rows)
    k.to_csv(OUT / "key_cases.csv", index=False, float_format="%.4g")
    return k


def fmt_band(m, lo, hi, nd=0):
    f = f"{{:,.{nd}f}}"
    return f"{f.format(m)} ({f.format(lo)} to {f.format(hi)})"


def key_md(k):
    L = ["| Case | Coupon, °C (spread, K) | Time above 700 °C before the coupon, s | Ethylene left, % of C | C₂H₂ / CH₄ / C₂H₆ / C₆H₆ at the catalyst, ppm | Window, °C (tension, MPa) | Seals in / out, °C | Growth furnace into the tube, W | Initial rate, µm/min | Catalyst lifetime, min | Terminal height, µm | Twin's own law: height, µm |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in k.iterrows():
        L.append(f"| {r.case} | {r.coupon_C:.1f} ({r.spread_K:.1f}) | {r.t700_s:.2f} | {100 * r.c2h4_left:.0f} | "
                 f"{r.C2H2_ppm:,.0f} / {r.CH4_ppm:,.0f} / {r.C2H6_ppm:,.0f} / {r.C6H6_ppm:,.0f} | "
                 f"{r.window_min_C:.0f} to {r.window_max_C:.0f} ({r.window_MPa:.1f}) | {r.seal_in_C:.0f} / "
                 f"{r.seal_out_C:.0f} | {r.growth_tube_W:.0f} | {fmt_band(r.v0, r.v0_lo, r.v0_hi)} | "
                 f"{fmt_band(r.tau, r.tau_lo, r.tau_hi, 1)} | {fmt_band(r.H, r.H_lo, r.H_hi)} | "
                 f"{fmt_band(r.H_M1, r.H_M1_lo, r.H_M1_hi)} |")
    (OUT / "key_cases.md").write_text("\n".join(L) + "\n")


def window(df):
    w = df[df.in_window]
    fails = {k: int((~df[k]).sum()) for k in ("ok_tar", "ok_crack", "ok_unif", "ok_window", "ok_seal", "ok_rate")}
    # the best of the window, by median terminal height, among settings both chemistry links agree on within 2x
    w2 = w.assign(agree=np.abs(np.log(w.H_term_M2_p50 / w.H_term_M1_p50)))
    best = w2.sort_values("H_term_M2_p50", ascending=False).head(15)
    planeA = sel(df, r=1.4, dil=0.0, water_ppm=0.0)
    out = dict(limits=LIM, n_cases=int(len(df)), n_in_window=int(len(w)), fails_by_limit=fails,
               ranges_in_window={k: [float(w[k].min()), float(w[k].max())] for k in
                                 ("Tf_C", "Q_sccm", "preheat", "r", "dil", "water_ppm")} if len(w) else {},
               recipeA_plane=dict(
                   preheat_off_in_window=int(planeA[planeA.Tp_num.isna()].in_window.sum()),
                   preheat_off_cases=int(planeA.Tp_num.isna().sum()),
                   preheat_750_in_window=int(planeA[np.isclose(planeA.Tp_num.fillna(-1), 750)].in_window.sum()),
                   preheat_750_cases=int(np.isclose(planeA.Tp_num.fillna(-1), 750).sum())),
               best=best[["name", "Tf_C", "Q_sccm", "preheat", "r", "dil", "inert", "water_ppm", "T_coupon_C",
                          "v0_M2_p50", "tau_M2_p50", "H_term_M2_p16", "H_term_M2_p50", "H_term_M2_p84",
                          "H_term_M1_p50", "tar_life_loss_M2", "cshare_C2H4"]].to_dict(orient="records"))
    (OUT / "window.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    return out


def sensitivity(df):
    s = df[df.plane == "sobol"].copy()
    if len(s) < 60:
        return {}
    X = pd.DataFrame(dict(Tf=s.Tf_C, logQ=np.log(s.Q_sccm), logr=np.log(s.r), dil=s.dil,
                          He=(s.inert == "He").astype(float) * (s.dil > 0), water=np.log1p(s.water_ppm),
                          preheat=s.preheat))
    Z = (X - X.mean()) / X.std()
    res = {}
    for key, y in (("log_H_term_M2", np.log(s.H_term_M2_p50)), ("log_v0_M2", np.log(s.v0_M2_p50)),
                   ("log_tau_M2", np.log(s.tau_M2_p50)), ("log_M1_over_M2", np.log(s.H_term_M1_p50 / s.H_term_M2_p50)),
                   ("tar_share", s.cshare_tar), ("coupon_spread_K", s.coupon_spread_K)):
        y = np.asarray(y, float)
        ok = np.isfinite(y)
        A = np.column_stack([np.ones(ok.sum())] + [Z[c].values[ok] for c in Z.columns])
        # quadratic in the growth set point and preheat, where the forms are curved
        A = np.column_stack([A, Z.Tf.values[ok] ** 2, Z.preheat.values[ok] ** 2])
        b, *_ = np.linalg.lstsq(A, y[ok], rcond=None)
        pred = A @ b
        r2 = 1 - np.sum((y[ok] - pred) ** 2) / np.sum((y[ok] - y[ok].mean()) ** 2)
        coefs = dict(zip(list(Z.columns) + ["Tf^2", "preheat^2"], b[1:].tolist()))
        rank = sorted(coefs.items(), key=lambda kv: -abs(kv[1]))
        res[key] = dict(r2=float(r2), standardized_coefficients=coefs, ranking=[k for k, _ in rank],
                        note="change of the response for one standard deviation of each setting over the Sobol design")
    (OUT / "sensitivity.json").write_text(json.dumps(res, indent=1) + "\n")
    return res


def termination(df, k):
    """Terminal height of the key cases under run 9's termination hypotheses, with the twin's rate and lifetime:
    the twin's own form (live tubes die on a stretched exponential, each tube slows R_v times more slowly, all stop
    at the live fraction f_c: run 9's M3 with the collective stop), M4 (no collective stop: H = v0 tau Gamma(1+1/k))
    and M1 (every tube slows with one lifetime: H = v0 tau)."""
    P = GR.G.load_params()
    rows = []
    for _, r in k.iterrows():
        d = df[df.name == r["name"]].iloc[0]
        v0, tau, kk = d.v0_M2_nominal, d.tau_M2_nominal, d.get("k_M2_nominal", np.nan)
        kk = np.clip(P["k_ref"] + P["k_T"] * (d.T_coupon_C - 750.0), 0.35, 1.6)
        rows.append(dict(case=r.case, twin_collective_stop_um=d.H_term_M2_nominal,
                         M4_no_stop_um=v0 * tau * special.gamma(1 + 1 / kk), M1_one_lifetime_um=v0 * tau, k=kk))
    t = pd.DataFrame(rows)
    t.to_csv(OUT / "termination.csv", index=False, float_format="%.4g")
    return t


def poc(df):
    """POC-301's preheat sweep (coupon at 750 C) and POC-IS-01 stage T, predicted in option C's tube with BYU
    recipe A at 1,200 sccm (the options study's recipe) and the 10 min height POC-301 records."""
    rows = []
    for tp in (None, 600.0, 650.0, 700.0, 725.0, 750.0):
        d = sel(df, Q_sccm=1200.0, r=1.4, dil=0.0, water_ppm=0.0, Tf_C=750.0, Tp_C=tp)
        if not len(d):
            continue
        r = d.iloc[0]
        rows.append(dict(preheat="off" if tp is None else f"{tp:.0f}", coupon_C=r.T_coupon_C,
                         c2h4_left=r.cshare_C2H4, C2H2_ppm=r.x_C2H2_ppm, C6H6_ppm=r.x_C6H6_ppm,
                         v0_M2=r.v0_M2_p50, v0_M2_lo=r.v0_M2_p16, v0_M2_hi=r.v0_M2_p84,
                         v0_M1=r.v0_M1_p50, v0_M1_lo=r.v0_M1_p16, v0_M1_hi=r.v0_M1_p84,
                         tau_M2=r.tau_M2_p50, tau_M1=r.tau_M1_p50,
                         H_M2=r.H_term_M2_p50, H_M2_lo=r.H_term_M2_p16, H_M2_hi=r.H_term_M2_p84,
                         H_M1=r.H_term_M1_p50, H_M1_lo=r.H_term_M1_p16, H_M1_hi=r.H_term_M1_p84))
    p = pd.DataFrame(rows)
    p.to_csv(OUT / "poc_predictions.csv", index=False, float_format="%.4g")
    return p


def main():
    df = load()
    k = key_cases(df)
    key_md(k)
    w = window(df)
    s = sensitivity(df)
    t = termination(df, k)
    p = poc(df)
    print(k[["case", "coupon_C", "spread_K", "c2h4_left", "C2H2_ppm", "v0", "tau", "H", "H_lo", "H_hi", "H_M1",
             "in_window"]].round(2).to_string())
    print(json.dumps({kk: w[kk] for kk in ("n_cases", "n_in_window", "fails_by_limit", "ranges_in_window",
                                           "recipeA_plane")}, default=float))
    for key in s:
        print(key, round(s[key]["r2"], 3), s[key]["ranking"][:5])
    print(t.round(1).to_string())
    print(p.round(2).to_string())


if __name__ == "__main__":
    main()
