#!/usr/bin/env python3
"""Option C: carbon on the tube wall and on the camera's flats, run by run, and what it does.

Inputs: out/along_<point>.csv (along_tube.py: 1D wall temperature and CRECK gas make-up along the whole tube) and, for
the flats, the inner-face temperature map of PR 89's 3D case c3_00 (../../sweep-c/out/3d/c3_00_*_window.npz), moved to
each point's set point with the 3D cases' trend.

Deposition kinetics (pyrolytic carbon, first order in each precursor, at the wall temperature, gas concentration at
the wall temperature), with each source's numbers as NOTES.md lists them:
- C2H4, C2H2, C6H6: Li et al. 2008 Table 1 (p. 1099), k = A exp(-Ea/RT) in m/s, fitted to Becker and Huettinger's
  CVD data at about 1000 C; times the hydrogen inhibition I = K / (K + c_H2/c_i) (Li and Deutschmann 2007 Eqs. 12-13);
- PAH (C10H8, CRECK's only PAH): Vignoles et al. 2004's lumped PAH constant (A = 7e7 m/s, Ea 230 kJ/mol, first
  order, no inhibition), a stretch: it was built for C14H10 from propane at 900 to 1200 C.
Two bounds: "high" is these constants as they are; "low" is one tenth of them, the factor that brings Li 2008 to
BYU's own measured carbon coating rates on nanotubes at 800 and 900 C (Fagergren 2018 pp. 29-30, see NOTES.md).

Then: thickness and mass per run, the transmission of the two flats against run count (thin absorbing film on quartz,
normal incidence), the runs until PR 87's 10 % trigger (and a 50 % one), the tube's inner emissivity rising and what
that does to the gas at the coupon (1D model with the inner emissivity changed), the carbon taken out of the gas, a
bake schedule and its time cost, and the drift the twin should carry between bakes.

    python options/transient-c/deposition/deposition.py      # writes out/deposition.json, out/twin_fouling.json, CSVs
"""
from __future__ import annotations

import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")          # one BLAS thread: the runner is shared with the transients

import inspect
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TC = HERE.parent
OPT = TC.parent
for p in (str(OPT / "sweep-c"), str(TC)):
    if p not in sys.path:
        sys.path.insert(0, p)
import common as C  # noqa: E402
import c_gas1d as G1  # noqa: E402
import cases as K  # noqa: E402

OUT = HERE / "out"
R = 8.314462618
M_C = 12.011e-3                     # kg/mol
RHO_PYC = 1800.0                    # kg/m3, deposited carbon (Snow 2020 p. 11; BYU's own assumption)
RUN_GROWTH_MIN = K.TIMING_MIN["grow"]   # minutes of carbon-bearing gas per run (pre-growth gas has no carbon)
LOW_FACTOR = 0.1                    # BYU-anchored bound (Fagergren 2018 against Li 2008; NOTES.md)
BOUNDS = (("high", 1.0), ("mid", LOW_FACTOR ** 0.5), ("low", LOW_FACTOR))   # mid: the log-uniform prior's median

# (A m/s, Ea J/mol, inhibition K or None, carbon atoms); Li 2008 Table 1, Li 2007 Eqs. 12-13, Vignoles 2004
ROUTES = {
    "C2H4": (72.4, 155.0e3, 1.104, 2),
    "C2H2": (13.5, 126.0e3, 3.269, 2),
    "C6H6": (4.71e5, 217.0e3, 0.5887, 6),
    "C10H8": (7.0e7, 230.0e3, None, 10),
}

# optics: blue backlight (imaging-and-fouling.md); 460 nm assumed
LAMBDA_NM = 460.0
N_QUARTZ = 1.465                    # fused silica near 460 nm (Malitson 1965)
FILMS = {"soot-like 1.95+0.79i": complex(1.95, 0.79),     # Bond and Bergstrom 2006, 550 nm (recalled)
         "graphite-like 2.62+1.32i": complex(2.62, 1.32)}  # Djurisic and Li 1999, ordinary ray at 460 nm
