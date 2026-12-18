#!/usr/bin/env python3
"""Option C sweep, growth step: initial growth rate, catalyst lifetime and terminal forest height for every case,
from the temperature and chemistry the coupled model computes at the catalyst, through the twin's growth truth
(twin/truth_growth.py on PR 76, branch claude/twin-truth; set TWIN_ROOT to a checkout of it).

The twin's truth already carries the repo's growth-kinetics and termination models: run 5's stretched-exponential
catalyst death (simulation/growth-kinetics/, fitted to Einarsson 2008), run 9's collective stop (growth ends when the
live fraction falls to f_c, Bedewy 2009), and their calibration on Run 10's 92 literature datasets (27 fitted). It
links the gas's history to growth through one number, the ethylene conversion before the catalyst, a: preheat
products raise the rate (gain G_a phi(a)) and, past a_pah, tar shortens the catalyst's life. The truth computes a
from a first-order law (Norinaga's pyrolysis rate) over an assumed residence. Here a comes from the computed history
instead, two ways:

- M2, species (the primary): CRECK's carbon share in the faster feedstocks (alkynes and dienes: C2H2, C3H4, C4H2,
  C4H4, C4H6 and their radicals) and in tar (benzene, naphthalene, cyclopentadiene) at the catalyst, mapped to the
  conversion that gives the same shares on Meshot 2009's preheat series (the truth's main preheat calibration,
  SabreTube, 0.08 s at 850 to 1150 C, computed with the same mechanism). The rate gain uses the active-species
  match and the tar penalty the tar match. Ethylene at the catalyst is CRECK's (the long hot residence turns some
  of it into ethane and methane). Anchored to BYU: BYU's hot-wall recipe (the truth's absolute anchor) is run
  through the same path on the truth's own hot-wall history (isothermal at the growth temperature for the fitted
  0.96 s at 1,000 sccm), and the rate and lifetime are rescaled so that BYU's recipe gives what the calibrated
  truth gives.
- M1, the truth's own law: the first-order conversion integrated over the computed history,
  a = 1 - exp(-k_p0 (p/8 kPa)^n_p int exp(-E_p / k_B T) dt), with the inlet ethylene, exactly as the truth treats
  a hot-wall reactor but with the modeled history in place of the fitted residence.

Uncertainty: 400 draws of the truth's 39 fitted variables from their covariance (twin_cov.py), the truth's hidden
field (6 % on rate, 8 % on lifetime, 10 % on tube density, log SD) and the coupon temperature (+-6 K at 1 sigma:
half of the coupon's computed offset from the set point, for the gray-quartz and furnace-profile assumptions).
Reported: median and the 16 to 84 % band. One run's own scatter (the truth's run-to-run noise: 10 % on rate, 13 %
on lifetime) is listed separately.

Catalyst: BYU's baseline in the twin (truth_growth.byu_baseline: Fe 3 nm on 30 nm Al2O3, Song 2011, Moulton 2010).

    TWIN_ROOT=... python options/sweep-c/growth.py out/1d/runner_1d.csv     # -> out/growth/runner_1d_growth.csv
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

TWIN_ROOT = Path(os.environ.get("TWIN_ROOT", "/home/runner/work/wt-twin"))
sys.path.insert(0, str(TWIN_ROOT))
from twin import physics as ph  # noqa: E402
from twin import truth_growth as G  # noqa: E402

OUTG = C.OUT / "growth"
KB = ph.KB
E_P_REC = 1.5271                 # eV, the E_p run1d.py's Arrhenius integral used
ACT = ("C2H2", "C2H3", "C3H4-P", "C3H4-A", "C3H3", "C4H2", "C4H4", "C4H6")
NC = {"C2H2": 2, "C2H3": 2, "C3H4-P": 3, "C3H4-A": 3, "C3H3": 3, "C4H2": 4, "C4H4": 4, "C4H6": 4}
FE, AL = 3.0, 30.0               # BYU baseline catalyst (truth_growth.byu_baseline)
SIG_T = 6.0                      # K, coupon temperature uncertainty at 1 sigma
MESHOT = dict(X={"C2H4": 0.197, "H2": 0.508, "HE": 0.295}, t=0.08, Tp=np.arange(820.0, 1161.0, 10.0))
BYU = dict(H2=311.0, C2H4=338.0, T=750.0)                    # BYU's most used hot-wall recipe (Kane, Fagergren, ...)


# ------------------------------------------------------------------ CRECK on the calibration series
def _gas():
    import cantera as ct
    return ct.Solution(str(C.MECH))


def _shares(g, X):
    nC = np.array([g.n_atoms(s, "C") for s in g.species_names])
    cx = nC * X
    tot = cx.sum()
    f = lambda names: float(sum(cx[g.species_index(s)] for s in names) / tot)  # noqa: E731
    return dict(act=f(ACT), tar=f(C.TAR), c2h4=f(("C2H4",)), sat=f(C.SATURATED),
                x_c2h4=float(X[g.species_index("C2H4")]))


def _iso(g, X0, T_K, t_s):
    import cantera as ct
    g.TPX = T_K, C.P_ATM, X0
    r = ct.IdealGasConstPressureReactor(g, energy="off", clone=False)
    net = ct.ReactorNet([r])
    net.advance(float(t_s))
    return r.phase.X.copy()


def calibration_series(path=None) -> dict:
    """CRECK's shares on Meshot 2009's preheat series and on BYU's hot-wall history (cached)."""
    path = path or OUTG / "calibration_series.json"
    if path.exists():
        return json.loads(path.read_text())
    warnings.filterwarnings("ignore")
    g = _gas()
    me = [dict(Tp=float(T), **_shares(g, _iso(g, MESHOT["X"], T + 273.15, MESHOT["t"]))) for T in MESHOT["Tp"]]
    byu = []
    for t in np.geomspace(0.2, 8.0, 25):
        byu.append(dict(t=float(t), **_shares(g, _iso(g, {"C2H4": BYU["C2H4"], "H2": BYU["H2"]},
                                                     BYU["T"] + 273.15, t))))
    out = dict(meshot=me, byu=byu, mechanism="CRECK C1-C3 HT (chem/mech-cache/creck.yaml)",
               meshot_conditions=dict(MESHOT, Tp=MESHOT["Tp"].tolist()), byu_conditions=BYU)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=1) + "\n")
    return out


