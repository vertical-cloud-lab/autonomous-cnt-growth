"""Population and collective growth-termination models of a CNT forest (run 9, model B of plan.md).

Every model returns the forest height H(t) (um) and the areal mass m(t) (ug/cm^2) of the same forest,
so the density of each new slice, dm/dH, is available too. Time t in s from the gas switch.
A forest of initial (top-slice) density rho0 (g/cm^3) grows at v0 (um/s) after an onset t0 (s).

Hypotheses (agent's formulation of the literature mechanisms; equations and sources in ../README.md):

  M1 "each tube slows"      all tubes share one decaying rate v0 exp(-s/tau); number density constant
                            (Futaba et al. 2005; Einarsson et al. 2008). dm/dH = rho0, constant.
  M1s "slows, then stops"   M1 with an abrupt stop at t_s (Meshot and Hart 2008).
  M2 "fewer tubes, collective stop"
                            tubes grow at v0 until each dies (survival f = exp(-(s/tau_d)^k)); dead tubes
                            are carried by the live ones; the forest stops when f < f_c (loss of the
                            self-supporting structure, Bedewy et al. 2009). H rises linearly then stops;
                            dm/dt = rho0 v0 f, so dm/dH = rho0 f falls toward the base.
  M4 "fewer tubes, anchored dead tubes (mean field)"
                            the forest rises at the live fraction's mean rate, v0 f (dead tubes still
                            anchored, force balance with equal stiffness, after Bedewy and Hart 2013);
                            H is model A's stretched curve; new slices hold only live tubes:
                            dm/dt = rho0 v0 f^2, dm/dH = rho0 f.
  M3 "both"                 per-tube slowing exp(-s/tau_v) and population decay with collective stop.
  M5 "supply-limited"       rate falls with height, v0 / (1 + H / L_D) (diffusion of the carbon source
                            through the forest); density constant.

Each model's parameters are positive and fitted in log space. Units: H in um, m in ug/cm^2,
rho in g/cm^3 (1 g/cm^3 x 1 um = 100 ug/cm^2).
"""
from __future__ import annotations

import numpy as np
from scipy.special import gammainc, gamma

G_UM_TO_UG_CM2 = 100.0  # 1 g/cm^3 * 1 um = 1e-4 g/cm^2 = 100 ug/cm^2


def _s(t, t0):
    return np.clip(np.asarray(t, float) - t0, 0.0, None)


def weib_int(s, tau, k):
    """int_0^s exp(-(u/tau)^k) du (closed form with the lower incomplete gamma function)."""
    return tau / k * gamma(1.0 / k) * gammainc(1.0 / k, (s / tau) ** k)


def weib2_int(s, tau, k):
    """int_0^s exp(-2 (u/tau)^k) du = (tau / 2^(1/k)) * weib_int(...)"""
    t2 = tau / 2.0 ** (1.0 / k)
    return weib_int(s, t2, k)


# ------------------------------------------------------------------ models
def m1(t, v0, tau, rho0, t0):
    s = _s(t, t0)
    H = v0 * tau * (1 - np.exp(-s / tau))
    return H, rho0 * G_UM_TO_UG_CM2 * H


def m1s(t, v0, tau, ts, rho0, t0):
    s = np.minimum(_s(t, t0), ts)
    H = v0 * tau * (1 - np.exp(-s / tau))
    return H, rho0 * G_UM_TO_UG_CM2 * H


def m2(t, v0, tau_d, k, fc, rho0, t0):
    s = _s(t, t0)
    fc = min(max(fc, 1e-9), 0.999999)
    tc = tau_d * (-np.log(fc)) ** (1.0 / k)
    sc = np.minimum(s, tc)
    H = v0 * sc
    m = rho0 * G_UM_TO_UG_CM2 * v0 * weib_int(sc, tau_d, k)
    return H, m


def m4(t, v0, tau_d, k, rho0, t0):
    s = _s(t, t0)
    H = v0 * weib_int(s, tau_d, k)
    m = rho0 * G_UM_TO_UG_CM2 * v0 * weib2_int(s, tau_d, k)
    return H, m


def m3(t, v0, tau_v, tau_d, fc, rho0, t0):
    """Per-tube slowing exp(-s/tau_v) and exponential population decay (k = 1) with a collective stop."""
    s = _s(t, t0)
    fc = min(max(fc, 1e-9), 0.999999)
    tc = tau_d * (-np.log(fc))
    sc = np.minimum(s, tc)
    H = v0 * tau_v * (1 - np.exp(-sc / tau_v))
    teff = 1.0 / (1.0 / tau_v + 1.0 / tau_d)
    m = rho0 * G_UM_TO_UG_CM2 * v0 * teff * (1 - np.exp(-sc / teff))
    return H, m


