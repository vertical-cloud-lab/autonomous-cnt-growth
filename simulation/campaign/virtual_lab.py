#!/usr/bin/env python3
"""Virtual CNT forest lab: the ground truth that the campaign simulations learn.

Question it serves: over one to ten years of autonomous runs, which planning policy and which surrogate
model build an accurate model of forest growth and properties fastest, and how long until the loop finds
a recipe within 1, 2 or 5 % of the best one (Sterling's ping G on PR 70)?

This is an agent-built synthetic truth, not a validated model. Its functional forms come from the
repository's simulation wave (PR 42, branch claude/simulation-wave) and its trends and magnitudes are
anchored on the literature data compiled there (run 10, simulation/validation-data/):

  growth curve      H(t) = v0 * int_0^min(t, t_c) exp(-(s/tau)^k) ds: run 5's stretched-exponential
                    catalyst lifetimes (simulation/growth-kinetics/kinetics.py; k = 0.44 to 0.97, median
                    0.67 on Einarsson 2008) with run 9's collective stop when the live fraction falls
                    below f_c (simulation/mesoscale/termination/models.py, M2/M4; Bedewy 2009).
  areal mass        dm/dt = rho0 * v0 * f(t)^2 (run 9's M4: new slices hold only live tubes), so the
                    mean density falls as the forest ages.
  growth rate       Arrhenius in the coupon temperature (E_v), Langmuir in the carbon supply,
                    raised by water (Li 2016: 52 -> 78 um/min from 14 to 450 ppm, li2016_fig8c.csv),
                    fastest near 2.5 to 3 nm Fe on thick Al2O3 (Moulton 2010, byu_baseline_growth.csv).
  lifetime          falls with temperature (E_tau), with too much carbon (run 5's pressure cliff,
                    Einarsson 2008), with thin Fe or thin Al2O3 (Fe lost to ripening and to the support),
                    peaks at a water-to-C2H4 ratio near 1:1000 (Futaba 2005/2006, "super-growth"), and
                    collapses when the preheater makes too much tar (Plata 2009: rate up about 5x while the
                    growth time falls from 21 to 1 min, plata2009_preheat_summary.csv).
  preheat           first-order C2H4 conversion in the preheat tube, residence 0.66 s at 1200 sccm
                    (ping C's preheat_residence figure, from run 2/3), activation energy 2.7 eV.
  gas cooling       the coupon runs cooler with more flow and more He and warmer with preheated gas
                    (the worry behind ping J's coupled model); calibrated set point at 1000 sccm, no He,
                    preheat off.
  tubes             outer diameter and number density from the Fe film (volume conservation), an active
                    fraction set by temperature, H2 and Al2O3; a forest needs a crowding density (Bedewy
                    2009), else it stays a mat.
  mechanics         modulus ~ rho^2.8 (Brieland 2014, brieland2014_ald_modulus_strength_vs_density.csv;
                    14 MPa at 0.048 g/cm^3), stiffer when better aligned and with wider tubes; recovery
                    after compression rises with tube diameter and alignment (run 6's classes recover
                    10 to 90 %).

Noise (heteroscedastic by construction):
  - each run's real inputs scatter about the set points (substrate 2.5 K after calibration, REQ-301;
    Fe 4 % and Al2O3 5 % from the QCM, DEC-251; water 15 %; flows 1 %; preheat 5 K). Where the response
    is steep (thin Fe, the water and carbon cliffs) this makes the scatter large; where it is flat, small;
  - intrinsic run-to-run and within-coupon scatter of rate, lifetime and tube density, calibrated so the
    standard recipe of Oliver et al. 2013 (RSI 84, 115105; automated furnace, n = 26) gives a height CV
    near 15 % and a density CV near 23 % (run_to_run_variation.csv), and the stripes of one coupon
    differ by 5 to 6 % (Meshot 2020's 7 to 12 % across a 4 in. wafer);
  - measurement: camera 0.9 um per reading (ping C, REQ-401's 2 um) plus 1 % scale per run; density 5 %;
    modulus 10 % (indenter) on top of 10 % forest-to-forest; recovery 0.04;
  - 1.3 % of runs end in a fault and give no data (operations model, out/results.json).

Inputs (10) and outputs: see DIMS and Lab.run(). One run grows one 15 x 15 mm coupon whose 13 x 13 mm
catalyst square carries three 4 mm stripes (DEC-201): Fe at Fe_c / w, Fe_c, Fe_c * w, same Al2O3.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
from scipy import special

KB = 8.617333262e-5          # eV/K
T_REF = 750.0 + 273.15       # K, BYU's growth temperature
P_ATM = 101.325              # kPa

# name, label, unit, low, high, scale
DIMS = [
    ("T_s", "substrate temperature", "°C", 650.0, 850.0, "lin"),
    ("Fe", "Fe thickness (middle stripe)", "nm", 0.3, 6.0, "log"),
    ("AlOx", "Al₂O₃ thickness", "nm", 3.0, 40.0, "log"),
    ("x_C2H4", "C₂H₄ mole fraction", "-", 0.02, 0.70, "log"),
    ("s_H2", "H₂ share of the rest (at most 60 % H₂)", "-", 0.0, 1.0, "lin"),
    ("f_He", "He share of the inert balance (rest Ar)", "-", 0.0, 1.0, "lin"),
    ("water", "water", "ppm", 1.0, 1000.0, "log"),
    ("Q", "total flow", "sccm", 200.0, 2000.0, "log"),
    ("T_p", "preheat set point (25 = off)", "°C", 25.0, 1000.0, "lin"),
    ("t_g", "growth time (gas on)", "min", 1.0, 45.0, "log"),
]
NAMES = [d[0] for d in DIMS]
D = len(DIMS)
I_FE, I_TG = NAMES.index("Fe"), NAMES.index("t_g")

# Hidden truth parameters (the campaign never sees these; parameter recovery is scored against them)
TRUTH = dict(
    v_ref=5.4,        # um/min at T_REF, 10 kPa C2H4, no preheat, no water, Fe at its optimum, no H2
    E_v=1.35,         # eV, growth-rate activation energy (literature 1.0 to 2.8 eV, ping C md_activation)
    p_sat=20.0,       # kPa, Langmuir saturation of the carbon supply
    Fe_opt_v=2.5,     # nm, fastest per-forest rate (Moulton 2010: 3 nm on 30 nm Al2O3)
    s_Fe_v=1.0,       # width of that optimum in ln(Fe)
    tau_ref=17.0,     # min, lifetime scale at T_REF
    E_tau=1.5,        # eV, lifetime falls with temperature
    p_c=80.0,         # kPa, carbon-supply cliff at T_REF
    E_c=1.8,          # eV, the cliff moves up with temperature
    n_c=4.0,          # sharpness of the cliff
    G_w=3.0,          # lifetime gain at the best water ratio
    r_opt=0.8,        # best water per C2H4 (parts per thousand)
    s_w=0.9,          # width of the water optimum in ln(ratio)
    r_kill=6.0,       # water per C2H4 (per mille) where oxidation kills the catalyst
    k_ref=0.65, k_T=0.0032,   # stretched-exponential shape (run 5: k_ref 0.70, k_T 0.0032 /C)
    f_c=0.12,         # live fraction at the collective stop (Bedewy 2009 order)
    E_p=2.7, kp0=1.1e11,      # preheat conversion of C2H4: 1/s, eV
    G_a=4.0, a_half=0.10,     # rate boost from preheat products
    a_pah=0.40,       # conversion at which tar starts to kill catalyst
    f_act=0.02,       # active fraction of Fe particles at full activation
    N_crit=3e9,       # cm^-2, crowding needed for a vertical forest
    cool=0.02,        # coupon cooling coefficient
)
# Parameters that a kinetic model can recover from the data (scored in surrogates.py)
RECOVERABLE = ["E_v", "E_tau", "r_opt", "Fe_opt_v", "k_ref", "r_kill", "E_c"]


# ------------------------------------------------------------------ input mapping
def lows_highs():
    lo = np.array([d[3] for d in DIMS])
    hi = np.array([d[4] for d in DIMS])
    return lo, hi


def from_unit(u):
    """Unit cube (n, 10) -> physical inputs (n, 10)."""
    u = np.atleast_2d(np.asarray(u, float))
    x = np.empty_like(u)
    for j, (_, _, _, lo, hi, sc) in enumerate(DIMS):
        if sc == "log":
            x[:, j] = np.exp(math.log(lo) + u[:, j] * (math.log(hi) - math.log(lo)))
        else:
            x[:, j] = lo + u[:, j] * (hi - lo)
    return x


def to_unit(x):
    x = np.atleast_2d(np.asarray(x, float))
    u = np.empty_like(x)
    for j, (_, _, _, lo, hi, sc) in enumerate(DIMS):
        if sc == "log":
            u[:, j] = (np.log(x[:, j]) - math.log(lo)) / (math.log(hi) - math.log(lo))
        else:
            u[:, j] = (x[:, j] - lo) / (hi - lo)
    return u


def gas(x):
    """Mole fractions from the inputs: C2H4, H2 (share of the rest, capped at 60 %), He and Ar."""
    xc = x[:, 3]
    xh = x[:, 4] * np.minimum(0.6, 1.0 - xc)
    xi = 1.0 - xc - xh
    return xc, xh, x[:, 5] * xi, (1.0 - x[:, 5]) * xi


# ------------------------------------------------------------------ helpers
def sig(z):
    return 1.0 / (1.0 + np.exp(-z))


def weib_int(t, tau, k):
    """int_0^t exp(-(s/tau)^k) ds."""
    a = 1.0 / k
    return tau / k * special.gamma(a) * special.gammainc(a, (np.clip(t, 0, None) / tau) ** k)


def weib2_int(t, tau, k):
    """int_0^t exp(-2 (s/tau)^k) ds."""
    return weib_int(t, tau / 2.0 ** (1.0 / k), k)


# ------------------------------------------------------------------ the truth
@dataclass
class Truth:
    p: dict = field(default_factory=lambda: dict(TRUTH))

    def state(self, x, extra=None):
        """Every hidden quantity at physical inputs x (n, 10). `extra` (dict of arrays) perturbs the run:
        multiplicative factors on v0, tau, N_a (log space). Returns a dict of arrays."""
        P = self.p
        x = np.atleast_2d(x)
        Ts, Fe, Al, _, _, fHe, water, Q, Tp, tg = (x[:, j] for j in range(D))
        xc, xh, xhe, xar = gas(x)
        x_inert = xhe + xar
        # coupon temperature (calibrated at 1000 sccm, no He, preheat off)
        Tgas = 25.0 + 0.6 * np.clip(Tp - 25.0, 0.0, None)
        Tc = Ts - P["cool"] * ((Ts - Tgas) * np.sqrt(Q / 1000.0) * (1.0 + 1.5 * fHe * x_inert) - (Ts - 25.0))
        TcK = Tc + 273.15
        # preheat conversion and the carbon supply at the coupon
        TpK = Tp + 273.15
        t_res = 0.66 * (1200.0 / Q) * (T_REF / TpK)
        a = 1.0 - np.exp(-P["kp0"] * np.exp(-P["E_p"] / (KB * TpK)) * t_res)
        boost = 1.0 + P["G_a"] * a / (a + P["a_half"])
        p_eff = P_ATM * xc * boost
        it = 1.0 / TcK - 1.0 / T_REF
        # growth rate (um/min)
        S = (p_eff / 10.0) / (1.0 + p_eff / P["p_sat"]) * (1.0 + 10.0 / P["p_sat"])
        h_rate = np.exp(1.2 * xh - 2.5 * xh ** 2)
        w_rate = 1.0 + 1.6 * (1.0 - np.exp(-water / 20.0)) + 0.04 * np.log1p(water / 120.0)
        fe_rate = np.exp(-np.log(Fe / P["Fe_opt_v"]) ** 2 / (2 * P["s_Fe_v"] ** 2))
        v0 = P["v_ref"] * np.exp(-P["E_v"] / KB * it) * S * h_rate * w_rate * fe_rate
        # catalyst lifetime (min)
        L_Fe = np.exp(0.7 * np.log(Fe / 3.0) - np.log1p((Fe / 6.0) ** 2) + math.log(1.25))
        L_Al = 1.0 - 0.85 * np.exp(-(Al / 6.0) ** 1.5)
        r = water / (xc * 1e6) * 1e3                      # water per C2H4, parts per thousand
        L_w_gain = 1.0 + P["G_w"] * np.exp(-np.log(r / P["r_opt"]) ** 2 / (2 * P["s_w"] ** 2))
        L_w_kill = 1.0 / (1.0 + (r / P["r_kill"]) ** 3)
        L_H2 = 1.0 + 1.2 * xh - 1.6 * xh ** 2
        p_c = P["p_c"] * np.exp(-P["E_c"] / KB * it)
        L_sup = 1.0 / (1.0 + (p_eff / p_c) ** P["n_c"])
        L_pah = 1.0 / (1.0 + (a / P["a_pah"]) ** 3)
        tau = (P["tau_ref"] * np.exp(P["E_tau"] / KB * it) * L_Fe * L_Al * L_w_gain * L_w_kill
               * L_H2 * L_sup * L_pah)
        k = np.clip(P["k_ref"] + P["k_T"] * (Tc - (T_REF - 273.15)), 0.4, 1.6)
        # tubes: diameter, number density, crowding
        d_o = 1.2 + 4.5 * Fe ** 0.85                       # nm
        d_p = 0.8 * d_o
        N_p = Fe * 1e-7 / (math.pi / 6.0 * (d_p * 1e-7) ** 3)   # particles per cm^2
        f_T = sig((TcK - 963.0) / 18.0)
        f_H = 0.35 + 0.65 * sig((xh - 0.04) / 0.02)
        f_Al = 1.0 - 0.8 * np.exp(-Al / 5.0)
        N_a = P["f_act"] * N_p * f_T * f_H * f_Al
        if extra is not None:
            v0 = v0 * np.exp(extra.get("lv", 0.0))
            tau = tau * np.exp(extra.get("lt", 0.0))
            N_a = N_a * np.exp(extra.get("ln", 0.0))
        g_crowd = sig((np.log(N_a) - math.log(P["N_crit"])) / 0.5)
        n_w = np.maximum(1.0, d_o / 1.36)
        lam = n_w * math.pi * 0.75 * d_o * 1e-7 * 7.7e-8   # g per cm of tube
        rho0 = N_a * lam                                   # g/cm^3
        t_c = tau * (-math.log(P["f_c"])) ** (1.0 / k)     # collective stop
        return dict(Tc=Tc, a=a, p_eff=p_eff, v0=v0, tau=tau, k=k, t_c=t_c, d_o=d_o, N_a=N_a,
                    g_crowd=g_crowd, rho0=rho0, r_w=r, L_sup=L_sup, L_w_kill=L_w_kill, tg=tg)

    def height(self, st, t):
        """Forest height (um) at time t (min) for a state dict; t broadcasts against the state."""
        te = np.minimum(t, st["t_c"])
        return st["v0"] * st["g_crowd"] * weib_int(te, st["tau"], st["k"])

    def props(self, st, t):
        """Mean density (g/cm^3), Hermans alignment S, modulus (MPa) and recovery at time t."""
        te = np.maximum(np.minimum(t, st["t_c"]), 1e-6)
        rho = st["rho0"] * weib2_int(te, st["tau"], st["k"]) / weib_int(te, st["tau"], st["k"])
        S = 0.25 + 0.55 * sig((np.log(st["N_a"]) - math.log(1.5e10)) / 0.8)
        E = 20.0 * (rho / 0.048) ** 2.4 * (S / 0.6) ** 2 * (st["d_o"] / 8.0) ** 0.5
        R = sig(0.3 + 1.2 * np.log(st["d_o"] / 8.0) + 4.0 * (S - 0.55) - 0.6 * np.log(rho / 0.02))
        return rho, S, E, R

    # noise-free targets at physical inputs (what the campaign's models are scored against)
    def targets(self, x):
        x = np.atleast_2d(x)
        st = self.state(x)
        H = self.height(st, x[:, I_TG])
        rho, S, E, R = self.props(st, x[:, I_TG])
        return dict(logH=np.log(H + 1.0), H=H, logrho=np.log(rho), logE=np.log(E), R=R,
                    logitR=np.log(R / (1 - R)), d_o=st["d_o"], S=S, v0=st["v0"], tau=st["tau"])


# ------------------------------------------------------------------ the lab (truth + noise + measurement)
NOISE = dict(
    dT=2.5, dFe=0.04, dAl=0.05, dW=0.15, dW_abs=2.0, dQ=0.01, dTp=5.0,   # input scatter (1 sigma)
    run_lv=0.07, run_lt=0.08, run_ln=0.22,          # run-to-run intrinsic (log)
    str_lv=0.05, str_lt=0.03, str_ln=0.06,          # stripe-to-stripe within a coupon (log)
    lt_cliff=0.20,                                  # extra lifetime scatter at the water and carbon cliffs
    cam_um=0.9, cam_scale=0.01,                     # camera
    rho_meas=0.05, E_meas=0.10, E_forest=0.10, R_meas=0.04, sem_d=0.08, sem_S=0.05,
    p_fault=0.013,
)
WEDGE = 1.5            # Fe ratio between neighboring stripes
N_STRIPES = 3
INSITU_FRAC = np.array([0.25, 0.5, 0.75, 1.0])   # in-situ readings kept for the model (fractions of t_g)


def stripes(x_run, wedge=WEDGE):
    """(n, 10) run recipes -> (n, 3, 10) stripe inputs (Fe x 1/w, 1, w), clipped to the Fe range."""
    x_run = np.atleast_2d(x_run)
    lo, hi = lows_highs()
    out = np.repeat(x_run[:, None, :], N_STRIPES, axis=1).copy()
    fac = wedge ** np.arange(-(N_STRIPES // 2), N_STRIPES // 2 + 1)
    out[:, :, I_FE] = np.clip(x_run[:, None, I_FE] * fac[None, :], lo[I_FE], hi[I_FE])
    return out


class Lab:
    """One call to run() is one batch of growth runs on the instrument."""

    def __init__(self, seed: int, noise: dict | None = None, wedge: float = WEDGE):
        self.truth = Truth()
        self.rng = np.random.default_rng(seed)
        self.n = dict(NOISE, **(noise or {}))
        self.wedge = wedge

    def _perturb(self, xs):
        n, r = self.n, self.rng
        xp = xs.copy()
        m = xs.shape[0]
        xp[:, 0] += r.normal(0, n["dT"], m)
        xp[:, 1] *= np.exp(r.normal(0, n["dFe"], m))
        xp[:, 2] *= np.exp(r.normal(0, n["dAl"], m))
        xp[:, 6] = np.clip(xp[:, 6] * np.exp(r.normal(0, n["dW"], m)) + r.normal(0, n["dW_abs"], m), 0.3, None)
        xp[:, 7] *= np.exp(r.normal(0, n["dQ"], m))
        xp[:, 3] *= np.exp(r.normal(0, n["dQ"], m))
        xp[:, 8] += np.where(xs[:, 8] > 100, r.normal(0, n["dTp"], m), 0.0)
        return xp

    def run(self, x_runs, indent=None, sem=None):
        """Grow a batch of coupons.

        x_runs: (n, 10) physical recipes (Fe = middle stripe). indent: (n, 3) bool, which stripes the
        at-line indenter tests (default all). sem: (n,) bool, coupons sent to SEM (default none).
        Returns a list of dicts, one per run (None for a run lost to a fault)."""
        x_runs = np.atleast_2d(x_runs)
        nr = x_runs.shape[0]
        if indent is None:
            indent = np.ones((nr, N_STRIPES), bool)
        if sem is None:
            sem = np.zeros(nr, bool)
        n, r = self.n, self.rng
        out = []
        for i in range(nr):
            if r.random() < n["p_fault"]:
                out.append(None)
                continue
            xs = stripes(x_runs[i:i + 1], self.wedge)[0]                 # (3, 10) nominal
            xs_real = self._perturb(np.repeat(x_runs[i:i + 1], N_STRIPES, 0))
            xs_real[:, I_FE] = xs[:, I_FE] * xs_real[:, I_FE] / x_runs[i, I_FE]   # run-level Fe error
            st0 = self.truth.state(xs_real)
            cliff = 1.0 - st0["L_sup"] * st0["L_w_kill"]
            extra = dict(
                lv=r.normal(0, n["run_lv"]) + r.normal(0, n["str_lv"], N_STRIPES),
                lt=(r.normal(0, n["run_lt"]) + r.normal(0, n["str_lt"], N_STRIPES)
                    + r.normal(0, 1.0) * n["lt_cliff"] * cliff),
                ln=r.normal(0, n["run_ln"]) + r.normal(0, n["str_ln"], N_STRIPES),
            )
            st = self.truth.state(xs_real, extra)
            tg = x_runs[i, I_TG]
            t_read = INSITU_FRAC * tg
            scale = 1.0 + r.normal(0, n["cam_scale"])
            H_curve = np.stack([self.truth.height(st, t) for t in t_read], axis=1)   # (3, 4)
            H_obs = np.clip(H_curve * scale + r.normal(0, n["cam_um"], H_curve.shape), 0.0, None)
            rho, S, E, R = self.truth.props(st, tg)
            # coupon-average density from weighing (mass-weighted over the stripes)
            H_end = H_curve[:, -1]
            rho_cpn = float(np.sum(rho * H_end) / max(np.sum(H_end), 1e-9))
            rho_obs = rho_cpn * math.exp(r.normal(0, n["rho_meas"]))
            E_obs = E * np.exp(r.normal(0, n["E_meas"], N_STRIPES) + r.normal(0, n["E_forest"], N_STRIPES))
            R_obs = np.clip(R + r.normal(0, n["R_meas"], N_STRIPES), 0.01, 0.99)
            can_test = H_end > 20.0                          # the punch needs a forest
            ind = indent[i] & can_test
            rec = dict(x_run=x_runs[i].copy(), x_stripes=xs, t_read=t_read, H_obs=H_obs,
                       rho_obs=rho_obs, E_obs=np.where(ind, E_obs, np.nan),
                       R_obs=np.where(ind, R_obs, np.nan), indented=ind)
            if sem[i]:
                rec["sem_d"] = float(st["d_o"][1] * math.exp(r.normal(0, n["sem_d"])))
                rec["sem_S"] = float(np.clip(S[1] + r.normal(0, n["sem_S"]), 0, 1))
            out.append(rec)
        return out


# ------------------------------------------------------------------ calendar (operations model)
OPS = dict(
    forests_per_year=5854.0,     # operations/README.md, 72-pocket hotel, nights and weekends unattended
    cycle_min_ref=65.3,          # min a run at t_g = 10 min (pick at 60 C, REQ-705)
    tg_ref=10.0,
    minutes_per_year=366 * 1440.0,   # the operations model simulates 2028
    indent_min=15.0,             # one at-line indentation with its recovery hold (operations: 10 to 15 min)
    evap_batch=7,                # coupons per evaporator batch (design/substrate/out/throughput.md)
)


def cycle_min(tg):
    """Minutes of cell time per run as a function of the growth time."""
    return OPS["cycle_min_ref"] - OPS["tg_ref"] + np.asarray(tg, float)


def utilization(forests_per_year=OPS["forests_per_year"]):
    """Share of the calendar the cell spends growing, from the operations model's yearly count."""
    return forests_per_year * OPS["cycle_min_ref"] / OPS["minutes_per_year"]