# ------------------------------------------------------------------ the truth's kinetics with a given conversion
def kin(P, Tc, xc_in, xh, water, p_c2h4, a_boost, a_tar, lv=0.0, lt=0.0, ln=0.0, Fe=FE, Al=AL):
    """twin/truth_growth.kinetics (cell=False) with the conversion and the ethylene pressure supplied instead of
    computed: same forms, same parameters. Tc: catalyst temperature (C). p_c2h4: kPa. a_boost, a_tar: conversion
    for the rate gain and for the tar penalty."""
    TcK = Tc + 273.15
    phi = (np.maximum(a_boost, 0.0) / P["a_half"]) ** P["m_a"]
    boost = 1.0 + P["G_a"] * phi / (1.0 + phi)
    p_eff = p_c2h4 * boost
    it = 1.0 / TcK - 1.0 / ph.T_REF_K
    S = (p_eff / 10.0) / (1.0 + p_eff / P["p_sat"]) * (1.0 + 10.0 / P["p_sat"])
    h_rate = np.exp(1.2 * xh - 2.5 * xh ** 2)
    w_rate = 1.0 + P["w_amp"] * (1.0 - np.exp(-water / P["w_half"]))
    fe_rate = ph.gauss_log(Fe, P["Fe_opt_v"], P["s_Fe_v"])
    v0 = P["v_ref"] * np.exp(-P["E_v"] / KB * it) * S * h_rate * w_rate * fe_rate * np.exp(lv)
    L_Fe = np.exp(0.7 * np.log(Fe / 3.0) - np.log1p((Fe / 6.0) ** 2) + math.log(1.25))
    L_Al = 1.0 - 0.85 * np.exp(-(Al / 6.0) ** 1.5)
    r = water / np.maximum(xc_in * 1e6, 1e-9) * 1e3
    L_w_gain = 1.0 + P["G_w"] * ph.gauss_log(np.maximum(r, 1e-9), P["r_opt"], P["s_w"])
    L_w_kill = 1.0 / (1.0 + (r / P["r_kill"]) ** 3)
    L_H2 = 1.0 + 1.2 * xh - 1.6 * xh ** 2
    p_c = P["p_c"] * np.exp(-P["E_c"] / KB * it)
    L_sup = 1.0 / (1.0 + (p_eff / p_c) ** P["n_c"])
    L_pah = 1.0 / (1.0 + (np.maximum(a_tar, 0.0) / P["a_pah"]) ** P["n_pah"])
    tau = (P["tau_ref"] * np.exp(P["E_tau"] / KB * it) * L_Fe * L_Al * L_w_gain * L_w_kill * L_H2 * L_sup * L_pah
           * np.exp(lt))
    k = np.clip(P["k_ref"] + P["k_T"] * (Tc - ph.T_REF_C), 0.35, 1.6)
    d_o = P["d_a"] + P["d_b"] * Fe ** P["d_e"]
    N_p = ph.particle_areal_density(Fe, 0.8 * d_o)
    f_T = ph.sig((TcK - 963.0) / 18.0)
    f_H = 0.35 + 0.65 * ph.sig((xh - 0.04) / 0.02)
    f_Al = 1.0 - 0.8 * np.exp(-Al / 5.0)
    N_a = P["f_act"] * N_p * f_T * f_H * f_Al * np.exp(ln)
    g_crowd = ph.crowding(N_a, P["N_crit"])
    t_c = ph.collective_stop(tau, k, P["f_c"])
    tau_v = P["R_v"] * tau
    H_term = v0 * g_crowd * ph.weib_int(t_c, tau_v, k)
    return dict(v0=v0 * g_crowd, tau=tau, k=k, t_c=t_c, H_term=H_term, boost=boost, L_pah=L_pah, p_eff=p_eff,
                rho0=N_a * ph.linear_mass_g_per_cm(d_o), N_a=N_a)