TRIGGERS = (0.90, 0.50)             # backlight gray level through both flats, as a share of the clean value

# the slot's footprint on the flat (params.yaml: 24 x 16 mm, centered at z = -4 mm)
SLOT_X, SLOT_Z = (-12.0, 12.0), (-12.0, 4.0)

# bake (burn-out) recipe, agent-proposed after imaging-and-fouling.md and the precedents in NOTES.md
TUBE_VOL_L = 1.91                   # 44 mm bore x 1,240 mm, plus the square section's corners
PURGE_VOLUMES = 6                   # imaging-and-fouling.md: six tube volumes of argon before and after air
AR_SLM = 1.0                        # argon controller, assumed 1 slm like the 1 slm ethylene controller (PR 89)
BAKE_C = 800.0                      # imaging-and-fouling.md
AIR_MIN = 10.0
RAMP_C_PER_MIN = K.HEAT_RAMP_C_PER_MIN
COOL_C_PER_MIN = 10.0               # assumed natural cooling near 800 C with the furnace closed

# coupon drift from the flats' film: the 3D model treats quartz as opaque, but clean quartz passes the coupon's short-wave
# radiation (about 0.2 to 3.5 um) out through the slots. A film on the flats blocks part of it.
F_SLOT = 0.0245                     # view factor, coupon top face to one slot's footprint above the coupon's plane
TAU_QUARTZ = 0.90                   # 3 mm fused quartz, 0.3 to 2.5 um, ignoring the OH band near 2.7 um
BAND_UM = (0.2, 3.5)
T_COUPON_K = 1010.0

# upper-bound case: catalyst carried onto the wall (a flake of forest with its iron landing in the hot zone, or iron
# rubbed onto a flat), which then grows nanotubes there in later runs as the coupon does
CAT_AREA_CM2 = 1.0                  # assumed area of catalyst-bearing debris per incident
RHO_FOREST_G_CM3 = 0.022            # as-grown forest, BYU (Fagergren 2018 Table 4.1, p. 41: 22.0 kg/m3 at the low end)
H_FOREST_UM = 450.0                 # about the tallest dry terminal height at the four points (profile/out, PR 89)

# carbon oxidation in O2 (Smith 1982 Fig. 9, p. 1056): intrinsic rate per area, impure carbons, P_O2 = 1 atm
SMITH_A_G_CM2_S = 305.0
SMITH_E_J = 42.8e3 * 4.184
O2_AIR = 0.21


def k_route(name: str, T: np.ndarray) -> np.ndarray:
    A, Ea, _, _ = ROUTES[name]
    return A * np.exp(-Ea / (R * T))


def carbon_flux(T_K: np.ndarray, X: dict) -> dict:
    """mol C / m2 / s by route at wall temperature T_K, mole fractions X (arrays)."""
    c_tot = C.P_ATM / (R * T_K)
    out = {}
    for s, (A, Ea, Kh, nC) in ROUTES.items():
        ci = X[s] * c_tot
        inh = 1.0 if Kh is None else Kh / (Kh + X["H2"] / np.maximum(X[s], 1e-30))
        out[s] = nC * k_route(s, T_K) * ci * inh
    return out


def nm_per_run(flux_molC: np.ndarray) -> np.ndarray:
    return flux_molC * M_C / RHO_PYC * RUN_GROWTH_MIN * 60.0 * 1e9


def load_along(point: str) -> dict:
    p = OUT / f"along_{point}.csv"
    a = np.genfromtxt(p, delimiter=",", names=True)
    return {n: a[n] for n in a.dtype.names}


def film_T(d_nm, N: complex, lam_nm: float = LAMBDA_NM, n0: float = N_QUARTZ, n2: float = 1.0):
    """Transmittance of quartz | absorbing film d | gas, normal incidence, relative to the bare quartz | gas face."""
    d = np.asarray(d_nm, float)
    r01, t01 = (n0 - N) / (n0 + N), 2 * n0 / (n0 + N)
    r12, t12 = (N - n2) / (N + n2), 2 * N / (N + n2)
    delta = 2 * np.pi * N * d / lam_nm
    t = t01 * t12 * np.exp(1j * delta) / (1 + r01 * r12 * np.exp(2j * delta))
    T = (n2 / n0) * np.abs(t) ** 2
    T0 = (n2 / n0) * abs(2 * n0 / (n0 + n2)) ** 2
    return T / T0


