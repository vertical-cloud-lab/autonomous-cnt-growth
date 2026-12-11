"""Stage heater (HeatWave 102746-01 button, growth BOM G11) on its supply (TDK-Lambda Z20-10-U, G84):
electrical power, current and voltage needed to hold a substrate setpoint in the growth gases, and
the heat it puts into the water-cooled cell.

Question: can G84 hold the substrate at 650 to 900 C in 1 atm of the recipe gases, and what heat
does the cell's cooling coil remove? Informs REQ-301, REQ-312, POC-302, IF-13 and the growth BOM
lines G11 and G84 (simulation wave run 5; budget-level model, superseded by run 1's FEA where they differ).

Model (every input listed in PARAMS with its source and range):
  P_el = P_rest(T_btn) + P_carrier(T_c) + P_gas,button(T_btn)
  - P_rest: the bare button's in-vacuum loss (HeatWave's drawing 102746 rev A1, note 1: 49.8 W at 800 C,
    64.1 W at 1000 C, 88.4 W at 1200 C) less the radiation of its bare face, which the carrier covers.
  - P_carrier: the 44 x 32 x 1.6 mm fused quartz carrier (G30) with a 20 x 20 mm Si coupon (G31): top
    radiation over the button, the overhang as an annular radiating fin (solved numerically), and gas
    loss from both faces.
  - P_gas: conduction and convection to the cold walls through the gas: an equivalent-sphere model
    (sphere of the hot assembly's area inside a sphere of the cell's near-wall radius):
      Nu = 2 r_o/(r_o - r_i)                      exact conduction between concentric spheres
         + (Nu_nat^3 + Nu_forced^3)^(1/3)         Churchill (1983) natural, Whitaker (1972) forced
    with the Kirchhoff potential of k(T) from Cantera (gasprops.py), so variable conductivity is exact
    in the conduction limit.
  - The button runs hotter than the carrier: the interface passes P_carrier through a gas gap plus
    radiation; the gap is uncertain (0.02 to 0.5 mm), so T_btn - T_c is solved, not assumed.
  - Wire resistance R(T) is fitted to the same HeatWave note (0.723, 0.809, 0.979 ohm); the supply
    delivers at most min(I_max^2 R, V_max^2 / R).

Validation inside the script (run with --check): the vacuum fit against HeatWave's three points; the
Kirchhoff conduction term against a finite-difference solve of 1-D spherical conduction with k(T);
the fin solver against the analytic linear annular fin (Bessel functions) at small temperature rise.

    python stage_heater.py --check          # validation cases
    python stage_heater.py --table          # power table for the recipe gases (writes ../out/stage_heater.json)
"""
from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass, field, replace
from pathlib import Path

import numpy as np
from scipy.integrate import solve_bvp
from scipy.optimize import brentq, least_squares

from gasprops import props

SIGMA = 5.670374419e-8
T0 = 273.15
OUT = Path(__file__).resolve().parents[1] / "out"

# HeatWave Labs drawing 102746 rev A1, note 1 ("estimated operation", in vacuum), as transcribed in
# cad/library/heatwave-labs/102746/part.yaml (electrical.estimated_operation): (T_C, V, A, W)
VENDOR = [(800.0, 6.0, 8.3, 49.8), (1000.0, 7.2, 8.9, 64.1), (1200.0, 9.3, 9.5, 88.4)]


