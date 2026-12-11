#!/usr/bin/env python3
"""What the in-situ channels see during infiltration (REQ-404 balance, REQ-508 reed).

Functions only; run_cases.py calls them on simulated runs.

Balance. The forest sits on a chip of projected area A; the balance reads the deposited mass
m(t) = A * m_area(t) plus white noise of sigma_10s (1 sigma of a 10 s average; REQ-404 asks for
10 ug) and, optionally, a linear drift (POC-IS-02 criterion 2: 20 ug per 10 min).

* rate_resolution: standard error of the deposition rate from a least-squares line through N
  10-s samples, sigma * sqrt(12 / (N (N^2 - 1))) / dt, against the window length.
* detect_seal: Monte Carlo of the time at which a two-segment fit (rate before / rate after) on the
  noisy mass record finds the seal, against the simulated seal time.
* fill fraction: mass at the seal over the mass a full fill would add, A H (rho_max - rho_f); its
  uncertainty from balance noise and from the inputs that set rho_max and H.

Reed. A stainless foil reed (25 um x 15 mm, design/mechanical/calc/sizing.py) carrying the forest.
Its first bending frequency f = (1.8751^2 / 2 pi) sqrt(EI / mu) / L^2, with EI per unit width of the
layered section (foil plus the forest's density profile, cut into layers) and mu the mass per area.
The forest's in-plane (bending-direction) modulus is E(z) = E_f + E_c * phi_c(z)^m, where phi_c is the
deposit's volume fraction: an estimate (exponent m = 2 as for open-cell foams, Gibson and Ashby;
E_c = 20 GPa, the stiffest BYU CI-CNT, Sypherd 2019, in design/mechanical/literature/review.md). It
is used only to compare a uniform fill with a skin at equal deposited mass.
"""
from __future__ import annotations

import math

import numpy as np

# Reed (design/mechanical/calc/sizing.py, section 3): 25 um x 15 mm stainless, at temperature
REED = {"t_s": 25e-6, "L": 15e-3, "E_s": 150e9, "rho_s": 8000.0}


def rate_resolution(sigma_10s: float, windows_s: np.ndarray, dt: float = 10.0) -> np.ndarray:
    """1-sigma standard error (kg/s) of a fitted slope over each window (s)."""
    n = np.maximum(np.floor(windows_s / dt), 2)
    return sigma_10s * np.sqrt(12.0 / (n * (n**2 - 1))) / dt


def _two_segment_fit(t: np.ndarray, y: np.ndarray, candidates: np.ndarray) -> float:
    """Best break time for a continuous two-segment line (least squares over candidates)."""
    best, tb = np.inf, float("nan")
    for c in candidates:
        x1 = np.minimum(t - c, 0.0)
        x2 = np.maximum(t - c, 0.0)
        X = np.column_stack([np.ones_like(t), x1, x2])
        coef, res, *_ = np.linalg.lstsq(X, y, rcond=None)
        sse = float(np.sum((y - X @ coef) ** 2))
        if sse < best:
            best, tb = sse, float(c)
    return tb


def detect_seal(t: np.ndarray, m: np.ndarray, t_seal: float, sigma_10s: float, drift_per_s: float = 0.0,
                n_mc: int = 200, window_s: float = 900.0, seed: int = 1) -> dict:
    """Monte Carlo: find the seal as the break of a two-segment line fitted to noisy 10-s samples
    within +/- window_s of the true seal. Returns the bias and spread of the estimate (s)."""
    if not np.isfinite(t_seal):
        return {"detectable": False}
    rng = np.random.default_rng(seed)
    ts = np.arange(max(0.0, t_seal - window_s), t_seal + window_s, 10.0)
    ms = np.interp(ts, t, m)
    cands = np.arange(ts[2], ts[-3], 5.0)
    est = []
    for _ in range(n_mc):
        y = ms + rng.normal(0.0, sigma_10s, ts.size) + drift_per_s * (ts - ts[0])
        est.append(_two_segment_fit(ts, y, cands))
    est = np.array(est) - t_seal
    return {"detectable": True, "bias_s": float(np.mean(est)), "sd_s": float(np.std(est)),
            "p95_abs_s": float(np.percentile(np.abs(est), 95)), "n_mc": n_mc, "window_s": window_s}


def layered_EI(layers: list[tuple[float, float]]) -> float:
    """Bending stiffness per unit width of stacked layers [(E, thickness), ...] bottom to top
    (the same formula as design/mechanical/calc/sizing.py composite_EI)."""
    z0, EA, EAz = 0.0, 0.0, 0.0
    spans = []
    for E, t in layers:
        spans.append((E, t, z0 + t / 2))
        EA += E * t
        EAz += E * t * (z0 + t / 2)
        z0 += t
    zn = EAz / EA
    return sum(E * (t**3 / 12 + t * (zc - zn) ** 2) for E, t, zc in spans)


def reed_frequency(rho_profile: np.ndarray, w: np.ndarray, rho_f: float, rho_dep: float,
                   E_f: float = 1e5, E_c: float = 20e9, m_exp: float = 2.0, reed: dict = REED) -> float:
    """First bending frequency (Hz) of the reed carrying a forest with density profile rho(z) on
    cells of widths w (bottom to top)."""
    phi_c = np.clip((rho_profile - rho_f) / rho_dep, 0.0, 1.0)
    E = E_f + E_c * phi_c**m_exp
    layers = [(reed["E_s"], reed["t_s"])] + list(zip(E, w))
    EI = layered_EI(layers)
    mu = reed["rho_s"] * reed["t_s"] + float(np.sum(rho_profile * w))
    return (1.8751**2 / (2 * math.pi)) * math.sqrt(EI / mu) / reed["L"] ** 2