def a_first_order(P, p_c2h4_in, arr_int, T_eff_K, E_rec=E_P_REC):
    """The truth's first-order ethylene conversion over a history whose Arrhenius integral (at E_rec) is arr_int;
    a drawn E_p moves the integral by exp(-(E_p - E_rec) / k_B T_eff)."""
    kp0 = P["k_p1173"] * math.exp(P["E_p"] / (KB * 1173.0))
    I = arr_int * np.exp(-(P["E_p"] - E_rec) / (KB * T_eff_K))
    return 1.0 - np.exp(-kp0 * (np.maximum(p_c2h4_in, 1e-6) / 8.0) ** P["n_p"] * I)


def a_twin_meshot(P, Tp_C):
    """The truth's conversion on Meshot 2009's preheat series (its calibration condition: 0.08 s at Tp, 20 kPa)."""
    kp0 = P["k_p1173"] * math.exp(P["E_p"] / (KB * 1173.0))
    p = ph.P_ATM_KPA * MESHOT["X"]["C2H4"]
    return 1.0 - np.exp(-kp0 * (p / 8.0) ** P["n_p"] * np.exp(-P["E_p"] / (KB * (np.asarray(Tp_C) + 273.15)))
                        * MESHOT["t"])


def species_map(P, cal, f_act, f_tar):
    """M2: the conversions that give the same active and tar carbon shares on Meshot 2009's series."""
    me = cal["meshot"]
    a_ser = a_twin_meshot(P, [m["Tp"] for m in me])
    fa = np.array([m["act"] for m in me])
    ft = np.array([m["tar"] for m in me])
    # below the series' lowest point, scale linearly to zero; above the highest, hold (flagged in the output)
    a_b = np.where(f_act < fa[0], a_ser[0] * f_act / fa[0], np.interp(f_act, fa, a_ser))
    a_t = np.where(f_tar < ft[0], a_ser[0] * f_tar / ft[0], np.interp(f_tar, ft, a_ser))
    return a_b, a_t


