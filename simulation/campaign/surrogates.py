#!/usr/bin/env python3
"""Physics-informed and plain surrogates of forest height, compared on fixed data streams.

The models (all predict ln(H + 1 um) at a recipe and a time; time is the tenth input):

  gp          plain Matern-5/2 ARD GP on the unit cube (sparse, 512 inducing points; hyperparameters
              from an exact BoTorch fit on a subset)
  gp_feat     the same GP on physics features: 1/T, ln of Fe, Al2O3, C2H4 partial pressure, water,
              the water-to-C2H4 ratio and flow, H2 fraction and its square, He share, preheat, ln t
  mech        a kinetic model with run 5's growth law (Arrhenius rate x stretched-exponential
              lifetimes, H = v0 * int_0^t exp(-(s/tau)^k) ds) and 27 free parameters, fitted by
              least squares: what a growth expert would write down, with a water optimum and a water
              kill, a carbon-supply cliff and a logistic "does it form a forest" term in T, Fe, Al2O3
              and H2. It is deliberately not the virtual lab's own model: no collective stop, no preheat
              chemistry (a linear and a quadratic term in the preheat instead), no gas cooling, no
              particle-size physics, different functional shapes. Its monotonic priors are built in:
              activation energies positive, height non-decreasing in time.
  mech_gp     mech as the GP's mean function, the GP fitted to its residuals (hybrid mechanistic plus
              residual model)
  nn          an ensemble of five multilayer perceptrons (scikit-learn, 2 x 64 units, early stopping);
              its spread gives the interval

Scored against the noise-free truth on the campaign's held-out set (campaign.test_set): RMSE of ln(H+1)
over all recipes and over recipes that grow a forest taller than 50 um, 90 % interval coverage, and for
mech and mech_gp the recovered kinetic parameters against the hidden truth (virtual_lab.TRUTH).
"""
from __future__ import annotations

import math
import warnings

import numpy as np
import torch
from scipy.optimize import least_squares

import engine as E
import virtual_lab as V

KB = V.KB
T_REF = V.T_REF

# ------------------------------------------------------------------ the kinetic (mechanistic) model
MECH_NAMES = ["ln_v", "E_v", "a_p", "p_s", "h1", "h2", "w_g", "ln_w0", "Fe_v", "s_v",
              "ln_tau", "E_tau", "b_fe", "b_al", "ln_r_opt", "s_w", "b_p", "c_tp", "k_ref",
              "ln_r_kill", "ln_pc", "E_c", "g0", "gT", "gFe", "gAl", "gH"]
MECH_X0 = np.array([math.log(5.0), 1.0, 1.0, 1.0, 0.5, -1.0, 1.0, math.log(20.0), math.log(2.0), 1.0,
                    math.log(10.0), 1.0, 0.3, 0.3, math.log(1.0), 1.0, 0.0, 0.0, 0.7,
                    math.log(10.0), math.log(60.0), 1.0, 2.0, 1.0, 0.5, 0.5, 2.0])
MECH_LO = np.array([-5, 0.05, 0.0, 0.0, -5, -10, 0.0, math.log(0.5), math.log(0.3), 0.2,
                    -5, 0.05, -3, -3, math.log(0.01), 0.2, -5, -5, 0.3,
                    math.log(0.5), math.log(5.0), 0.0, -10, -10, -10, -10, -20])
MECH_HI = np.array([6, 4.0, 3.0, 5.0, 5, 5, 5.0, math.log(2000), math.log(10), 5.0,
                    8, 4.0, 3, 3, math.log(100), 5.0, 5, 5, 1.6,
                    math.log(500.0), math.log(1000.0), 5.0, 10, 10, 10, 10, 20])


def _phys(U):
    X = V.from_unit(U)
    xc, xh, xhe, xar = V.gas(X)
    return X, xc, xh