def years_from_minutes(cell_minutes, forests_per_year=OPS["forests_per_year"]):
    return np.asarray(cell_minutes) / (utilization(forests_per_year) * OPS["minutes_per_year"])


# ------------------------------------------------------------------ checks (python virtual_lab.py)
def standard_recipe_oliver2013():
    """Oliver et al. 2013 (RSI 84, 115105) Table 5: 775 C, He/H2/C2H4 400/100/100 sccm, 10 min, about
    10 to 15 ppm water; Fe film on Si (stack not given; 1 nm Fe on 10 nm Al2O3 assumed)."""
    xc = 100 / 600
    xh = 100 / 600
    s_h = xh / min(0.6, 1 - xc)
    return np.array([[775.0, 1.0, 10.0, xc, s_h, 1.0, 12.0, 600.0, 25.0, 10.0]])


def byu_baseline():
    """BYU's hot-wall recipe in this cell's terms: 750 C, H2/C2H4 400/700 sccm, Fe 3 nm on 30 nm Al2O3
    (Song 2011, Moulton 2010), 5 min, water unknown (10 ppm assumed), preheat off."""
    xc = 700 / 1100
    xh = 400 / 1100
    return np.array([[750.0, 3.0, 30.0, xc, xh / min(0.6, 1 - xc), 0.0, 10.0, 1100.0, 25.0, 5.0]])


