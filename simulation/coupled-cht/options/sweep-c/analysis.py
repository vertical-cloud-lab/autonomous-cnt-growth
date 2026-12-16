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
# full scales of the growth BOM's mass flow controllers (design/growth/bom.csv G24 to G27), sccm: reported beside the
# window, not part of it (a larger controller is a cheap change)
MFC_SCCM = dict(C2H4=1000.0, H2=1000.0, AR=2000.0, HE=1000.0)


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
    # the same limits with the twin's own law in place of the species link (it charges all conversion to tar)
    df["in_window_M1"] = (df.ok_crack & df.ok_unif & df.ok_window & df.ok_seal
                          & (1.0 - df.L_pah_M1_nominal <= LIM["tar_life_loss"]) & (df.v0_M1_p50 >= LIM["rate_min"]))
    # each gas's flow against the BOM's controllers
    mix = [C.mixture(r, d, i, w) for r, d, i, w in zip(df.r, df.dil, df.inert, df.water_ppm)]
    ok = np.ones(len(df), bool)
    for gname, cap in MFC_SCCM.items():
        f = np.array([m.get(gname, 0.0) for m in mix]) * df.Q_sccm.values
        df[f"{gname.lower()}_sccm"] = f
        ok &= f <= cap + 1e-6
    df["ok_mfc"] = ok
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
    ("Recipe A, as PR 87 (preheat 750 °C)", dict(Tp_C=750.0)),
    ("Recipe A, preheat off", dict(Tp_C=None)),
    ("Growth furnace 700 °C", dict(Tf_C=700.0, Tp_C=None)),
    ("Growth furnace 800 °C", dict(Tf_C=800.0, Tp_C=None)),
    ("300 sccm", dict(Q_sccm=300.0, Tp_C=None)),
    ("2,000 sccm", dict(Q_sccm=2000.0, Tp_C=None)),
    ("300 sccm, preheat 750 °C", dict(Q_sccm=300.0, Tp_C=750.0)),
    ("2,000 sccm, preheat 750 °C", dict(Q_sccm=2000.0, Tp_C=750.0)),
    ("C₂H₄:H₂ 4 (80 % C₂H₄)", dict(r=4.0, Tp_C=None)),
    ("C₂H₄:H₂ 0.25 (20 % C₂H₄)", dict(r=0.25, Tp_C=None)),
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
    # the short table for the README and the issue report
    L = ["| Case | Coupon, °C (spread, K) | Gas above 700 °C before the coupon, s | Ethylene left, % | C₂H₂, ppm | "
         "Tar, % of carbon | Initial rate, µm/min | Catalyst lifetime, min | Terminal height, µm | Twin's own law, µm "
         "| Within limits |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in k.iterrows():
        L.append(f"| {r.case} | {r.coupon_C:.1f} ({r.spread_K:.1f}) | {r.t700_s:.1f} | {100 * r.c2h4_left:.0f} | "
                 f"{r.C2H2_ppm:,.0f} | {100 * r.tar_share:.1f} | {fmt_band(r.v0, r.v0_lo, r.v0_hi)} | "
                 f"{fmt_band(r.tau, r.tau_lo, r.tau_hi, 1)} | {fmt_band(r.H, r.H_lo, r.H_hi)} | {r.H_M1:,.0f} | "
                 f"{'yes' if r.in_window else 'no'} |")
    (OUT / "key_cases_short.md").write_text("\n".join(L) + "\n")


def splice_readme(blocks: dict):
    """Replace each generated block of README.md (between <!-- name:start --> and <!-- name:end -->)."""
    rd = Path(__file__).resolve().parent / "README.md"
    if not rd.exists():
        return
    t = rd.read_text()
    for name, body in blocks.items():
        a, b = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
        if a in t and b in t:
            t = t[:t.index(a) + len(a)] + "\n" + body.rstrip() + "\n" + t[t.index(b):]
    rd.write_text(t)


def window(df):
    w = df[df.in_window]
    fails = {k: int((~df[k]).sum()) for k in ("ok_tar", "ok_crack", "ok_unif", "ok_window", "ok_seal", "ok_rate")}
    # the best of the window, by median terminal height, among settings both chemistry links agree on within 2x
    w2 = w.assign(agree=np.abs(np.log(w.H_term_M2_p50 / w.H_term_M1_p50)))
    best = w2.sort_values("H_term_M2_p50", ascending=False).head(15)
    planeA = sel(df, r=1.4, dil=0.0, water_ppm=0.0)
    # how often the two chemistry links agree (species link over the twin's own law), and where the gas stays hot
    ratio = df.H_term_M2_p50 / df.H_term_M1_p50.clip(lower=1e-6)
    agree = (ratio >= 0.5) & (ratio <= 2.0)
    hot = (df.Tp_num.fillna(0.0) >= 700.0) | (df.Q_sccm <= 500.0)
    links = dict(median_species_over_twin_law=float(np.median(ratio)), within_2x=float(agree.mean()),
                 within_2x_in_window=float(agree[df.in_window].mean()) if df.in_window.any() else None,
                 median_ratio_preheat_700_plus_or_500_sccm_or_less=float(np.median(ratio[hot])),
                 n_preheat_700_plus_or_500_sccm_or_less=int(hot.sum()))
    # the share of the Sobol settings inside the window, by total flow
    sob = df[df.plane == "sobol"]
    edges = (300.0, 500.0, 800.0, 1200.0, 1600.0, 2000.0)
    flow_pass = {f"{lo:.0f} to {hi:.0f}": float(sob[(sob.Q_sccm >= lo) & ((sob.Q_sccm < hi) | (hi == edges[-1]))
                                                    & (sob.Q_sccm <= edges[-1])].in_window.mean())
                 for lo, hi in zip(edges[:-1], edges[1:])}
    out = dict(limits=LIM, n_cases=int(len(df)), n_in_window=int(len(w)), fails_by_limit=fails, links=links,
               sobol_in_window_by_flow_sccm=flow_pass,
               n_in_window_twin_law=int(df.in_window_M1.sum()),
               n_in_window_both_links=int((df.in_window & df.in_window_M1).sum()),
               n_in_window_within_bom_mfcs=int((df.in_window & df.ok_mfc).sum()),
               n_both_links_within_bom_mfcs=int((df.in_window & df.in_window_M1 & df.ok_mfc).sum()),
               mfc_full_scale_sccm=MFC_SCCM,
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
        twin = d.H_term_M2_nominal
        m4, m1 = v0 * tau * special.gamma(1 + 1 / kk) / twin, v0 * tau / twin
        rows.append(dict(case=r.case, twin_median_um=d.H_term_M2_p50, ratio_M4_no_stop=m4, ratio_M1_one_lifetime=m1,
                         M4_no_stop_um=m4 * d.H_term_M2_p50, M1_one_lifetime_um=m1 * d.H_term_M2_p50, k=kk))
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


def rob_tube(n_draws=400, seed=84):
    """The model check in Rob's tube furnace (POC-301's hot-wall arm, POC-IS-01 stage T): BYU's recipe ratio
    (311/338 H2/C2H4) at 750 C in BYU's 1 in. tube, at several total flows. The twin's calibrated hot-wall history
    holds the gas isothermal at the growth temperature for t_hw = 0.956 s x 1000 sccm / Q, so the flow sets how long
    the ethylene cooks before the catalyst. The two links part there: the twin's own law turns that time into tar
    (its first-order conversion), the species link (CRECK on the same isothermal history) mostly into ethane and
    methane. Heights at 5.5 min (BYU's usual growth) and terminal, median and 16 to 84 %."""
    P0 = GR.G.load_params()
    cal = GR.calibration_series()
    Ps, _ = GR.load_draws(n_draws, seed)
    by = cal["byu"]
    ts = np.log([b["t"] for b in by])
    rng = np.random.default_rng(seed + 7)
    flows = np.array([200.0, 325.0, 649.0, 1000.0, 1500.0])
    xc, xh = 338.0 / 649.0, 311.0 / 649.0
    res = {m: {k: np.empty((len(Ps), len(flows))) for k in ("v0", "tau", "H55", "H")} for m in ("M2", "M1")}
    t_res = np.empty((len(Ps), len(flows)))
    for j, P in enumerate(Ps):
        dT = 0.0 if j == 0 else rng.normal(0.0, GR.SIG_T)
        lv = 0.0 if j == 0 else rng.normal(0, GR.G.HIDDEN["field_lv"])
        lt = 0.0 if j == 0 else rng.normal(0, GR.G.HIDDEN["field_lt"])
        ln = 0.0 if j == 0 else rng.normal(0, GR.G.HIDDEN["field_ln"])
        lv_a, lt_a, _ = GR.byu_anchor(P, cal)
        t_hw = P["_t_hw"] * 1000.0 / flows
        t_res[j] = t_hw
        f_act = np.interp(np.log(t_hw), ts, [b["act"] for b in by])
        f_tar = np.interp(np.log(t_hw), ts, [b["tar"] for b in by])
        x_c = np.interp(np.log(t_hw), ts, [b["x_c2h4"] for b in by])
        a_b, a_t = GR.species_map(P, cal, f_act, f_tar)
        p_in = GR.ph.P_ATM_KPA * xc
        st2 = GR.kin(P, 750.0 + dT, xc, xh, 10.0, GR.ph.P_ATM_KPA * x_c, a_b, a_t, lv + lv_a, lt + lt_a, ln)
        kp0 = P["k_p1173"] * math.exp(P["E_p"] / (GR.KB * 1173.0))
        a1 = 1.0 - np.exp(-kp0 * (p_in / 8.0) ** P["n_p"] * math.exp(-P["E_p"] / (GR.KB * 1023.15)) * t_hw)
        st1 = GR.kin(P, 750.0 + dT, xc, xh, 10.0, p_in, a1, a1, lv, lt, ln)
        for m, st in (("M2", st2), ("M1", st1)):
            res[m]["v0"][j], res[m]["tau"][j], res[m]["H"][j] = st["v0"], st["tau"], st["H_term"]
            tt = np.minimum(5.5, st["t_c"])
            res[m]["H55"][j] = st["v0"] * GR.ph.weib_int(tt, P["R_v"] * st["tau"], st["k"])
    rows = []
    for i, Q in enumerate(flows):
        r = dict(flow_sccm=Q, residence_s=float(np.median(t_res[1:, i])))
        for m in ("M2", "M1"):
            for k in ("v0", "tau", "H55", "H"):
                q = np.percentile(res[m][k][1:, i], [16, 50, 84])
                r[f"{k}_{m}_p16"], r[f"{k}_{m}_p50"], r[f"{k}_{m}_p84"] = q
        rows.append(r)
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "rob_tube_predictions.csv", index=False, float_format="%.4g")
    return out


def tp_txt(v):
    return "off" if v == 0 else f"{v:.0f}"


def band(m, lo, hi, nd=0):
    f = f"{{:,.{nd}f}}"
    return f"{f.format(m)} ({f.format(lo)} to {f.format(hi)})"


def summary(df, k, w, s, t, p, rt):
    """out/summary.md: the tables the README and the issue report quote, generated (never typed by hand)."""
    L = ["# Option C sweep: generated tables", "",
         "Written by `analysis.py` from `out/cases_runner_1d.csv` and `out/growth/cases_runner_1d_growth.csv`. "
         "Recipe A is BYU's H2/C2H4 1.4 mixture at 1,200 sccm and a 750 C growth furnace, dry, preheat off unless "
         "named. Bands are 16 to 84 % over the twin's constants, the coupon temperature (6 K) and the hidden field; "
         "one run's own scatter adds 10 % on rate and 13 % on lifetime.", "",
         "## Heat, flow and chemistry at the coupon", "",
         "| Case | Coupon, °C (spread over 15 mm, K) | Gas above 700 °C before the coupon, s | Ethylene left, % of carbon "
         "| C₂H₂ / CH₄ / C₆H₆, ppm | Tar, % of carbon | Window, °C (peak tension, MPa) | Seals in / out, °C "
         "| Heat into the tube, growth / preheat furnace, W |",
         "|---|---|---|---|---|---|---|---|---|"]
    for _, r in k.iterrows():
        L.append(f"| {r.case} | {r.coupon_C:.1f} ({r.spread_K:.1f}) | {r.t700_s:.2f} | {100 * r.c2h4_left:.0f} | "
                 f"{r.C2H2_ppm:,.0f} / {r.CH4_ppm:,.0f} / {r.C6H6_ppm:,.0f} | {100 * r.tar_share:.1f} | "
                 f"{r.window_min_C:.0f} to {r.window_max_C:.0f} ({r.window_MPa:.1f}) | {r.seal_in_C:.0f} / "
                 f"{r.seal_out_C:.0f} | {r.growth_tube_W:.0f} / {r.preheat_tube_W:.0f} |")
    L += ["", "## Growth: species link (primary) and the twin's own law", "",
          "| Case | Initial rate, µm/min | Catalyst lifetime, min | Terminal height, µm | Twin's own law: terminal "
          "height, µm | Within the operating window |", "|---|---|---|---|---|---|"]
    for _, r in k.iterrows():
        L.append(f"| {r.case} | {band(r.v0, r.v0_lo, r.v0_hi)} | {band(r.tau, r.tau_lo, r.tau_hi, 1)} | "
                 f"{band(r.H, r.H_lo, r.H_hi)} | {band(r.H_M1, r.H_M1_lo, r.H_M1_hi)} | "
                 f"{'yes' if r.in_window else 'no'} |")
    L += ["", "## Operating window", "",
          f"{w['n_in_window']} of {w['n_cases']} cases pass every limit. Cases failing each limit: "
          + ", ".join(f"{kk[3:]} {v}" for kk, v in w["fails_by_limit"].items()) + ".", "",
          "Limits: " + "; ".join(f"{kk} {v}" for kk, v in w["limits"].items()) + ".", "",
          f"Judged with the twin's own law in place of the species link, {w['n_in_window_twin_law']} cases pass "
          f"({w['n_in_window_both_links']} on both links). Within the growth BOM's mass flow controllers "
          f"(full scale, sccm: " + ", ".join(f"{kk} {v:,.0f}" for kk, v in w["mfc_full_scale_sccm"].items())
          + f"): {w['n_in_window_within_bom_mfcs']} of the window's cases, {w['n_both_links_within_bom_mfcs']} of "
          f"those passing on both links.", "",
          f"The two links' terminal heights agree within 2 times in {100 * w['links']['within_2x']:.0f} % of the cases "
          f"({100 * w['links']['within_2x_in_window']:.0f} % inside the window); the species link over the twin's law "
          f"has a median of {w['links']['median_species_over_twin_law']:.2f}, and "
          f"{w['links']['median_ratio_preheat_700_plus_or_500_sccm_or_less']:.1f} where the preheat is 700 °C or more "
          f"or the flow 500 sccm or less ({w['links']['n_preheat_700_plus_or_500_sccm_or_less']} cases). Sobol "
          "settings inside the window, by total flow: " + "; ".join(f"{kk} sccm {100 * v:.0f} %" for kk, v in
                                                            w["sobol_in_window_by_flow_sccm"].items()) + ".", "",
          "Best ten within the window, by median terminal height:", "",
          "| Furnace, °C | Flow, sccm | Preheat, °C | C₂H₄:H₂ | Dilution | Water, ppm | Coupon, °C | Rate, µm/min "
          "| Lifetime, min | Terminal height, µm | Twin's own law, µm |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for b in w["best"][:10]:
        dil = f"{100 * b['dil']:.0f} % {b['inert']}" if b["dil"] > 0.005 else "none"
        L.append(f"| {b['Tf_C']:.0f} | {b['Q_sccm']:,.0f} | {tp_txt(b['preheat'])} | "
                 f"{b['r']:.2f} | {dil} | {b['water_ppm']:.0f} | {b['T_coupon_C']:.0f} | {b['v0_M2_p50']:.0f} | "
                 f"{b['tau_M2_p50']:.1f} | {band(b['H_term_M2_p50'], b['H_term_M2_p16'], b['H_term_M2_p84'])} | "
                 f"{b['H_term_M1_p50']:.0f} |")
    if s:
        L += ["", "## Which settings matter (standardized effects on the 512 Sobol cases)", "",
              "| Response | R² | Strongest settings, in order |", "|---|---|---|"]
        for kk, v in s.items():
            L.append(f"| {kk} | {v['r2']:.2f} | " + ", ".join(v["ranking"][:5]) + " |")
    L += ["", "## Termination: run 9's forms with the same rate and lifetime", "",
          "The twin stops growth when the live fraction falls to f_c (run 9's collective stop). The other forms keep "
          "the rate and lifetime and change only how growth ends; each is the ratio to the twin's form at the best-fit "
          "constants, applied to the median.", "",
          "| Case | Twin (collective stop), µm | Stretched exponential, no stop | One lifetime (exponential) |",
          "|---|---|---|---|"]
    for _, r in t.iterrows():
        L.append(f"| {r.case} | {r.twin_median_um:.0f} | {r.M4_no_stop_um:.0f} µm (x{r.ratio_M4_no_stop:.2f}) | "
                 f"{r.M1_one_lifetime_um:.0f} µm (x{r.ratio_M1_one_lifetime:.2f}) |")
    st = df[(df.plane == "Tf_Q_preoff") & np.isclose(df.Q_sccm, 1500.0) & np.isclose(df.Tf_C, 750.0)]
    if len(st):
        r = st.iloc[0]
        L += ["", "## Starting recipe: recipe A's ratio at 1,500 sccm, growth furnace 750 °C, preheat off, dry", "",
              f"Within the window on {'both links' if r.in_window and r.in_window_M1 else 'the species link only'}; "
              f"C₂H₄ {r.c2h4_sccm:,.0f} and H₂ {r.h2_sccm:,.0f} sccm "
              f"({'within' if r.ok_mfc else 'beyond'} the BOM's 1 slm controllers). Coupon {r.T_coupon_C:.1f} °C "
              f"(spread {r.coupon_spread_K:.1f} K); {r.time_above_700C_before_coupon_s:.2f} s above 700 °C before "
              f"the coupon; {100 * r.cshare_C2H4:.0f} % of the carbon still ethylene; {r.x_C2H2_ppm:,.0f} ppm C₂H₂; "
              f"{100 * r.cshare_tar:.2f} % of the carbon in tar. Species link: "
              f"{fmt_band(r.v0_M2_p50, r.v0_M2_p16, r.v0_M2_p84)} µm/min, lifetime "
              f"{fmt_band(r.tau_M2_p50, r.tau_M2_p16, r.tau_M2_p84, 1)} min, terminal height "
              f"{fmt_band(r.H_term_M2_p50, r.H_term_M2_p16, r.H_term_M2_p84)} µm. Twin's own law: "
              f"{fmt_band(r.H_term_M1_p50, r.H_term_M1_p16, r.H_term_M1_p84)} µm."]
    L += ["", "## POC-301's preheat series, predicted in option C (recipe A, 1,200 sccm, furnace 750 °C)", "",
          "| Preheat, °C | Ethylene left, % | C₂H₂, ppm | C₆H₆, ppm | Rate, µm/min (species / twin's law) "
          "| Terminal height, µm, species link | Terminal height, µm, twin's law |", "|---|---|---|---|---|---|---|"]
    for _, r in p.iterrows():
        L.append(f"| {r.preheat} | {100 * r.c2h4_left:.0f} | {r.C2H2_ppm:,.0f} | {r.C6H6_ppm:,.0f} | "
                 f"{r.v0_M2:.0f} / {r.v0_M1:.0f} | {band(r.H_M2, r.H_M2_lo, r.H_M2_hi)} | "
                 f"{band(r.H_M1, r.H_M1_lo, r.H_M1_hi)} |")
    L += ["", "## The model check in Rob's tube furnace (BYU's recipe ratio, 750 °C, 1 in. tube)", "",
          "| Flow, sccm | Gas at temperature before the catalyst, s | Height at 5.5 min, µm, species link "
          "| Height at 5.5 min, µm, twin's law | Terminal, µm, species link | Terminal, µm, twin's law |",
          "|---|---|---|---|---|---|"]
    for _, r in rt.iterrows():
        L.append(f"| {r.flow_sccm:,.0f} | {r.residence_s:.1f} | {band(r.H55_M2_p50, r.H55_M2_p16, r.H55_M2_p84)} | "
                 f"{band(r.H55_M1_p50, r.H55_M1_p16, r.H55_M1_p84)} | {band(r.H_M2_p50, r.H_M2_p16, r.H_M2_p84)} | "
                 f"{band(r.H_M1_p50, r.H_M1_p16, r.H_M1_p84)} |")
    fb = OUT / "growth" / "cases_byu_1d_growth.csv"
    if fb.exists():
        c = pd.read_csv(OUT / "cases_byu_1d.csv")
        g = pd.read_csv(fb).drop(columns=["T_coupon_C"])
        b = c.merge(g, on="name")
        b = b[np.isclose(b.water_ppm, 10.0)].sort_values(["Tp_C", "Tf_C"])
        L += ["", "## BYU's own recipe (311/338 sccm H₂/C₂H₄, 649 sccm, 10 ppm water) in option C", "",
              "| Furnace, °C | Preheat | Coupon, °C | Gas above 700 °C before the coupon, s | Ethylene left, % "
              "| Rate, µm/min | Lifetime, min | Terminal height, µm, species link | Twin's law, µm |",
              "|---|---|---|---|---|---|---|---|---|"]
        for _, r in b.iterrows():
            L.append(f"| {r.Tf_C:.0f} | {tp_txt(C.tp_value(r.Tp_C) or 0)} | {r.T_coupon_C:.0f} | {r.time_above_700C_before_coupon_s:.1f} | "
                     f"{100 * r.cshare_C2H4:.0f} | {band(r.v0_M2_p50, r.v0_M2_p16, r.v0_M2_p84)} | "
                     f"{band(r.tau_M2_p50, r.tau_M2_p16, r.tau_M2_p84, 1)} | "
                     f"{band(r.H_term_M2_p50, r.H_term_M2_p16, r.H_term_M2_p84)} | {r.H_term_M1_p50:.0f} |")
    (OUT / "summary.md").write_text("\n".join(L) + "\n")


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
    rt = rob_tube()
    print(rt[["flow_sccm", "residence_s", "H55_M2_p50", "H55_M1_p50", "H_M2_p16", "H_M2_p50", "H_M2_p84",
              "H_M1_p16", "H_M1_p50", "H_M1_p84"]].round(1).to_string())
    summary(df, k, w, s, t, p, rt)
    splice_readme({"key-cases": (OUT / "key_cases_short.md").read_text()})


if __name__ == "__main__":
    main()
