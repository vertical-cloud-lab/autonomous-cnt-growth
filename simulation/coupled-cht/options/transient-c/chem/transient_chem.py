#!/usr/bin/env python3
"""Option C, time-dependent gas chemistry: the species reaching the catalyst (x = 0) against time after the growth gas
is switched on, at the four points of ../cases.py (issue 84, part 2).

What happens physically. The mass flow controllers switch from the pre-growth gas (argon where the ethylene will be,
the same H2 and the same total flow) to the growth gas. The new gas runs down the 1/4 in. feed line, enters the 44 mm
quartz tube at x = -800 mm, crosses about 0.6 m of tube near room temperature at under 2 cm/s, heats in the growth
furnace and reaches the coupon at x = 0. On the way its front smears out (axial dispersion), and in the hot part the
ethylene starts to break down. So the catalyst first sees nothing new, then a rising mixture of the two gases whose
chemistry is that of a partly diluted feed, and only later the steady growth gas.

Model, in three pieces:

1. Transport (no chemistry): the tube is a chain of stirred tanks in series whose residence times and axial
   dispersion follow the 1D tube model's gas (../c_gas1d.py at the point's flow and set points). Each tank is as long
   as the Taylor-Aris dispersion asks for: a tank of residence tau has variance tau^2, a stretch of laminar flow has
   variance 2 D_eff dx / u^3 (Levenspiel's open-open dispersion model), so a tank ends where its tau^2 reaches the
   variance of the rings it holds; D_eff = D_m + u^2 R^2 / (48 D_m) (Taylor 1953, Aris 1956) with D_m the
   mixture-averaged diffusivity of C2H4 in the growth gas (Cantera, CRECK transport) at the local gas temperature.
   Upstream: the feed line from the mass flow controllers (a pure delay plus its own Taylor-Aris spread), and an
   optional well-mixed volume where the 1/4 in. jet enters the 44 mm tube (a sensitivity case).
2. Chemistry: the gas entering the tube at time t is a mixture, a fraction f of growth gas and 1 - f of pre-growth
   gas. Each mixture is marched through the steady 1D thermal history with CRECK (../sweep-c/run1d.py's plug-flow
   march, the one PR 89 used), giving the species at the coupon for f on a grid; the species at the catalyst at time
   t are those of the f that the transport chain delivers at x = 0 at t ("mix, then react"). This holds when the
   hot, reacting part of the path (1 to 3 s at the center and the high-flow corners) is short against the width of
   the front (tens of seconds), so each parcel's f barely changes while it reacts; check_split() tests it against a
   chain of reacting tanks (Cantera reactors with operator splitting) at the center.
3. Water fed with the growth gas: the same transport, plus the time the walls take to wet up. Water adsorbs on the
   stainless feed line and on the cold quartz inlet until each wall holds what its isotherm asks for at the feed's
   water; a Freundlich isotherm, q = q1 (c / 1 ppm)^(1/n), is calibrated on the one published breakthrough found for
   electropolished 316L tubing (US 5,479,727, Example 3: 12 m of 1/4 in. tubing, 950 ppb in N2 at 500 sccm, front at
   the outlet after 7.5 min), with 1/n from 0.3 to 0.6 as the range (Freundlich fits best for water on stainless
   steel: Sefa, Setina and Erjavec, Mater. Tehnol. 48, 119 (2014)). DEC-303 makes the water from O2 instead (1 % O2
   in Ar, burned with the H2 in the hot gas): o2_conversion() and run_o2() follow that path, with no wall uptake.

    python transient_chem.py center [--style argon|byu] [--mix 0.088]   # one point (also low, high725, high775)
    python transient_chem.py check_recipe_a   # this path against PR 89's recipe A
    python transient_chem.py check_split      # the reacting-tank check at the center
    python transient_chem.py water            # water fed as water at the center, 50/100/200 ppm, with wall uptake
    python transient_chem.py o2               # water made from O2 (DEC-303) at the center; conversion at all points
    python transient_chem.py strat            # density contrast and gravity-current speeds at the switch
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
import warnings
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent                     # transient-c/chem
TC = HERE.parent                                           # transient-c
OPT = TC.parent                                            # options
SWEEP = OPT / "sweep-c"
for p in (str(TC), str(SWEEP), str(OPT), str(OPT.parent), str(OPT.parent / "cht")):
    if p not in sys.path:
        sys.path.insert(0, p)
import cases as K  # noqa: E402
import common as C  # noqa: E402
import c_gas1d as G1  # noqa: E402
import run1d as R1  # noqa: E402

warnings.filterwarnings("ignore")
OUT = HERE / "out"
P = C.P_ATM
T0 = 273.15                     # sccm reference (0 C, 1 atm), the repo's convention
R_GAS = 8.314462618
RI = G1.OC["tube"]["id"] / 2e3  # 0.022 m
VM = R_GAS * T0 / P             # m3/mol at the sccm reference

# feed line from the mass flow controller manifold to the tube's inlet coupling (agent-assumed: nothing in the
# repo fixes it): 2.0 m of 1/4 in. OD x 0.035 in. wall electropolished 316L (ID 4.57 mm), at room temperature
LINE_L, LINE_ID = 2.0, 4.572e-3
# extra wetted stainless area in the controllers, valves and fittings (agent-assumed)
LINE_EXTRA_AREA = 100e-4         # m2
# where the 1/4 in. jet enters the 44 mm tube: well-mixed length for the sensitivity case (two tube diameters)
MIX_L_SENS = 2 * 2 * RI
F_GRID = np.array([0.0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 1.0])
GROUPS = dict(C2H4=("C2H4",), C2H2=("C2H2",), CH4=("CH4",), ACT_other=tuple(s for s in C.ACTIVE if s != "C2H2"),
              TAR=C.TAR, H2=("H2",), H2O=("H2O",), C2H6=("C2H6",), C6H6=("C6H6",))
TRACK = ("C2H4", "C2H2", "C6H6")


# ------------------------------------------------------------------------------------------- the point's gas
def point_case(name: str, water_ppm: float = 0.0) -> dict:
    p = K.POINTS[name]
    return dict(name=f"{name}_w{water_ppm:g}", Q_sccm=p["Q_sccm"], r=K.R_A, dil=0.0, inert="Ar",
                water_ppm=float(water_ppm), Tp_C=p["Tp_C"], Tf_C=p["Tf_C"], plane="transient-c")


O2_MIX = 0.01   # DEC-303's water source: 1 % O2 in Ar (BOM G62, design/growth/analysis/sizing.py S3), 2 H2O per O2


def feed_X(name: str, style: str, f: float, water_ppm: float = 0.0, source: str = "h2o") -> dict:
    """Mole fractions entering the tube for a growth-gas fraction f (molar mixing at the inlet). source "h2o": water
    fed as water (a bubbler); "o2": DEC-303's method, O2 from the 1 % O2/Ar mix at half the water target, which
    burns with the H2 in the hot gas."""
    p = K.POINTS[name]
    g = dict(p["growth_sccm"])
    pre = dict(p["pregrowth_sccm"]) if style == "argon" else dict(p["byu_style_pregrowth_sccm"])
    q_g, q_p = sum(g.values()), sum(pre.values())
    X = {}
    for k, v in g.items():
        X[k] = X.get(k, 0.0) + f * v / q_g
    for k, v in pre.items():
        X[k] = X.get(k, 0.0) + (1.0 - f) * v / q_p
    if water_ppm > 0 and source == "o2":
        xo = 0.5 * water_ppm * 1e-6 * f   # O2 arrives with the growth gas; O2 does not stick to the cold walls
        xa = xo * (1.0 - O2_MIX) / O2_MIX
        X = {k: v * (1.0 - xo - xa) for k, v in X.items()}
        X["O2"] = xo
        X["AR"] = X.get("AR", 0.0) + xa
    elif water_ppm > 0:
        w = water_ppm * 1e-6 * f          # water arrives with the growth gas (before the walls are counted)
        X = {k: v * (1.0 - w) for k, v in X.items()}
        X["H2O"] = w
    return X


# ------------------------------------------------------------------------------------------- 1D history
def history(name: str) -> dict:
    """The steady 1D thermal history of the growth gas (PR 89's model and ring residence times)."""
    c = point_case(name)
    X = C.mixture(c["r"], c["dil"], c["inert"], 0.0)
    r = G1.solve(c["Tp_C"], c["Tf_C"], gas=X, sccm=c["Q_sccm"])
    x, Tg = r["x_mm"], r["Tg"]
    t = 0.5 * (r["t_edge"][:-1] + r["t_edge"][1:])
    dt = np.diff(np.concatenate([[0.0], 0.5 * (t[1:] + t[:-1]), [t[-1] + 0.5 * (t[-1] - t[-2])]]))  # run1d.py
    up = x < 0.0
    return dict(x_mm=x, Tg=Tg, Tw=r["Tw"], dt=dt, up=up, i_c=int(np.where(up)[0][-1]), mdot=r["mdot"],
                dx=G1.DX, raw=r)


def diffusivity(T_K: np.ndarray, X: dict, species="C2H4") -> np.ndarray:
    """Mixture-averaged diffusivity (m2/s) of a species in the gas X at T, mole-fraction based
    (Cantera mix_diff_coeffs_mole, CRECK transport): (1 - X_k) / sum_j X_j / D_kj. Cantera's plain mix_diff_coeffs is
    the mass-flux form, (1 - Y_k) / ..., which for ethylene (95 % of the growth gas's mass) is 9 times smaller."""
    import cantera as ct
    g = ct.Solution(str(C.MECH))
    g.transport_model = "mixture-averaged"
    out = []
    for T in np.atleast_1d(T_K):
        g.TPX = float(T), P, X
        out.append(g.mix_diff_coeffs_mole[g.species_index(species)])
    return np.array(out)


def dispersion(h: dict, X_growth: dict, species="C2H4") -> dict:
    """Per ring of the tube up to the coupon: velocity, D_m, D_eff and the dispersion variance."""
    m = h["up"]
    Tg, dt = h["Tg"][m], h["dt"][m]
    dx = h["dx"]
    u = dx / dt
    Tq = np.linspace(280.0, 1400.0, 57)
    Dq = diffusivity(Tq, X_growth, species)
    Dm = np.interp(Tg, Tq, Dq)
    Deff = Dm + u ** 2 * RI ** 2 / (48.0 * Dm)
    var = 2.0 * Deff * dx / u ** 3
    return dict(x_mm=h["x_mm"][m], Tg=Tg, dt=dt, u=u, Dm=Dm, Deff=Deff, var=var, tau=float(dt.sum()),
                var_total=float(var.sum()), radial_time=RI ** 2 / Dm)


def tanks(d: dict, refine: float = 1.0) -> list[dict]:
    """Group rings into stirred tanks whose variance matches the rings' Taylor-Aris variance (refine > 1: more,
    smaller tanks, i.e. less dispersion than Taylor-Aris)."""
    out, tau, var, x0, i0 = [], 0.0, 0.0, None, 0
    for i in range(len(d["dt"])):
        if x0 is None:
            x0, i0 = d["x_mm"][i] - 2.5, i
        tau += d["dt"][i]
        var += d["var"][i] / refine
        if tau * tau >= var or i == len(d["dt"]) - 1:
            out.append(dict(x0=x0, x1=d["x_mm"][i] + 2.5, tau=tau, rings=(i0, i + 1),
                            T=float(np.sum(d["Tg"][i0:i + 1] * d["dt"][i0:i + 1]) / tau)))
            tau, var, x0 = 0.0, 0.0, None
    return out


def line_delay(name: str, X_growth: dict) -> dict:
    """Feed line: plug-flow delay at room temperature and its Taylor-Aris variance (the gas speeds up in the
    narrow line: about 1.5 m/s at 1,500 sccm)."""
    Q = K.POINTS[name]["Q_sccm"] * 1e-6 / 60.0 * K.T_ROOM_K / T0       # m3/s at room temperature
    A = math.pi * LINE_ID ** 2 / 4
    u = Q / A
    Dm = float(diffusivity(np.array([K.T_ROOM_K]), X_growth)[0])
    Deff = Dm + u ** 2 * (LINE_ID / 2) ** 2 / (48 * Dm)
    tau = LINE_L / u
    return dict(tau=tau, var=2 * Deff * LINE_L / u ** 3, u=u, Dm=Dm, Deff=Deff, Q_m3_s=Q)


def step_response(taus: list[float], t: np.ndarray, delay: float = 0.0, var_extra: float = 0.0) -> np.ndarray:
    """Fraction of the new gas leaving a chain of stirred tanks after a step at t = 0 (exact exponential
    integrator of the linear chain), shifted by a delay and smeared by an extra Gaussian variance."""
    from scipy.linalg import expm
    n = len(taus)
    A = np.zeros((n, n))
    for i, tau in enumerate(taus):
        A[i, i] = -1.0 / tau
        if i:
            A[i, i - 1] = 1.0 / tau
    b = np.zeros(n)
    b[0] = 1.0 / taus[0]
    h = float(t[1] - t[0])
    Eh = expm(A * h)
    G = np.linalg.solve(A, (Eh - np.eye(n)) @ b)          # response over one step to a unit inlet
    F = np.zeros(n)
    out = np.zeros(len(t))
    for k in range(1, len(t)):
        F = Eh @ F + G
        out[k] = F[-1]
    if delay > 0 or var_extra > 0:
        out = shift_smear(t, out, delay, var_extra)
    return np.clip(out, 0.0, 1.0)


def shift_smear(t, y, delay, var_extra):
    """Delay a response and convolve it with a Gaussian of the given variance (both in s, s^2)."""
    ys = np.interp(t - delay, t, y, left=0.0)
    if var_extra <= 0:
        return ys
    h = t[1] - t[0]
    s = math.sqrt(var_extra)
    k = np.arange(-int(6 * s / h) - 1, int(6 * s / h) + 2) * h
    w = np.exp(-0.5 * (k / s) ** 2)
    w /= w.sum()
    pad = len(k) // 2
    yp = np.concatenate([np.zeros(pad), ys, np.full(pad, ys[-1])])
    return np.convolve(yp, w, mode="valid")[:len(t)]


def analytic_step(t: np.ndarray, tau: float, var: float) -> dict:
    """Advection-dispersion step response at the outlet with mean tau and variance var: the inverse Gaussian
    (first passage of drifting Brownian motion, the open-open dispersion model's large-Pe form) and the Gaussian."""
    from scipy.stats import invgauss, norm
    lam = tau ** 3 / var                                   # inverse Gaussian shape (mean tau, variance tau^3/lam)
    ig = invgauss.cdf(t, mu=tau / lam, scale=lam)
    ga = norm.cdf(t, loc=tau, scale=math.sqrt(var))
    return dict(invgauss=ig, gauss=ga)


# ------------------------------------------------------------------------------------------- chemistry
def pfr_table(name: str, style: str, water_ppm: float = 0.0, source: str = "h2o") -> dict:
    """Species at the coupon (mole fractions, all species) for each growth-gas fraction f of F_GRID, by PR 89's
    plug-flow march along the 1D history (cached in out/cache/)."""
    cache = OUT / "cache" / (f"pfr_{name}_{style}_w{water_ppm:g}" + ("_o2" if source == "o2" else "") + ".npz")
    if cache.exists():
        z = np.load(cache, allow_pickle=False)
        if np.array_equal(z["f"], F_GRID):
            return dict(f=z["f"], X=z["X"], species=[str(s) for s in z["species"]])
    tab = _pfr_table(name, style, water_ppm, source)
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.savez(cache, f=tab["f"], X=tab["X"], species=np.array(tab["species"]))
    return tab


def _pfr_table(name: str, style: str, water_ppm: float = 0.0, source: str = "h2o") -> dict:
    h = history(name)
    m = h["x_mm"] < 7.5
    rows = {}
    g = R1.gas()
    for f in F_GRID:
        X = feed_X(name, style, float(f), water_ppm, source)
        rec, _ = R1.march(X, h["Tg"][m], h["dt"][m], record_idx=(h["i_c"],))
        Y = rec[h["i_c"]]
        g.TPY = 300.0, P, Y
        rows[float(f)] = g.X.copy()
    return dict(f=F_GRID.copy(), X=np.array([rows[float(f)] for f in F_GRID]), species=list(g.species_names))


def interp_f(table: dict, f: np.ndarray) -> np.ndarray:
    """Species at the catalyst for the delivered fractions f (piecewise linear in f; the products' curvature in f
    is resolved by the grid's spacing at low f)."""
    F, X = table["f"], table["X"]
    f = np.clip(f, 0.0, 1.0)
    out = np.empty((len(f), X.shape[1]))
    for j in range(X.shape[1]):
        out[:, j] = np.interp(f, F, X[:, j])
    return out


def group(table_species: list[str], Xt: np.ndarray, names) -> np.ndarray:
    idx = [table_species.index(s) for s in names if s in table_species]
    return Xt[:, idx].sum(axis=1)


def settle_times(t: np.ndarray, y: np.ndarray, y_ss: float, tols=(0.05, 0.01)) -> dict:
    """First time after which y stays within tol of its steady value (s from the valve switch)."""
    out = {}
    for tol in tols:
        bad = np.abs(y - y_ss) > tol * abs(y_ss)
        out[f"{int(tol * 100)}pct_s"] = float(t[np.where(bad)[0][-1] + 1]) if bad.any() else 0.0
    return out


# ------------------------------------------------------------------------------------------- one point
def run_point(name: str, style: str = "argon", water_ppm: float = 0.0, mix_L: float = 0.0, t_end: float = 300.0,
              h_s: float = 0.05, save: bool = True, source: str = "h2o", refine: float = 1.0) -> dict:
    t_start = time.time()
    X_g = feed_X(name, "argon", 1.0, 0.0)
    X_mid = feed_X(name, style, 0.5, 0.0)                   # the front's middle: half growth gas, half pre-growth
    h = history(name)
    d = dispersion(h, X_mid)
    tk = tanks(d, refine)
    taus = [k["tau"] for k in tk]
    ln = line_delay(name, X_mid)
    if mix_L > 0:                                          # well-mixed jet zone at the inlet, in place of its rings
        Q_in = K.POINTS[name]["Q_sccm"] * 1e-6 / 60.0 * K.T_ROOM_K / T0
        taus = [math.pi * RI ** 2 * mix_L / Q_in] + taus
    t = np.arange(0.0, t_end + h_s / 2, h_s)
    f = step_response(taus, t, delay=ln["tau"], var_extra=ln["var"])
    an = analytic_step(t, d["tau"] + ln["tau"], d["var_total"] / refine + ln["var"])
    tab = pfr_table(name, style, water_ppm, source)
    Xt = interp_f(tab, f)
    sp = tab["species"]
    Xss = tab["X"][-1]
    series = {k: group(sp, Xt, v) for k, v in GROUPS.items()}
    ss = {k: float(group(sp, Xss[None, :], v)[0]) for k, v in GROUPS.items()}
    settle = {k: settle_times(t, series[k], ss[k]) for k in TRACK}
    # what the first minutes deliver: integrals from the valve switch, and the seconds of steady gas they equal
    deliver = {}
    for T_int in (60.0, 120.0, 180.0, 300.0):
        m = t <= T_int + 1e-9
        deliver[f"first_{int(T_int)}s"] = {
            k: dict(integral_ppm_s=float(np.trapezoid(series[k][m], t[m]) * 1e6),
                    steady_equivalent_s=float(np.trapezoid(series[k][m], t[m]) / ss[k]) if ss[k] > 0 else None)
            for k in ("C2H4", "C2H2", "CH4", "ACT_other", "TAR", "C6H6")}
    lag = {k: float(t[-1] - np.trapezoid(series[k], t) / ss[k]) if ss[k] > 0 else None for k in series}
    first = float(t[np.argmax(f > 0.01)])
    res = dict(point=name, style=style, water_ppm=water_ppm, water_source=source, mix_L_m=mix_L,
               dispersion_factor=1.0 / refine, why=K.POINTS[name]["why"],
               settings=dict(Q_sccm=K.POINTS[name]["Q_sccm"], Tf_C=K.POINTS[name]["Tf_C"], Tp_C=K.POINTS[name]["Tp_C"],
                             growth_sccm=K.POINTS[name]["growth_sccm"],
                             pregrowth_sccm=K.POINTS[name]["pregrowth_sccm"] if style == "argon"
                             else K.POINTS[name]["byu_style_pregrowth_sccm"]),
               transport=dict(n_tanks=len(tk), tank_len_mm_min_max=[float(min(k["x1"] - k["x0"] for k in tk)),
                                                                    float(max(k["x1"] - k["x0"] for k in tk))],
                              tube_tau_s=d["tau"], tube_sigma_s=math.sqrt(d["var_total"] / refine), line=ln,
                              Dm_cold_m2_s=float(d["Dm"][0]), Dm_coupon_m2_s=float(d["Dm"][-1]),
                              Deff_cold_m2_s=float(d["Deff"][0]), Deff_coupon_m2_s=float(d["Deff"][-1]),
                              u_cold_m_s=float(d["u"][0]), u_coupon_m_s=float(d["u"][-1]),
                              radial_mixing_time_cold_s=float(d["radial_time"][0]),
                              mean_arrival_s=float(np.trapezoid(1 - f, t)), first_arrival_1pct_s=first,
                              chain_vs_invgauss_max_abs=float(np.max(np.abs(f - an["invgauss"]))),
                              chain_vs_gauss_max_abs=float(np.max(np.abs(f - an["gauss"])))),
               steady_ppm={k: v * 1e6 for k, v in ss.items()}, settle_s=settle, delivered=deliver,
               lost_seconds=lag, seconds=round(time.time() - t_start, 1))
    if save:
        tag = (f"{name}_{style}_w{water_ppm:g}" + ("_o2" if source == "o2" else "")
               + (f"_mix{mix_L * 1e3:.0f}mm" if mix_L > 0 else "") + (f"_disp{1 / refine:g}x" if refine != 1 else ""))
        OUT.mkdir(parents=True, exist_ok=True)
        T_C = coupon_T(name)
        cols = ["t_s", "T_C", "f_growth", "X_C2H4", "X_C2H2", "X_ACT_other", "X_TAR", "X_H2", "X_H2O", "X_CH4",
                "X_C2H6", "X_C6H6"]
        arr = np.column_stack([t, np.full(len(t), T_C), f, series["C2H4"], series["C2H2"], series["ACT_other"],
                               series["TAR"], series["H2"], series["H2O"], series["CH4"], series["C2H6"],
                               series["C6H6"]])
        np.savetxt(OUT / f"cat_{tag}.csv", arr, delimiter=",", header=",".join(cols), comments="",
                   fmt=["%.3f", "%.2f", "%.6f"] + ["%.6e"] * 9)
        keep = [i for i, s in enumerate(sp) if Xss[i] > 1e-9 or s in ("H2O", "AR")]
        step = max(1, int(round(0.5 / h_s)))
        np.savetxt(OUT / f"cat_{tag}_species.csv", np.column_stack([t[::step], Xt[::step][:, keep]]), delimiter=",",
                   header="t_s," + ",".join(sp[i] for i in keep), comments="", fmt="%.6e")
        res["files"] = [f"out/cat_{tag}.csv", f"out/cat_{tag}_species.csv"]
        res["T_C_note"] = ("T_C is the coupon's steady temperature from PR 89's 3D fits (../sweep-c/coupon.py) at the "
                           "growth gas; the coupon's own transient after the switch comes from the two-way runs")
        res["T_coupon_C"] = T_C
        (OUT / f"cat_{tag}.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    return res


_COUPON = {}


def coupon_T(name: str) -> float:
    """The coupon's steady center temperature: PR 89's 1D case corrected with its 3D fits."""
    if name in _COUPON:
        return _COUPON[name]
    cache = OUT / "cache" / f"coupon_{name}.json"
    if cache.exists():
        _COUPON[name] = json.loads(cache.read_text())["T_coupon_C"]
        return _COUPON[name]
    import pandas as pd
    import coupon as CP
    c = point_case(name)
    row, _ = R1.run_case(dict(c))
    row["Tp_C"] = c["Tp_C"] if c["Tp_C"] is not None else float("nan")
    fits = json.loads((SWEEP / "out" / "coupon_fits.json").read_text())
    fits = fits.get("fits", fits)
    df = CP.apply({k: v for k, v in fits.items() if isinstance(v, dict) and "beta" in v}, pd.DataFrame([row]))
    _COUPON[name] = float(df.T_coupon_C.iloc[0])
    keep = {k: row[k] for k in row if k.startswith(("x_", "cshare_", "gas_C", "wall_C", "time_", "seal_"))}
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(dict(T_coupon_C=_COUPON[name], offset_K=float(df.offset_K.iloc[0]),
                                     run1d_row={k: float(v) for k, v in keep.items() if isinstance(v, (int, float))}),
                                indent=1) + "\n")
    return _COUPON[name]


# ------------------------------------------------------------------------------------------- water and the walls
# US 5,479,727 (Fine, Johnson and Langan, Air Products; filed 1994, issued 1996): 12 m of 1/4 in. electropolished 316L
# tubing, N2 at 500 sccm (Example 1; equilibrated with 950 ppb water at 25 psia). Example 3 (and 6): "There is a delay
# of 7.5 min. until the moisture front is detected at the tube outlet" after the switch from dry N2 (< 20 ppb) to
# 950 ppb. Example 2 (and 5): dried at 500 sccm and 14.7 psia, "The untreated tubing dries down to 100 ppb in 48 min."
# The bore is not stated: 4.57 mm (0.035 in. wall) here. The breakthrough's pressure is not restated: 1 atm here.
PATENT = dict(L=12.0, ID=4.572e-3, sccm=500.0, ppm=0.95, t_front_s=7.5 * 60, t_dry_100ppb_s=48 * 60, T=298.15)
INV_N = (0.3, 0.45, 0.6)          # Freundlich 1/n: low, central, high capacity at 50 to 200 ppm (agent-chosen range)
SILICA = (0.5, 1.0, 2.0)          # cold fused quartz per area, relative to the steel (agent-chosen; see NOTES.md)


def q_patent() -> dict:
    """Water held per m2 of electropolished 316L at 0.95 ppm (mol/m2), from the breakthrough's mass balance: the
    walls take up all the water fed until the front leaves the line, t_front = tau (1 + (4/ID) q / c)."""
    Q = PATENT["sccm"] * 1e-6 / 60.0 * PATENT["T"] / T0
    A = math.pi * PATENT["ID"] ** 2 / 4
    tau = PATENT["L"] / (Q / A)
    c = PATENT["ppm"] * 1e-6 * P / (R_GAS * PATENT["T"])
    q = (PATENT["t_front_s"] / tau - 1.0) * c * PATENT["ID"] / 4.0
    return dict(q_mol_m2=q, molecules_cm2=q * 6.02214076e23 / 1e4, tau_line_s=tau, c_mol_m3=c)


def q_of(ppm, inv_n, q095):
    return q095 * (np.asarray(ppm, float) / PATENT["ppm"]) ** inv_n


def wet_areas(name: str) -> dict:
    """Wetted areas that hold water at room temperature: the steel feed line (bore plus fittings) and the cold
    quartz inlet (rings below 100 C count fully, fading to nothing at 200 C, from the 1D wall temperature)."""
    h = history(name)
    Tw = h["Tw"] - 273.15
    w = np.clip((200.0 - Tw) / 100.0, 0.0, 1.0)
    ring = math.pi * 2 * RI * h["dx"]
    m = h["up"]
    return dict(steel_m2=math.pi * LINE_ID * LINE_L + LINE_EXTRA_AREA, quartz_m2=float(np.sum(w[m]) * ring),
                quartz_cold_len_mm=float(np.sum(w[m]) * h["dx"] * 1e3))


def dry_down_factor() -> float:
    """How much slower the patent's measured dry-down is than local equilibrium predicts, at the central 1/n: slow
    desorption of strongly held water (Haider and Shadman, IEEE Trans. CHMT 14, 1991, doi:10.1109/33.83935, abstract
    only), plus the analyzer's own response."""
    qp = q_patent()
    n_tot = PATENT["sccm"] / (VM * 1e6) / 60.0
    A = math.pi * PATENT["ID"] * PATENT["L"]
    inv_n = INV_N[1]
    t_eq = qp["tau_line_s"] + A * qp["q_mol_m2"] / (n_tot * PATENT["ppm"] * 1e-6) * inv_n * (0.1 / PATENT["ppm"]) ** (inv_n - 1)
    return PATENT["t_dry_100ppb_s"] / t_eq


def water_series(name: str, ppm: float, t: np.ndarray, f: np.ndarray, case: int = 1) -> dict:
    """Water at the catalyst after the switch to growth gas carrying ppm water (case 0, 1, 2: low, central, high
    wall capacity). The walls' uptake delays the water front by their inventory over the water feed rate (a
    favorable isotherm keeps the front sharp); the gas's own dispersion f(t) then smears it."""
    qp = q_patent()
    ar = wet_areas(name)
    n_tot = K.POINTS[name]["Q_sccm"] / (VM * 1e6) / 60.0          # mol/s
    inv_n, sq = INV_N[case], SILICA[case]
    inv = (ar["steel_m2"] + sq * ar["quartz_m2"]) * float(q_of(ppm, inv_n, qp["q_mol_m2"]))   # mol held at ppm
    lag = inv / (n_tot * ppm * 1e-6)
    x = ppm * 1e-6 * np.interp(t - lag, t, f, left=0.0)
    within = settle_times(t, x, ppm * 1e-6, tols=(0.10, 0.05))
    return dict(X=x, lag_s=lag, inventory_mol=inv, within_s=within, inv_n=inv_n, silica=sq)


def dry_tail(name: str, ppm: float, t_after_s: np.ndarray, case: int = 1) -> np.ndarray:
    """Water (ppm) still bleeding from the walls t seconds after the water was turned off (walls equilibrated at
    ppm), local equilibrium on the Freundlich isotherm, slowed by the patent's measured dry-down factor."""
    qp = q_patent()
    ar = wet_areas(name)
    n_tot = K.POINTS[name]["Q_sccm"] / (VM * 1e6) / 60.0
    inv_n, sq = INV_N[case], SILICA[case]
    A = ar["steel_m2"] + sq * ar["quartz_m2"]
    pref = A * qp["q_mol_m2"] * inv_n / (n_tot * PATENT["ppm"] * 1e-6)      # s, at X = 0.95 ppm
    teq = np.asarray(t_after_s, float) / dry_down_factor()
    with np.errstate(divide="ignore", invalid="ignore"):
        x = PATENT["ppm"] * (np.maximum(teq, 1e-9) / pref) ** (1.0 / (inv_n - 1.0))
    return np.minimum(x, ppm)


def stratification(name: str, style: str) -> dict:
    """Density contrast across the front in the cold inlet, and the speed of the gravity current it would drive
    along the top or bottom of the horizontal tube, against the mean gas speed there. Front speed of a full-depth
    lock exchange, 0.5 (g' H)^0.5 (Benjamin 1968; Shin, Dalziel and Linden 2004), with H the 44 mm bore: an
    order-of-magnitude estimate for a round tube."""
    import cantera as ct
    g = ct.Solution(str(C.MECH))
    g.transport_model = "mixture-averaged"
    out = {}
    pre = dict(argon=feed_X(name, "argon", 0.0), byu=feed_X(name, "byu", 0.0),
               nitrogen={("N2" if k == "AR" else k): v for k, v in feed_X(name, "argon", 0.0).items()})
    g.TPX = K.T_ROOM_K, P, feed_X(name, "argon", 1.0)
    rho_g, mu_g, M_g = g.density, g.viscosity, g.mean_molecular_weight
    u = K.POINTS[name]["Q_sccm"] * 1e-6 / 60.0 * K.T_ROOM_K / T0 / (math.pi * RI ** 2)
    for k, X in pre.items():
        g.TPX = K.T_ROOM_K, P, X
        rho_p = g.density
        dr = abs(rho_p - rho_g) / (0.5 * (rho_p + rho_g))
        gp = 9.81 * dr
        Ug = 0.5 * math.sqrt(gp * 2 * RI)
        nu = mu_g / rho_g
        q2 = u * math.pi * RI ** 2 / (2 * RI)                  # inflow per unit width of the tube (m2/s)
        Uq = (gp * q2) ** (1.0 / 3.0)                           # constant-inflow current, dimensional analysis
        out[k] = dict(M_pre=g.mean_molecular_weight, M_growth=M_g, drho_over_rho=dr,
                      growth_gas="lighter" if rho_g < rho_p else "heavier", gravity_current_m_s=Ug,
                      gravity_current_const_inflow_m_s=Uq, layer_mm_const_inflow=q2 / Uq * 1e3 if Uq > 0 else None,
                      mean_speed_m_s=u, ratio=Ug / u if u > 0 else None,
                      ratio_const_inflow=Uq / u if u > 0 else None, Re=Ug * 2 * RI / nu,
                      crossing_s_cold_0p55m=0.55 / (Ug + u) if Ug > 0 else 0.55 / u,
                      crossing_s_cold_0p55m_const_inflow=0.55 / (Uq + u) if Uq > 0 else 0.55 / u)
    return out


def check_recipe_a() -> dict:
    """The march through this script's path reproduces PR 89's recipe A at the coupon (C2H2 455.6 ppm preheat off,
    951.7 ppm with the preheat at 750 C)."""
    out = {}
    for tp, ref in ((None, 455.6), (750.0, 951.7)):
        X = C.mixture(1.4, 0.0, "Ar", 0.0)
        r = G1.solve(tp, 750.0, gas=X, sccm=1200.0)
        x, Tg = r["x_mm"], r["Tg"]
        t = 0.5 * (r["t_edge"][:-1] + r["t_edge"][1:])
        dt = np.diff(np.concatenate([[0.0], 0.5 * (t[1:] + t[:-1]), [t[-1] + 0.5 * (t[-1] - t[-2])]]))
        i_c = int(np.where(x < 0.0)[0][-1])
        m = x < 7.5
        rec, _ = R1.march(X, Tg[m], dt[m], record_idx=(i_c,))
        g = R1.gas()
        g.TPY = 300.0, P, rec[i_c]
        out["off" if tp is None else "750"] = dict(C2H2_ppm=float(g.X[g.species_index("C2H2")] * 1e6), PR89_ppm=ref)
    return out


def check_split(name: str = "center", t0: float = 15.0, t1: float = 75.0, h_s: float = 0.1, refine: float = 1.0,
                T_min: float = 773.15) -> dict:
    """The 'mix, then react' shortcut against a chain of reacting tanks: the tanks upstream of the first ring above
    T_min only carry the front (as in run_point); from there to the coupon each tank is a Cantera constant-pressure
    reactor at its residence-weighted temperature, advanced in time with Strang splitting (exact transport of the
    linear chain over h/2, chemistry over h, transport over h/2). Writes out/check_split_<name>.json."""
    import cantera as ct
    from scipy.linalg import expm
    t_start = time.time()
    X_mid = feed_X(name, "argon", 0.5, 0.0)
    h = history(name)
    d = dispersion(h, X_mid)
    tk = tanks(d, refine)
    ln = line_delay(name, X_mid)
    i_hot = next(i for i, k in enumerate(tk) if k["T"] >= T_min)
    up_taus = [k["tau"] for k in tk[:i_hot]]
    hot = tk[i_hot:]
    t = np.arange(0.0, t1 + h_s / 2, h_s)
    f_in = step_response(up_taus, t, delay=ln["tau"], var_extra=ln["var"]) if up_taus else (t > ln["tau"]).astype(float)
    g = ct.Solution(str(C.MECH))
    ns = g.n_species
    Xg = np.zeros(ns)
    Xp = np.zeros(ns)
    for k, v in feed_X(name, "argon", 1.0).items():
        Xg[g.species_index(k)] = v
    for k, v in feed_X(name, "argon", 0.0).items():
        Xp[g.species_index(k)] = v
    n = len(hot)
    A = np.zeros((n, n))
    for i, k in enumerate(hot):
        A[i, i] = -1.0 / k["tau"]
        if i:
            A[i, i - 1] = 1.0 / k["tau"]
    E2 = expm(A * h_s / 2)
    b = np.zeros(n)
    b[0] = 1.0 / hot[0]["tau"]
    G2 = np.linalg.solve(A, (E2 - np.eye(n)) @ b)           # inflow over h/2 (constant inlet over the step)
    Xt = np.tile(Xp, (n, 1))                                # mole fractions per tank (molar holdup fixed)
    reactors = []
    for k in hot:
        gg = ct.Solution(str(C.MECH))
        gg.TPX = k["T"], P, Xp
        r = ct.IdealGasConstPressureReactor(gg, energy="off", clone=False)
        net = ct.ReactorNet([r])
        net.rtol, net.atol = 1e-7, 1e-16
        reactors.append((gg, r, net))
    ic = g.species_index("C2H4")
    rec = []
    k0 = int(round(t0 / h_s))
    for step in range(len(t) - 1):
        fin = 0.5 * (f_in[step] + f_in[step + 1])
        Xin = fin * Xg + (1 - fin) * Xp
        if step < k0:                                       # before t0 nothing carbon-bearing has reached the hot tanks
            if f_in[step + 1] > 1e-6:
                raise SystemExit(f"t0 = {t0} s is too late: f_in = {f_in[step + 1]:.2e}")
            continue
        Xt = E2 @ Xt + np.outer(G2, Xin)
        for i, (gg, r, net) in enumerate(reactors):
            if Xt[i, ic] < 1e-9:
                continue
            gg.TPX = hot[i]["T"], P, np.maximum(Xt[i], 0.0)
            r.syncState()
            net.reinitialize()
            net.advance(net.time + h_s)
            Xt[i] = gg.X
        Xt = E2 @ Xt + np.outer(G2, Xin)
        rec.append(np.concatenate([[t[step + 1]], Xt[-1]]))
    rec = np.array(rec)
    # the shortcut at the same settings and time grid
    sh = run_point(name, "argon", 0.0, 0.0, t_end=t1, h_s=h_s, save=False)
    tab = pfr_table(name, "argon", 0.0)
    f_full = step_response([k["tau"] for k in tk], t, delay=ln["tau"], var_extra=ln["var"])
    Xs = interp_f(tab, f_full)
    sp = tab["species"]
    res = dict(point=name, hot_tanks=n, T_min_K=T_min, hot_from_mm=hot[0]["x0"], h_s=h_s, refine=refine,
               seconds=round(time.time() - t_start, 1), compare={})
    for key in ("C2H4", "C2H2", "C6H6", "CH4"):
        j = sp.index(key)
        chain = rec[:, 1 + j]
        short = np.interp(rec[:, 0], t, Xs[:, j])
        ss_chain, ss_short = chain[-1], tab["X"][-1, j]
        res["compare"][key] = dict(steady_chain_ppm=float(ss_chain * 1e6), steady_plugflow_ppm=float(ss_short * 1e6),
                                   steady_ratio=float(ss_chain / ss_short) if ss_short > 0 else None,
                                   max_abs_diff_normalized=float(np.max(np.abs(chain / ss_chain - short / ss_short))),
                                   settle_5pct_chain_s=settle_times(rec[:, 0], chain, ss_chain)["5pct_s"],
                                   settle_5pct_shortcut_s=settle_times(rec[:, 0], short, ss_short)["5pct_s"])
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"check_split_{name}.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    np.savetxt(OUT / f"check_split_{name}.csv",
               np.column_stack([rec[:, 0]] + [rec[:, 1 + sp.index(k)] for k in ("C2H4", "C2H2", "C6H6", "CH4")]
                               + [np.interp(rec[:, 0], t, Xs[:, sp.index(k)]) for k in ("C2H4", "C2H2", "C6H6", "CH4")]),
               delimiter=",", comments="", fmt="%.6e",
               header="t_s,chain_C2H4,chain_C2H2,chain_C6H6,chain_CH4,short_C2H4,short_C2H2,short_C6H6,short_CH4")
    return res


