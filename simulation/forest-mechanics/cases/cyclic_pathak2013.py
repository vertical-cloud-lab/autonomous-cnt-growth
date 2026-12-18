"""Cyclic check against Pathak et al. 2013 (Run 10's digitized SI Fig. S9).

Fit a class ("P", interior VACNT micropillar, Hart-group growth) to ONE monotonic load-unload test
(S9d, circular interior pillar, to strain 0.89), then predict the five load-unload cycles of another
interior pillar (S9c, square, cycled to 0.155, 0.342, 0.530, 0.714 and 0.886) without refitting:
peak stress per cycle, strain at the end of each unloading, and loop area. Source: S. Pathak et al.,
ACS Nano 7, 8593 (2013), Supporting Information, doi:10.1021/nn402710j; data vector-extracted by Run 10
(simulation/validation-data/forest-mechanics/pathak2013si_figS9_micropillar_cycles.csv).
Model: forestfe.chain1d, 40 folds, the floating-catalyst parameterization of cases/calibrate.py with
E = 9.1 MPa (the SI's interior-pillar unloading modulus) and a uniform density (interior pillars
collapse with no clear bottom-first order, SI pp. 11-12).
Writes out/cyclic/pathak2013.json and figures/cyclic_pathak2013.png.
Run from simulation/forest-mechanics: python cases/cyclic_pathak2013.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "cases"))
import calibrate as CAL  # noqa: E402
from forestfe import chain1d as C1  # noqa: E402

SRC = REPO / "simulation" / "validation-data" / "forest-mechanics" / "pathak2013si_figS9_micropillar_cycles.csv"
OUT = ROOT / "out" / "cyclic"
OUT.mkdir(parents=True, exist_ok=True)
N, TR = 40, 600


def params(th):
    return CAL._params_float(th, 9.1e6, 100)


def path_from_peaks(peaks):
    """Triangle cycles to each peak and back to zero, equal time per unit of strain travel."""
    legs = []
    for p in peaks:
        legs += [p, p]
    total = sum(legs)
    edges = np.concatenate([[0], np.cumsum(legs)]) / total

    def f(s):
        i = min(int(np.searchsorted(edges, s, side="right")) - 1, len(legs) - 1)
        t = (s - edges[i]) / (edges[i + 1] - edges[i])
        p = peaks[i // 2]
        return p * t if i % 2 == 0 else p * (1 - t)
    return f, total


def cycles_from_model(r, peaks):
    """Split a multi-cycle run into cycles: peak stress, strain where unloading reaches zero, loop area."""
    e, s = r["strain"], r["stress"]
    tol = 3 * float(np.max(np.abs(np.diff(e))))      # the output is sampled, so peaks are hit within a few samples
    out = []
    k0 = 0
    for p in peaks:
        kmax = k0 + int(np.argmax(e[k0:] >= p - tol)) if np.any(e[k0:] >= p - tol) else len(e) - 1
        kmax = kmax + int(np.argmax(e[kmax:kmax + 10]))
        kend = kmax + int(np.argmax(e[kmax:] <= tol)) if np.any(e[kmax:] <= tol) else len(e) - 1
        up_e, up_s = e[k0:kmax + 1], s[k0:kmax + 1]
        dn_e, dn_s = e[kmax:kend + 1], s[kmax:kend + 1]
        z = np.where(dn_s <= 1e-3 * max(up_s.max(), 1e-9))[0]
        res = float(dn_e[z[0]]) if len(z) else float(dn_e[-1])
        area = float(np.trapezoid(up_s, up_e) + np.trapezoid(dn_s, dn_e))
        out.append({"max_strain": p, "peak_stress_MPa": float(up_s.max() / 1e6), "zero_force_strain": res, "loop_area_kJ_m3": area / 1e3})
        k0 = kend
    return out


def cycles_from_data(d):
    out = []
    for i in range(1, 6):
        ld, un = d[d["segment"] == f"load{i}"], d[d["segment"] == f"unload{i}"]
        area = float(np.trapezoid(ld["stress_MPa"], ld["strain"]) + np.trapezoid(un["stress_MPa"], un["strain"])) * 1e3
        # the punch adheres: unloading continues into tension (down to about -0.07 MPa) and pulls the pillar
        # back up, so compare the first zero-force crossing (the model has no adhesion) and also give the end
        ue, us = un["strain"].values, un["stress_MPa"].values
        z = np.where(us <= 0.0)[0]
        if len(z) and z[0] > 0:
            j = z[0]
            zf = float(ue[j - 1] + (ue[j] - ue[j - 1]) * us[j - 1] / (us[j - 1] - us[j]))
        else:
            zf = float(ue[-1])
        out.append({"max_strain": float(ld["strain"].max()), "peak_stress_MPa": float(ld["stress_MPa"].max()),
                    "zero_force_strain": zf, "strain_at_end_of_unloading_with_adhesion": float(ue[-1]),
                    "min_stress_on_unloading_MPa": float(us.min()), "loop_area_kJ_m3": area})
    return out


def main():
    df = pd.read_csv(SRC, comment="#")
    d9d = df[df["curve"].str.startswith("S9d")]
    ld = d9d[d9d["segment"] == "load1"]
    o = np.argsort(ld["strain"].values)
    ex, sx = ld["strain"].values[o], ld["stress_MPa"].values[o] * 1e6
    tgt_e = np.array([0.05, 0.2, 0.4, 0.6, 0.8])
    tgt_s = np.interp(tgt_e, ex, sx)
    tgt_res = float(d9d[d9d["segment"] == "unload1"]["strain"].values[-1])
    emax_d = float(ex.max())
    f9d = lambda s: emax_d * (s / 0.45 if s <= 0.45 else (max(0.0, (0.9 - s) / 0.45)))

    def resid(th):
        try:
            r = C1.run(params(th), 1e-3, N, f9d, ratio=1.0, transits=TR)
        except FloatingPointError:
            return np.full(len(tgt_e) + 1, 10.0)
        k = int(np.argmax(r["strain"]))
        up_e, up_s = r["strain"][:k + 1], r["stress"][:k + 1]
        oo = np.argsort(up_e)
        m = np.interp(tgt_e, up_e[oo], up_s[oo])
        return np.concatenate([(m - tgt_s) / tgt_s, [(r["final_strain"] - tgt_res) / 0.05]])

    th0 = np.log([0.2e6, 1.0, 0.1e6, 1e6, 0.3])
    lo, hi = np.log([0.02e6, 0.8, 0.005e6, 0.01e6, 0.02]), np.log([1e6, 3.0, 5e6, 100e6, 1.0])
    sol = least_squares(resid, th0, bounds=(lo, hi), diff_step=0.03, max_nfev=60)
    p = params(sol.x)
    # blind prediction of S9c's five cycles
    d9c = df[df["curve"].str.startswith("S9c")]
    data_cycles = cycles_from_data(d9c)
    peaks = [c["max_strain"] for c in data_cycles]
    f9c, total = path_from_peaks(peaks)
    # unloading must be slow enough for the pillar to follow the punch back (the model's recovery is damped);
    # check by repeating at 5x the loading time
    runs = {}
    for slow in (1, 5):
        rr = C1.run(p, 1e-3, N, f9c, ratio=1.0, transits=slow * TR * total / (2 * emax_d), n_out=6000)
        runs[slow] = (rr, cycles_from_model(rr, peaks))
    r, model_cycles = runs[5]
    model_cycles_fast = runs[1][1]
    out = {"fit_on": "S9d circular interior pillar, one load-unload to 0.89", "fit_cost": float(sol.cost),
           "fit_targets_MPa": (tgt_s / 1e6).tolist(), "fit_target_strains": tgt_e.tolist(), "fit_target_final_strain": tgt_res,
           "fit_residuals": sol.fun.tolist(), "params": {k: (list(v) if isinstance(v, tuple) else v) for k, v in p.__dict__.items()},
           "predicted_S9c": model_cycles, "predicted_S9c_5x_faster": model_cycles_fast, "measured_S9c": data_cycles,
           "note": "S9c and S9d are different pillars; S9c's plateau is about 1.5x S9d's, so compare shapes (ratios to cycle 1) as well as levels"}
    (OUT / "pathak2013.json").write_text(json.dumps(out, indent=1))
    np.savetxt(OUT / "pathak2013_S9c_model.csv", np.column_stack([r["strain"], r["stress"] / 1e6]), delimiter=",",
               header="nominal_strain,nominal_stress_MPa", comments="")
    for mc, dc in zip(model_cycles, data_cycles):
        print(f"cycle to {dc['max_strain']:.3f}: peak {mc['peak_stress_MPa']:.3f} vs {dc['peak_stress_MPa']:.3f} MPa; "
              f"zero-force strain {mc['zero_force_strain']:.3f} vs {dc['zero_force_strain']:.3f}; "
              f"loop {mc['loop_area_kJ_m3']:.1f} vs {dc['loop_area_kJ_m3']:.1f} kJ/m3")
    print("fit residuals", np.round(sol.fun, 3))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    axes[0].plot(ex, sx / 1e6, "k.", ms=2, label="S9d measured (Pathak 2013 SI; fit target)")
    un = d9d[d9d["segment"] == "unload1"]
    axes[0].plot(un["strain"], un["stress_MPa"], "k.", ms=2)
    rf = C1.run(p, 1e-3, N, f9d, ratio=1.0, transits=TR)
    axes[0].plot(rf["strain"], rf["stress"] / 1e6, color="#C44E52", lw=1.5, label="model fit (simulation)")
    axes[0].set_title("fit: one load-unload of an interior pillar", fontsize=9)
    axes[1].plot(d9c["strain"], d9c["stress_MPa"], "k.", ms=2, label="S9c measured, 5 cycles (not fitted)")
    axes[1].plot(r["strain"], r["stress"] / 1e6, color="#4C72B0", lw=1.2, label="model prediction (simulation)")
    axes[1].set_title("prediction: five cycles of another interior pillar", fontsize=9)
    for ax in axes:
        ax.set_xlabel("engineering strain")
        ax.set_ylabel("engineering stress (MPa)")
        ax.grid(alpha=0.3)
        ax.legend(fontsize=7.5, loc="upper left")
    fig.suptitle("Cyclic check against Pathak et al. 2013 (data digitized by Run 10; model is simulation)", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(ROOT / "figures" / "cyclic_pathak2013.png", dpi=150)


if __name__ == "__main__":
    main()