def m5(t, v0, LD, rho0, t0):
    s = _s(t, t0)
    H = LD * (np.sqrt(1.0 + 2.0 * v0 * s / LD) - 1.0)
    return H, rho0 * G_UM_TO_UG_CM2 * H


H_CRUST = 5.0  # um: the crust (dense, tangled top layer from the crowding stage) forms in the first few um


def with_crust(f):
    """Add a crust of areal mass mc (ug/cm^2), laid down in the first H_CRUST um of growth."""
    def g(t, *p):
        *q, mc = p
        H, m = f(t, *q)
        return H, m + mc * (1.0 - np.exp(-H / H_CRUST))
    return g


MODELS = {
    "M1": (m1, ["v0", "tau", "rho0", "t0"]),
    "M1s": (m1s, ["v0", "tau", "ts", "rho0", "t0"]),
    "M2": (m2, ["v0", "tau_d", "k", "fc", "rho0", "t0"]),
    "M3": (m3, ["v0", "tau_v", "tau_d", "fc", "rho0", "t0"]),
    "M4": (m4, ["v0", "tau_d", "k", "rho0", "t0"]),
    "M5": (m5, ["v0", "LD", "rho0", "t0"]),
}
for _k in list(MODELS):
    MODELS[_k + "c"] = (with_crust(MODELS[_k][0]), MODELS[_k][1] + ["mc"])

LABELS = {
    "M1": "M1 each tube slows",
    "M1s": "M1s slows, then abrupt stop",
    "M2": "M2 fewer tubes, collective stop",
    "M3": "M3 slowing + fewer tubes + stop",
    "M4": "M4 fewer tubes, anchored (mean field)",
    "M5": "M5 supply-limited by height",
}
for _k in list(LABELS):
    LABELS[_k + "c"] = LABELS[_k] + " + crust"


def density_profile(t, H, m):
    """Density of each new slice (g/cm^3) from the in-situ pair: dm/dH."""
    dH = np.gradient(H, t)
    dm = np.gradient(m, t)
    with np.errstate(divide="ignore", invalid="ignore"):
        rho = np.where(dH > 1e-12, dm / dH / G_UM_TO_UG_CM2, np.nan)
    return rho


def identities():
    """Identities between the models (run: python models.py). Returns the largest relative difference of each."""
    t = np.linspace(0.0, 3000.0, 601)
    v0, tau, rho0, t0 = 1.5, 600.0, 0.03, 20.0
    H1, m1_ = m1(t, v0, tau, rho0, t0)
    H4, m4_ = m4(t, v0, tau, 1.0, rho0, t0)
    H2, m2_ = m2(t, v0, tau, 0.6, 1e-12, rho0, t0)
    H4k, _ = m4(t, v0, tau, 0.6, rho0, t0)
    H3, m3_ = m3(t, v0, 1e12, tau, 0.3, rho0, t0)
    H2e, m2e = m2(t, v0, tau, 1.0, 0.3, rho0, t0)
    H3v, m3v = m3(t, v0, 400.0, tau, 1e-12, rho0, t0)
    teff = 1.0 / (1.0 / 400.0 + 1.0 / tau)
    H1t, _ = m1(t, v0, teff, rho0, t0)

    def rel(a, b):
        return float(np.max(np.abs(a - b)) / np.max(np.abs(b)))
    return {
        "M4 height at k = 1 equals M1 height": rel(H4, H1),
        "M3 with tau_v -> infinity equals M2 at k = 1 (height)": rel(H3, H2e),
        "M3 with tau_v -> infinity equals M2 at k = 1 (mass)": rel(m3_, m2e),
        "M2 mass (no stop) equals rho0 x M4 height, any k: absorbance cannot tell M2 from M4": rel(m2_, rho0 * G_UM_TO_UG_CM2 * H4k),
        "M3 mass (no stop) equals rho0 x M1 height with 1/tau = 1/tau_v + 1/tau_d": rel(m3v, rho0 * G_UM_TO_UG_CM2 * H1t),
        "M4 mass equals rho0 x M4 height with tau_d / 2^(1/k): same stretched family": rel(
            m4(t, v0, tau, 0.6, rho0, t0)[1], rho0 * G_UM_TO_UG_CM2 * m4(t, v0, tau * 2 ** (-1 / 0.6), 0.6, rho0, t0)[0]),
    }


if __name__ == "__main__":
    for k_, v_ in identities().items():
        print(f"{v_:.2e}  {k_}")
