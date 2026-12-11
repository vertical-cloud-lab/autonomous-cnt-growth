#!/usr/bin/env python3
"""Which in-situ measurements tell the termination models apart, at what noise and sampling rate?

For each true model X (models.py) with base parameters for the instrument's forests, and each rival Y,
the expected AIC difference is the noise-free misfit of the best Y plus the parameter penalty:
    dAIC(X -> Y) = min_theta_Y sum_i [(H_X - H_Y)^2 / sH^2 + (m_X - m_Y)^2 / sm^2] + 2 (k_Y - k_X)
(an asymptotic, noise-averaged likelihood-ratio test). Y is rejected decisively when dAIC > 10.
Height is sampled every dtH s with noise sH (um); mass every dtm s with noise sm (ug on a forest of
area A cm^2). A Monte Carlo check (noisy data, all models refitted, AICc) runs at the requirement
values: REQ-401 (2 um, 1 Hz) and REQ-404 (10 ug, 10 s average).

    python discriminate.py --out ../out/termination      # about 10 min on one core
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, str(Path(__file__).resolve().parent))
import models as M  # noqa: E402

# Base parameters (agent-proposed, chosen to give the same scale for every hypothesis: about 1 mm of
# forest at 0.03 g/cm3 in a 40 min run; ethylene MWCNT forests grow 0.1 to 10 um/s (in-situ options,
# design/in-situ/options.md) and reach 0.5 to 2 mm). Each is the truth in turn.
TRUE = {
    "M1": dict(v0=1.5, tau=600.0, rho0=0.03, t0=30.0),
    "M1s": dict(v0=1.5, tau=900.0, ts=900.0, rho0=0.03, t0=30.0),
    "M2": dict(v0=1.5, tau_d=500.0, k=1.0, fc=0.30, rho0=0.03, t0=30.0),
    "M3": dict(v0=1.5, tau_v=1200.0, tau_d=900.0, fc=0.40, rho0=0.03, t0=30.0),
    "M4": dict(v0=1.5, tau_d=600.0, k=0.7, rho0=0.03, t0=30.0),
    "M5": dict(v0=1.5, LD=300.0, rho0=0.03, t0=30.0),
}
MAXNFEV = 400
FEW_STARTS = True
BOUNDS = {"v0": (1e-3, 1e3), "tau": (1.0, 1e6), "ts": (1.0, 1e5), "rho0": (1e-4, 2.0), "t0": (0.01, 1e4),
          "tau_d": (1.0, 1e6), "k": (0.2, 6.0), "fc": (1e-4, 0.9999), "tau_v": (1.0, 1e6), "LD": (1.0, 1e6)}


def predict(name, p, tH, tm):
    f, names = M.MODELS[name]
    H = f(tH, *[p[n] for n in names])[0]
    m = f(tm, *[p[n] for n in names])[1]
    return H, m


def fit(name, tH, H, sH, tm, m, sm, starts, use_mass=True):
    """Weighted least squares in log-parameter space from several starts; returns best chi2, params."""
    f, names = M.MODELS[name]
    lo = np.log([BOUNDS[n][0] for n in names])
    hi = np.log([BOUNDS[n][1] for n in names])

    def resid(lp):
        q = np.exp(lp)
        Hy = f(tH, *q)[0]
        r = [(Hy - H) / sH]
        if use_mass and m is not None:
            r.append((f(tm, *q)[1] - m) / sm)
        return np.concatenate(r)
    best = None
    for st in starts:
        x0 = np.clip(np.log([st[n] for n in names]), lo + 1e-6, hi - 1e-6)
        try:
            r = least_squares(resid, x0, bounds=(lo, hi), x_scale=1.0, max_nfev=MAXNFEV, ftol=1e-10, xtol=1e-10)
        except Exception:  # noqa: BLE001
            continue
        c2 = float(np.sum(r.fun ** 2))
        if best is None or c2 < best[0]:
            best = (c2, dict(zip(names, np.exp(r.x))), r)
    return best


def starts_for(name, tH, H):
    """Starting points from the data's scale (several, to avoid local minima)."""
    Hf = max(H[-1], 1.0)
    T = tH[-1]
    v = max(np.max(np.gradient(H, tH)), 1e-3)
    base = dict(v0=v, tau=Hf / v, ts=0.5 * T, rho0=0.03, t0=max(1.0, tH[np.argmax(H > 0.01 * Hf)] * 0.8 if (H > 0.01 * Hf).any() else 10.0),
                tau_d=Hf / v, k=1.0, fc=0.3, tau_v=2 * Hf / v, LD=Hf / 3)
    out = [base]
    for fac in ((0.5,) if FEW_STARTS else (0.5, 2.0)):
        b = dict(base)
        b.update(tau=base["tau"] * fac, tau_d=base["tau_d"] * fac, ts=min(base["ts"] * fac * 1.5, 0.95 * T),
                 LD=base["LD"] * fac, fc=0.5 if fac < 1 else 0.1, k=0.7 if fac < 1 else 1.5)
        out.append(b)
    return out