def thickness_for(T_target_two: float, N: complex) -> float:
    """Film thickness on each flat (nm) at which the two flats together pass T_target_two of the clean light."""
    d = np.linspace(0, 400, 40001)
    T2 = film_T(d, N) ** 2
    i = int(np.argmax(T2 <= T_target_two))
    return float(d[i]) if T2[i] <= T_target_two else float("nan")


def flats_map(Tf_C: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Inner-face temperature map (x mm, z mm, T K) of a flat at set point Tf_C.

    c3_00's map (Tf 750 C), moved by the 3D cases' trend of the slot center's inner face with the set point
    (c3_01, c3_00, c3_02 at 700, 750, 800 C: 599.2, 640.6, 681.7 C, recipe A's flow)."""
    z = np.load(next((OPT / "sweep-c" / "out" / "3d").glob("c3_00_*_window.npz")))
    a = z["inner"]
    tf = np.array([700.0, 750.0, 800.0])
    ts = np.array([599.2, 640.6, 681.7])
    shift = np.interp(Tf_C, tf, ts, left=None, right=None) - 640.6
    if Tf_C < 700 or Tf_C > 800:
        shift = np.polyval(np.polyfit(tf, ts, 1), Tf_C) - 640.6
    return a[:, 0] * 1e3, a[:, 1] * 1e3, a[:, 2] + shift


def solve_inner_eps(eps_inner: float, *args, **kw):
    """c_gas1d.solve with the tube's inner (bore) emissivity set apart from the outer one (a carbon film darkens only
    the bore). Built from c_gas1d.solve's own source with the one assignment changed, so the model is otherwise the same."""
    src = inspect.getsource(G1.solve)
    assert "eps_i = EPS_Q" in src
    src = src.replace("def solve(", "def _solve_eps(").replace("eps_i = EPS_Q", "eps_i = EPS_INNER")
    ns = dict(vars(G1))
    ns["EPS_INNER"] = eps_inner
    exec(compile(src, G1.__file__ + " (solve, inner emissivity)", "exec"), ns)
    return ns["_solve_eps"](*args, **kw)


def planck(lam_um, T):
    lam = np.asarray(lam_um) * 1e-6
    return 1.0 / (lam ** 5 * (np.exp(1.438777e-2 / (lam * T)) - 1.0))


def band_fraction(T, lo=BAND_UM[0], hi=BAND_UM[1]):
    lam = np.linspace(0.05, 200.0, 400000)
    B = planck(lam, T)
    m = (lam >= lo) & (lam <= hi)
    return float(np.trapezoid(B[m], lam[m]) / np.trapezoid(B, lam))


def band_loss(d_nm, N: complex, T=T_COUPON_K):
    """Planck-weighted (at the coupon's temperature) loss of transmission of one film over the quartz's clear band,
    with the film's N held at its 460 nm value (a simplification; NOTES.md)."""
    lam = np.linspace(BAND_UM[0], BAND_UM[1], 400)
    B = planck(lam, T)
    Tl = np.array([film_T(d_nm, N, lam_nm=l * 1e3) for l in lam])
    return float(np.trapezoid(B * (1.0 - Tl), lam) / np.trapezoid(B, lam))


def coupon_drift_max_K(T=T_COUPON_K) -> float:
    """Upper estimate of how much warmer the coupon gets once the flats pass no short-wave light at all: the loss
    2 F_s tau f_band sigma T^4 (per unit emissivity and area) over a conductance of 8 sigma T^3 (two faces)."""
    return 2 * F_SLOT * TAU_QUARTZ * band_fraction(T) * T / 8.0


def smith_rate_g_cm2_s(T_C: float, o2: float = O2_AIR, order: float = 1.0) -> float:
    T = T_C + 273.15
    return SMITH_A_G_CM2_S * np.exp(-SMITH_E_J / (R * T)) * o2 ** order


def main() -> int:
    res, twin = {}, {}
    Di = 44e-3
    feed_scale = {}
    for name, pt in K.POINTS.items():
        A = load_along(name)
        x, Tw = A["x_mm"], A["wall_C"] + 273.15
        X = {s: A[f"X_{s}"] for s in ("H2",) + tuple(ROUTES)}
        fl = carbon_flux(Tw, X)
        tot = sum(fl.values())
        hi = nm_per_run(tot)                                  # nm per run, high bound
        share = {s: float(np.sum(fl[s] * 1.0) / np.sum(tot)) for s in fl}
        ring_area = np.pi * Di * 5e-3                          # m2 per 5 mm ring
        mass_hi_mg = float(np.sum(tot) * ring_area * M_C * RUN_GROWTH_MIN * 60 * 1e6)
        ipk = int(np.argmax(hi))
        # flats: gas at the coupon's ring, temperatures from the 3D map
        i0 = int(np.argmin(np.abs(x - 0.0)))
        xf, zf, Tf_map = flats_map(pt["Tf_C"])
        Xf = {s: np.full(Tf_map.shape, X[s][i0]) for s in X}
        ff = nm_per_run(sum(carbon_flux(Tf_map, Xf).values()))
        in_slot = (xf >= SLOT_X[0]) & (xf <= SLOT_X[1]) & (zf >= SLOT_Z[0]) & (zf <= SLOT_Z[1])
        flat_slot_mean, flat_slot_max = float(ff[in_slot].mean()), float(ff[in_slot].max())
        flat_all_mean = float(ff.mean())
        # feed carbon per run (mol C): C2H4 sccm x 2 C
        q_c2h4 = pt["growth_sccm"]["C2H4"]
        molC_feed = q_c2h4 * 1e-3 / 22.414 * 2 * RUN_GROWTH_MIN
        # optics
        optics = {}
        for fname, N in FILMS.items():
            o = {}
            for trig in TRIGGERS:
                d_star = thickness_for(trig, N)
                o[f"per_flat_nm_at_{int(round(100 * (1 - trig)))}pct_drop"] = d_star
                for bound, fac in BOUNDS:
                    rate = fac * flat_slot_mean
                    # the area-mean transmission through the slot (thickness varies over it)
                    n_runs = np.arange(1, 2001)
                    Tm = np.array([np.mean(film_T(fac * ff[in_slot] * n, N) ** 2) for n in n_runs[:400]])
                    k = int(np.argmax(Tm <= trig)) if np.any(Tm <= trig) else None
                    o[f"runs_to_{int(round(100 * (1 - trig)))}pct_drop_{bound}"] = (k + 1) if k is not None else ">400"
            optics[fname] = o
        # transmission against run count for the figure (center film model = soot-like)
        curves = {}
        for fname, N in FILMS.items():
            for bound, fac in BOUNDS:
                n_runs = np.arange(0, 121)
                curves[f"{fname}|{bound}"] = [float(np.mean(film_T(fac * ff[in_slot] * n, N) ** 2)) for n in n_runs]
        res[name] = dict(
            Q_sccm=pt["Q_sccm"], Tf_C=pt["Tf_C"], Tp_C=pt["Tp_C"], why=pt["why"],
            wall_peak_nm_per_run_high=float(hi[ipk]), wall_peak_nm_per_run_low=float(LOW_FACTOR * hi[ipk]),
            wall_peak_x_mm=float(x[ipk]), wall_peak_wall_C=float(Tw[ipk] - 273.15),
            wall_nm_per_run_at_coupon_high=float(np.interp(0.0, x, hi)),
            hot_length_mm_above_half_peak=float(5.0 * np.sum(hi >= 0.5 * hi[ipk])),
            mass_per_run_mg_high=mass_hi_mg, mass_per_run_mg_low=LOW_FACTOR * mass_hi_mg,
            mass_100_runs_mg_high=100 * mass_hi_mg, mass_100_runs_mg_low=100 * LOW_FACTOR * mass_hi_mg,
            wall_peak_100_runs_nm_high=100 * float(hi[ipk]), wall_peak_100_runs_nm_low=100 * LOW_FACTOR * float(hi[ipk]),
            route_share=share,
            flats_slot_mean_nm_per_run_high=flat_slot_mean, flats_slot_mean_nm_per_run_low=LOW_FACTOR * flat_slot_mean,
            flats_slot_max_nm_per_run_high=flat_slot_max, flats_whole_mean_nm_per_run_high=flat_all_mean,
            flats_slot_inner_C_mean=float(Tf_map[in_slot].mean() - 273.15),
            flats_vs_wall_peak=float(flat_slot_mean / hi[ipk]),
            carbon_fed_per_run_g=molC_feed * 12.011, carbon_deposited_share_of_feed_high=float(
                mass_hi_mg * 1e-3 / (molC_feed * 12.011)),
            optics=optics)
        res[name]["_curves"] = curves
        np.savetxt(OUT / f"deposition_{name}.csv",
                   np.column_stack([x, Tw - 273.15, hi, LOW_FACTOR * hi] + [nm_per_run(fl[s]) for s in ROUTES]),
                   delimiter=",", fmt="%.6g", comments="",
                   header="x_mm,wall_C,nm_per_run_high,nm_per_run_low," + ",".join(f"nm_per_run_high_{s}" for s in ROUTES))
        print(f"{name:8s} wall peak {hi[ipk]:6.2f} nm/run at x = {x[ipk]:+.0f} mm ({Tw[ipk]-273.15:.0f} C), "
              f"mass {mass_hi_mg:5.2f} mg/run; flats (slot) {flat_slot_mean:5.2f} nm/run at {Tf_map[in_slot].mean()-273.15:.0f} C; "
              f"routes {', '.join(f'{k} {100*v:.1f} %' for k, v in share.items())}", flush=True)
        print("          ", json.dumps(optics), flush=True)

    # emissivity: the bore darkening from 0.75 (clean quartz, the model's) to 0.85 and 0.95
    emis = {}
    for name, pt in K.POINTS.items():
        Xm = C.mixture(K.R_A, 0.0, "Ar", 0.0)
        rows = {}
        for e in (G1.EPS_Q, 0.85, 0.95):
            r = solve_inner_eps(e, pt["Tp_C"], pt["Tf_C"], gas=Xm, sccm=pt["Q_sccm"])
            xx = r["x_mm"]
            t = 0.5 * (r["t_edge"][:-1] + r["t_edge"][1:])
            up = xx < 0
            rows[f"{e:.2f}"] = dict(gas_C_at_coupon=float(np.interp(0.0, r["edges_mm"], r["Tg_edge"]) - 273.15),
                                    wall_C_at_coupon=float(np.interp(0.0, xx, r["Tw"]) - 273.15),
                                    time_above_700C_before_coupon_s=float(r["dt"][(r["Tg"] > 973.15) & up].sum()),
                                    seal_outlet_C=float(r["Tw"][-1] - 273.15), seal_inlet_C=float(r["Tw"][0] - 273.15))
        base = rows[f"{G1.EPS_Q:.2f}"]
        fit = json.loads((OPT / "sweep-c" / "out" / "coupon_fits.json").read_text())
        fo = fit["fits"]["offset_K"]
        bg = fo["beta"][fo["features"].index("g")]
        for k, v in rows.items():
            v["coupon_change_K_gas_side"] = float(bg * (v["gas_C_at_coupon"] - base["gas_C_at_coupon"]))
        emis[name] = rows
        print(name, "emissivity", json.dumps({k: {kk: round(vv, 2) for kk, vv in v.items()} for k, v in rows.items()}))

    # bake: time per bake and the oxidation check
    purge_min = PURGE_VOLUMES * TUBE_VOL_L / AR_SLM
    bake_steps = dict(argon_purge_before_air_min=purge_min, ramp_to_bake_min=None, dry_air_min=AIR_MIN,
                      argon_purge_after_air_min=purge_min, cool_back_min=None)
    ox = {}
    for Tb in (750.0, 800.0, 850.0):
        rr = smith_rate_g_cm2_s(Tb)
        nm_per_min = rr / (RHO_PYC * 1e-3) * 1e7 * 60
        ox[f"{Tb:.0f}C"] = dict(rate_g_cm2_s=rr, nm_per_min_smith=nm_per_min, nm_per_min_10x_slower=nm_per_min / 10,
                                nm_per_min_100x_slower=nm_per_min / 100,
                                nm_removed_10min_smith=10 * nm_per_min, nm_removed_10min_100x_slower=0.1 * nm_per_min)
    sched = {}
    for name, pt in K.POINTS.items():
        ramp = max(0.0, BAKE_C - pt["Tf_C"]) / RAMP_C_PER_MIN
        cool = max(0.0, BAKE_C - pt["Tf_C"]) / COOL_C_PER_MIN
        total = 2 * purge_min + ramp + AIR_MIN + cool
        o = res[name]["optics"]["soot-like 1.95+0.79i"]
        og = res[name]["optics"]["graphite-like 2.62+1.32i"]
        n_hi = min(int(o["runs_to_10pct_drop_high"]) if o["runs_to_10pct_drop_high"] != ">400" else 400,
                   int(og["runs_to_10pct_drop_high"]) if og["runs_to_10pct_drop_high"] != ">400" else 400)
        n_lo = min(int(o["runs_to_10pct_drop_low"]) if o["runs_to_10pct_drop_low"] != ">400" else 400,
                   int(og["runs_to_10pct_drop_low"]) if og["runs_to_10pct_drop_low"] != ">400" else 400)
        wall_at_trigger_hi = n_hi * res[name]["wall_peak_nm_per_run_high"]
        wall_at_trigger_lo = n_lo * res[name]["wall_peak_nm_per_run_low"]
        sched[name] = dict(bake_total_min=total, ramp_min=ramp, cool_min=cool, purge_min_each=purge_min,
                           runs_between_bakes_high=n_hi, runs_between_bakes_low=n_lo,
                           minutes_per_run_high=total / n_hi, minutes_per_run_low=total / n_lo,
                           wall_peak_nm_at_bake_high=wall_at_trigger_hi, wall_peak_nm_at_bake_low=wall_at_trigger_lo,
                           air_min_needed_at_800C_10x_slower=wall_at_trigger_hi / ox["800C"]["nm_per_min_10x_slower"])
        print(name, "bake", json.dumps({k: (round(v, 2) if isinstance(v, float) else v) for k, v in sched[name].items()}))
    # coupon drift from the flats' film, and the transmission table for the twin
    dmax = coupon_drift_max_K()
    fb = band_fraction(T_COUPON_K)
    d_tab = [0, 0.5, 1, 1.5, 2, 3, 4, 5, 7, 10, 15, 20, 30, 50, 75, 100, 150, 200]
    trans_tab = {f: [[d, float(film_T(d, N) ** 2), float(1 - (1 - band_loss(d, N)) ** 2)] for d in d_tab]
                 for f, N in FILMS.items()}
    drift = {}
    for f, N in FILMS.items():
        drift[f] = {}
        for trig in TRIGGERS:
            d_star = thickness_for(trig, N)
            two = 1 - (1 - band_loss(d_star, N)) ** 2           # both slots' share of the band blocked (each slot one film)
            drift[f][f"at_{int(round(100 * (1 - trig)))}pct_drop"] = dict(per_flat_nm=d_star, band_blocked_share=two,
                                                                          coupon_warmer_K=dmax * two)
    # bake variants (minutes): PR 87's recipe, and a faster one at the set point with 2 slm argon
    variants = {}
    for vname, (T_b, slm, air) in {"PR 87: 800 C, 10 min air, argon 1 slm": (800.0, 1.0, AIR_MIN),
                                    "proposed: 850 C, 10 min air, argon 2 slm": (850.0, 2.0, AIR_MIN),
                                    "fast: set point, 5 min air, argon 2 slm": (None, 2.0, 5.0)}.items():
        variants[vname] = {}
        for name, pt in K.POINTS.items():
            Tb = pt["Tf_C"] if T_b is None else T_b
            ramp = max(0.0, Tb - pt["Tf_C"]) / RAMP_C_PER_MIN
            cool = max(0.0, Tb - pt["Tf_C"]) / COOL_C_PER_MIN
            purge = PURGE_VOLUMES * TUBE_VOL_L / slm
            variants[vname][name] = dict(bake_C=Tb, total_min=2 * purge + ramp + air + cool, purge_min_each=purge,
                                         ramp_min=ramp, cool_min=cool, air_min=air)
    # how long air takes to clear the flats (at the 50 % trigger) and the wall's peak (at the bake interval), at the
    # bake temperature: the flats sit below the furnace at the slots (3D trend), the wall's peak about 5 K below it
    clear = {}
    for Tb in (750.0, 800.0, 850.0):
        xf, zf, Tmap = flats_map(Tb)
        ins = (xf >= SLOT_X[0]) & (xf <= SLOT_X[1]) & (zf >= SLOT_Z[0]) & (zf <= SLOT_Z[1])
        T_fl = float(Tmap[ins].mean() - 273.15)
        r_fl = smith_rate_g_cm2_s(T_fl) / (RHO_PYC * 1e-3) * 1e7 * 60       # nm per min, Smith's line
        r_w = smith_rate_g_cm2_s(Tb - 5.0) / (RHO_PYC * 1e-3) * 1e7 * 60
        d_fl = max(thickness_for(0.5, N) for N in FILMS.values())           # thickest film at the 50 % trigger
        clear[f"{Tb:.0f}C"] = dict(flats_slot_C=T_fl, flats_nm_per_min_smith=r_fl, wall_nm_per_min_smith=r_w,
                                   flats_film_nm=d_fl,
                                   minutes_flats={f"{f}x_slower": d_fl / (r_fl / f) for f in (1, 10, 100)},
                                   minutes_wall_30nm={f"{f}x_slower": 30.0 / (r_w / f) for f in (1, 10, 100)})
    plan = {}
    for name in K.POINTS:
        rows = {}
        for trig in TRIGGERS:
            tk = f"{int(round(100 * (1 - trig)))}pct_drop"
            for bound, _ in BOUNDS:
                ns = []
                for f in FILMS:
                    v = res[name]["optics"][f][f"runs_to_{tk}_{bound}"]
                    ns.append(400 if v == ">400" else int(v))
                n = min(ns)
                rows[f"{tk}|{bound}"] = dict(runs_between_bakes=n, **{
                    f"min_per_run[{vn}]": variants[vn][name]["total_min"] / n for vn in variants})
        plan[name] = rows
    twin = dict(
        what="Option C fouling of the tube and the camera's flats, for the twin (issue 84, transient-c/deposition)",
        status="SIMULATED, agent-proposed, nothing measured",
        rate_prior="log-uniform between the low and high bounds (factor 10), the same factor at every point; mid is its median",
        per_point={n: dict(Q_sccm=r["Q_sccm"], Tf_C=r["Tf_C"], Tp_C=r["Tp_C"],
                           flats_nm_per_run=dict(low=r["flats_slot_mean_nm_per_run_low"],
                                                 mid=LOW_FACTOR ** 0.5 * r["flats_slot_mean_nm_per_run_high"],
                                                 high=r["flats_slot_mean_nm_per_run_high"]),
                           wall_peak_nm_per_run=dict(low=r["wall_peak_nm_per_run_low"], high=r["wall_peak_nm_per_run_high"],
                                                     x_mm=r["wall_peak_x_mm"]),
                           mass_mg_per_run=dict(low=r["mass_per_run_mg_low"], high=r["mass_per_run_mg_high"]),
                           carbon_taken_from_feed_ppm_high=1e6 * r["carbon_deposited_share_of_feed_high"])
                   for n, r in res.items()},
        transmission_table=dict(columns=["per_flat_nm", "backlight_through_both_flats_rel", "coupon_band_blocked_share"],
                                lambda_nm=LAMBDA_NM, films=trans_tab),
        coupon_drift=dict(max_K_if_flats_opaque=dmax, band_fraction=fb,
                          note="coupon warmer = max_K x band_blocked_share; at the bake triggers below", at_triggers=drift,
                          tube_wall_darkening_1D="gas at the coupon +0.1 K or less and wall +0.2 K or less for inner "
                                                 "emissivity 0.75 to 0.95 (emissivity block)"),
        bake_clear_minutes=clear,

        bake=dict(trigger="backlight gray level through the empty section, before each insert",
                  recommended_trigger_drop=0.5, pr87_trigger_drop=0.1, variants=variants, runs_and_cost=plan,
                  end_rule="end the air step when the backlight is back within 2 % of its clean value, capped at 30 min",
                  after_bake="argon purge, then the pre-growth gas at temperature before the next run; carry runs-since-bake "
                             "as a covariate (first-run effects after a bake are reported but not quantified here)"))
    (OUT / "twin_fouling.json").write_text(json.dumps(twin, indent=1, default=float) + "\n")
    print("coupon drift max", round(dmax, 2), "K; band fraction", round(fb, 3))
    print(json.dumps(drift, indent=None, default=float))
    print(json.dumps(plan["center"], default=float))
    print(json.dumps(clear, default=float))
    cat = dict(area_cm2=CAT_AREA_CM2, forest_density_g_cm3=RHO_FOREST_G_CM3, height_um=H_FOREST_UM,
               mg_per_incident_per_run=CAT_AREA_CM2 * RHO_FOREST_G_CM3 * H_FOREST_UM * 1e-4 * 1e3,
               vs_pyrolytic_mg_per_run_center=dict(high=res["center"]["mass_per_run_mg_high"],
                                                  low=res["center"]["mass_per_run_mg_low"]),
               note="iron is not removed by an air bake; on a flat it regrows a forest in the camera's view every run "
                    "until the tube is cleaned wet or swapped")
    print("catalyst upper bound", json.dumps(cat, default=float))
    twin["catalyst_upper_bound"] = cat
    (OUT / "twin_fouling.json").write_text(json.dumps(twin, indent=1, default=float) + "\n")
    out = dict(points=res, emissivity=emis, oxidation=ox, bake_clear=clear, catalyst_upper_bound=cat, bake=sched,
               bake_steps=bake_steps,
               bake_variants=variants,
               bake_plan=plan, coupon_drift=twin["coupon_drift"],
               constants=dict(routes={k: dict(A_m_s=v[0], Ea_kJ_mol=v[1] / 1e3, K_inhibition=v[2], carbon_atoms=v[3])
                                      for k, v in ROUTES.items()}, rho_pyc_kg_m3=RHO_PYC, run_growth_min=RUN_GROWTH_MIN,
                              low_factor=LOW_FACTOR, lambda_nm=LAMBDA_NM, n_quartz=N_QUARTZ,
                              films={k: [v.real, v.imag] for k, v in FILMS.items()}, triggers=TRIGGERS,
                              tube_volume_L=TUBE_VOL_L, purge_volumes=PURGE_VOLUMES, argon_slm=AR_SLM, bake_C=BAKE_C,
                              air_min=AIR_MIN, cool_C_per_min=COOL_C_PER_MIN,
                              smith=dict(A_g_cm2_s=SMITH_A_G_CM2_S, E_kcal_mol=42.8, o2_air=O2_AIR)))
    curves = {k: v.pop("_curves") for k, v in res.items()}
    (OUT / "deposition.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    (OUT / "transmission_curves.json").write_text(json.dumps(curves) + "\n")
    print("wrote out/deposition.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