def mech_predict(theta, U):
    """ln(H + 1) of the kinetic model at unit inputs U (n, 10)."""
    (ln_v, E_v, a_p, p_s, h1, h2, w_g, ln_w0, ln_fe_v, s_v, ln_tau, E_tau, b_fe, b_al, ln_r_opt, s_w,
     b_p, c_tp, k_ref, ln_r_kill, ln_pc, E_c, g0, gT, gFe, gAl, gH) = theta
    X, xc, xh = _phys(U)
    T = X[:, 0] + 273.15
    it = 1.0 / T - 1.0 / T_REF
    pc = V.P_ATM * xc
    tp = np.clip(X[:, 8] - 25.0, 0, None) / 1000.0
    w = X[:, 6]
    ln_v0 = (ln_v - E_v / KB * it + a_p * np.log(pc / 10.0) - np.log1p(p_s * pc / 10.0)
             + h1 * xh + h2 * xh ** 2 + w_g * np.log1p(w / math.exp(ln_w0))
             - (np.log(X[:, 1]) - ln_fe_v) ** 2 / (2 * s_v ** 2) + b_p * tp)
    r = w / (xc * 1e6) * 1e3
    p_cliff = math.exp(ln_pc) * np.exp(-E_c / KB * it)
    ln_t = (ln_tau + E_tau / KB * it + b_fe * np.log(X[:, 1] / 3.0) + b_al * np.log(X[:, 2] / 10.0)
            + np.log1p(3.0 * np.exp(-(np.log(r) - ln_r_opt) ** 2 / (2 * s_w ** 2))) + c_tp * tp ** 2
            - np.log1p((r / math.exp(ln_r_kill)) ** 3) - np.log1p((pc / p_cliff) ** 4))
    k = np.clip(k_ref, 0.3, 1.6)
    tau = np.exp(np.clip(ln_t, -6, 8))
    forest = 1.0 / (1.0 + np.exp(-(g0 + gT * (T - T_REF) / 100.0 + gFe * np.log(X[:, 1])
                                   + gAl * np.log(X[:, 2] / 10.0) + gH * xh)))
    H = np.exp(np.clip(ln_v0, -20, 10)) * forest * V.weib_int(X[:, V.I_TG], tau, k)
    return np.log(H + 1.0)


def fit_mech(U, y, seed=0, n_max=20000, x0=None, n_starts=3):
    """Least-squares fit of the kinetic model (soft L1 loss); returns theta and the residual RMS."""
    rng = np.random.default_rng(seed)
    if len(y) > n_max:
        idx = rng.choice(len(y), n_max, replace=False)
        U, y = U[idx], y[idx]
    best = None
    starts = [MECH_X0 if x0 is None else np.clip(x0, MECH_LO + 1e-9, MECH_HI - 1e-9)]
    for _ in range(n_starts - 1):
        starts.append(np.clip(starts[0] + rng.normal(0, 0.3, len(MECH_X0)) * (MECH_HI - MECH_LO) * 0.1,
                              MECH_LO + 1e-9, MECH_HI - 1e-9))
    for s in starts:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = least_squares(lambda th: mech_predict(th, U) - y, s, bounds=(MECH_LO, MECH_HI),
                              loss="soft_l1", f_scale=0.3, max_nfev=300)
        if best is None or r.cost < best.cost:
            best = r
    return best.x, float(np.sqrt(np.mean((mech_predict(best.x, U) - y) ** 2)))


def recovered(theta):
    """The kinetic parameters a person would read off the fit, against the hidden truth."""
    d = dict(zip(MECH_NAMES, theta))
    return dict(E_v=d["E_v"], E_tau=d["E_tau"], r_opt=math.exp(d["ln_r_opt"]), Fe_opt_v=math.exp(d["Fe_v"]),
                k_ref=d["k_ref"], r_kill=math.exp(d["ln_r_kill"]), E_c=d["E_c"])


# ------------------------------------------------------------------ physics features
def features(U):
    X, xc, xh = _phys(U)
    T = X[:, 0] + 273.15
    r = X[:, 6] / (xc * 1e6) * 1e3
    F = np.column_stack([
        (1.0 / T - 1.0 / 1123.15) / (1.0 / 923.15 - 1.0 / 1123.15),
        np.log(X[:, 1]), np.log(X[:, 2]), np.log(V.P_ATM * xc), xh, xh ** 2, X[:, 5],
        np.log(X[:, 6]), np.log(r), np.log(X[:, 7]), X[:, 8] / 1000.0, np.log(X[:, 9]),
    ])
    return F