@dataclass
class Params:
    # geometry (cad/library/heatwave-labs/102746/part.yaml; growth BOM G30, G31; Lesker C6-0450)
    d_btn: float = 25.4e-3          # button diameter, m
    t_btn: float = 7.62e-3          # button body thickness, m (0.30 in.)
    carrier: tuple = (44e-3, 32e-3, 1.6e-3)   # fused quartz carrier, m
    coupon: tuple = (20e-3, 20e-3, 0.5e-3)    # Si coupon, m
    r_wall: float = 0.040           # equivalent near-wall radius of the cell, m (2.5 in. tube arms: 30 mm walls; 30 to 50)
    t_wall_c: float = 30.0          # cooled cell wall, C (agent-proposed 20 to 40)
    p_pa: float = 88.0e3            # cell pressure: Provo ambient 86 kPa plus the vent check valve (G112, 1/3 psig)
    # radiative properties (agent-proposed ranges, see README)
    eps_face: float = 0.45          # bare button face (alumina + Pt/Rh wire), 0.30 to 0.60
    eps_top: float = 0.70           # carrier top with coupon, effective incl. transmitted button radiation, 0.50 to 0.85
    eps_q: float = 0.70             # quartz overhang, each face, 0.50 to 0.85
    eps_int: float = 0.45           # button face to carrier underside, effective emissivity of the gap, 0.3 to 0.6
    k_q: float = 1.9                # fused quartz conductivity near 900 K, W/m/K (1.6 to 2.2)
    gap: float = 0.10e-3            # mean gas gap between face and carrier, m (0.02 to 0.5 mm, log-uniform)
    # gas-loss model form factor (multiplies the convective part; 0.7 to 1.4) and vendor-curve factor
    conv_factor: float = 1.0
    vendor_factor: float = 1.0      # +-15 % on HeatWave's estimated in-vacuum power
    # supply (TDK-Lambda Z20-10-U): 20 V, 10 A
    v_max: float = 20.0
    i_max: float = 10.0
    # lumped heat capacity of button + stem + carrier + coupon + share of clamp, J/K (20 to 35)
    heat_capacity: float = 27.0


# ---------------------------------------------------------------- vendor calibration
def vacuum_fit():
    """Fit P = a (T - Tw) + b sigma (T^4 - Tw^4) to HeatWave's three in-vacuum points (Tw = 25 C)."""
    tw = 25.0 + T0
    T = np.array([v[0] for v in VENDOR]) + T0
    P = np.array([v[3] for v in VENDOR])
    res = least_squares(lambda x: x[0] * (T - tw) + x[1] * SIGMA * (T**4 - tw**4) - P,
                        x0=[0.05, 1e-4], bounds=([0, 0], [np.inf, np.inf]))
    a, b = res.x
    pred = a * (T - tw) + b * SIGMA * (T**4 - tw**4)
    return a, b, pred, P


def resistance_fit():
    """Wire resistance R(T) = V/I at HeatWave's three points; quadratic in T (C)."""
    T = np.array([v[0] for v in VENDOR])
    R = np.array([v[1] / v[2] for v in VENDOR])
    c = np.polyfit(T, R, 2)
    return c, R


_A, _B, _, _ = vacuum_fit()
_RC, _ = resistance_fit()


def p_vac_bare(tc: float, p: Params) -> float:
    tw = 25.0 + T0
    T = tc + T0
    return p.vendor_factor * (_A * (T - tw) + _B * SIGMA * (T**4 - tw**4))


def r_wire(tc: float) -> float:
    """Hot resistance (ohm); below 800 C the quadratic is held to a linear extrapolation of its 800 C slope."""
    if tc >= 800.0:
        return float(np.polyval(_RC, tc))
    slope = float(np.polyval(np.polyder(_RC), 800.0))
    return float(np.polyval(_RC, 800.0) + slope * (tc - 800.0))


# ---------------------------------------------------------------- gas
def kirchhoff(t_hot_k: float, t_cold_k: float, X: dict, p: Params, n: int = 24) -> float:
    """Integral of k dT from t_cold to t_hot (W/m), Gauss-Legendre in T."""
    if t_hot_k <= t_cold_k:
        return 0.0
    x, w = np.polynomial.legendre.leggauss(n)
    T = 0.5 * (t_hot_k - t_cold_k) * x + 0.5 * (t_hot_k + t_cold_k)
    k = np.array([props(float(t), p.p_pa, X)["k"] for t in T])
    return float(0.5 * (t_hot_k - t_cold_k) * np.sum(w * k))