ALIASES = {"tau": ("tau_d", "tau_v"), "tau_d": ("tau", "tau_v"), "tau_v": ("tau", "tau_d")}


def seed_from_truth(X, Y, T, base):
    """A start for Y built from X's true parameters, so nested pairs find the exact match."""
    st = dict(base)
    st.update(k=1.0, fc=1e-3, ts=0.999 * T, tau_v=1e5, LD=1e5)
    for k, v in TRUE[X].items():
        st[k] = v
        for al in ALIASES.get(k, ()):
            if al not in TRUE[X]:
                st[al] = v
    if X in ("M2", "M3") and Y in ("M1s",):  # linear-then-stop: a long tau and the stop time
        tc = TRUE[X]["tau_d"] * (-np.log(TRUE[X]["fc"])) ** (1.0 / TRUE[X].get("k", 1.0))
        st.update(tau=1e5, ts=tc)
    if X == "M1s" and Y in ("M2", "M3"):
        st.update(tau_d=1e5, fc=np.exp(-TRUE[X]["ts"] / 1e5), tau_v=TRUE[X]["tau"])
    return st


def expected_daic(X, Y, sH, dtH, sm, dtm, A, T):
    tH = np.arange(0.0, T + 1e-9, dtH)
    tm = np.arange(0.0, T + 1e-9, dtm)
    H, m = predict(X, TRUE[X], tH, tm)
    smA = sm / A if np.isfinite(sm) else np.inf
    use_mass = np.isfinite(smA)
    st = starts_for(Y, tH, H)
    st.append(seed_from_truth(X, Y, T, st[0]))
    best = fit(Y, tH, H, sH, tm, m if use_mass else None, smA if use_mass else 1.0, st, use_mass)
    kX, kY = len(M.MODELS[X][1]), len(M.MODELS[Y][1])
    if not use_mass:  # height only: rho0 is not identifiable in any model
        kX, kY = kX - 1, kY - 1
    return best[0] + 2 * (kY - kX), best[1]


