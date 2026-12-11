"""Calibrate the homogenized forest model to published uniaxial compression of four forest classes.

Classes (targets in literature/calibration-data.csv; nominal strain, nominal stress):
  S  soft fixed-catalyst forest: Hutchens 2011 thesis, 50 um pillars, 0.11 g/cm3 (Fig. 4.1, p. 49;
     Ch. 5.3, p. 68). Peak 0.2 MPa at 0.02, plateau 0.1 MPa after the drop, 0.27 at 0.45, 0.4 at
     0.6, about 5 % recovery after 0.84.
  L  LPCVD forest of Lu et al. 2012 (215 um, uniaxial, one cycle to 0.133): initial slope 6.8 MPa,
     peak 0.48 MPa at 0.09-0.10, 70-80 % of the work dissipated. Its flat-punch indentation
     (0.55 MPa plateau, 1.15 times the yield) is kept for the blind check (cases/indent_lu2012.py).
  M  medium floating-catalyst forest: Raney 2012 thesis (50 % H2, 0.125 g/cm3) and Blesgen 2013:
     initial slope 11 MPa, plateau 1.3-2.5 MPa, 1.9 MPa at 0.4, 4.8-5.9 MPa at 0.8, residual
     strain 0.1 after a cycle to 0.8, 1.08 MJ/m3 dissipated.
  D  dense floating-catalyst forest: Raney 2012 thesis (0 % H2, 0.23 g/cm3): progressive plateau
     2 to 10 MPa, 32.3 MPa at 0.8, residual 0.1, 4.73 MJ/m3 dissipated.

Model: forestfe.chain1d (uniaxial strain column of folds, the same material routine as the 2-D
code; checked against it in validation/chain_checks.py). Fit: scipy least_squares on a few
log-parameters per class, everything else fixed and stated below (agent-proposed where marked).
Writes out/calibration/<class>.json, out/calibration/curves.csv and out/calibration/summary.json.
Run from simulation/forest-mechanics: python cases/calibrate.py [--quick]
"""
from __future__ import annotations

import dataclasses
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from forestfe import chain1d as C1  # noqa: E402
from forestfe import column as COL  # noqa: E402
from forestfe import explicit as X  # noqa: E402

OUT = ROOT / "out" / "calibration"
OUT.mkdir(parents=True, exist_ok=True)
FIT_N, FIT_TRANSITS = 40, 400          # fitting resolution (checked against FINAL_* below)
FINAL_N, FINAL_TRANSITS = 100, 2000


def cycle_path(eps_max, hold=0.1):
    """Load to eps_max, unload, then hold at zero punch displacement (recovery is read at the end)."""
    half = 0.5 * (1.0 - hold)

    def f(s):
        if s <= half:
            return eps_max * s / half
        if s <= 2 * half:
            return eps_max * (2 * half - s) / half
        return 0.0
    return f


# ---------------------------------------------------------------------------------------------------
# parameterizations: theta (log values) -> ForestParams. Fixed values and their basis are inline.
def params_S(th):
    """Soft forest with a local softening well (Hutchens 2011 Ch. 5: hardening, softening, rehardening).

    After its peak a fold softens to a valley (0.6 of the propagation stress, agent-proposed from the
    0.02-0.03 MPa humps on a 0.1 MPa plateau, Hutchens Fig. 4.1) and only rehardens once it has closed
    (log compaction 0.9, about 60 % local strain, as Hutchens' folds close before the next forms); its neighbors, which have lost their peak, then yield at the propagation
    stress. This gives discrete folds that form one after another from the weakest (base) end.
    """
    gp, gpost, g125, g16, EB, ratio = np.exp(th)
    p = X.ForestParams(
        EA_z=10e6 - EB, EA_t=1e6, GA=1e6, EB_z=EB, EB_t=0.1 * EB, GB=0.1 * EB,   # E = 10 MPa (Hutchens: E/sigma0 = 100)
        g_e=(0.0, 0.003, 0.05, 0.9, 1.25, 1.6), g_s=(0.9 * gp, gp, 0.6 * gpost, 1.05 * gpost, max(g125, 1.1 * gpost), g16),
        e_peak=0.003, g_min_post=gpost, e_soft_end=0.05, Kd=0.0, rho=110, rho_ref=110, nE=2, nS=2)
    p._ratio = float(ratio)        # fitted top-to-base density ratio (bounded by the literature's 1.8-4.4)
    return p


def params_L(th):
    g0, gp, gpost, EB = np.exp(th)
    return X.ForestParams(
        EA_z=6.8e6 - EB, EA_t=0.68e6, GA=0.68e6, EB_z=EB, EB_t=0.1 * EB, GB=0.1 * EB,  # E = 6.8 MPa (Lu 2012 Fig. 3)
        g_e=(0.0, 0.025, 0.08, 0.95, 1.25, 1.6), g_s=(g0, gp, gpost, 1.1 * gpost, 4 * gpost, 20 * gpost),
        e_peak=0.025, g_min_post=gpost, e_soft_end=0.95, Kd=0.0, rho=80, rho_ref=80, nE=2, nS=2)


