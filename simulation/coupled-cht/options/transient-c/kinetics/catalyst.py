#!/usr/bin/env python3
"""Time-dependent model of an Fe on Al2O3 catalyst population growing a CNT forest (option C transients, issue 84).

Agent-built, literature-anchored, fitted on in-situ growth curves (fit.py). Every constant says where it comes
from: "fitted" (fit.py, with its Laplace standard error in out/fit.json), a literature number with its source, or
"assumed". It is a model of the literature's reactors carried to option C, not a measurement of option C.

States (one forest, one catalyst film; time t in minutes):

  phi    reduced (metallic) fraction of the Fe. Reduced by H2 (and by the hydrocarbon, at half H2's strength) with time
         constant tau_red; bulk re-oxidation by water only when X_H2O / X_H2 exceeds the Fe/FeO equilibrium ratio
         (0.19 at 750 C from the NASA Glenn data in Cantera's nasa_condensed.yaml and nasa_gas.yaml; fe_feo_ratio()).
  n      particle number, relative to the film just dewetted. Ostwald ripening and subsurface loss,
         dn/dt = -k_n W n^2 (two-dimensional coarsening at constant Fe volume), slowed by water,
         W = 1 / (1 + ppm / w_rip) (water impedes ripening: Amama 2009, Nano Lett. 9, 44; Sakurai 2012).
  theta  incubation: carbon saturation and cap nucleation, dtheta/dt = (1 - theta) / tau_inc, tau_inc falling as
         the carbon supply J rises (Puretzky 2005's surface-carbon step).
  E_i    encapsulation of particle class i (16 classes, log-normal spread sig_m of their reactivity), the
         carbonaceous layer that ends a particle's growth: dE_i/dt = m_i kappa, survival s_i = exp(-E_i).
         Puretzky 2005 (Appl. Phys. A 81, 223), as Einarsson 2008 (arXiv 0708.1682, Eqs. 2-5, pp. 4-5) restates it:
         the initial rate gamma0 is proportional to J exp(-Ea / k_B T) and the lifetime tau is proportional to
         k_sb / (k_cl J): layer formation competes with carbon incorporation. Here
           kappa = [k_cl (J / 10 kPa)^nu_J Arr(E_cl) + k_tar (p_tar / 0.1 kPa) Arr(E_cl)] Pi + kill(water)
         where Pi = 1 / (1 + eps_H2 X_H2 + eps_w ppm / 100) is the share of new layer that hardens before H2 and H2O
         etch it away (amorphous carbon is etched, graphitic shells are not), and kill(water) is the oxidative loss
         at high water per carbon (the twin's r_kill form, assumed).
  H      forest height. The forest top moves at the per-tube rate
           v = v_ref Arr(E_v) S(J) F_H2 F_w theta phi sum_i w_i s_i^(1/R_v)
         (the per-tube rate decays R_v times slower than the live count, Bedewy 2009 via the twin), until the live
         fraction L = n sum_i w_i s_i falls to f_c (Bedewy 2009's collective stop), after which it stays.

Carbon supply (kPa of C2H4 equivalent), per molecule at the catalyst:
  J = p_C2H4 + b_C2H2 p_C2H2 + b_act p_ACT_other + p_C3H6,   S(J) = (J / 10) / (1 + J / J_sat) (1 + 10 / J_sat)
Alkanes (CH4, C2H6) feed nothing at these temperatures and do not poison; tar (benzene, naphthalene,
cyclopentadiene, fulvene) feeds nothing and poisons through k_tar.

Rate factors: F_H2 = exp(1.2 X_H2 - 2.5 X_H2^2) (the twin's assumed H2 factor, kept so the two models share it);
F_w = 1 + w_amp (1 - exp(-ppm / w_half)) (phenomenological, fitted on Li 2016's moisture series; no mechanism
claimed).

Input time series (CSV, one row per time, linear between rows):
  t_s       time from the start of the record, s (the catalyst's history: anneal or reduce steps, then growth)
  T_C       catalyst (coupon) temperature, C
  X_C2H4    ethylene mole fraction at the catalyst
  X_C2H2    acetylene
  X_ACT_other  the other faster unsaturates: C3H4 (propyne and allene), C4H2, C4H4, C4H6 (sum of mole fractions)
  X_TAR     tar and soot precursors: C6H6, C10H8, C5H6, fulvene (sum)
  X_H2      hydrogen
  X_H2O     water
  optional: X_C3H6 (propene, counted like ethylene), P_kPa (default 101.325)
The rest is inert. Growth starts wherever the carbon supply is nonzero.

    python transient-c/kinetics/catalyst.py run <timeseries.csv> [--params out/fit.json] [--draws 200]
        -> <timeseries>_growth.csv (t_s, rate_um_min, height_um, live_fraction, phi, n, theta) and a JSON summary
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
KB = 8.617333262e-5
T_REF_K = 1023.15                 # 750 C
P_ATM_KPA = 101.325

# Gauss-Hermite nodes for the log-normal class spread (probabilists' weights, normalized)
_Z, _W = np.polynomial.hermite_e.hermegauss(16)
_W = _W / _W.sum()

# ---------------------------------------------------------------------------------------------- parameters
# name: (value, prior SD or None, space, fitted?, source)
PARAMS = {
    "v_ref": (40.0, 1.5, "log", True, "fitted; um/min per tube at 750 C, J = 10 kPa, dry, no H2"),
    "E_v": (1.5, 0.3, "lin", True, "fitted; prior 1.5 eV: Einarsson 2008 p. 6 (1.5 eV), Puretzky 2005 overall 2 eV, "
                                   "1.6 eV for carbon bulk diffusion (both as cited by Einarsson 2008 p. 6)"),
    "J_sat": (300.0, 1.0, "log", True, "fitted; kPa, Langmuir saturation of the supply (twin p_sat 299 kPa prior)"),
    "b_C2H2": (30.0, 1.5, "log", True, "fitted; acetylene per molecule against ethylene (preheat series)"),
    "b_act": (30.0, 1.5, "log", True, "fitted; C3H4, C4H2, C4H4, C4H6 per molecule against ethylene"),
    "tau_inc0": (0.3, 1.0, "log", True, "fitted; min, incubation at 750 C and J = 10 kPa"),
    "k_cl": (0.1, 1.5, "log", True, "fitted; 1/min, encapsulation per (J / 10 kPa)^nu_J at 750 C"),
    "nu_J": (1.0, 0.3, "lin", True, "fitted; prior 1 (Puretzky 2005: lifetime ~ 1/J, as Einarsson 2008 Eq. 4)"),
    "E_cl": (1.0, 0.5, "lin", True, "fitted; eV, the lifetime's fall with temperature (layer formation against "
                                    "incorporation); twin's E_tau 0.42 +- 0.22, run 5 fit 1.5 on Einarsson 2008"),
    "k_tar": (0.5, 2.0, "log", True, "fitted; 1/min per 0.1 kPa of tar at 750 C (preheat series' short lifetimes)"),
    "eps_H2": (1.0, 1.0, "log", True, "fitted; H2's etch protection, Pi = 1/(1 + eps_H2 X_H2 + ...)"),
    "eps_w": (0.3, 1.5, "log", True, "fitted; water's etch protection per 100 ppm (Futaba 2005's 'activity "
                                     "preserver'; Li 2016 saw no lifetime change)"),
    "w_amp": (1.6, 0.5, "log", True, "fitted; rate gain from water at saturation (prior: twin, Li 2016)"),
    "w_half": (20.0, 0.7, "log", True, "fitted; ppm for half the water rate gain (prior: twin)"),
    "sig_m": (0.8, 0.7, "log", True, "fitted; log spread of the particles' encapsulation rates"),
    "R_v": (2.0, 1.0, "log", True, "fitted; per-tube rate decays R_v times slower than the live count "
                                  "(prior: twin, Bedewy 2009)"),
    "f_c": (0.12, 0.4, "log", True, "fitted; live fraction at the collective stop (prior: twin, Bedewy 2009)"),
    "k_n": (0.02, 1.0, "log", True, "fitted; 1/min, ripening and subsurface loss at 750 C, dry"),
    "t0_li": (1.0, 1.0, "lin", True, "fitted; min, Li 2016's coupon heat-up after rapid insertion into the hot "
                                     "tube (a reactor delay, not a catalyst constant; used only by fit.py)"),
    "E_n": (2.0, None, "lin", False, "assumed; eV, ripening's activation (no number found in the time box)"),
    "w_rip": (50.0, None, "log", False, "assumed; ppm of water that halves ripening (Amama 2009 qualitative)"),
    "tau_red0": (0.5, None, "log", False, "assumed; min to reduce the Fe oxide at 750 C in 50 % H2"),
    "E_red": (0.7, None, "lin", False, "assumed; eV"),
    "r_kill": (6.0, None, "log", False, "assumed; water per C2H4 per mille where oxidation kills (twin prior)"),
    "k_ox": (0.5, None, "log", False, "assumed; 1/min oxidative kill at r = r_kill"),
}
OFFSETS = ("lv_plata", "lt_plata", "lv_hart", "lt_hart", "lv_li", "lt_li", "lv_byu", "lt_byu")
OFFSET_PRIOR_SD = 1.5             # log units, wide: reactors differ (catalyst deposition, temperature readings)


def defaults() -> dict:
    P = {k: v[0] for k, v in PARAMS.items()}
    P.update({k: 0.0 for k in OFFSETS})
    return P


def load(path: Path | None = None) -> dict:
    path = path or OUT / "fit.json"
    P = defaults()
    if path.exists():
        d = json.loads(path.read_text())
        P.update(d["params"])
    return P


_FE_SP: tuple | None = None
_FE_TABLE: tuple | None = None


def _fe_species():
    global _FE_SP
    if _FE_SP is None:
        import cantera as ct
        cs = {s.name: s for s in ct.Species.list_from_file("nasa_condensed.yaml") if s.name in ("Fe(a)", "FeO(s)")}
        gs = {s.name: s for s in ct.Species.list_from_file("nasa_gas.yaml") if s.name in ("H2", "H2O")}
        _FE_SP = (cs, gs)
    return _FE_SP


def fe_feo_ratio(T_C: float) -> float:
    """X_H2O / X_H2 at the Fe(alpha)/FeO(s) equilibrium, from the NASA Glenn data in Cantera's
    nasa_condensed.yaml and nasa_gas.yaml (Fe + H2O = FeO + H2). Above it, bulk Fe oxidizes to FeO."""
    cs, gs = _fe_species()
    T = T_C + 273.15
    g = lambda sp: sp.thermo.h(T) - T * sp.thermo.s(T)        # noqa: E731
    dG = g(cs["FeO(s)"]) + g(gs["H2"]) - g(cs["Fe(a)"]) - g(gs["H2O"])
    return math.exp(dG / (8314.462618 * T))


def fe_feo_table():
    """(T_C grid, ratio) from 25 to 900 C, for the stepper."""
    global _FE_TABLE
    if _FE_TABLE is None:
        tg = np.arange(25.0, 901.0, 25.0)
        _FE_TABLE = (tg, np.array([fe_feo_ratio(float(x)) for x in tg]))
    return _FE_TABLE


# ---------------------------------------------------------------------------------------------- rates
def arr(E, T_K):
    return np.exp(-E / KB * (1.0 / T_K - 1.0 / T_REF_K))


def drivers(P: dict, T_C, X: dict, p_kpa=P_ATM_KPA) -> dict:
    """Instantaneous rates for arrays of conditions (X: mole-fraction arrays by column name)."""
    T_K = np.asarray(T_C, float) + 273.15
    g = lambda k: np.asarray(X.get(k, 0.0), float)               # noqa: E731
    pC2H4, pC2H2, pACT, pTAR = (g(k) * p_kpa for k in ("X_C2H4", "X_C2H2", "X_ACT_other", "X_TAR"))
    pC3H6 = g("X_C3H6") * p_kpa
    xh2, xw = g("X_H2"), g("X_H2O")
    ppm = xw * 1e6
    J = pC2H4 + P["b_C2H2"] * pC2H2 + P["b_act"] * pACT + pC3H6
    S = (J / 10.0) / (1.0 + J / P["J_sat"]) * (1.0 + 10.0 / P["J_sat"])
    F_H2 = np.exp(1.2 * xh2 - 2.5 * xh2 ** 2)
    F_w = 1.0 + P["w_amp"] * (1.0 - np.exp(-ppm / P["w_half"]))
    v0 = P["v_ref"] * arr(P["E_v"], T_K) * S * F_H2 * F_w                  # um/min, before theta, phi, s
    tau_inc = P["tau_inc0"] * (10.0 / np.maximum(J, 1e-6)) * arr(-P["E_v"], T_K)
    Pi = 1.0 / (1.0 + P["eps_H2"] * xh2 + P["eps_w"] * ppm / 100.0)
    r_w = ppm / np.maximum((pC2H4 + pC2H2 + pACT) / p_kpa * 1e6, 1e-9) * 1e3    # water per hydrocarbon, per mille
    kill = P["k_ox"] * (r_w / P["r_kill"]) ** 3
    kappa = ((P["k_cl"] * (np.maximum(J, 0.0) / 10.0) ** P["nu_J"] + P["k_tar"] * pTAR / 0.1)
             * arr(P["E_cl"], T_K) * Pi + kill * (J > 0))
    W = 1.0 / (1.0 + ppm / P["w_rip"])
    k_n = P["k_n"] * arr(P["E_n"], T_K) * W
    x_red = xh2 + 0.5 * (g("X_C2H4") + g("X_C2H2"))
    tau_red = P["tau_red0"] * (0.5 / np.maximum(x_red, 1e-6)) * arr(-P["E_red"], T_K)
    return dict(J=J, S=S, v0=v0, tau_inc=tau_inc, kappa=kappa, Pi=Pi, k_n=k_n, tau_red=tau_red, r_w=r_w,
                ppm=ppm, xh2=xh2)


# ---------------------------------------------------------------------------------------------- constant conditions
def curve_const(P: dict, T_C: float, X: dict, t_min, lv=0.0, lt=0.0, anneal_min=0.0, anneal_T_C=None,
                anneal_ppm=None, phi0=1.0, n_grid=400, t_end=None) -> dict:
    """Height and rates at times t_min (min from the growth gas reaching the catalyst) for constant conditions,
    in closed form on a geometric time grid (the general stepper simulate() gives the same: check_consistency()).
    lv, lt: log offsets on rate and lifetime (reactor differences). anneal_*: time at temperature before growth
    (ripening; anneal_ppm defaults to the growth water level). The stop time t_c is interpolated in log L, so the
    result is smooth in the parameters (needed by the fit's finite-difference Jacobian)."""
    d = drivers(P, T_C, X)
    v0 = float(d["v0"]) * math.exp(lv)
    kap = float(d["kappa"]) * math.exp(-lt)
    tau_inc = float(d["tau_inc"])
    k_n = float(d["k_n"])
    Ta = T_C if anneal_T_C is None else anneal_T_C
    ppm_a = float(d["ppm"]) if anneal_ppm is None else anneal_ppm
    k_na = P["k_n"] * float(arr(P["E_n"], Ta + 273.15)) / (1.0 + ppm_a / P["w_rip"])
    n0 = 1.0 / (1.0 + k_na * anneal_min)
    t_min = np.atleast_1d(np.asarray(t_min, float))
    t_end = max(float(np.max(t_min)), 1e-2) if t_end is None else max(float(t_end), float(np.max(t_min)))
    tg = np.concatenate([[0.0], np.geomspace(1e-3, t_end, n_grid - 1)])
    m = np.exp(P["sig_m"] * _Z)                                   # class multipliers (median 1)
    m = m / np.sum(_W * m)                                        # mean 1, so kappa is the mean rate
    s = np.exp(-np.outer(tg, m) * kap)                           # (t, class)
    L = (1.0 / (1.0 / n0 + k_n * tg)) * (s @ _W)
    sv = (s ** (1.0 / P["R_v"])) @ _W
    theta = 1.0 - np.exp(-tg / tau_inc)
    phi = 1.0 - (1.0 - phi0) * np.exp(-tg / float(d["tau_red"]))
    v = v0 * theta * phi * sv
    Hc = np.concatenate([[0.0], np.cumsum(0.5 * (v[1:] + v[:-1]) * np.diff(tg))])
    lnL, lnf = np.log(np.maximum(L, 1e-300)), math.log(P["f_c"])
    below = np.nonzero(lnL < lnf)[0]
    if len(below) == 0:
        t_c = math.inf
    elif below[0] == 0:
        t_c = 0.0
    else:
        i = int(below[0])
        fr = (lnL[i - 1] - lnf) / max(lnL[i - 1] - lnL[i], 1e-300)
        t_c = float(tg[i - 1] + fr * (tg[i] - tg[i - 1]))
    H_at = np.interp(np.minimum(t_min, t_c), tg, Hc)
    H = np.interp(np.minimum(tg, t_c), tg, Hc)
    v_eff = np.where(tg < t_c, v, 0.0)
    # e-folding time of the live count (the "lifetime" PR 89 reports as tau), from L / L0 = 1/e
    lnr = lnL - lnL[0]
    e_idx = np.nonzero(lnr < -1.0)[0]
    tau_e = float(np.interp(-1.0, lnr[e_idx[0]::-1], tg[e_idx[0]::-1])) if len(e_idx) and e_idx[0] > 0 else math.inf
    return dict(t=tg, H=H, Hc=Hc, v=v_eff, L=L, t_c=t_c, tau_e=tau_e, v0=v0, kappa=kap, tau_inc=tau_inc, n0=n0,
                J=float(d["J"]), Pi=float(d["Pi"]), H_at=H_at, v_max=float(np.max(v_eff)) if len(v_eff) else 0.0,
                H_term=float(np.interp(min(t_c, t_end), tg, Hc)), stopped=bool(math.isfinite(t_c)))


def terminal(P: dict, T_C: float, X: dict, lv=0.0, lt=0.0, t_end=240.0, **kw) -> dict:
    """Terminal height (um), stop time t_c and live-count e-folding time tau_e (min), and peak rate (um/min) for
    constant conditions; if growth has not stopped by t_end, H_term is the height at t_end (stopped False)."""
    c = curve_const(P, T_C, X, np.array([t_end]), lv, lt, n_grid=500, **kw)
    return dict(H_term=c["H_term"], t_c=c["t_c"], tau_e=c["tau_e"], v=c["v_max"], v0=c["v0"], kappa=c["kappa"],
                J=c["J"], stopped=c["stopped"])


# ---------------------------------------------------------------------------------------------- time series
def simulate(P: dict, t_s: np.ndarray, T_C: np.ndarray, X: dict, lv=0.0, lt=0.0, phi0=0.0, dt_s=0.5) -> dict:
    """General stepper for a time series (anneal, reduce and growth steps in one record). Exact exponential
    updates over each step with the rates frozen at the step's start. Growth (theta, encapsulation, height)
    runs where J > 0; ripening and reduction run throughout."""
    t_s = np.asarray(t_s, float)
    tt = np.arange(t_s[0], t_s[-1] + 1e-9, dt_s)
    Ti = np.interp(tt, t_s, np.asarray(T_C, float))
    Xi = {k: np.interp(tt, t_s, np.asarray(v, float)) for k, v in X.items()}
    d = drivers(P, Ti, Xi)
    m = np.exp(P["sig_m"] * _Z)
    m = m / np.sum(_W * m)
    phi, n, theta, H, stopped = phi0, 1.0, 0.0, 0.0, False
    E = np.zeros_like(m)
    rec = {k: np.empty(len(tt)) for k in ("rate_um_min", "height_um", "live_fraction", "phi", "n", "theta", "J")}
    tgr, rgr = fe_feo_table()
    ratio_eq = np.interp(Ti, tgr, rgr)
    xw_all = Xi["X_H2O"] if "X_H2O" in Xi else np.zeros(len(tt))
    for j in range(len(tt)):
        dt = dt_s / 60.0 if j else 0.0
        on = d["J"][j] > 1e-6
        # reduction and (above the Fe/FeO ratio) bulk oxidation
        xh = max(float(d["xh2"][j]), 1e-9)
        oxid = float(xw_all[j]) / xh > ratio_eq[j]
        if oxid:
            phi = phi * math.exp(-dt / max(float(d["tau_red"][j]), 1e-6))
        else:
            phi = 1.0 - (1.0 - phi) * math.exp(-dt / max(float(d["tau_red"][j]), 1e-6))
        n = 1.0 / (1.0 / n + float(d["k_n"][j]) * dt)
        if on and not stopped:
            theta = 1.0 - (1.0 - theta) * math.exp(-dt / max(float(d["tau_inc"][j]), 1e-9))
            E = E + m * float(d["kappa"][j]) * math.exp(-lt) * dt
        s = np.exp(-E)
        L = n * float(s @ _W)
        if on and L < P["f_c"]:
            stopped = True
        v = 0.0 if (stopped or not on) else (float(d["v0"][j]) * math.exp(lv) * theta * phi
                                             * float((s ** (1.0 / P["R_v"])) @ _W))
        if j:
            H += 0.5 * (v + rec["rate_um_min"][j - 1]) * dt
        for k, val in (("rate_um_min", v), ("height_um", H), ("live_fraction", L), ("phi", phi), ("n", n),
                       ("theta", theta), ("J", float(d["J"][j]))):
            rec[k][j] = val
    on_idx = np.nonzero(rec["J"] > 1e-6)[0]
    t_on = float(tt[on_idx[0]]) if len(on_idx) else math.nan
    st = np.nonzero((rec["live_fraction"] < P["f_c"]) & (rec["J"] > 1e-6))[0]
    t_stop = float(tt[st[0]]) if len(st) else math.nan
    return dict(t_s=tt, **rec, t_growth_start_s=t_on, t_stop_s=t_stop, H_final_um=float(H))


def check_consistency(P=None) -> dict:
    """The closed form and the stepper on one constant condition (they should agree within 1 %)."""
    P = P or load()
    X = dict(X_C2H4=0.583, X_H2=0.417, X_H2O=0.0, X_C2H2=4.6e-4, X_ACT_other=5e-5, X_TAR=1e-5)
    c = curve_const(P, 737.0, X, np.array([10.0]), n_grid=3000)
    t = np.array([0.0, 600.0])
    s = simulate(P, t, np.array([737.0, 737.0]), {k: np.array([v, v]) for k, v in X.items()}, phi0=1.0, dt_s=0.2)
    return dict(closed_um=float(c["H_at"][0]), stepper_um=float(s["height_um"][-1]))


def read_series(path: Path) -> tuple[np.ndarray, np.ndarray, dict]:
    import pandas as pd
    df = pd.read_csv(path, comment="#")
    X = {k: df[k].values for k in df.columns if k.startswith("X_")}
    return df["t_s"].values, df["T_C"].values, X


def draws(n: int, seed: int = 84) -> list[dict]:
    """Parameter sets from the fit's Laplace covariance (fitted parameters only; offsets left at zero for
    option C, whose reactor is BYU-like: the BYU offsets are applied by the caller)."""
    fit = json.loads((OUT / "fit.json").read_text())
    names, z0, cov = fit["names"], np.array(fit["z"]), np.array(fit["cov"])
    rng = np.random.default_rng(seed)
    w, V = np.linalg.eigh(0.5 * (cov + cov.T))
    Z = z0 + (rng.standard_normal((n, len(z0))) * np.sqrt(np.clip(w, 0, None))) @ V.T
    out = []
    for row in Z:
        P = load()
        for nm, val in zip(names, row):
            sp = PARAMS[nm][2] if nm in PARAMS else "lin"
            P[nm] = math.exp(val) if sp == "log" else val
        out.append(P)
    return out


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("series")
    r.add_argument("--params", default=None)
    r.add_argument("--draws", type=int, default=0)
    r.add_argument("--reactor", default="byu", help="offsets to apply: byu (option C's anchor), none")
    r.add_argument("--phi0", type=float, default=0.0, help="reduced fraction at the record's start")
    sub.add_parser("check")
    a = ap.parse_args()
    if a.cmd == "check":
        print(json.dumps(check_consistency()))
        return
    P = load(Path(a.params) if a.params else None)
    lv = P.get("lv_byu", 0.0) if a.reactor == "byu" else 0.0
    lt = P.get("lt_byu", 0.0) if a.reactor == "byu" else 0.0
    t, T, X = read_series(Path(a.series))
    res = simulate(P, t, T, X, lv, lt, phi0=a.phi0)
    import pandas as pd
    dst = Path(a.series).with_name(Path(a.series).stem + "_growth.csv")
    pd.DataFrame({k: res[k] for k in ("t_s", "rate_um_min", "height_um", "live_fraction", "phi", "n", "theta",
                                      "J")}).to_csv(dst, index=False, float_format="%.6g")
    summ = dict(series=str(a.series), H_final_um=res["H_final_um"], t_growth_start_s=res["t_growth_start_s"],
                t_stop_s=res["t_stop_s"], reactor_offsets=dict(lv=lv, lt=lt))
    if a.draws:
        Hs = []
        for Pd in draws(a.draws):
            rr = simulate(Pd, t, T, X, Pd.get("lv_byu", 0.0), Pd.get("lt_byu", 0.0), phi0=a.phi0, dt_s=2.0)
            Hs.append(rr["H_final_um"])
        summ["H_final_um_p16_50_84"] = [float(np.percentile(Hs, q)) for q in (16, 50, 84)]
    dst.with_suffix(".json").write_text(json.dumps(summ, indent=1) + "\n")
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