def byu_anchor(P, cal):
    """Log factors on rate and lifetime that make BYU's recipe come out of the M2 path as it does from the
    calibrated truth (its hot-wall history: isothermal at 750 C for t_hw 1000/Q)."""
    Q = BYU["H2"] + BYU["C2H4"]
    xc, xh = BYU["C2H4"] / Q, BYU["H2"] / Q
    t_hw = P["_t_hw"] * 1000.0 / Q
    # the calibrated truth: first-order conversion over t_hw at 750 C, inlet ethylene
    kp0 = P["k_p1173"] * math.exp(P["E_p"] / (KB * 1173.0))
    p_in = ph.P_ATM_KPA * xc
    a_cal = 1.0 - math.exp(-kp0 * (p_in / 8.0) ** P["n_p"] * math.exp(-P["E_p"] / (KB * (BYU["T"] + 273.15))) * t_hw)
    ref = kin(P, BYU["T"], xc, xh, 10.0, p_in, a_cal, a_cal)
    # the M2 path on the same history
    by = cal["byu"]
    ts = np.array([b["t"] for b in by])
    lt_ = np.log(t_hw)
    f_act = float(np.interp(lt_, np.log(ts), [b["act"] for b in by]))
    f_tar = float(np.interp(lt_, np.log(ts), [b["tar"] for b in by]))
    x_c2h4 = float(np.interp(lt_, np.log(ts), [b["x_c2h4"] for b in by]))
    a_b, a_t = species_map(P, cal, np.array([f_act]), np.array([f_tar]))
    m2 = kin(P, BYU["T"], xc, xh, 10.0, ph.P_ATM_KPA * x_c2h4, a_b, a_t)
    return (float(np.log(np.squeeze(ref["v0"]) / np.squeeze(m2["v0"]))),
            float(np.log(np.squeeze(ref["tau"]) / np.squeeze(m2["tau"]))),
            dict(a_cal=a_cal, a_m2_boost=float(a_b[0]), a_m2_tar=float(a_t[0]), f_act=f_act, f_tar=f_tar,
                 boost_cal=float(ref["boost"]), boost_m2=float(m2["boost"][0]), L_pah_cal=float(ref["L_pah"]),
                 L_pah_m2=float(m2["L_pah"][0]), t_hw_s=t_hw))


# ------------------------------------------------------------------ parameters
def draw_z(n: int, seed: int = 84):
    """The draws of the twin's fitted variables (its own variables: logs for log-scaled constants) from the
    linearized covariance, clipped to the fit's bounds. Also returns the standard normal variates and the
    covariance's eigenvalues, from which twin_cov.py's likelihood weights are computed for exactly these draws."""
    cv = json.loads((OUTG / "twin_cov.json").read_text())
    z0 = np.array(cv["z"])
    cov = np.array(cv["cov"])
    lo, hi = np.array(cv["lo"]), np.array(cv["hi"])
    rng = np.random.default_rng(seed)
    # symmetric square root (the covariance is near singular for a few pairs)
    w, V = np.linalg.eigh(0.5 * (cov + cov.T))
    xi = rng.standard_normal((n, len(z0)))
    sc = OUTG / "twin_draw_scales.json"
    if sc.exists():      # measured widths along each direction (twin_cov.py scales): a split normal
        d = json.loads(sc.read_text())
        step = np.where(xi > 0, xi * np.array(d["plus"]), xi * np.array(d["minus"]))
    else:
        step = xi * np.sqrt(np.clip(w, 0, None))
    Z = np.clip(z0 + step @ V.T, lo, hi)
    return cv, z0, Z, xi, w


def draw_weights(n: int, seed: int = 84):
    """Likelihood weights of the draws (twin_cov.py weights), or None when absent or for other draws."""
    f = OUTG / "twin_draw_weights.json"
    if not f.exists():
        return None
    d = json.loads(f.read_text())
    if d["n"] != n or d["seed"] != seed:
        return None
    return np.array(d["w"]), d