def _params_float(th, E0, rho, ratio_note=None):
    gpl, h, EB, Kd, rten = np.exp(th)
    return X.ForestParams(
        EA_z=max(E0 - EB, 0.05 * E0), EA_t=0.1 * E0, GA=0.1 * E0, EB_z=EB, EB_t=0.1 * EB, GB=0.1 * EB,
        g_e=(0.0, 0.01, 0.05, 0.8, 1.6, 2.0), g_s=(gpl, 1.15 * gpl, gpl, h * gpl, h * h * gpl, h ** 3 * gpl),
        e_peak=0.01, g_min_post=gpl, e_soft_end=0.05, Kd=Kd, cd=0.3, pd=2.0, rho=rho, rho_ref=rho, nE=2, nS=2,
        r_ten=min(rten, 1.0))


def params_M(th):
    return _params_float(th, 11e6, 125)      # initial slope 11 MPa (Raney 2012 thesis, 50 % H2)


def params_D(th):
    # initial slope not reported for 0 % H2: scaled from M with E ~ rho^2 (agent-proposed):
    # 11 MPa x (0.23 / 0.125)^2 = 37 MPa
    return _params_float(th, 37e6, 230)


CLASSES = {
    "S": dict(label="soft fixed-catalyst forest (Hutchens 2011, 0.11 g/cm3)", make=params_S,
              th0=np.log([0.3e6, 0.14e6, 0.8e6, 4.0e6, 0.03e6, 2.5]), lo=[0.05e6, 0.02e6, 0.1e6, 0.5e6, 0.003e6, 1.8], hi=[1e6, 0.5e6, 5e6, 20e6, 0.15e6, 4.4],
              # top-to-base density ratio 1.9: literature range 1.8-4.4 (literature/review.md)
              ratio=1.9, eps_max=0.84,
              points=[(0.05, 0.10e6), (0.20, 0.13e6), (0.45, 0.27e6), (0.60, 0.40e6)], peak=(0.05, 0.20e6),
              final_strain=0.80, W_diss=None, diss_frac=None,
              source="Hutchens2011thesis Fig. 4.1a,b p. 49 and Ch. 5.3 p. 68 (plateau ratio 1.3; linear 40 % property gradient)",
              # one element per fold: 2 um folds in a 60 um pillar (Hutchens 2011 p. 51); the sharp peak needs
              # quasi-static loading in the fit itself (400 transits overshoots it by 40 %)
              fit_n=30, fit_transits=1500, final_n=30, final_transits=4000),
    "L": dict(label="LPCVD forest (Lu 2012, 215 um, uniaxial)", make=params_L,
              th0=np.log([0.3e6, 0.45e6, 0.4e6, 0.5e6]), lo=[0.05e6, 0.1e6, 0.05e6, 0.01e6], hi=[1e6, 1.5e6, 1.5e6, 3.4e6], ratio=1.4, eps_max=0.133,
              points=[(0.03, 0.20e6), (0.06, 0.38e6)], peak=(0.133, 0.48e6),
              final_strain=None, W_diss=None, diss_frac=0.75,
              source="Lu2012 p. 1553 and Fig. 3: slope 6.8 MPa, peak 0.48 MPa at 0.09-0.10, 70-80 % dissipated (points at 0.03 and 0.06 from the 6.8 MPa slope with the curve bending over; agent-read)"),
    "M": dict(label="medium floating-catalyst forest (Raney 2012, 50 % H2, 0.125 g/cm3)", make=params_M,
              th0=np.log([0.8e6, 1.2, 3e6, 10e6, 0.3]), lo=[0.1e6, 0.8, 0.2e6, 0.1e6, 0.02], hi=[3e6, 3.0, 10e6, 300e6, 1.0], ratio=1.4, eps_max=0.8,
              points=[(0.15, 1.5e6), (0.40, 1.9e6), (0.80, 5.4e6)], peak=None,
              final_strain=0.10, W_diss=1.08e6, diss_frac=None,
              source="Raney2012thesis (plateau 1.3-2.5 MPa, 5.9 +/- 1.8 MPa at 0.8, residual 0.1, 1.08 +/- 0.44 MJ/m3) and Blesgen2013 Fig. 1 (1.9 MPa at 0.4, 4.8 MPa at 0.8)"),
    "D": dict(label="dense floating-catalyst forest (Raney 2012, 0 % H2, 0.23 g/cm3)", make=params_D,
              th0=np.log([2.5e6, 1.5, 10e6, 60e6, 0.3]), lo=[0.3e6, 0.8, 0.5e6, 1e6, 0.02], hi=[10e6, 3.0, 35e6, 2000e6, 1.0], ratio=2.0, eps_max=0.8,
              points=[(0.10, 2.0e6), (0.60, 10e6), (0.80, 32.3e6)], peak=None,
              final_strain=0.10, W_diss=4.73e6, diss_frac=None,
              source="Raney2012thesis: plateau 2-10 MPa (progressive), 32.3 +/- 5.9 MPa at 0.8, residual 0.1, 4.73 +/- 1.45 MJ/m3"),
}