class FeatScaler:
    def __init__(self, F):
        self.lo, self.hi = F.min(0), F.max(0)

    def __call__(self, F):
        return (F - self.lo) / np.maximum(self.hi - self.lo, 1e-9)


# ------------------------------------------------------------------ fitting and scoring one model
def fit_gp(Utr, ytr, seed, m=512, mean_fn=None, transform=None):
    rng = np.random.default_rng(seed)
    Xtr = transform(Utr) if transform else Utr
    base = mean_fn(Utr) if mean_fn else 0.0
    r = ytr - base
    idx = rng.choice(len(r), size=min(len(r), 800), replace=False)
    hyp = E.fit_hypers(Xtr[idx], r[idx], seed)
    Z = E.choose_inducing(Xtr, m, rng)
    gp = E.SparseGP(*hyp, Z=Z)
    for a in range(0, len(r), 50000):
        gp.add(Xtr[a:a + 50000], r[a:a + 50000])

    def predict(U):
        X = transform(U) if transform else U
        mu, var = gp.predict(torch.as_tensor(X))
        return mu.numpy() + (mean_fn(U) if mean_fn else 0.0), np.sqrt(var.numpy())
    return predict


def fit_nn(Utr, ytr, seed, n_members=5):
    from sklearn.neural_network import MLPRegressor
    rng = np.random.default_rng(seed)
    n = min(len(ytr), 30000)
    idx = rng.choice(len(ytr), n, replace=False)
    mem = []
    for i in range(n_members):
        b = rng.choice(idx, n, replace=True)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            m = MLPRegressor(hidden_layer_sizes=(64, 64), alpha=1e-4, learning_rate_init=3e-3, max_iter=400, early_stopping=True,
                             n_iter_no_change=20, random_state=seed * 10 + i).fit(Utr[b], ytr[b])
        mem.append(m)

    def predict(U):
        P = np.stack([m.predict(U) for m in mem])
        return P.mean(0), P.std(0) + 1e-6
    return predict


def score(pred, Ut, tt, forest):
    mu, sd = pred(Ut)
    err = mu - tt["logH"]
    z = err / sd
    return dict(rmse=float(np.sqrt(np.mean(err ** 2))), rmse_forest=float(np.sqrt(np.mean(err[forest] ** 2))),
                cover90=float(np.mean(np.abs(z) < 1.645)), cover90_forest=float(np.mean(np.abs(z[forest]) < 1.645)))


def compare(Utr, ytr, Ut, tt, forest, seed, models=("gp", "gp_feat", "mech", "mech_gp", "nn"), theta0=None):
    """Fit every model on (Utr, ytr) and score it. Returns {model: scores} plus the mech parameters."""
    out = {}
    theta = None
    if any(m.startswith("mech") for m in models):
        theta, res = fit_mech(Utr, ytr, seed, x0=theta0)
        out["mech_params"] = recovered(theta)
        out["mech_resid_rms"] = res
    for m in models:
        torch.manual_seed(seed)
        if m == "gp":
            p = fit_gp(Utr, ytr, seed)
        elif m == "gp_feat":
            F = features(Utr)
            sc = FeatScaler(F)
            p = fit_gp(Utr, ytr, seed, transform=lambda U: sc(features(U)))
        elif m == "mech":
            sig = out["mech_resid_rms"]
            p = lambda U, th=theta, s=sig: (mech_predict(th, U), np.full(len(U), s))
        elif m == "mech_gp":
            p = fit_gp(Utr, ytr, seed, mean_fn=lambda U, th=theta: mech_predict(th, U))
        elif m == "nn":
            p = fit_nn(Utr, ytr, seed)
        out[m] = score(p, Ut, tt, forest)
    return out, theta