def load_draws(n: int, seed: int = 84):
    cv, z0, Z, _, _ = draw_z(n, seed)
    names = cv["names"]
    base = G.load_params()
    Ps = []
    for row in np.vstack([z0, Z]):
        P = dict(base)
        for i, nm in enumerate(names):
            if nm in G.PRIOR:
                P[nm] = math.exp(row[i]) if G.PRIOR[nm][2] == "log" else row[i]
            elif nm == "t_hw":
                P["_t_hw"] = math.exp(row[i])
        Ps.append(P)
    return Ps, cv["twin_commit"]


# ------------------------------------------------------------------ the cases
def case_inputs(df: pd.DataFrame) -> pd.DataFrame:
    d = pd.DataFrame(index=df.index)
    d["xc_in"] = [C.mixture(r, dl, i, w)["C2H4"] for r, dl, i, w in zip(df.r, df.dil, df.inert, df.water_ppm)]
    d["xh_in"] = [C.mixture(r, dl, i, w)["H2"] for r, dl, i, w in zip(df.r, df.dil, df.inert, df.water_ppm)]
    tot_c = 2.0 * df["x_C2H4_ppm"] / np.maximum(df["cshare_C2H4"], 1e-12)         # carbon atoms per 1e6 molecules
    act = sum(NC[s] * df.get(f"x_{s}_ppm", 0.0) for s in ACT)
    d["f_act"] = act / tot_c
    d["f_tar"] = df["cshare_tar"]
    d["p_c2h4_cat"] = df["x_C2H4_ppm"] * 1e-6 * ph.P_ATM_KPA
    d["T_eff_K"] = np.maximum(df["Tf_C"], pd.to_numeric(df["Tp_C"], errors="coerce").fillna(0.0)) + 273.15
    return d