def simulate(cls, params, n=None, transits=None, n_snaps=0):
    c = CLASSES[cls]
    n = n or c.get("fit_n", FIT_N)
    transits = transits or c.get("fit_transits", FIT_TRANSITS)
    r = C1.run(params, 1e-3, n, cycle_path(c["eps_max"]), ratio=getattr(params, "_ratio", c["ratio"]),
               transits=transits, n_snaps=n_snaps)
    eps, sig = r["strain"], r["stress"]
    k = int(np.argmax(eps))
    m = COL.loop_metrics(eps, sig)
    up_e, up_s = eps[:k + 1], sig[:k + 1]
    order = np.argsort(up_e)
    model_pts = [float(np.interp(e, up_e[order], up_s[order])) for e, _ in c["points"]]
    m["final_strain"] = r["final_strain"]
    if c.get("peak"):
        m["peak_Pa"] = float(up_s[up_e <= c["peak"][0]].max())
    m["recovery_final"] = float((eps[k] - r["final_strain"]) / eps[k])
    return r, m, model_pts


def residuals(th, cls):
    c = CLASSES[cls]
    try:
        r, m, pts = simulate(cls, c["make"](th))
    except FloatingPointError:
        return np.full(len(c["points"]) + 4, 10.0)
    res = [(p - s) / s for p, (_, s) in zip(pts, c["points"])]
    res.append((m["final_strain"] - c["final_strain"]) / 0.05 if c["final_strain"] is not None else 0.0)
    res.append((m["peak_Pa"] - c["peak"][1]) / c["peak"][1] if c.get("peak") else 0.0)
    res.append((m["dissipated_J_per_m3"] - c["W_diss"]) / c["W_diss"] if c["W_diss"] else 0.0)
    res.append((m["dissipated_fraction"] - c["diss_frac"]) / 0.1 if c["diss_frac"] else 0.0)
    return np.array(res)


def fit(cls, quick=False):
    c = CLASSES[cls]
    t = time.time()
    lo, hi = np.log(c["lo"]), np.log(c["hi"])
    sol = least_squares(residuals, np.clip(c["th0"], lo + 1e-9, hi - 1e-9), args=(cls,), diff_step=0.03,
                        max_nfev=12 if quick else 60, bounds=(lo, hi), x_scale=1.0, method="trf")
    p = c["make"](sol.x)
    fn, ft = c.get("final_n", FINAL_N), c.get("final_transits", FINAL_TRANSITS)
    r, m, pts = simulate(cls, p, n=fn, transits=ft, n_snaps=60)
    _, m_fit, pts_fit = simulate(cls, p)
    out = {"class": cls, "label": c["label"], "source": c["source"], "density_ratio_top_to_base": getattr(p, "_ratio", c["ratio"]),
           "params": {k: (list(v) if isinstance(v, tuple) else v) for k, v in dataclasses.asdict(p).items()},
           "theta": sol.x.tolist(), "cost": float(sol.cost), "nfev": int(sol.nfev),
           "targets": {"points": c["points"], "peak": c.get("peak"), "final_strain": c["final_strain"], "W_diss": c["W_diss"],
                       "diss_frac": c["diss_frac"]},
           "final_run": {"n_el": fn, "transits": ft, "points_Pa": pts, **m},
           "fit_run": {"n_el": c.get("fit_n", FIT_N), "transits": c.get("fit_transits", FIT_TRANSITS), "points_Pa": pts_fit, **m_fit},
           "runtime_s": time.time() - t}
    (OUT / f"{cls}.json").write_text(json.dumps(out, indent=1))
    np.savetxt(OUT / f"{cls}_curve.csv", np.column_stack([r["strain"], r["stress"]]), delimiter=",",
               header="nominal_strain,nominal_stress_Pa", comments="")
    np.savez_compressed(OUT / f"{cls}_snaps.npz", snap_strain=r["snap_strain"], snap_emax=r["snap_emax"],
                        snap_t=r["snap_t"], z=r["z"], rel_density=r["rel_density"])
    print(cls, "cost %.4g nfev %d  points model %s target %s  final strain %.3f  W_diss %.3g  diss_frac %.3f  (%.0f s)" % (
        sol.cost, sol.nfev, [round(x / 1e6, 3) for x in pts], [round(s / 1e6, 3) for _, s in c["points"]],
        m["final_strain"], m["dissipated_J_per_m3"], m["dissipated_fraction"], time.time() - t), "peak", m.get("peak_Pa"), flush=True)
    return out


if __name__ == "__main__":
    quick = "--quick" in sys.argv
    which = [a for a in sys.argv[1:] if not a.startswith("--")] or list(CLASSES)
    summary = {cls: fit(cls, quick) for cls in which}
    prev = json.loads((OUT / "summary.json").read_text()) if (OUT / "summary.json").exists() else {}
    prev.update({k: {"cost": v["cost"], "final_run": v["final_run"], "label": v["label"]} for k, v in summary.items()})
    (OUT / "summary.json").write_text(json.dumps(prev, indent=1))