def run_water(name: str = "center", ppms=(50.0, 100.0, 200.0), t_end: float = 300.0, h_s: float = 0.05) -> dict:
    """The center with water fed in the growth gas: the gas species as run_point gives them, and water at the
    catalyst from the wall model (low, central, high capacity), plus the walls' bleed after the water is turned
    off. Overwrites X_H2O in out/cat_<point>_argon_w<ppm>.csv with the central case."""
    out = dict(point=name, patent_calibration=q_patent(), wet_areas=wet_areas(name),
               dry_down_factor=dry_down_factor(), inv_n=INV_N, silica=SILICA, levels={})
    t = np.arange(0.0, t_end + h_s / 2, h_s)
    for ppm in ppms:
        r = run_point(name, "argon", ppm, 0.0, t_end=t_end, h_s=h_s, save=True)
        tag = f"{name}_argon_w{ppm:g}"
        arr = np.loadtxt(OUT / f"cat_{tag}.csv", delimiter=",", skiprows=1)
        f = arr[:, 2]
        cases = [water_series(name, ppm, t, f, c) for c in range(3)]
        arr[:, 8] = cases[1]["X"]
        hdr = open(OUT / f"cat_{tag}.csv").readline().strip()
        np.savetxt(OUT / f"cat_{tag}.csv", arr, delimiter=",", header=hdr, comments="",
                   fmt=["%.3f", "%.2f", "%.6f"] + ["%.6e"] * 9)
        np.savetxt(OUT / f"water_{tag}.csv", np.column_stack([t, f] + [c["X"] * 1e6 for c in cases]), delimiter=",",
                   header="t_s,f_growth,H2O_ppm_low_capacity,H2O_ppm_central,H2O_ppm_high_capacity", comments="",
                   fmt="%.4f")
        tail_t = np.array([60.0, 300.0, 600.0, 1200.0, 1800.0, 2700.0, 3600.0])
        out["levels"][f"{ppm:g}"] = dict(
            gas_front_C2H4_5pct_s=r["settle_s"]["C2H4"]["5pct_s"],
            water=[dict(case=["low", "central", "high"][i], inv_n=c["inv_n"], silica=c["silica"], lag_s=c["lag_s"],
                        inventory_umol=c["inventory_mol"] * 1e6, within_10pct_s=c["within_s"]["10pct_s"],
                        within_5pct_s=c["within_s"]["5pct_s"]) for i, c in enumerate(cases)],
            bleed_after_off_ppm={f"{int(x / 60)}min": [float(dry_tail(name, ppm, np.array([x]), c)[0]) for c in range(3)]
                                 for x in tail_t},
            gas_species_change_vs_dry={k: r["steady_ppm"][k] for k in ("C2H2", "C6H6", "CH4")})
    (OUT / f"water_{name}.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    return out


def o2_conversion(name: str, water_ppm: float = 100.0) -> dict:
    """DEC-303's water source at a point's steady state: the share of the oxygen fed (O2 from the 1 % O2/Ar mix at
    half the water target) that reaches the catalyst as water, and where the rest is (O2 left, CO, CO2, oxygenates)."""
    h = history(name)
    m = h["x_mm"] < 7.5
    X = feed_X(name, "argon", 1.0, water_ppm, "o2")
    rec, _ = R1.march(X, h["Tg"][m], h["dt"][m], record_idx=(h["i_c"],))
    g = R1.gas()
    g.TPY = 300.0, P, rec[h["i_c"]]
    o_fed = 2.0 * X["O2"]
    share = {}
    for k in g.species_names:
        nO = g.n_atoms(k, "O")
        if nO and g.X[g.species_index(k)] * nO > 1e-4 * o_fed:
            share[k] = float(g.X[g.species_index(k)] * nO / o_fed)
    share = dict(sorted(share.items(), key=lambda kv: -kv[1]))
    ppm = {k: float(g.X[g.species_index(k)] * 1e6) for k in ("H2O", "O2", "CO", "CO2", "CH2O", "C2H2", "C2H4")}
    return dict(point=name, water_target_ppm=water_ppm, O2_fed_ppm=X["O2"] * 1e6, O_share_at_catalyst=share,
                water_yield=ppm["H2O"] / water_ppm, ppm_at_catalyst=ppm,
                gas_above_500C_s=float(np.sum(h["dt"][(h["Tg"] > 773.15) & (np.arange(len(h["dt"])) <= h["i_c"])])))


def run_o2(name: str = "center", ppms=(50.0, 100.0, 200.0), t_end: float = 300.0) -> dict:
    """Water made from O2 (DEC-303) at the center: species at the catalyst against time (no wall wet-up: O2 does
    not stick to cold walls, and the water forms where the walls are hot), and the O2 conversion at every point."""
    out = dict(method="O2 from 1 % O2 in Ar at half the water target; CRECK plug-flow march along the 1D history",
               levels={}, conversion_100ppm={})
    for ppm in ppms:
        r = run_point(name, "argon", ppm, 0.0, t_end=t_end, source="o2")
        tag = f"{name}_argon_w{ppm:g}_o2"
        arr = np.loadtxt(OUT / f"cat_{tag}.csv", delimiter=",", skiprows=1)
        t, xw = arr[:, 0], arr[:, 8]
        out["levels"][f"{ppm:g}"] = dict(steady=o2_conversion(name, ppm),
                                         water_within_10pct_s=settle_times(t, xw, xw[-1], (0.10, 0.05)),
                                         gas_front_C2H4_5pct_s=r["settle_s"]["C2H4"]["5pct_s"],
                                         steady_ppm=r["steady_ppm"], files=r["files"])
    for pt in K.POINTS:
        out["conversion_100ppm"][pt] = o2_conversion(pt, 100.0)
    (OUT / f"o2_water_{name}.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    return out


def o2_recipe_a(water_ppm: float = 100.0, preheats=(None, 650.0, 750.0, 850.0)) -> dict:
    """DEC-303's O2 method at PR 89's recipe A (1,200 sccm, growth furnace 750 C) against the preheat: the share of the
    oxygen that reaches the coupon as water. Writes out/o2_recipe_a.json."""
    out = {}
    g = R1.gas()
    for tp in preheats:
        X = C.mixture(1.4, 0.0, "Ar", 0.0)
        xo = 0.5 * water_ppm * 1e-6
        xa = xo * (1.0 - O2_MIX) / O2_MIX
        X = {k: v * (1.0 - xo - xa) for k, v in X.items()}
        X["O2"], X["AR"] = xo, X.get("AR", 0.0) + xa
        r = G1.solve(tp, 750.0, gas=C.mixture(1.4, 0.0, "Ar", 0.0), sccm=1200.0)
        x, Tg = r["x_mm"], r["Tg"]
        t = 0.5 * (r["t_edge"][:-1] + r["t_edge"][1:])
        dt = np.diff(np.concatenate([[0.0], 0.5 * (t[1:] + t[:-1]), [t[-1] + 0.5 * (t[-1] - t[-2])]]))
        i_c = int(np.where(x < 0.0)[0][-1])
        m = x < 7.5
        rec, _ = R1.march(X, Tg[m], dt[m], record_idx=(i_c,))
        g.TPY = 300.0, P, rec[i_c]
        ppm = {k: float(g.X[g.species_index(k)] * 1e6) for k in ("H2O", "O2", "CO", "CH2O", "CH3CHO", "C2H2")}
        out["off" if tp is None else f"{tp:g}"] = dict(water_yield=ppm["H2O"] / water_ppm, ppm_at_coupon=ppm,
                                                       gas_above_500C_s=float(np.sum(dt[(Tg > 773.15) & (x < 0.0)])))
    (OUT / "o2_recipe_a.json").write_text(json.dumps(out, indent=1) + "\n")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", default="center", nargs="?")
    ap.add_argument("--style", default="argon")
    ap.add_argument("--water", type=float, default=0.0)
    ap.add_argument("--mix", type=float, default=0.0)
    ap.add_argument("--t-end", type=float, default=300.0)
    ap.add_argument("--refine", type=float, default=1.0, help="tanks per Taylor-Aris tank (2: half the dispersion)")
    a = ap.parse_args()
    if a.what in K.POINTS:
        r = run_point(a.what, a.style, a.water, a.mix, a.t_end, refine=a.refine)
        print(json.dumps({k: r[k] for k in ("transport", "steady_ppm", "settle_s", "lost_seconds", "seconds")},
                         indent=1, default=float))
    elif a.what == "check_recipe_a":
        r = check_recipe_a()
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "check_recipe_a.json").write_text(json.dumps(r, indent=1) + "\n")
        print(json.dumps(r, indent=1))
    elif a.what == "check_split":
        print(json.dumps(check_split(), indent=1, default=float))
    elif a.what == "water":
        print(json.dumps(run_water(), indent=1, default=float)[:3000])
    elif a.what == "o2":
        r = run_o2()
        print(json.dumps({k: dict(yield_=v["steady"]["water_yield"], ppm=v["steady"]["ppm_at_catalyst"],
                                  within=v["water_within_10pct_s"]) for k, v in r["levels"].items()}, indent=1))
        print(json.dumps({k: dict(yield_=v["water_yield"], O2_left_ppm=v["ppm_at_catalyst"]["O2"],
                                  share=v["O_share_at_catalyst"]) for k, v in r["conversion_100ppm"].items()},
                         indent=1, default=float))
    elif a.what == "o2_recipe_a":
        print(json.dumps(o2_recipe_a(), indent=1))
    elif a.what == "strat":
        r = {n: {s: stratification(n, s) for s in ("argon", "byu")} for n in K.POINTS}
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "stratification.json").write_text(json.dumps(r, indent=1, default=float) + "\n")
        print(json.dumps(r["center"], indent=1, default=float))