def predict(df: pd.DataFrame, Tc: np.ndarray, n_draws=400, seed=84, spread_lo=None, spread_hi=None):
    """Growth outcomes for every case: medians and 16/84 % for M2 (species) and M1 (the truth's law)."""
    cal = calibration_series()
    Ps, commit = load_draws(n_draws, seed)
    I = case_inputs(df)
    rng = np.random.default_rng(seed + 1)
    n = len(df)
    keys = ("v0", "tau", "t_c", "H_term", "boost", "L_pah")
    res = {m: {k: np.empty((len(Ps), n)) for k in keys} for m in ("M2", "M1")}
    anchors = []
    for j, P in enumerate(Ps):
        if j == 0:
            dT = np.zeros(n)
            lv = lt = ln = np.zeros(n)
        else:
            dT = np.full(n, rng.normal(0.0, SIG_T))      # systematic: one offset per draw, shared by all cases
            lv = rng.normal(0, G.HIDDEN["field_lv"], n)
            lt = rng.normal(0, G.HIDDEN["field_lt"], n)
            ln = rng.normal(0, G.HIDDEN["field_ln"], n)
        T = Tc + dT
        lv_a, lt_a, info = byu_anchor(P, cal)
        anchors.append(info | dict(lv=lv_a, lt=lt_a))
        a_b, a_t = species_map(P, cal, I["f_act"].values, I["f_tar"].values)
        st2 = kin(P, T, I.xc_in.values, I.xh_in.values, df.water_ppm.values, I.p_c2h4_cat.values, a_b, a_t,
                  lv + lv_a, lt + lt_a, ln)
        a1 = a_first_order(P, ph.P_ATM_KPA * I.xc_in.values, df.arrhenius_int_s.values, I.T_eff_K.values)
        st1 = kin(P, T, I.xc_in.values, I.xh_in.values, df.water_ppm.values, ph.P_ATM_KPA * I.xc_in.values, a1, a1,
                  lv, lt, ln)
        for m, st in (("M2", st2), ("M1", st1)):
            for k in keys:
                res[m][k][j] = st[k]
        if j == 0:
            nominal_a = dict(a_boost_M2=a_b, a_tar_M2=a_t, a_M1=a1)
            # uniformity: terminal height at the coupon's coolest and hottest points (nominal parameters)
            if spread_lo is not None:
                lo_ = kin(P, T - spread_lo, I.xc_in.values, I.xh_in.values, df.water_ppm.values,
                          I.p_c2h4_cat.values, a_b, a_t, lv_a, lt_a)
                hi_ = kin(P, T + spread_hi, I.xc_in.values, I.xh_in.values, df.water_ppm.values,
                          I.p_c2h4_cat.values, a_b, a_t, lv_a, lt_a)
                unif = (hi_["H_term"] - lo_["H_term"]) / st2["H_term"]
    out = pd.DataFrame(index=df.index)
    out["name"] = df["name"]
    out["T_coupon_C"] = Tc
    for c in ("f_act", "f_tar", "p_c2h4_cat"):
        out[c] = I[c].values
    for k, v in nominal_a.items():
        out[k] = v
    for m in ("M2", "M1"):
        for k in keys:
            arr = res[m][k]
            out[f"{k}_{m}_nominal"] = arr[0]
            if k in ("v0", "tau", "t_c", "H_term"):
                q = np.nanpercentile(arr[1:], [16, 50, 84], axis=0)
                out[f"{k}_{m}_p16"], out[f"{k}_{m}_p50"], out[f"{k}_{m}_p84"] = q
    if spread_lo is not None:
        out["H_term_spread_frac_M2"] = unif
    meta = dict(twin_commit=commit, n_draws=n_draws, seed=seed, catalyst=dict(Fe_nm=FE, Al2O3_nm=AL),
                sigma_T_K=SIG_T, hidden_field=dict(lv=G.HIDDEN["field_lv"], lt=G.HIDDEN["field_lt"],
                                                     ln=G.HIDDEN["field_ln"]),
                run_to_run_scatter=json.loads((TWIN_ROOT / "twin" / "data" / "truth_noise_params.json").read_text())
                ["noise"],
                byu_anchor_nominal=anchors[0],
                byu_anchor_band=dict(lv_p16=float(np.percentile([a["lv"] for a in anchors[1:]], 16)),
                                     lv_p84=float(np.percentile([a["lv"] for a in anchors[1:]], 84)),
                                     lt_p16=float(np.percentile([a["lt"] for a in anchors[1:]], 16)),
                                     lt_p84=float(np.percentile([a["lt"] for a in anchors[1:]], 84))))
    return out, meta


def height_curves(df: pd.DataFrame, Tc: np.ndarray, times_min: np.ndarray, n_draws=400, seed=84):
    """Forest height against growth time for a few cases (species link, M2), and for the twin's own BYU hot-wall
    baseline (its calibration anchor: BYU's recipe at 750 C in BYU's 1 in. tube), from the same draws as predict():
    H(t) = v0 * int_0^min(t, t_c) exp(-(s / (R_v tau))^k) ds. Returns {"cases": [n_case, 3, n_t] (16/50/84 %),
    "byu_tube": [3, n_t]}."""
    cal = calibration_series()
    Ps, _ = load_draws(n_draws, seed)
    I = case_inputs(df)
    rng = np.random.default_rng(seed + 1)
    n, t = len(df), np.asarray(times_min, float)
    Hc = np.empty((len(Ps), n, len(t)))
    Hb = np.empty((len(Ps), len(t)))
    Q = BYU["H2"] + BYU["C2H4"]
    xc, xh = BYU["C2H4"] / Q, BYU["H2"] / Q
    for j, P in enumerate(Ps):
        if j == 0:
            dT, lv, lt, ln = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
        else:
            dT = np.full(n, rng.normal(0.0, SIG_T))
            lv = rng.normal(0, G.HIDDEN["field_lv"], n)
            lt = rng.normal(0, G.HIDDEN["field_lt"], n)
            ln = rng.normal(0, G.HIDDEN["field_ln"], n)
        lv_a, lt_a, _ = byu_anchor(P, cal)
        a_b, a_t = species_map(P, cal, I["f_act"].values, I["f_tar"].values)
        st = kin(P, Tc + dT, I.xc_in.values, I.xh_in.values, df.water_ppm.values, I.p_c2h4_cat.values, a_b, a_t,
                 lv + lv_a, lt + lt_a, ln)
        tt = np.minimum(t[None, :], st["t_c"][:, None])
        Hc[j] = st["v0"][:, None] * ph.weib_int(tt, (P["R_v"] * st["tau"])[:, None], st["k"][:, None])
        t_hw = P["_t_hw"] * 1000.0 / Q
        kp0 = P["k_p1173"] * math.exp(P["E_p"] / (KB * 1173.0))
        p_in = ph.P_ATM_KPA * xc
        a_cal = 1.0 - math.exp(-kp0 * (p_in / 8.0) ** P["n_p"] * math.exp(-P["E_p"] / (KB * (BYU["T"] + 273.15)))
                               * t_hw)
        rb = kin(P, BYU["T"], xc, xh, 10.0, p_in, a_cal, a_cal)
        tb = np.minimum(t, float(np.squeeze(rb["t_c"])))
        Hb[j] = float(np.squeeze(rb["v0"])) * ph.weib_int(tb, P["R_v"] * float(np.squeeze(rb["tau"])),
                                                          float(np.squeeze(rb["k"])))
    q = lambda a: np.nanpercentile(a[1:], [16, 50, 84], axis=0)  # noqa: E731
    return dict(cases=np.moveaxis(q(Hc), 0, 1), byu_tube=q(Hb), best_cases=Hc[0], best_byu_tube=Hb[0])


