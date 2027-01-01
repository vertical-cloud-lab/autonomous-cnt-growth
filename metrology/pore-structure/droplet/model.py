#!/usr/bin/env python3
"""Droplet test on a CNT forest's plain twin: forward model, inversion and simulated measurement error (issue 122).

    python metrology/pore-structure/droplet/model.py            # writes out/error_budget.{csv,md}, out/timescales.md
    python metrology/pore-structure/droplet/model.py --n 4000   # more Monte Carlo draws per case

**Question.** How well does a small oil drop on the twin, filmed from the side and from above, together with weighing,
measure (a) the spacing and the gap between the fibers the liquid flows around (tubes, or bundles of them) and (b) the
porosity, for each forest type, and how long does one test take? Everything is agent-proposed and simulated: no
droplet has been put on one of these forests in this project.

**Forward model** (sources in ../README.md section 2 and ../literature/):
- The forest is a square array of aligned cylinders of radius ``a`` (a tube, a bundle, or a coated tube), solid
  fraction ``phi``, spacing ``s = a sqrt(pi/phi)``, gap ``g = s - 2a``, porosity ``eps = 1 - phi``, height ``h``.
- Capillary pressure of a wetting liquid: ``P_c = gamma cos(theta) S / eps`` with the wetted area per volume
  ``S = 2 phi / a`` (the hydraulic-radius estimate of Carman).
- Permeability across the tubes (sideways wicking): Happel's cell model,
  ``K = a^2/(8 phi) [-ln phi - (1 - phi^2)/(1 + phi^2)]`` (Happel 1959, doi:10.1002/aic.690050211).
- The liquid is fed from a small cap at the needle's tip, touching the forest top (source radius ``r0``, 0.3 to
  0.8 mm, not known in advance); the pump delivers ``V`` faster than the forest drinks it, so the forest's own
  suction sets the pace. The cap's Laplace pressure (about 50 Pa) is neglected against the forest's suction
  (about 10^5 Pa). Sharp front, full saturation, Darcy flow.
- Where the forest is taller than ``r0``, the front first grows as a hemisphere,
  ``R^3/(3 r0) - R^2/2 + r0^2/6 = D t``, until it reaches the silicon; from then on it spreads sideways through the
  layer as ``R^2 (2 ln(R/r_s) - 1) + r_s^2 = 4 D (t - t_s)``, with the virtual source ``r_s`` and the time ``t_s``
  set so that volume and flow match at the switch. A forest shorter than ``r0`` spreads sideways from the start.
  In both, ``D = K P_c / (mu eps)``, which reduces to ``D = a gamma cos(theta) B(phi) / (4 mu eps^2)``,
  ``B(phi) = -ln phi - (1 - phi^2)/(1 + phi^2)``.
- The drop is used up when ``eps h pi R^2 = V``, so the final wetted radius is ``R_f = sqrt(V/(pi eps h))``.

Written in terms of the spacing, ``D ~ s sqrt(phi) B(phi)``: for 0.003 < phi < 0.05 the factor ``sqrt(phi) B(phi)``
changes by only about +-12 %, so the soak-in speed reports the spacing almost independently of the density. The final
wetted area reports ``eps``, which on an as-grown forest is 0.99 or more and therefore says almost nothing about the
solid fraction ``phi``.

**Inversion.** ``D`` from a least-squares fit of the sideways law to the front radius ``R(t)`` seen from above, with
``r_s`` and ``t_s`` fitted too (the frames before the front is 1.5 times the source radius and 1.5 times the forest
height away are dropped); ``phi`` from weighing (and, on infiltrated forests, also from the wetted area); then
``a = 4 mu eps^2 D / (gamma cos(theta) B(phi))``, ``s = a sqrt(pi/phi)``, ``g = s - 2a``.

Solid fractions are reported as relative errors (linear, so a weighing that reads zero counts as -100 %); spacing and
gap as 1 sigma of the log.

**Errors.** Each Monte Carlo draw has *random* errors that differ from run to run (drop volume, the front's edge, the
height at the drop, the balance, and a per-run model error for forest-to-forest differences in waviness and bundling
that the cylinder model does not hold) and *systematic* errors shared by every run of a campaign (the cylinder model's
constant, the liquid's viscosity and surface tension, the tubes' envelope density). Run-to-run comparisons only see the
random part; a comparison with SEM or with another lab sees both, and SEM on a few samples calibrates the model's
constant. Every size below is agent-proposed and listed in ``NOISE``.

**What it leaves out:** densification of bare tubes by the liquid (the cheap test of README section 7 measures it);
liquid creeping on past the front after the drop is used up (partial saturation); 3D flow while the front is shorter
than the forest is tall; the top crust; wavy tubes beyond a per-run factor; and the patterned sample next to the twin.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from dataclasses import dataclass, asdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"

# ---------------------------------------------------------------------------------------------------- liquids
# gamma (N/m), mu (Pa s), rho (kg/m3), vapor pressure (Pa) near 25 C, d ln(mu)/dT (1/K). Handbook values; sources in
# ../literature/droplet-physics.md (the liquids table). cos(theta) = 1: oils and alkanes wet graphitic carbon.
LIQUIDS = {
    "PDMS 5 cSt": dict(gamma=0.0197, mu=4.6e-3, rho=913.0, p_vap=1.0, dlnmu_dT=-0.020, cos_theta=1.0),
    "PDMS 10 cSt": dict(gamma=0.0201, mu=9.35e-3, rho=935.0, p_vap=0.1, dlnmu_dT=-0.019, cos_theta=1.0),
    "hexadecane": dict(gamma=0.0271, mu=3.03e-3, rho=770.0, p_vap=0.2, dlnmu_dT=-0.018, cos_theta=1.0),
    "dodecane": dict(gamma=0.0249, mu=1.34e-3, rho=746.0, p_vap=18.0, dlnmu_dT=-0.015, cos_theta=1.0),
}

# ---------------------------------------------------------------------------------------------------- forests
RHO_WALL = 2.10e3          # kg/m3, graphitic walls of a multiwall tube (assumed)
RHO_PYC = 1.90e3           # kg/m3, CVD-infiltrated (pyrolytic) carbon (assumed)
INNER_OVER_OUTER = 0.5     # inner/outer diameter of a multiwall tube (assumed); the core is taken as closed to liquid
WINDOW_M2 = 6e-3 * 13e-3   # the twin's 6 x 13 mm window (design/substrate/sputter-module/README.md section 4)
R_TARGET_M = 2.0e-3        # the drop volume is chosen for a 2 mm final wetted radius (4 mm spot in a 6 mm window)


@dataclass
class Forest:
    key: str
    label: str
    h_um: float            # forest height
    n_per_um2: float       # tubes per um2 (the flow fibers, if the tubes are not bundled)
    d_o_nm: float          # tube outer diameter
    coat_nm: float = 0.0   # infiltrated carbon on each tube (0 = as grown)

    def a_m(self):
        return (0.5 * self.d_o_nm + self.coat_nm) * 1e-9

    def s_m(self):
        return 1.0 / math.sqrt(self.n_per_um2 * 1e12)

    def phi(self):
        return math.pi * self.a_m() ** 2 / self.s_m() ** 2

    def rho_env(self):
        """Mass per volume of solid (closed tube cores counted as solid), kg/m3."""
        phi_t = math.pi * (0.5 * self.d_o_nm * 1e-9) ** 2 / self.s_m() ** 2
        m_tube = phi_t * RHO_WALL * (1 - INNER_OVER_OUTER ** 2)
        m_coat = (self.phi() - phi_t) * RHO_PYC
        return (m_tube + m_coat) / self.phi()

    def rho_forest(self):
        return self.phi() * self.rho_env()     # kg/m3

    def gap_m(self):
        return self.s_m() - 2 * self.a_m()


# Nominal forests (agent-proposed from the group's published sizes): BYU forests from 4 nm Fe had 89 to 152 tubes per
# um2 (metrology/sem-survey.md [2]); 300 um BYU forests 4 to 9 kg/m3 (simulation/integration/xcheck-forest-growth-md);
# chromatography plates about 50 um tall, collimators 100 to 880 um, ultra-black 0.6 to 0.9 mm from 1 nm Fe
# (design/substrate/sputter-module/README.md section 4). The coating is a placeholder for "partly infiltrated".
FORESTS = [
    Forest("tlc", "Chromatography twin, as grown (50 um)", 50.0, 120.0, 8.0),
    Forest("tlc_inf", "Chromatography twin, partly infiltrated (50 um, 10 nm C)", 50.0, 120.0, 8.0, 10.0),
    Forest("coll", "Collimator twin, as grown (500 um)", 500.0, 120.0, 8.0),
    Forest("coll_inf", "Collimator twin, partly infiltrated (500 um, 10 nm C)", 500.0, 120.0, 8.0, 10.0),
    Forest("coll_inf2", "Collimator twin, heavily infiltrated (500 um, 25 nm C)", 500.0, 120.0, 8.0, 25.0),
    Forest("black", "Ultra-black twin, as grown (700 um)", 700.0, 150.0, 6.0),
]
# A broad prior on the solid fraction (log space), used only where weighing and the wetted area say little:
# as grown 0.01 (0.003 to 0.03 at 1 sigma), infiltrated 0.1 (0.03 to 0.3). Assumed.
PHI_PRIOR = {False: (math.log(0.01), 1.2), True: (math.log(0.1), 1.2)}

# ---------------------------------------------------------------------------------------------------- noise
NOISE = dict(
    # random, per run (1 sigma)
    V_disp=0.02,          # dispensed volume (syringe pump, 10 uL syringe)
    V_img=0.015,          # drop volume read from the side camera before it touches the forest
    R_px_um=8.0,          # front radius per frame from the top camera (about 1 pixel at 6.5 um plus edge noise)
    R_bias=0.01,          # the wetted edge's contrast threshold: one scale error per run
    r0_um=30.0,           # footprint radius from the side camera
    h_um=2.0, h_rel=0.02, # forest height at the drop against the in-situ reading (camera 2 um, REQ-401; local 2 %)
    m_mg=0.02,            # forest mass from two weighings (the twin's 0.02 mg: 0.01 mg readability, buoyancy, handling)
    model_run=0.08,       # per-run model error on D (waviness, bundling, crust differ between forests); assumed
    T_K=0.5,              # liquid temperature, logged (mu moves about 2 %/K)
    fps=10.0,             # top-camera frames per second
    # systematic, per campaign (1 sigma, log or relative)
    model_sys_before_bare=1.5,    # model constant before SEM calibration, bare forests: published capillary-pressure
    model_sys_before_coated=0.7,  # forms differ 12 to 40 times (bare) and 3 to 5 times (coated) (literature/droplet-physics.md)
    model_sys_after=0.10,   # after SEM calibration on 5 samples (assumed; README section 4)
    mu_sys=0.03,          # liquid lot viscosity
    gamma_sys=0.01,       # liquid surface tension
    rho_env_sys=0.12,     # envelope density of the tubes (inner/outer diameter 0.5 +- 0.1)
)


# ---------------------------------------------------------------------------------------------------- physics
def bracket(phi):
    phi = np.asarray(phi, float)
    return -np.log(phi) - (1 - phi ** 2) / (1 + phi ** 2)


def D_of(a, phi, liq):
    """Sideways imbibition coefficient (m2/s) for cylinders of radius a (m) at solid fraction phi."""
    eps = 1 - phi
    return a * liq["gamma"] * liq["cos_theta"] * bracket(phi) / (4 * liq["mu"] * eps ** 2)


def a_from_D(D, phi, liq):
    eps = 1 - phi
    return 4 * liq["mu"] * eps ** 2 * D / (liq["gamma"] * liq["cos_theta"] * bracket(phi))


def F(R, r0):
    """Left side of the radial imbibition law, F(R) = 4 D t."""
    R = np.asarray(R, float)
    return R ** 2 * (2 * np.log(R / r0) - 1) + r0 ** 2


def R_of_t(t, r0, D, R_max):
    """Front radius at times t (monotone inverse of F), capped at R_max (drop used up)."""
    Rg = np.geomspace(r0, max(R_max, r0 * 1.0001), 4000)
    tg = F(Rg, r0) / (4 * D)
    return np.interp(t, tg, Rg, right=R_max)


def cap_footprint(V, theta_deg=40.0):
    """Footprint radius of a spherical cap of volume V at an apparent angle (the drop as it lands; assumed 40 deg)."""
    th = math.radians(theta_deg)
    # V = pi r^3 (2 - 3cos + cos^3) / (3 sin^3)
    k = math.pi * (2 - 3 * math.cos(th) + math.cos(th) ** 3) / (3 * math.sin(th) ** 3)
    return (V / k) ** (1 / 3)


def drop_volume_for(h_m, eps_guess):
    return math.pi * R_TARGET_M ** 2 * h_m * eps_guess


def vertical_fill_time(f: Forest, liq):
    """Time for the liquid to reach the substrate under the drop (flow along the tubes, Happel's parallel K)."""
    a, phi = f.a_m(), f.phi()
    Kpar = a ** 2 / (4 * phi) * (-math.log(phi) - 1.5 + 2 * phi - phi ** 2 / 2)
    eps = 1 - phi
    Pc = liq["gamma"] * liq["cos_theta"] * 2 * phi / (a * eps)
    Dz = Kpar * Pc / (liq["mu"] * eps)
    return (f.h_um * 1e-6) ** 2 / (2 * Dz)


# ---------------------------------------------------------------------------------------------------- one test
def front_truth(t, r0, h, D, R_f):
    """Front radius at the forest top: a hemisphere from the source until it reaches the silicon (if h > r0), then
    sideways through the layer from a virtual source r_s that matches the flow at the switch; capped at R_f."""
    t = np.asarray(t, float)
    if h > r0:
        Rg = np.linspace(r0, h, 2000)
        tg = (Rg ** 3 / (3 * r0) - Rg ** 2 / 2 + r0 ** 2 / 6) / D
        t1 = tg[-1]
        R_c = h * math.sqrt(2.0 / 3.0)                    # cylinder holding the hemisphere's volume
        r_s = R_c * math.exp(1.0 - h / r0)                # flow at the switch: h / ln(R_c/r_s) = 1/(1/r0 - 1/h)
        t_s = t1 - F(R_c, r_s) / (4 * D)
        R2 = R_of_t(np.maximum(t - t_s, 0.0), r_s, D, R_f)
        R = np.where(t < t1, np.interp(t, tg, Rg), np.maximum(R2, R_c))
        return np.minimum(R, R_f), r_s
    return R_of_t(t, r0, D, R_f), r0


def fit_D(t, R, r_lo, r_hi):
    """Least squares on F(R; r_s) = 4 D (t - t_s): D and t_s are linear at each r_s, and r_s is found on a grid,
    then refined by a bounded scalar search. Residuals are measured in radius (dF/dR = 4 R ln(R/r_s))."""
    from scipy.optimize import minimize_scalar

    def sse(log_rs):
        r_s = math.exp(log_rs)
        ok = R > 1.02 * r_s
        if ok.sum() < 5:
            return np.inf, np.nan
        y = F(R[ok], r_s)
        A = np.vstack([t[ok], np.ones(ok.sum())]).T
        coef, *_ = np.linalg.lstsq(A, y, rcond=None)
        if coef[0] <= 0:
            return np.inf, np.nan
        dR = (y - A @ coef) / np.maximum(4 * R[ok] * np.log(R[ok] / r_s), 1e-12)
        return float(np.mean(dR ** 2)), coef[0] / 4.0

    grid = np.linspace(math.log(r_lo), math.log(r_hi), 40)
    vals = [sse(g)[0] for g in grid]
    k = int(np.argmin(vals))
    lo, hi = grid[max(k - 1, 0)], grid[min(k + 1, len(grid) - 1)]
    res = minimize_scalar(lambda g: sse(g)[0], bounds=(lo, hi), method="bounded", options=dict(xatol=1e-4))
    best = res.x if res.fun <= vals[k] else grid[k]
    return sse(best)[1], math.exp(best)


def combine(phi_w, sw_rel, phi_d, sd_rel, prior):
    """Solid fraction from weighing, the wetted area and the prior, inverse-variance weighted in log space. A reading
    that is not positive, or whose relative error is over 100 %, is left out."""
    terms = [prior]
    if phi_w > 0 and sw_rel < 1.0:
        terms.append((math.log(phi_w), sw_rel))
    if phi_d > 0 and sd_rel < 1.0:
        terms.append((math.log(phi_d), sd_rel))
    w = np.array([1.0 / max(sd, 1e-6) ** 2 for _, sd in terms])
    m = np.array([mu for mu, _ in terms])
    return float(math.exp(np.dot(w, m) / w.sum()))


def simulate(f: Forest, liq_name: str, rng, n=NOISE, n_draws=2000, sys_kind="after", m_mg=None):
    """Monte Carlo of one forest type. Returns log errors of s, g and phi for each method and error kind."""
    liq0 = LIQUIDS[liq_name]
    m_sig = n["m_mg"] if m_mg is None else m_mg
    a, phi, h = f.a_m(), f.phi(), f.h_um * 1e-6
    eps = 1 - phi
    s_true, g_true = f.s_m(), f.gap_m()
    rho_env = f.rho_env()
    eps_guess = 0.99 if f.coat_nm == 0 else 0.9
    V_set = drop_volume_for(h, eps_guess)
    m_true = f.rho_forest() * WINDOW_M2 * h * 1e6       # mg
    keys = ("s_rand", "g_rand", "phi_w_rand", "phi_d_rand", "phi_c_rand",
            "s_abs", "g_abs", "phi_w_abs", "phi_d_abs", "phi_c_abs", "t_test", "R_f", "n_frames")
    rows = {k: [] for k in keys}
    for _ in range(n_draws):
        # --- systematic offsets (one campaign)
        sys_model = rng.normal(0, n["model_sys_after"] if sys_kind == "after" else
                               n["model_sys_before_bare"] if f.coat_nm == 0 else n["model_sys_before_coated"])
        mu_true = liq0["mu"] * math.exp(rng.normal(0, n["mu_sys"]))
        g_true_liq = liq0["gamma"] * (1 + rng.normal(0, n["gamma_sys"]))
        rho_env_assumed = rho_env * math.exp(rng.normal(0, n["rho_env_sys"]))
        # --- the run
        T_err = rng.normal(0, n["T_K"])
        liq_true = dict(liq0, mu=mu_true * math.exp(liq0["dlnmu_dT"] * T_err), gamma=g_true_liq)
        D_true = D_of(a, phi, liq_true) * math.exp(rng.normal(0, n["model_run"]))
        V = V_set * (1 + rng.normal(0, n["V_disp"]))
        r0 = rng.uniform(0.3e-3, 0.8e-3)
        R_f = math.sqrt(V / (math.pi * eps * h))
        # time to the end: run the front on a coarse grid until it reaches R_f
        t_probe = np.geomspace(1e-3, 1e5, 4000)
        R_probe, _ = front_truth(t_probe, r0, h, D_true, R_f)
        t_end = float(t_probe[np.argmax(R_probe >= R_f * 0.9999)]) if np.any(R_probe >= R_f * 0.9999) else 1e5
        t = np.arange(0, t_end * 1.25, 1.0 / n["fps"])
        R, _ = front_truth(t, r0, h, D_true, R_f)
        bias = 1 + rng.normal(0, n["R_bias"])
        R_obs = R * bias + rng.normal(0, n["R_px_um"] * 1e-6, R.shape)
        lo = 1.5 * max(r0, h)
        sel = (R_obs > lo) & (R_obs < 0.9 * R_f) & (t < t_end)
        if sel.sum() < 8:
            sel = (R_obs > 1.1 * max(r0, h)) & (R_obs < 0.97 * R_f) & (t < t_end)
        D_fit, r_s_fit = fit_D(t[sel], R_obs[sel], 0.05e-3, max(r0, h) * 1.5)
        D_hat = D_fit * math.exp(sys_model)       # the model's constant, as calibrated
        R_f_obs = float(np.median(R_obs[t > t_end * 1.05])) if np.any(t > t_end * 1.05) else float(R_obs[-1])
        V_obs = V * (1 + rng.normal(0, n["V_img"]))
        h_obs = h * (1 + rng.normal(0, n["h_rel"])) + rng.normal(0, n["h_um"] * 1e-6)
        m_obs = m_true + rng.normal(0, m_sig)
        # --- porosity: weighing, droplet area, inverse-variance combination
        phi_w = m_obs * 1e-6 / (rho_env_assumed * WINDOW_M2 * h_obs)
        eps_d = V_obs / (math.pi * R_f_obs ** 2 * h_obs)
        phi_d = 1 - eps_d
        sw_rel = math.hypot(m_sig / max(m_obs, 1e-9), n["h_rel"]) if m_obs > 0 else 9.0
        n_post = max(int(np.sum(t > t_end * 1.05)), 1)
        sd_rel = eps_d * math.sqrt(n["V_img"] ** 2 + 4 * n["R_bias"] ** 2 + n["h_rel"] ** 2
                                   + 4 * (n["R_px_um"] * 1e-6 / R_f) ** 2 / n_post) / max(1 - eps_d, 1e-9)
        prior = PHI_PRIOR[f.coat_nm > 0]
        phi_c = combine(phi_w if m_obs > 0 else -1.0, sw_rel, 1 - eps_d, sd_rel, prior)
        # --- spacing and gap from D with the best phi (handbook liquid values at the logged temperature)
        def invert(Dv, ph):
            a_h = a_from_D(Dv, ph, liq0)
            s_h = a_h * math.sqrt(math.pi / ph)
            return s_h, s_h - 2 * a_h
        s_hat, g_hat = invert(D_hat, phi_c)
        rows["s_abs"].append(math.log(s_hat / s_true) if s_hat > 0 else np.nan)
        rows["g_abs"].append(math.log(g_hat / g_true) if g_hat > 0 else np.nan)
        rows["phi_w_abs"].append(phi_w / phi - 1)
        rows["phi_d_abs"].append(phi_d / phi - 1)
        rows["phi_c_abs"].append(phi_c / phi - 1)
        rows["t_test"].append(t_end)
        rows["R_f"].append(R_f)
        rows["n_frames"].append(int(sel.sum()))
        # --- the random part only: the same inversion with the campaign's shared offsets removed
        D_r = D_fit * (mu_true / liq0["mu"]) * (liq0["gamma"] / g_true_liq)
        phi_w_r = phi_w * rho_env_assumed / rho_env
        phi_c_r = combine(phi_w_r if m_obs > 0 else -1.0, sw_rel, 1 - eps_d, sd_rel, prior)
        s_r, g_r = invert(D_r, phi_c_r)
        rows["s_rand"].append(math.log(s_r / s_true) if s_r > 0 else np.nan)
        rows["g_rand"].append(math.log(g_r / g_true) if g_r > 0 else np.nan)
        rows["phi_w_rand"].append(phi_w_r / phi - 1)
        rows["phi_d_rand"].append(phi_d / phi - 1)
        rows["phi_c_rand"].append(phi_c_r / phi - 1)
    out = {k: np.asarray(v, float) for k, v in rows.items()}
    return out, dict(V_uL=V_set * 1e9, m_mg=m_true, phi=phi, eps=eps, s_nm=s_true * 1e9, g_nm=g_true * 1e9,
                     a_nm=a * 1e9, rho_kg_m3=f.rho_forest(), D_m2_s=D_of(a, phi, liq0))


def robust_sd(x):
    """1 sigma from the 16th and 84th percentiles (robust to the rare failed inversion)."""
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    lo, hi = np.percentile(x, [15.865, 84.135])
    return 0.5 * (hi - lo)


def contact_angle_cassie(phi_top, theta_y_deg):
    """Cassie-Baxter apparent angle on tube tips with solid fraction phi_top at the top surface."""
    c = phi_top * (math.cos(math.radians(theta_y_deg)) + 1) - 1
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


# ---------------------------------------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--n", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=122)
    ap.add_argument("--liquid", default="hexadecane")
    a = ap.parse_args(argv)
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(a.seed)
    rows, nominal = [], {}
    for f in FORESTS:
        for m_sig, bal in ((NOISE["m_mg"], "0.02 mg"), (0.003, "0.003 mg")):
            res_after, nom = simulate(f, a.liquid, rng, n_draws=a.n, sys_kind="after", m_mg=m_sig)
            res_before, _ = simulate(f, a.liquid, rng, n_draws=a.n, sys_kind="before", m_mg=m_sig)
            res_inst, _ = simulate(f, a.liquid, rng, n=dict(NOISE, model_run=0.0), n_draws=a.n, sys_kind="after",
                                   m_mg=m_sig)
            nominal[f.key] = nom
            row = dict(forest=f.key, label=f.label, balance=bal, liquid=a.liquid,
                       frames=int(np.median(res_after["n_frames"])),
                       V_uL=round(nom["V_uL"], 3), m_mg=round(nom["m_mg"], 4), phi=round(nom["phi"], 4),
                       s_nm=round(nom["s_nm"], 1), g_nm=round(nom["g_nm"], 1),
                       t_test_s=round(float(np.median(res_after["t_test"])), 1))
            row["g_inst"] = round(robust_sd(res_inst["g_rand"]), 4)
            row["s_inst"] = round(robust_sd(res_inst["s_rand"]), 4)
            for k in ("s", "g", "phi_w", "phi_d", "phi_c"):
                row[f"{k}_rand"] = round(robust_sd(res_after[f"{k}_rand"]), 4)
                row[f"{k}_abs_after"] = round(robust_sd(res_after[f"{k}_abs"]), 4)
                row[f"{k}_abs_before"] = round(robust_sd(res_before[f"{k}_abs"]), 4)
            rows.append(row)
    with open(OUT / "error_budget.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    # timescales for each liquid
    tl = []
    for f in FORESTS:
        eps_guess = 0.99 if f.coat_nm == 0 else 0.9
        V = drop_volume_for(f.h_um * 1e-6, eps_guess)
        r0 = 0.5e-3
        R_f = math.sqrt(V / (math.pi * (1 - f.phi()) * f.h_um * 1e-6))
        for name, liq in LIQUIDS.items():
            D = D_of(f.a_m(), f.phi(), liq)
            tp = np.geomspace(1e-4, 1e6, 6000)
            Rp, _ = front_truth(tp, r0, f.h_um * 1e-6, D, R_f)
            t_side = float(tp[np.argmax(Rp >= R_f * 0.9999)])
            tl.append(dict(forest=f.key, liquid=name, V_uL=V * 1e9, D=D, t_side=t_side,
                           t_down=vertical_fill_time(f, liq), evap_note=liq["p_vap"]))
    # write the markdown
    md = ["# Droplet test: simulated measurement error (generated by `model.py`; do not edit)", "",
          f"Liquid {a.liquid}; {a.n} Monte Carlo draws per case; seed {a.seed}. Errors are 1 sigma of the log, "
          "so 0.10 is about 10 %. SIMULATED: no droplet test has been run on these forests.", "",
          "**Instrument only** is the random error with the per-run model error set to zero. "
          "**Random (run to run)** holds only what differs between runs: drop volume, the front's edge, the height at "
          "the drop, the balance and a per-run model error of 8 %. **Absolute** adds what every run of a campaign "
          "shares: the cylinder model's constant (10 % after SEM calibration; before it, 1.5 in the log for bare forests and "
          "0.7 for coated ones, because published capillary-pressure forms differ 12 to 40 times on bare forests and 3 to "
          "5 times on coated ones, literature/droplet-physics.md), the liquid's viscosity and "
          "surface tension, and the tubes' envelope density (12 %).", "",
          "| Forest | Balance | Drop (uL) | Forest mass (mg) | Solid fraction | Spacing s (nm) | Gap g (nm) | Test (s) | "
          "g, instrument only | s random | g random | g after SEM cal. | g before | phi by weighing, random | "
          "phi by drop area, random | phi combined, random |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['label']} | {r['balance']} | {r['V_uL']:.2f} | {r['m_mg']:.3f} | {r['phi']:.4f} | "
                  f"{r['s_nm']:.0f} | {r['g_nm']:.0f} | {r['t_test_s']:.0f} | {r['g_inst']:.3f} | {r['s_rand']:.3f} | "
                  f"{r['g_rand']:.3f} | "
                  f"{r['g_abs_after']:.3f} | {r['g_abs_before']:.3f} | {r['phi_w_rand']:.3f} | {r['phi_d_rand']:.3f} | "
                  f"{r['phi_c_rand']:.3f} |")
    md += ["", "## How long one test takes", "",
           "Time for the front to reach its final radius (drop volume chosen for a 2 mm wetted radius, fed from a "
           "0.5 mm source) and for the liquid to reach the silicon under the source (along the tubes, Happel's "
           "parallel permeability), from the nominal forests above. Vapor pressure near 25 C.", "",
           "| Forest | Liquid | Drop (uL) | D (m2/s) | Sideways, to R_f (s) | Down to the Si (s) | Vapor pressure (Pa) |",
           "|---|---|---|---|---|---|---|"]
    for r in tl:
        md.append(f"| {r['forest']} | {r['liquid']} | {r['V_uL']:.2f} | {r['D']:.2e} | {r['t_side']:.0f} | "
                  f"{r['t_down']:.3f} | {r['evap_note']:g} |")
    md += ["", "## Contact angle alone", "",
           "Cassie-Baxter angle of water (Young angle 85 degrees on graphitic carbon, assumed) on the tube tips, for "
           "three spacings at the same solid fraction: the angle is the same, so it carries no pore size.", "",
           "| Solid fraction at the top | Spacing (nm) | Apparent angle (deg) |", "|---|---|---|"]
    for phi_top in (0.006, 0.07):
        for s_nm in (50, 100, 1000):
            md.append(f"| {phi_top} | {s_nm} | {contact_angle_cassie(phi_top, 85.0):.1f} |")
    md += ["", "Inputs: `NOISE` and `FORESTS` in [`model.py`](../model.py)."]
    (OUT / "error_budget.md").write_text("\n".join(md) + "\n")
    (OUT / "nominal.json").write_text(json.dumps(nominal, indent=1) + "\n")
    (OUT / "timescales.json").write_text(json.dumps(tl, indent=1) + "\n")
    print(f"wrote {OUT/'error_budget.md'} ({len(rows)} rows)")
    for r in rows:
        print(f"{r['forest']:9s} {r['balance']:8s} V={r['V_uL']:.2f}uL m={r['m_mg']:.3f}mg phi={r['phi']:.4f} "
              f"s={r['s_nm']:.0f} g={r['g_nm']:.0f} t={r['t_test_s']:.0f}s fr={r['frames']} | g_inst={r['g_inst']:.3f} "
              f"g_rand={r['g_rand']:.3f} "
              f"g_after={r['g_abs_after']:.3f} g_before={r['g_abs_before']:.3f} | phi_w={r['phi_w_rand']:.3f} "
              f"phi_d={r['phi_d_rand']:.3f} phi_c={r['phi_c_rand']:.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