def mc_check(sH, dtH, sm, dtm, A, T, nrep, rng):
    """Noisy data from each true model; refit all models; fraction choosing the truth (AICc)."""
    out = {}
    tH = np.arange(0.0, T + 1e-9, dtH)
    tm = np.arange(0.0, T + 1e-9, dtm)
    for X in TRUE:
        H0, m0 = predict(X, TRUE[X], tH, tm)
        wins = {Y: 0 for Y in TRUE}
        for _ in range(nrep):
            H = H0 + rng.normal(0, sH, H0.shape)
            m = m0 + rng.normal(0, sm / A, m0.shape) if np.isfinite(sm) else None
            n = len(H) + (len(m) if m is not None else 0)
            aicc = {}
            for Y in TRUE:
                st = starts_for(Y, tH, H)
                b = fit(Y, tH, H, sH, tm, m, sm / A if m is not None else 1.0, st, m is not None)
                k = len(M.MODELS[Y][1]) - (0 if m is not None else 1)
                aicc[Y] = b[0] + 2 * k + 2 * k * (k + 1) / max(n - k - 1, 1)
            wins[min(aicc, key=aicc.get)] += 1
        out[X] = {Y: w / nrep for Y, w in wins.items()}
        print("MC", X, out[X], flush=True)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "out" / "termination"))
    ap.add_argument("--T", type=float, default=2400.0, help="run length, s")
    ap.add_argument("--area", type=float, default=1.0, help="forest area on the balance, cm^2")
    ap.add_argument("--mc", type=int, default=30)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    rng = np.random.default_rng(9)
    names = list(TRUE)
    # 1. height only, against height noise (1 Hz)
    sH_list = [0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 50.0]
    height_only = {}
    for X in names:
        for Y in names:
            if X == Y:
                continue
            d, _ = expected_daic(X, Y, 1.0, 1.0, np.inf, 10.0, a.area, a.T)  # misfit at unit noise
            kpen = 2 * ((len(M.MODELS[Y][1]) - 1) - (len(M.MODELS[X][1]) - 1))
            mis = d - kpen
            height_only[f"{X}->{Y}"] = {"misfit_at_1um_1Hz": mis, "k_penalty": kpen,
                                        "dAIC": {str(s): mis / s ** 2 + kpen for s in sH_list},
                                        "max_noise_um_for_dAIC10_at_1Hz": float(np.sqrt(max(mis, 0) / max(10 - kpen, 1e-9))) if 10 - kpen > 0 else float("inf")}
            print("H-only", X, Y, round(mis, 2), flush=True)
    # 2. height (REQ-401: 2 um, 1 Hz) plus mass at several noise levels (10 s), forest of 1 cm^2
    sm_list = [1.0, 3.0, 10.0, 30.0, 100.0, 300.0, 1000.0]
    with_mass = {}
    for X in names:
        for Y in names:
            if X == Y:
                continue
            row = {}
            for sm in sm_list:
                d, p = expected_daic(X, Y, 2.0, 1.0, sm, 10.0, a.area, a.T)
                row[str(sm)] = d
            with_mass[f"{X}->{Y}"] = row
            print("H+m", X, Y, {k: round(v, 1) for k, v in row.items()}, flush=True)
    # 3. sampling interval at REQ noise, height only
    dt_list = [1.0, 5.0, 15.0, 60.0, 300.0]
    sampling = {}
    for X in names:
        for Y in names:
            if X == Y:
                continue
            sampling[f"{X}->{Y}"] = {str(dt): expected_daic(X, Y, 2.0, dt, np.inf, 10.0, a.area, a.T)[0] for dt in dt_list}
    # 4. Monte Carlo at the requirements: height only, then height + mass
    mc_h = mc_check(2.0, 1.0, np.inf, 10.0, a.area, a.T, a.mc, rng)
    mc_hm = mc_check(2.0, 1.0, 10.0, 10.0, a.area, a.T, a.mc, rng)
    res = {"true_parameters": TRUE, "run_length_s": a.T, "forest_area_cm2": a.area,
           "height_only_vs_noise": height_only, "height_2um_1Hz_plus_mass_10s": with_mass,
           "height_only_vs_sampling_interval_at_2um": sampling,
           "mc_req_height_only": mc_h, "mc_req_height_and_mass": mc_hm, "mc_reps": a.mc,
           "wall_s": round(time.time() - t0, 1)}
    (out / "discrimination.json").write_text(json.dumps(res, indent=1, default=float))
    print(f"wrote {out / 'discrimination.json'} in {res['wall_s']} s")


if __name__ == "__main__":
    main()