def nusselt(t_hot_k: float, X: dict, p: Params, r_i: float, u: float) -> tuple[float, float, float]:
    """Equivalent-sphere Nusselt number (based on D_i = 2 r_i): conduction to the enclosure plus convection."""
    tw = p.t_wall_c + T0
    tf = 0.5 * (t_hot_k + tw)
    g = props(tf, p.p_pa, X)
    d = 2 * r_i
    ra = 9.81 * (t_hot_k - tw) / tf * d**3 / (g["nu"] * g["alpha"])
    pr = g["Pr"]
    nu_nat = 0.589 * ra**0.25 / (1 + (0.469 / pr) ** (9 / 16)) ** (4 / 9)
    re = u * d / g["nu"]
    nu_f = (0.4 * re**0.5 + 0.06 * re ** (2 / 3)) * pr**0.4
    nu_cond = 2 * p.r_wall / (p.r_wall - r_i)
    nu_conv = p.conv_factor * (nu_nat**3 + nu_f**3) ** (1 / 3)
    return nu_cond + nu_conv, nu_cond, ra


@dataclass
class GasCase:
    name: str
    sccm: dict            # flows by species (Cantera names)
    note: str = ""

    def jet_velocity(self, t_gas_k: float, p: Params) -> float:
        """Mean velocity at the preheat tube exit (20.5 mm ID, growth G2), m/s; the jet reaches the carrier edge."""
        q_std = sum(self.sccm.values()) * 1e-6 / 60.0         # m3/s at 0 C, 1 atm (Alicat standard is 25 C: +9 %, inside the range)
        q = q_std * (t_gas_k / T0) * (101325.0 / p.p_pa)
        return q / (math.pi / 4 * 0.0205**2)

    @property
    def X(self) -> dict:
        return {k: v for k, v in self.sccm.items() if v > 0}


# ---------------------------------------------------------------- carrier overhang fin
def annular_fin(tb_k: float, p: Params, h_gas: float, r1: float, r2: float, n: int = 200):
    """Heat (W) leaving the annular overhang (r1..r2) of the carrier: in-plane conduction, radiation and
    gas loss from both faces, insulated tip. Solved with solve_bvp; returns (q, tip temperature K)."""
    tw = p.t_wall_c + T0
    t = p.carrier[2]

    def f(r, y):
        T, q = y            # q = -k t r dT/dr (W per radian)
        dT = -q / (p.k_q * t * r)
        loss = 2 * (p.eps_q * SIGMA * (T**4 - tw**4) + h_gas * (T - tw))   # both faces
        dq = -loss * r
        return np.vstack([dT, dq])

    def bc(ya, yb):
        return np.array([ya[0] - tb_k, yb[1]])

    r = np.linspace(r1, r2, n)
    y0 = np.vstack([np.linspace(tb_k, 0.6 * tb_k + 0.4 * tw, n), np.linspace(1.0, 0.0, n)])
    sol = solve_bvp(f, bc, r, y0, tol=1e-6, max_nodes=20000)
    if not sol.success:
        raise RuntimeError("fin solve failed: " + sol.message)
    q_total = 2 * math.pi * sol.sol(r1)[1]
    return float(q_total), float(sol.sol(r2)[0])


def annular_fin_linear_analytic(m: float, r1: float, r2: float, k: float, t: float, theta_b: float) -> float:
    """Analytic heat rate of a linear annular fin with insulated tip (Incropera Table 3.5), W."""
    from scipy.special import i0, i1, k0, k1
    num = k1(m * r1) * i1(m * r2) - i1(m * r1) * k1(m * r2)
    den = k0(m * r1) * i1(m * r2) + i0(m * r1) * k1(m * r2)
    return 2 * math.pi * k * r1 * t * theta_b * m * num / den