def self_check():
    """kin() must reproduce the truth's kinetics() when given the truth's own conversion and inlet ethylene."""
    P = G.load_params()
    rng = np.random.default_rng(3)
    n = 200
    Ts = rng.uniform(650, 850, n)
    xc = np.exp(rng.uniform(np.log(0.02), np.log(0.7), n))
    xh = rng.uniform(0, 0.3, n)
    w = np.exp(rng.uniform(0, np.log(1000), n))
    Q = np.exp(rng.uniform(np.log(200), np.log(2000), n))
    Tp = rng.uniform(25, 1000, n)
    t_res = ph.residence_time_cell(Q, Tp)
    st = G.kinetics(P, Ts, FE, AL, xc, xh, 0.0 * xc, w, Q, Tp, t_res=t_res, cell=False)
    mine = kin(P, Ts, xc, xh, w, ph.P_ATM_KPA * xc, st["a"], st["a"])
    H_truth = st["v0"] * st["g_crowd"] * ph.weib_int(st["t_c"], st["tau_v"], st["k"])
    err = dict(v0=float(np.max(np.abs(mine["v0"] / (st["v0"] * st["g_crowd"]) - 1))),
               tau=float(np.max(np.abs(mine["tau"] / st["tau"] - 1))),
               H=float(np.max(np.abs(mine["H_term"] / H_truth - 1))))
    assert max(err.values()) < 1e-10, err
    return err


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cases", help="out/1d/<design>.csv merged with the coupon columns (out/cases_<design>.csv)")
    ap.add_argument("--draws", type=int, default=400)
    a = ap.parse_args()
    print("self-check", self_check())
    df = pd.read_csv(C.HERE / a.cases if not Path(a.cases).is_absolute() else a.cases)
    out, meta = predict(df, df["T_coupon_C"].values, a.draws, spread_lo=df["coupon_below_center_K"].values,
                        spread_hi=df["coupon_above_center_K"].values)
    OUTG.mkdir(parents=True, exist_ok=True)
    stem = Path(a.cases).stem
    out.to_csv(OUTG / f"{stem}_growth.csv", index=False, float_format="%.5g")
    meta["cases"] = a.cases
    meta["twin_root_commit"] = subprocess.run(["git", "-C", str(TWIN_ROOT), "rev-parse", "--short=7", "HEAD"],
                                              capture_output=True, text=True).stdout.strip()
    (OUTG / f"{stem}_growth_meta.json").write_text(json.dumps(meta, indent=1, default=float) + "\n")
    print(json.dumps(meta["byu_anchor_nominal"], default=float))


if __name__ == "__main__":
    main()