def checks(n_mc=400, seed=0):
    tr = Truth()
    res = {}
    # 1. scatter at Oliver 2013's standard recipe, uniform coupon (wedge 1), all stripes pooled per run
    lab = Lab(seed, wedge=1.0, noise=dict(p_fault=0.0))
    x = standard_recipe_oliver2013()
    recs = lab.run(np.repeat(x, n_mc, 0))
    H = np.array([r["H_obs"][1, -1] for r in recs])
    rho = np.array([r["rho_obs"] for r in recs])
    res["oliver2013_height_cv"] = float(H.std() / H.mean())
    res["oliver2013_density_cv"] = float(rho.std() / rho.mean())
    res["oliver2013_height_mean_um"] = float(H.mean())
    res["oliver2013_density_mean_g_cm3"] = float(rho.mean())
    within = np.array([r["H_obs"][:, -1].std() / r["H_obs"][:, -1].mean() for r in recs])
    res["within_coupon_height_cv_median"] = float(np.median(within))
    # 2. BYU baseline rate (Song 2011: 22 to 26 um/min; Moulton 2010: 16 to 22)
    t = tr.targets(byu_baseline())
    res["byu_baseline_rate_um_min"] = float(t["v0"][0])
    res["byu_baseline_height_5min_um"] = float(t["H"][0])
    # 3. trends: Fe (rate peak), water (rate ratio 450 vs 14 ppm), preheat (rate up, lifetime down)
    xb = byu_baseline().repeat(6, 0)
    xb[:, 1] = [2, 3, 4, 5, 7.5, 6.0]
    v = tr.targets(np.clip(xb, *lows_highs()))["v0"]
    res["rate_vs_Fe_2_3_4_5_6nm_rel_to_3nm"] = [float(z) for z in (v[[0, 1, 2, 3, 5]] / v[1])]
    xw = byu_baseline().repeat(2, 0)
    xw[:, 0] = 775.0
    xw[:, 6] = [14.1, 449.8]
    vw = tr.targets(xw)["v0"]
    res["rate_ratio_450_vs_14ppm_water"] = float(vw[1] / vw[0])        # Li 2016: 77.8 / 52.3 = 1.49
    xp = standard_recipe_oliver2013().repeat(4, 0)
    xp[:, 8] = [25.0, 860.0, 920.0, 1000.0]
    tp = tr.targets(xp)
    res["preheat_rate_rel_off_25_860_920_1000C"] = [float(z) for z in tp["v0"] / tp["v0"][0]]
    res["preheat_tau_min_25_860_920_1000C"] = [float(z) for z in tp["tau"]]
    # 4. ranges over the domain (Sobol sample)
    from scipy.stats import qmc
    u = qmc.Sobol(D, scramble=True, seed=seed).random(4096)
    tt = tr.targets(from_unit(u))
    res["domain_share_forest_over_50um"] = float(np.mean(tt["H"] > 50))
    res["domain_height_quantiles_um_5_50_95"] = [float(q) for q in np.percentile(tt["H"], [5, 50, 95])]
    res["domain_modulus_quantiles_MPa_5_50_95"] = [float(q) for q in np.percentile(np.exp(tt["logE"]), [5, 50, 95])]
    return res


if __name__ == "__main__":
    import json
    print(json.dumps(checks(), indent=1))