# ---------------------------------------------------------------- steady state
def steady(t_sub_c: float, case: GasCase, p: Params, t_gas_c: float = 750.0) -> dict:
    """Electrical power to hold the carrier center (substrate) at t_sub_c in gas case `case`."""
    tw = p.t_wall_c + T0
    tc = t_sub_c + T0
    L, W, t = p.carrier
    a_face = math.pi * p.d_btn**2 / 4
    a_side = math.pi * p.d_btn * p.t_btn
    a_back = a_face
    a_carrier_top = L * W
    r1 = p.d_btn / 2
    r2 = math.sqrt((L * W - a_face) / math.pi + r1**2)      # equivalent annulus of the overhang
    a_hot = a_carrier_top + (L * W - a_face) + 2 * (L + W) * t + a_side + a_back
    r_i = math.sqrt(a_hot / (4 * math.pi))
    u = case.jet_velocity(t_gas_c + T0, p)
    X = case.X if case.X else {"AR": 1.0}
    vacuum = not case.X

    def h_equiv(t_hot_k):
        """Gas heat flux per unit area at surface temperature t_hot_k, as (q'' , h_eff)."""
        if vacuum:
            return 0.0, 0.0
        nu, _, _ = nusselt(t_hot_k, X, p, r_i, u)
        phi = kirchhoff(t_hot_k, tw, X, p)
        qpp = nu / (2 * r_i) * phi
        return qpp, qpp / (t_hot_k - tw)

    # carrier: top over the button, gas on top over the button, overhang fin
    q_gas_c, h_c = h_equiv(tc)
    q_top = p.eps_top * SIGMA * (tc**4 - tw**4) * a_face + q_gas_c * a_face
    q_fin, t_tip = annular_fin(tc, p, h_c, r1, r2)
    q_edges = (p.eps_q * SIGMA * (t_tip**4 - tw**4) + h_c * (t_tip - tw)) * 2 * (L + W) * t
    p_carrier = q_top + q_fin + q_edges

    # button temperature: the interface passes p_carrier by gas conduction across the gap plus radiation
    def interface(tb):
        tm = 0.5 * (tb + tc)
        k_gap = 0.0 if vacuum else props(tm, p.p_pa, X)["k"]
        g_cond = k_gap * a_face / p.gap
        g_rad = SIGMA * a_face / (2 / p.eps_int - 1) * (tb**4 - tc**4)
        return g_cond * (tb - tc) + g_rad - p_carrier

    tb = brentq(interface, tc, tc + 1500.0)
    t_btn_c = tb - T0
    p_face_bare = p.eps_face * SIGMA * a_face * (tb**4 - tw**4)
    p_rest = max(p_vac_bare(t_btn_c, p) - p_face_bare, 0.25 * p_vac_bare(t_btn_c, p))
    q_gas_b, _ = h_equiv(tb)
    p_gas_btn = q_gas_b * (a_side + a_back)
    p_el = p_rest + p_carrier + p_gas_btn
    r = r_wire(t_btn_c + 25.0)          # wire about 25 K above the body thermocouple (agent-proposed)
    i = math.sqrt(p_el / r)
    v = i * r
    p_avail = min(p.i_max**2 * r, p.v_max**2 / r)
    return {
        "case": case.name, "t_sub_c": t_sub_c, "t_btn_c": t_btn_c, "p_el_w": p_el, "p_rest_w": p_rest,
        "p_carrier_w": p_carrier, "p_fin_w": q_fin, "p_gas_btn_w": p_gas_btn, "current_a": i, "voltage_v": v,
        "r_ohm": r, "p_avail_w": p_avail, "margin_w": p_avail - p_el, "jet_m_s": u, "fin_tip_c": t_tip - T0,
        "gas_frac": 0.0 if vacuum else (q_gas_c * a_face + h_c * 0 + p_gas_btn) / p_el,
    }


CASES = {
    "vacuum": GasCase("vacuum", {}, "no gas (HeatWave's rating condition)"),
    "ar_purge": GasCase("Ar 1000 sccm (purge, cool)", {"AR": 1000}),
    "anneal": GasCase("anneal Ar 400 / H2 200", {"AR": 400, "H2": 200}),
    "grow": GasCase("grow Ar 400 / H2 200 / C2H4 100", {"AR": 400, "H2": 200, "C2H4": 100}, "baseline recipe"),
    "grow_byu": GasCase("BYU-type 1200 sccm: H2 600 / C2H4 400 / Ar 200", {"H2": 600, "C2H4": 400, "AR": 200},
                        "agent-proposed H2-rich mix at REQ-302's 1200 sccm"),
    "grow_he": GasCase("He 400 / H2 200 / C2H4 100", {"HE": 400, "H2": 200, "C2H4": 100}, "He carrier (G27)"),
    "infiltrate": GasCase("infiltrate Ar 400 / C2H4 100", {"AR": 400, "C2H4": 100}, "REQ-312, 800 to 900 C"),
}


