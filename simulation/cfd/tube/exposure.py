"""Residence and exposure-time distribution of C2H4 molecules in the preheat tube, by a Lagrangian random walk
through the converged OpenFOAM gas fields (fields.npz written by tube_cht.py). The method passed validation V2
(../validation/rtd.py: segregated laminar RTD and Taylor-Aris dispersion).

Particles enter flux-weighted at the inlet and move with the gas velocity (u_x, u_r) plus molecular diffusion,
dX = [u + grad(rho D) / rho] dt + sqrt(2 D dt) N(0, 1), reflected at the wall and the inlet, until they leave at the
tube outlet. D is the tracer diffusivity of C2H4 in the recipe's gas (Blanc's law from Cantera's binary diffusion
coefficients). Each particle records: transit time, time inside the 200 mm heated zone, time with the local gas
temperature within 10, 25 and 50 K of the set point, the peak temperature it saw, and the time above 600 C.

Usage: python exposure.py <case dir> --tset 750 --case byuA [--n 20000]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import cantera as ct
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import geometry as G  # noqa: E402
from tube_cht import COMPOSITIONS, P_ATM  # noqa: E402


def blanc_D(sccm: dict, species: str = "C2H4"):
    gas = ct.Solution("gri30.yaml", transport_model="mixture-averaged")
    tot = sum(sccm.values()); X = {k: v / tot for k, v in sccm.items()}
    T = np.linspace(280, 1500, 123)
    D = []
    k = gas.species_index(species)
    for t in T:
        gas.TPX = t, P_ATM, X
        b = gas.binary_diff_coeffs[k]
        D.append(1.0 / sum(X[s] / b[gas.species_index(s)] for s in X))
    return T, np.array(D), gas.mean_molecular_weight


def bilinear(xg, rg, F, x, r):
    i = np.clip(np.searchsorted(xg, x) - 1, 0, len(xg) - 2)
    j = np.clip(np.searchsorted(rg, r) - 1, 0, len(rg) - 2)
    tx = np.clip((x - xg[i]) / (xg[i + 1] - xg[i]), 0, 1)
    tr = np.clip((r - rg[j]) / (rg[j + 1] - rg[j]), 0, 1)
    return ((1 - tx) * (1 - tr) * F[i, j] + tx * (1 - tr) * F[i + 1, j] + (1 - tx) * tr * F[i, j + 1]
            + tx * tr * F[i + 1, j + 1])


def run(case_dir: Path, tset_c: float, comp: str, n: int = 20000, dt: float | None = None, seed: int = 7,
        q_sccm: float = 1200.0, diffusion: bool = True) -> dict:
    d = np.load(case_dir / "fields.npz")
    x, r, T, ux, ur = d["x"], d["r"], d["T"], d["ux"], d["ur"]
    R = G.TUBE_ID / 2e3
    # extend the grids to the axis and the wall (symmetry at r = 0, no slip at r = R, wall T = gas cell T)
    rg = np.r_[0.0, r, R]
    def ext(a, wall):
        return np.c_[a[:, :1], a, wall]
    Tg = ext(T, T[:, -1:])
    uxg = ext(ux, np.zeros((len(x), 1)))
    urg = np.c_[np.zeros((len(x), 1)), ur, np.zeros((len(x), 1))]
    tD, DD, W = blanc_D(COMPOSITIONS[comp])
    Dg = np.interp(Tg, tD, DD) if diffusion else np.zeros_like(Tg)
    rho = P_ATM * W * 1e-3 / (8.314462618 * Tg)
    rD = rho * Dg
    gx = np.gradient(rD, x, axis=0) / rho
    gr = np.gradient(rD, rg, axis=1) / rho
    gr[:, 0] = 0.0
    if dt is None:
        dt = min(5e-3, 1e-3 * 1200.0 / q_sccm)
    rng = np.random.default_rng(seed)
    # flux-weighted entry at the first cell column
    cand = R * np.sqrt(rng.random(8 * n))
    w = np.interp(cand, rg, rho[0] * uxg[0])
    keep = rng.random(8 * n) < w / w.max()
    r0 = cand[keep][:n]
    th = rng.random(n) * 2 * np.pi
    px = np.full(n, x[0]); py = r0 * np.cos(th); pz = r0 * np.sin(th)
    tset = tset_c + 273.15
    xh0, xh1 = (G.X_FURNACE_C - G.HEATED_HALF) * 1e-3, (G.X_FURNACE_C + G.HEATED_HALF) * 1e-3
    acc = {k: np.zeros(n) for k in ("transit", "heated", "w10", "w25", "w50", "above600C")}
    tmax = np.zeros(n)
    alive = np.ones(n, bool)
    xend = x[-1]
    step = 0
    max_steps = int(400.0 / dt)
    while alive.any() and step < max_steps:
        i = np.where(alive)[0]
        X, Y, Z = px[i], py[i], pz[i]
        rr = np.sqrt(Y ** 2 + Z ** 2)
        u = bilinear(x, rg, uxg, X, rr)
        v = bilinear(x, rg, urg, X, rr)
        tl = bilinear(x, rg, Tg, X, rr)
        # exposure accumulators (left-point rule)
        acc["transit"][i] += dt
        acc["heated"][i] += dt * ((X >= xh0) & (X <= xh1))
        for key, dT in (("w10", 10.0), ("w25", 25.0), ("w50", 50.0)):
            acc[key][i] += dt * (tl >= tset - dT)
        acc["above600C"][i] += dt * (tl >= 873.15)
        tmax[i] = np.maximum(tmax[i], tl)
        cx = cy = 0.0
        if diffusion:
            D = bilinear(x, rg, Dg, X, rr)
            sx = bilinear(x, rg, gx, X, rr)
            sr = bilinear(x, rg, gr, X, rr)
            s = np.sqrt(2 * D * dt)
            ex, ey, ez = rng.standard_normal((3, len(i)))
        else:
            sx = sr = s = 0.0
            ex = ey = ez = 0.0
        cosv = np.where(rr > 0, Y / np.maximum(rr, 1e-30), 1.0)
        sinv = np.where(rr > 0, Z / np.maximum(rr, 1e-30), 0.0)
        X = X + (u + sx) * dt + s * ex
        Y = Y + (v + sr) * cosv * dt + s * ey
        Z = Z + (v + sr) * sinv * dt + s * ez
        rn = np.sqrt(Y ** 2 + Z ** 2)
        out = rn > R
        fac = np.where(out, (2 * R - rn) / np.maximum(rn, 1e-30), 1.0)
        Y, Z = Y * fac, Z * fac
        X = np.where(X < x[0], 2 * x[0] - X, X)
        px[i], py[i], pz[i] = X, Y, Z
        alive[i[X >= xend]] = False
        step += 1
    done = ~alive
    res = {"n": int(n), "n_exited": int(done.sum()), "dt_s": dt, "diffusion": diffusion}
    for k, a in acc.items():
        a = a[done]
        res[k] = {"mean": float(a.mean()), "p05": float(np.percentile(a, 5)), "p10": float(np.percentile(a, 10)),
                  "p50": float(np.percentile(a, 50)), "p90": float(np.percentile(a, 90)),
                  "p95": float(np.percentile(a, 95)), "frac_ge_1s": float(np.mean(a >= 1.0))}
    res["Tmax_C"] = {"p05": float(np.percentile(tmax[done], 5) - 273.15),
                     "p50": float(np.percentile(tmax[done], 50) - 273.15)}
    np.savez_compressed(case_dir / f"exposure{'_nodiff' if not diffusion else ''}.npz",
                        **{k: v[done] for k, v in acc.items()}, tmax=tmax[done])
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("case_dir")
    ap.add_argument("--tset", type=float, required=True)
    ap.add_argument("--case", default="byuA")
    ap.add_argument("--q", type=float, default=1200.0)
    ap.add_argument("--n", type=int, default=20000)
    ap.add_argument("--no-diffusion", action="store_true")
    ap.add_argument("--out", default=str(HERE / "out"))
    a = ap.parse_args()
    res = run(Path(a.case_dir), a.tset, a.case, n=a.n, q_sccm=a.q, diffusion=not a.no_diffusion)
    name = Path(a.case_dir).name + ("-nodiff" if a.no_diffusion else "")
    Path(a.out).mkdir(parents=True, exist_ok=True)
    (Path(a.out) / f"exposure_{name}.json").write_text(json.dumps(res, indent=1))
    print(name, json.dumps({k: (v["mean"], v["p10"], v["p90"]) if isinstance(v, dict) and "mean" in v else v
                            for k, v in res.items()}))


if __name__ == "__main__":
    main()
