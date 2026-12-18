#!/usr/bin/env python3
"""Carbon deposition kinetics and pore closure calibrated on BYU's own carbon infiltration data,
then checked on data the fit did not use.

Data (Run 10, ../validation-data/infiltration/, each file's header gives source, page and checks):

* Fit (calibration): mean density of 200 um wide carbon-infiltrated forest beams at H2 311 sccm +
  C2H4 338 sccm (x_C2H4 = 0.521), 800 to 950 C, 10 to 150 min (Sypherd 2019 Table 2.1 with the
  corrected labels; Snow 2020 Table 3.1 is the same beams). Beams 0.2 mm x 6 mm, 300-425 um tall,
  grown from 4 nm Fe at 750 C; tube furnace at about 1 atm (Provo, about 86 kPa: the theses do not
  state the pressure).
* Held out (validation): the same conditions on 250 and 300 um wide beams grown on the same chips
  (Snow 2020 Tables 3.2 and 3.3), and the H2 396.5 and 492.4 sccm rows (only the C2H4 dilution is
  modeled, so any extra H2 inhibition shows up as a miss); and the radial coating rates at 900 C
  from Bowden 2023 and Roberts 2026 (short forests and microelectrodes).

Model: the 2-D planar solver (cvi_2d.py), half a beam (x = 0 symmetry to the open side at
x = 100 um, open top), first-order deposition in C2H4 with k_s(T) = k900 exp(-Ea/R (1/T - 1/1173 K))
and a pore-closure (percolation) porosity eps_p below which gas no longer moves through the
coated forest (Tomadakis-Sotirchos form, exponent 0.66 for 3-D random fibers). k_s lumps every
species the BYU hot-wall furnace makes from C2H4 before the gas reaches the beam (the gas matures
along the hot zone), so it is an effective constant for that furnace, not for C2H4 at a cold-wall
substrate (see README, "What the calibration means for the cold-wall cell").

    python calibrate_byu.py [--out out] [--quick]

Writes out/calibrate_byu.json and .md. Run time about 10 min on the 4-vCPU runner (--quick: 1 min).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

import cvi_2d as c2
import cvi_model as cm
import gas_props as gp

HERE = Path(__file__).resolve().parent
VD = HERE.parent / "validation-data" / "infiltration"

P_PROVO = 86.0e3          # Pa, standard atmosphere at 1390 m; the theses say "atmospheric"
RHO_PYC = 1800.0          # kg/m3, the deposit density Snow 2020 used to convert density to porosity (p. 11)
BEAM_H = 360e-6           # m, middle of the 300-425 um height range (Sypherd p. 3)
D_OUT, D_IN = 8e-9, 4e-9  # m, as-grown tube (Roberts 2026: 7.5 +/- 1.6 nm; Song 2011: 8-10 nm)
SPACING = 150e-9          # m, hex-equivalent spacing: validate_published.py V3 (Song 2011 profile) fits 150 nm of the
                          # stated 100-150 nm; Fagergren 2018 density vs top diameter gives about 160 nm
T_REF = 1173.15


def read_csv(path: Path) -> list[dict]:
    with open(path) as fh:
        rows = [ln for ln in fh if not ln.startswith("#")]
    return list(csv.DictReader(rows))


def forest(spacing: float = SPACING, H: float = BEAM_H, eps_p: float = 0.0, arrangement: str = "random") -> cm.Forest:
    m_line = 2100.0 * math.pi / 4 * (D_OUT**2 - D_IN**2)
    n = 2.0 / (math.sqrt(3.0) * spacing**2)
    return cm.Forest(H=H, d_out=D_OUT, d_in=D_IN, rho_f=n * m_line, rho_wall=2100.0,
                     arrangement=arrangement, eps_p=eps_p, alpha=0.66)


GAMMA_M = 1e-3            # reaction probability of the lumped capping precursor (fixed; 1e-4 and 1e-2 are
                          # the bracket: benzene-like to radical-like). It sets the cap thickness only.
EPS_P = 0.05              # pore-closure porosity (Hutchison 2010: 7 vol% voids; Devlin 1990: 7-17 % final)


def x_matured(T_C: float, xM900: float, EM: float, x_c2h4: float = 0.521) -> float:
    """Mole fraction of the lumped capping precursor reaching the beam (made from C2H4 in the hot zone)."""
    T = T_C + 273.15
    return xM900 * math.exp(-EM / gp.R * (1.0 / T - 1.0 / T_REF)) * (x_c2h4 / 0.521)


def process(T_C: float, k900: float, Ea: float, x_c2h4: float = 0.521, xM900: float = 0.0, EM: float = 0.0,
            gamma: float = GAMMA_M) -> cm.Process:
    T = T_C + 273.15
    xM = x_matured(T_C, xM900, EM, x_c2h4)
    x = {"C2H4": x_c2h4, "H2": 1.0 - x_c2h4 - xM}
    kin = {"C2H4": cm.Kinetics(k900, Ea, T_REF)}
    if xM > 0:
        x["C6H6"] = xM                    # transport properties of benzene stand in for the precursor
        kin["C6H6"] = cm.Kinetics(gamma * gp.mean_speed("C6H6", T) / 4.0, 0.0, T)
    return cm.Process(T=T, P=P_PROVO, x=x, kinetics=kin, delta_bl=3e-3, rho_pyc=RHO_PYC)


def beam_density(T_C: float, times_min, k900: float, Ea: float, eps_p: float, width: float = 200e-6,
                 x_c2h4: float = 0.521, spacing: float = SPACING, Nx: int = 20, Nz: int = 30,
                 return_model: bool = False, xM900: float = 0.0, EM: float = 0.0, grade: float = 200.0,
                 gamma: float = GAMMA_M, tau: float = 1.0):
    """Mean density (kg/m3) of a beam of the given width at the given times. tau divides the forest's
    diffusivity in both directions (bulk and Knudsen alike: waviness, bundling); 1 is the as-modeled forest."""
    f = forest(spacing=spacing, eps_p=eps_p)
    p = process(T_C, k900, Ea, x_c2h4, xM900, EM, gamma)
    g = c2.Geometry2D(kind="planar", H=BEAM_H, x_max=width / 2, side="open", Nx=Nx, Nz=Nz,
                      grade_z=grade, grade_x=grade)
    an = c2.Aniso(tau_z=tau, eps_p_z=eps_p, alpha_z=0.66, tau_x=tau, eps_p_x=max(eps_p, 0.0), alpha_x=0.66)
    m = c2.Model2D(f, p, g, an)
    t_end = max(times_min) * 60.0
    n_out = int(round(max(times_min))) + 1          # one output per minute
    t, R, nfev = m.run(t_end, n_out=n_out, rtol=1e-5, max_step=60.0)
    area = float(np.sum(m.vol))
    rho_mean = np.array([float(np.sum(m.density(Rk) * m.vol)) / area for Rk in R])
    out = np.interp(np.asarray(times_min, float) * 60.0, t, rho_mean)
    if return_model:
        return out, (m, t, R, rho_mean)
    return out


def fit_rows(rows: list[dict]) -> dict[float, list[tuple[float, float]]]:
    by_T: dict[float, list[tuple[float, float]]] = {}
    for r in rows:
        by_T.setdefault(float(r["temperature"]), []).append((float(r["time"]), float(r["density"])))
    return {T: sorted(v) for T, v in sorted(by_T.items())}


SCATTER = 100.0           # kg/m3, run-to-run scatter of neighboring conditions (one growth per condition)
PRECAP = {800.0: (25.0, 45.0, 70.0), 850.0: (10.0, 25.0), 900.0: (10.0,)}            # before the plateau
PLATEAU = {850.0: (45.0, 70.0, 150.0), 900.0: (25.0, 45.0, 70.0), 950.0: (10.0, 25.0, 45.0)}


def _job(args):
    T, times, kw = args
    return beam_density(T, times, **kw)


POOL = None


def pmap(jobs):
    """Run beam_density jobs on all CPUs (fork pool created on first use)."""
    global POOL
    if POOL is None:
        import multiprocessing as mp
        POOL = mp.get_context("fork").Pool(processes=min(4, mp.cpu_count()))
    return POOL.map(_job, jobs)


def residuals(theta4, data, sel, Nx, Nz, gamma=GAMMA_M):
    k900, Ea, xM900, EM = theta4
    jobs, pts_all = [], []
    for T, times in sel.items():
        pts = [p for p in data[T] if p[0] in times]
        pts_all.append(pts)
        jobs.append((T, [p[0] for p in pts], dict(k900=k900, Ea=Ea, eps_p=EPS_P, Nx=Nx, Nz=Nz, xM900=xM900, EM=EM, gamma=gamma)))
    res = []
    for pts, model in zip(pts_all, pmap(jobs)):
        res += [(mo - p[1]) / SCATTER for mo, p in zip(model, pts)]
    return np.array(res)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--max-nfev", type=int, default=25)
    ap.add_argument("--gamma", type=float, default=GAMMA_M, help="capping-precursor reaction probability")
    ap.add_argument("--mesh", type=int, nargs=2, default=None, metavar=("NX", "NZ"))
    ap.add_argument("--tag", default="", help="suffix for the output file names")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    Nx, Nz = a.mesh if a.mesh else ((12, 18) if a.quick else (24, 36))
    gam = a.gamma

    syp = read_csv(VD / "sypherd2019_infiltration_matrix.csv")
    snow = read_csv(VD / "snow2020_density_vs_beam_width.csv")
    fit = [r for r in syp if abs(float(r["h2_flow_sccm"]) - 311) < 1]
    data = fit_rows(fit)

    # ---- stage 1: bulk C2H4 kinetics from the points before the plateau (no capping precursor) ----
    nfev = a.max_nfev
    st1 = least_squares(lambda th: residuals((math.exp(th[0]), th[1] * 1e5, 0.0, 0.0), data, PRECAP, Nx, Nz, gam),
                        np.array([math.log(1.1e-6), 2.46]), bounds=([math.log(1e-8), 0.8], [math.log(1e-3), 4.5]),
                        diff_step=[0.03, 0.02], max_nfev=nfev)
    k900, Ea = math.exp(st1.x[0]), st1.x[1] * 1e5
    # ---- stage 2: capping-precursor level and temperature dependence from the plateaus -------------
    best = None
    for lx in np.log([3e-5, 1e-4, 3e-4, 1e-3, 3e-3]):
        for em in (2.5, 4.0, 5.5):
            r = residuals((k900, Ea, math.exp(lx), em * 1e5), data, PLATEAU, Nx, Nz, gam)
            if best is None or np.sum(r**2) < best[0]:
                best = (float(np.sum(r**2)), lx, em)
    st2 = least_squares(lambda th: residuals((k900, Ea, math.exp(th[0]), th[1] * 1e5), data, PLATEAU, Nx, Nz, gam),
                        np.array([best[1], best[2]]), bounds=([math.log(1e-7), 0.0], [math.log(1e-2), 9.0]),
                        diff_step=[0.03, 0.02], max_nfev=nfev)
    # ---- stage 3: all four together on all points ---------------------------------------------------
    st3 = least_squares(lambda th: residuals((math.exp(th[0]), th[1] * 1e5, math.exp(th[2]), th[3] * 1e5), data,
                                             {T: tuple(p[0] for p in pts) for T, pts in data.items()}, Nx, Nz, gam),
                        np.array([st1.x[0], st1.x[1], st2.x[0], st2.x[1]]),
                        bounds=([math.log(1e-8), 0.8, math.log(1e-7), 0.0], [math.log(1e-3), 4.5, math.log(1e-2), 9.0]),
                        diff_step=[0.03, 0.02, 0.03, 0.02], max_nfev=nfev)
    k900, Ea, xM900, EM = math.exp(st3.x[0]), st3.x[1] * 1e5, math.exp(st3.x[2]), st3.x[3] * 1e5
    eps_p = EPS_P
    J = st3.jac
    dof = max(1, len(st3.fun) - 4)
    s2 = float(np.sum(st3.fun**2) / dof)
    try:
        cov = np.linalg.inv(J.T @ J) * s2
        sd = np.sqrt(np.diag(cov))
    except np.linalg.LinAlgError:
        cov, sd = None, np.full(4, np.nan)
    stages = {"stage1_bulk": {"k900": math.exp(st1.x[0]), "Ea_kJ": st1.x[1] * 100, "rms": float(np.sqrt(np.mean(st1.fun**2))) * SCATTER},
              "stage2_cap": {"xM900": math.exp(st2.x[0]), "EM_kJ": st2.x[1] * 100, "rms": float(np.sqrt(np.mean(st2.fun**2))) * SCATTER},
              "stage3_joint_rms": float(np.sqrt(np.mean(st3.fun**2))) * SCATTER, "nfev": [int(st1.nfev), int(st2.nfev), int(st3.nfev)]}
    print(json.dumps(stages), flush=True)
    fit_table = []
    for T, pts in data.items():
        tm = [p[0] for p in pts]
        model = beam_density(T, tm, k900, Ea, eps_p, Nx=Nx, Nz=Nz, xM900=xM900, EM=EM, gamma=gam)
        for (tt, rho), mo in zip(pts, model):
            fit_table.append({"T_C": T, "t_min": tt, "rho_measured": rho, "rho_model": float(mo)})
    rms_fit = float(np.sqrt(np.mean([(r["rho_model"] - r["rho_measured"]) ** 2 for r in fit_table])))

    # ---- held out: widths 250 and 300 um (Snow), all three H2 flows ---------------------------------
    held = []
    for r in snow:
        w = float(r["beam_width"])
        T = float(r["temperature"]); tm = float(r["time"]); h2 = float(r["h2_flow_sccm"])
        x = 338.0 / (338.0 + h2)
        held.append({"width_um": w, "T_C": T, "t_min": tm, "h2_sccm": h2, "x_c2h4": x,
                     "rho_measured": float(r["density"])})
    keys = sorted({(h["width_um"], h["T_C"], h["h2_sccm"]) for h in held})
    jobs = []
    for key in keys:
        times = sorted({hh["t_min"] for hh in held if (hh["width_um"], hh["T_C"], hh["h2_sccm"]) == key})
        jobs.append((key[1], times, dict(k900=k900, Ea=Ea, eps_p=eps_p, width=key[0] * 1e-6, x_c2h4=338.0 / (338.0 + key[2]),
                                          Nx=Nx, Nz=Nz, xM900=xM900, EM=EM, gamma=gam)))
    cache = {key: dict(zip(j[1], vals)) for key, j, vals in zip(keys, jobs, pmap(jobs))}
    for h in held:
        h["rho_model"] = float(cache[(h["width_um"], h["T_C"], h["h2_sccm"])][h["t_min"]])

    # ---- mesh check at the optimum: 1.5x finer in both directions --------------------------------------
    mesh_rows = []
    fine = (int(round(1.5 * Nx)), int(round(1.5 * Nz)))
    mjobs = []
    for T, pts in data.items():
        for mesh in ((Nx, Nz), fine):
            mjobs.append((T, [p[0] for p in pts], dict(k900=k900, Ea=Ea, eps_p=eps_p, Nx=mesh[0], Nz=mesh[1], xM900=xM900, EM=EM, gamma=gam)))
    mres = pmap(mjobs)
    for i, T in enumerate(data):
        coarse, finer = np.asarray(mres[2 * i]), np.asarray(mres[2 * i + 1])
        mesh_rows.append({"T_C": T, "mesh": [Nx, Nz], "fine_mesh": list(fine), "rho_mesh": coarse.tolist(), "rho_fine": finer.tolist(),
                          "max_rel_diff": float(np.max(np.abs(coarse - finer) / finer))})

    def rms(sel):
        sel = list(sel)
        return float(np.sqrt(np.mean([(s["rho_model"] - s["rho_measured"]) ** 2 for s in sel]))) if sel else float("nan")

    def bias(sel):
        sel = list(sel)
        return float(np.mean([s["rho_model"] - s["rho_measured"] for s in sel])) if sel else float("nan")

    summary_held = {}
    for w in (200.0, 250.0, 300.0):
        for h2 in (311.0, 396.5, 492.4):
            sel = [h for h in held if h["width_um"] == w and abs(h["h2_sccm"] - h2) < 1]
            summary_held[f"w{int(w)}_h2_{h2}"] = {"n": len(sel), "rms": rms(sel), "bias": bias(sel)}
    # width trend: measured and model mean density ratio 300/200 over matching conditions
    ratios_meas, ratios_mod = [], []
    for h in held:
        if h["width_um"] != 300.0:
            continue
        mate = [g for g in held if g["width_um"] == 200.0 and g["T_C"] == h["T_C"] and g["t_min"] == h["t_min"] and g["h2_sccm"] == h["h2_sccm"]]
        if mate:
            ratios_meas.append(h["rho_measured"] / mate[0]["rho_measured"])
            ratios_mod.append(h["rho_model"] / mate[0]["rho_model"])

    # ---- radial coating rate at 900 C against Bowden 2023 and Roberts 2026 ---------------------------
    p900 = process(900.0, k900, Ea, x_c2h4=0.521)
    c = 0.521 * gp.concentration(p900.T, p900.P)
    v_model = gp.SPECIES["C2H4"].nC * k900 * c * cm.M_C / RHO_PYC        # m/s, at the outside gas
    rates = {"model_radial_nm_per_min_900C": v_model * 1e9 * 60,
             "bowden2023_radial_nm_per_min": (350 - 50) / 2 / (15.5 - 2),
             "roberts2026_radial_nm_per_min_0_30s": (22.6 - 7.5) / 2 / 0.5,
             "roberts2026_radial_nm_per_min_15_30s": (22.6 - 10.2) / 2 / 0.25}

    out = {
        "fit": {"k900_m_s": k900, "k900_sd_log": float(sd[0]), "Ea_kJ_mol": Ea / 1e3, "Ea_sd_kJ_mol": float(sd[1] * 100),
                "xM900": xM900, "xM900_sd_log": float(sd[2]), "EM_kJ_mol": EM / 1e3, "EM_sd_kJ_mol": float(sd[3] * 100),
                "eps_p_fixed": eps_p, "gamma_M_fixed": gam, "rms_kg_m3": rms_fit, "n_points": len(fit_table),
                "stages": stages, "cost": float(st3.cost), "status": int(st3.status),
                "fixed": {"P_Pa": P_PROVO, "rho_pyc": RHO_PYC, "H_m": BEAM_H, "d_out": D_OUT, "d_in": D_IN,
                          "spacing_m": SPACING, "arrangement": "random", "alpha": 0.66, "x_c2h4": 0.521, "mesh": [Nx, Nz]}},
        "fit_table": fit_table,
        "held_out": {"by_width_and_h2": summary_held,
                     "density_ratio_300_over_200_measured_mean": float(np.mean(ratios_meas)) if ratios_meas else None,
                     "density_ratio_300_over_200_model_mean": float(np.mean(ratios_mod)) if ratios_mod else None,
                     "n_pairs": len(ratios_meas), "rows": held},
        "radial_rate_900C": rates,
        "mesh_check": mesh_rows,
        "cpu_s": round(time.time() - t0, 1),
    }
    (a.out / f"calibrate_byu{a.tag}.json").write_text(json.dumps(out, indent=1))
    md = ["# Carbon kinetics calibrated on BYU beam densities (simulation)", "",
          f"Fit to {len(fit_table)} mean densities of 200 um beams (H2 311 sccm, 800-950 C): "
          f"C2H4 k_s(900 C) = {k900:.3g} m/s (log SD {sd[0]:.2f}), Ea = {Ea/1e3:.0f} +/- {sd[1]*100:.0f} kJ/mol; "
          f"capping precursor x_M(900 C) = {xM900:.3g} (log SD {sd[2]:.2f}), E_M = {EM/1e3:.0f} +/- {sd[3]*100:.0f} kJ/mol "
          f"(reaction probability {gam:g} and closure porosity {eps_p} fixed); RMS {rms_fit:.0f} kg/m3.", "",
          f"Stages: bulk only (pre-plateau points) k900 {stages['stage1_bulk']['k900']:.3g} m/s, Ea {stages['stage1_bulk']['Ea_kJ']:.0f} kJ/mol, "
          f"RMS {stages['stage1_bulk']['rms']:.0f}; precursor only (plateau points) x_M {stages['stage2_cap']['xM900']:.3g}, "
          f"E_M {stages['stage2_cap']['EM_kJ']:.0f} kJ/mol, RMS {stages['stage2_cap']['rms']:.0f}.", "",
          "| T (C) | t (min) | measured (kg/m3) | model (kg/m3) |", "|---|---|---|---|"]
    md += [f"| {r['T_C']:.0f} | {r['t_min']:.0f} | {r['rho_measured']:.0f} | {r['rho_model']:.0f} |" for r in fit_table]
    md += ["", "Held out (not used in the fit):", "", "| width (um) | H2 (sccm) | n | RMS (kg/m3) | bias (kg/m3) |", "|---|---|---|---|---|"]
    for k, v in summary_held.items():
        w, h2 = k.split("_h2_")
        md.append(f"| {w[1:]} | {h2} | {v['n']} | {v['rms']:.0f} | {v['bias']:+.0f} |")
    md += ["", f"Width trend, 300 um over 200 um mean density, {len(ratios_meas)} matched conditions: measured "
           f"{np.mean(ratios_meas):.2f}, model {np.mean(ratios_mod):.2f}." if ratios_meas else "",
           "", f"Radial coating rate at 900 C at the outside gas: model {rates['model_radial_nm_per_min_900C']:.1f} nm/min; "
           f"Bowden 2023 {rates['bowden2023_radial_nm_per_min']:.1f}; Roberts 2026 {rates['roberts2026_radial_nm_per_min_0_30s']:.1f} "
           f"(0-30 s) and {rates['roberts2026_radial_nm_per_min_15_30s']:.1f} (15-30 s).", "",
           "Mesh check at the optimum (" + ", ".join(f"{m['T_C']:.0f} C: {100 * m['max_rel_diff']:.2f} %" for m in mesh_rows)
           + f"; mesh {Nx}x{Nz} vs {fine[0]}x{fine[1]}, surface grading 200).", "",
           f"Run time {out['cpu_s']} s. Command: `python calibrate_byu.py --gamma {gam:g}" + (f" --tag {a.tag}" if a.tag else "") + "`."]
    (a.out / f"calibrate_byu{a.tag}.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main())