# ---------------------------------------------------------------- transient (ramp and cool-down)
def transient(t_set_c: float, case: GasCase, p: Params, ramp_c_per_min: float, t0_c: float = 25.0,
              dt: float = 1.0, hold_s: float = 0.0, cool_to_c: float | None = None, max_s: float = 7200):
    """Lumped stage: C dT/dt = P_el - P_loss(T). The controller follows the ramp, limited by the supply.
    Heat-up from t0_c to t_set_c, hold, then (if cool_to_c) heater off until the substrate is below it.
    Returns arrays (time s, T C, P_el W) and the times reached."""
    # loss curve: P_loss(T) = steady-state power at T (the heater holds T in steady state)
    grid = np.linspace(min(t0_c, 25.0) + 5.0, t_set_c + 60.0, 18)
    loss = np.array([steady(float(tt), case, p)["p_el_w"] if tt > 60 else 0.0 for tt in grid])
    avail = np.array([steady(float(tt), case, p)["p_avail_w"] if tt > 60 else p.i_max**2 * r_wire(25.0) for tt in grid])

    def ploss(T):
        return float(np.interp(T, grid, loss)) if T > grid[0] else 0.0

    def pavail(T):
        return float(np.interp(T, grid, avail))

    ts, Ts, Ps = [0.0], [t0_c], [0.0]
    T, tt = t0_c, 0.0
    t_reach = None
    while tt < max_s:
        target = min(t_set_c, t0_c + ramp_c_per_min / 60.0 * tt)
        # ideal controller: power that would put T on target at the next step, clipped to [0, available]
        need = ploss(T) + p.heat_capacity * (min(t_set_c, t0_c + ramp_c_per_min / 60.0 * (tt + dt)) - T) / dt
        pe = min(max(need, 0.0), pavail(T))
        T += dt * (pe - ploss(T)) / p.heat_capacity
        tt += dt
        ts.append(tt); Ts.append(T); Ps.append(pe)
        if t_reach is None and T >= t_set_c - 3.0:
            t_reach = tt
        if t_reach is not None and tt >= t_reach + hold_s:
            break
    t_cool = None
    if cool_to_c is not None:
        tc0 = tt
        while tt < tc0 + max_s:
            T += dt * (0.0 - ploss(T)) / p.heat_capacity
            tt += dt
            ts.append(tt); Ts.append(T); Ps.append(0.0)
            if T <= cool_to_c:
                t_cool = tt - tc0
                break
    return np.array(ts), np.array(Ts), np.array(Ps), t_reach, t_cool


# ---------------------------------------------------------------- checks
def check() -> dict:
    out = {}
    a, b, pred, P = vacuum_fit()
    out["vacuum_fit"] = {"a_W_per_K": a, "eps_area_cm2": b * 1e4, "pred_W": pred.tolist(), "vendor_W": P.tolist(),
                         "max_dev_pct": float(np.max(np.abs(pred / P - 1)) * 100)}
    c, R = resistance_fit()
    out["resistance_ohm"] = {"vendor": R.tolist(), "r_650": r_wire(650), "r_750": r_wire(750), "r_900": r_wire(900)}
    # Kirchhoff conduction vs finite-difference spherical conduction with k(T) in Ar/H2
    p = Params()
    X = {"AR": 400, "H2": 200}
    ri, ro, thot, tcold = 0.017, 0.040, 1023.15, 303.15
    q_kirch = 4 * math.pi * ri * ro / (ro - ri) * kirchhoff(thot, tcold, X, p)
    n = 400
    r = np.linspace(ri, ro, n)
    T = np.linspace(thot, tcold, n)
    for _ in range(60):     # Picard iteration on k(T): d/dr(r^2 k dT/dr) = 0
        k = np.array([props(float(t), p.p_pa, X)["k"] for t in T])
        kf = 0.5 * (k[1:] + k[:-1]) * (0.5 * (r[1:] + r[:-1])) ** 2 / np.diff(r)
        A = np.zeros((n, n)); rhs = np.zeros(n)
        A[0, 0] = A[-1, -1] = 1.0; rhs[0], rhs[-1] = thot, tcold
        for j in range(1, n - 1):
            A[j, j - 1], A[j, j + 1] = kf[j - 1], kf[j]
            A[j, j] = -(kf[j - 1] + kf[j])
        Tn = np.linalg.solve(A, rhs)
        if np.max(np.abs(Tn - T)) < 1e-6:
            T = Tn
            break
        T = Tn
    k = np.array([props(float(t), p.p_pa, X)["k"] for t in T])
    q_fd = float(-4 * math.pi * (0.5 * (r[0] + r[1])) ** 2 * 0.5 * (k[0] + k[1]) * (T[1] - T[0]) / (r[1] - r[0]))
    out["kirchhoff_vs_fd"] = {"q_kirchhoff_W": q_kirch, "q_fd_W": q_fd, "dev_pct": 100 * (q_fd / q_kirch - 1)}
    # fin solver vs analytic linear annular fin (radiation off, small temperature rise, constant h)
    p2 = replace(p, eps_q=0.0, t_wall_c=25.0)
    h = 20.0
    q_num, _ = annular_fin(T0 + 25.0 + 1.0, p2, h, 0.0127, 0.0212)
    m = math.sqrt(2 * h / (p2.k_q * p2.carrier[2]))
    q_an = annular_fin_linear_analytic(m, 0.0127, 0.0212, p2.k_q, p2.carrier[2], 1.0)
    out["fin_vs_analytic"] = {"q_num_W": q_num, "q_analytic_W": q_an, "dev_pct": 100 * (q_num / q_an - 1)}
    # relative gas penalty against Hart 2006 (MIT thesis, Fig. 6-14 read at a constant 4.87 A: Ar/H2 about +15 %
    # and He/H2 about +25 % over Ar; H2 fractions not stated). Same total flow, substrate at 800 C.
    ar = steady(800.0, GasCase("Ar 600", {"AR": 600}), p)["p_el_w"]
    arh = steady(800.0, GasCase("Ar 400 / H2 200", {"AR": 400, "H2": 200}), p)["p_el_w"]
    heh = steady(800.0, GasCase("He 400 / H2 200", {"HE": 400, "H2": 200}), p)["p_el_w"]
    out["hart_2006_relative"] = {"ArH2_over_Ar_pct": 100 * (arh / ar - 1), "HeH2_over_Ar_pct": 100 * (heh / ar - 1),
                                 "hart_ArH2_pct": 15.0, "hart_HeH2_pct": 25.0,
                                 "note": "Hart's 5 cm2 Si platform also loses heat to its electrodes; indicative only"}
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--table", action="store_true")
    a = ap.parse_args()
    res = {}
    if a.check:
        res["checks"] = check()
        print(json.dumps(res["checks"], indent=1))
        OUT.mkdir(exist_ok=True)
        (OUT / "stage_heater_checks.json").write_text(json.dumps(res["checks"], indent=1))
    if a.table:
        p = Params()
        rows = []
        for key, case in CASES.items():
            temps = [650, 750, 850, 900] if key != "infiltrate" else [800, 850, 900]
            for tsub in temps:
                s = steady(float(tsub), case, p)
                rows.append(s)
                print(f"{case.name:45s} {tsub:5.0f} C: P {s['p_el_w']:6.1f} W  btn {s['t_btn_c']:6.0f} C  "
                      f"I {s['current_a']:5.2f} A  V {s['voltage_v']:5.2f}  avail {s['p_avail_w']:5.1f} W  "
                      f"(rest {s['p_rest_w']:.0f}, carrier {s['p_carrier_w']:.0f}, fin {s['p_fin_w']:.0f}, gas btn {s['p_gas_btn_w']:.0f})")
        res["table"] = rows
        OUT.mkdir(exist_ok=True)
        (OUT / "stage_heater_nominal.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
