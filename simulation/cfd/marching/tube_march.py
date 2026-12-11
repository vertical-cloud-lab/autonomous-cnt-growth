"""Preheat tube, first-cut model: steady laminar gas flow through the MTI quartz tube from the inlet cap to the
outlet in the cell, with the furnace wall profile inside the furnace and the tube's own heat balance outside it.

Why: Run 3 (gas chemistry) needs the gas temperature history before the OpenFOAM runs land, and the OpenFOAM
model needs an independent check. This is a parabolic (marching) 2D axisymmetric energy solve:

    G(r) cp(T) dT/dx = (1/r) d/dr (k(T) r dT/dr),   G(r) = 2 G_m (1 - r^2/R^2),  G_m = mdot / (pi R^2)

Assumptions (each one is checked or bracketed by the OpenFOAM runs, see ../README.md):
- mass flux profile stays parabolic (developed laminar flow); no axial conduction (Peclet Re Pr is 4 to 30 here,
  so steep wall steps are smeared over a few mm in reality); no buoyancy (secondary flow in the horizontal tube
  speeds up heating, so this is conservative for heat-up); frozen composition (no pyrolysis heat);
- wall: inside the furnace the quartz inner wall equals the furnace profile (quartz conduction resistance
  2.25 mm / 1.4 W/m/K = 0.0016 m2K/W, against 1/h_gas of 0.02 to 0.1 m2K/W); outside it, the wall temperature
  balances the gas-side flux against natural convection and radiation (per zone, ZONE_BC below);
- properties: Cantera 3.2 gri30.yaml, mixture-averaged transport, ideal gas at 1 atm.

Usage: python tube_march.py [--out ../out] [--nr 40] [--dx 0.25]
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

SIGMA = 5.670374419e-8
P_ATM = 101325.0
T_STD, P_STD = 273.15, 101325.0        # sccm reference: 0 C, 1 atm (design/growth/analysis/sizing.py T_STD)
T_ROOM = 298.15

# Recipes (mole fractions from the sccm in design/growth/analysis/sizing.py RECIPES)
COMPOSITIONS = {
    "byuA": {"H2": 500.0, "C2H4": 700.0},          # BYU growth A, 1200 sccm (Hutchison 2008), REQ-302's flow
    "byuB": {"H2": 193.0, "C2H4": 129.0},          # BYU growth B, 322 sccm (Wood 2011)
    "infil": {"AR": 199.5, "C2H4": 189.9},         # BYU carbon infiltration, 389.4 sccm (Wood 2011)
    "mit": {"H2": 302.0, "C2H4": 121.0, "AR": 175.0},  # MIT cold-wall, 598 sccm (Giannetto 2023)
}


def furnace_profile(xi_mm: np.ndarray, t_set: float, g100: float = 0.85, t_end: float = T_ROOM) -> np.ndarray:
    """Quartz wall temperature inside the furnace against distance from the heated-zone center (K).

    Assumed shape until MTI's chart is digitized: flat (+-2 C) over the 60 mm uniform zone MTI quotes at 600 C,
    then a Gaussian fall-off set by g100 = fraction of the rise left at the end of the 200 mm heated zone.
    """
    a = np.abs(xi_mm)
    ld = (G.HEATED_HALF - G.UNIFORM_HALF) / math.sqrt(-math.log(g100))
    g = np.where(a <= G.UNIFORM_HALF, 1.0, np.exp(-((a - G.UNIFORM_HALF) / ld) ** 2))
    return t_end + (t_set - t_end) * g


class Props:
    """Mixture properties against T at 1 atm, tabulated from Cantera."""

    def __init__(self, sccm: dict[str, float], p: float = P_ATM):
        gas = ct.Solution("gri30.yaml", transport_model="mixture-averaged")
        tot = sum(sccm.values())
        self.X = {k: v / tot for k, v in sccm.items()}
        self.T = np.linspace(280.0, 1500.0, 245)
        cols = {"rho": [], "cp": [], "k": [], "mu": [], "D_C2H4": []}
        for t in self.T:
            gas.TPX = t, p, self.X
            cols["rho"].append(gas.density)
            cols["cp"].append(gas.cp_mass)
            cols["k"].append(gas.thermal_conductivity)
            cols["mu"].append(gas.viscosity)
            cols["D_C2H4"].append(gas.mix_diff_coeffs[gas.species_index("C2H4")])
        self.tab = {k: np.array(v) for k, v in cols.items()}
        gas.TPX = T_STD, P_STD, self.X
        self.rho_std = gas.density
        self.mw = gas.mean_molecular_weight

    def __call__(self, name: str, t):
        return np.interp(t, self.T, self.tab[name])


def air_natconv_h(t_w: float, d_o: float, t_inf: float = T_ROOM) -> float:
    """Churchill-Chu natural convection from a horizontal cylinder in air (W/m2/K)."""
    air = AIR
    tf = 0.5 * (t_w + t_inf)
    air.TP = tf, P_ATM
    nu = air.viscosity / air.density
    alpha = air.thermal_conductivity / (air.density * air.cp_mass)
    ra = 9.81 * (1.0 / tf) * abs(t_w - t_inf) * d_o ** 3 / (nu * alpha) + 1e-12
    pr = nu / alpha
    nu_d = (0.60 + 0.387 * ra ** (1 / 6) / (1 + (0.559 / pr) ** (9 / 16)) ** (8 / 27)) ** 2
    return nu_d * air.thermal_conductivity / d_o


AIR = ct.Solution("air.yaml")

# External condition on the quartz outer surface outside the furnace, per zone (agent-set, bracketed in README):
#   kind 'air': natural convection (Churchill-Chu) + radiation, eps_q, to the room at 25 C
#   kind 'contact': conductance h to metal at t_metal (KF coupling: 0.39 mm radial gap to the coupling bore)
#   kind 'annulus': conduction across the process-gas annulus to the adapter bore + radiation (eps_eff)
#   kind 'cell': convection h to the cell gas at t_gas + radiation to the water-cooled arm at t_wall
EPS_QUARTZ = 0.80
ZONE_BC = {
    "inlet_air": {"kind": "air"},
    "outlet_air": {"kind": "air"},
    "kf_coupling": {"kind": "contact", "h": 100.0, "t_metal": 303.15},
    "kf_gap": {"kind": "contact", "h": 100.0, "t_metal": 303.15},
    "cf_adapter": {"kind": "annulus", "t_metal": 303.15, "eps_s": 0.30},
    "cell_arm": {"kind": "cell", "h": 10.0, "t_gas": 353.15, "t_wall": 303.15},
}


def q_out(zone: str, t_w: float, props: Props) -> tuple[float, float]:
    """Heat loss per unit outer area (W/m2) at wall temperature t_w and its derivative d q / d t_w."""
    bc = ZONE_BC[zone]
    d_o = G.TUBE_OD * 1e-3
    if bc["kind"] == "air":
        h = air_natconv_h(t_w, d_o)
        q = h * (t_w - T_ROOM) + EPS_QUARTZ * SIGMA * (t_w ** 4 - T_ROOM ** 4)
        dq = h + 4 * EPS_QUARTZ * SIGMA * t_w ** 3
    elif bc["kind"] == "contact":
        q = bc["h"] * (t_w - bc["t_metal"])
        dq = bc["h"]
    elif bc["kind"] == "annulus":
        r_o, r_b = d_o / 2, G.ADAPTER_BORE * 1e-3 / 2
        k = float(props("k", 0.5 * (t_w + bc["t_metal"])))
        h = k / (r_o * math.log(r_b / r_o))
        eps = 1.0 / (1 / EPS_QUARTZ + (r_o / r_b) * (1 / bc["eps_s"] - 1))
        q = h * (t_w - bc["t_metal"]) + eps * SIGMA * (t_w ** 4 - bc["t_metal"] ** 4)
        dq = h + 4 * eps * SIGMA * t_w ** 3
    else:  # cell
        q = bc["h"] * (t_w - bc["t_gas"]) + EPS_QUARTZ * SIGMA * (t_w ** 4 - bc["t_wall"] ** 4)
        dq = bc["h"] + 4 * EPS_QUARTZ * SIGMA * t_w ** 3
    return q, dq


def zone_at(x: float) -> str:
    for name, x0, x1 in G.zones():
        if x0 - 1e-9 <= x <= x1 + 1e-9:
            return name
    raise ValueError(x)


def march(comp: str, q_sccm: float, t_set_c: float, nr: int = 40, dx_mm: float = 0.25, g100: float = 0.85,
          furnace_on: bool = True) -> dict:
    props = Props(COMPOSITIONS[comp])
    R = G.TUBE_ID * 1e-3 / 2
    A = math.pi * R ** 2
    mdot = q_sccm * 1e-6 / 60.0 * props.rho_std           # kg/s
    gm = mdot / A
    # finite-volume radial grid, cell centers rc, faces rf
    rf = np.linspace(0.0, R, nr + 1)
    rc = 0.5 * (rf[1:] + rf[:-1])
    vol = 0.5 * (rf[1:] ** 2 - rf[:-1] ** 2)               # per radian, per unit length
    gr = 2 * gm * (1 - (rc / R) ** 2)                      # mass flux at cell centers
    # cell-averaged mass flux so that sum(g*vol)*2pi = mdot exactly
    gr = gr * (mdot / (2 * math.pi * np.sum(gr * vol)))
    t_set = t_set_c + 273.15
    x0, x1 = G.X_TUBE_START, G.X_TUBE_END
    nx = int(round((x1 - x0) / dx_mm)) + 1
    xs = np.linspace(x0, x1, nx)
    T = np.full(nr, T_ROOM)
    rows = []
    t_b_acc = t_c_acc = 0.0
    tw_prev = T_ROOM
    for i, x in enumerate(xs):
        zone = zone_at(x)
        if i > 0:
            dx = (xs[i] - xs[i - 1]) * 1e-3
            furnace = zone.startswith("furnace")
            for _it in range(4 if not furnace else 1):
                if furnace:
                    tw = float(furnace_profile(np.array([x - G.X_FURNACE_C]), t_set if furnace_on else T_ROOM, g100)[0])
                else:
                    tw = tw_prev
                k_c = props("k", T)
                cp_c = props("cp", T)
                # face conductances (per radian): k r / dr
                kf = np.zeros(nr + 1)
                kf[1:-1] = 0.5 * (k_c[1:] + k_c[:-1]) * rf[1:-1] / (rc[1:] - rc[:-1])
                kw = k_c[-1] * rf[-1] / (rf[-1] - rc[-1])      # last cell center to the wall
                a = np.zeros(nr); b = np.zeros(nr); c = np.zeros(nr); d = np.zeros(nr)
                for j in range(nr):
                    conv = gr[j] * cp_c[j] * vol[j] / dx
                    b[j] = conv + kf[j] + kf[j + 1]
                    d[j] = conv * T_prev_step[j] if i > 0 else conv * T[j]
                    if j > 0:
                        a[j] = -kf[j]
                    if j < nr - 1:
                        c[j] = -kf[j + 1]
                if furnace:
                    b[-1] += kw
                    d[-1] += kw * tw
                    Tn = _thomas(a, b, c, d)
                else:
                    # Robin: per radian, heat from gas to wall kw (T_last - tw) = q_out(tw) * R_o / 1 (outer area per
                    # radian and length = R_o); solve together with a Newton update on tw
                    r_o = G.TUBE_OD * 1e-3 / 2
                    bb = b.copy(); bb[-1] += kw
                    t_a = _thomas(a, bb, c, d)                   # wall at 0 K
                    unit = np.zeros(nr); unit[-1] = kw
                    t_b = _thomas(a, bb, c, unit)                # response to a 1 K wall
                    for _n in range(50):
                        q, dq = q_out(zone, tw, props)
                        f = kw * (t_a[-1] + tw * t_b[-1] - tw) - q * r_o
                        df = kw * (t_b[-1] - 1.0) - dq * r_o
                        step = -f / df
                        tw += step
                        if abs(step) < 1e-6:
                            break
                    Tn = t_a + tw * t_b
                tw_prev = tw
            T_prev_step[:] = Tn
            T = Tn.copy()
        else:
            T_prev_step = T.copy()
            tw = T_ROOM
        cp_c = props("cp", T)
        t_b = float(np.sum(gr * cp_c * T * vol) / np.sum(gr * cp_c * vol))
        rho_b = float(props("rho", t_b))
        u_m = mdot / (A * rho_b)
        u_c = gr[0] / float(props("rho", T[0]))
        if i > 0:
            dxm = (xs[i] - xs[i - 1]) * 1e-3
            t_b_acc += dxm / u_m
            t_c_acc += dxm / u_c
        rows.append((x, zone, tw, T[0], t_b, u_c, u_m, t_b_acc, t_c_acc, rho_b))
    keys = ["x_mm", "zone", "T_wall_K", "T_center_K", "T_bulk_K", "u_center_m_s", "u_mean_m_s", "t_bulk_s",
            "t_center_s", "rho_bulk_kg_m3"]
    out = {k: [r[n] for r in rows] for n, k in enumerate(keys)}
    out["meta"] = {"comp": comp, "X": props.X, "q_sccm": q_sccm, "t_set_C": t_set_c, "g100": g100, "nr": nr,
                   "dx_mm": dx_mm, "mdot_kg_s": mdot, "Re_inlet": 2 * R * gm / float(props("mu", T_ROOM)),
                   "Re_hot": 2 * R * gm / float(props("mu", t_set)),
                   "Pr_hot": float(props("cp", t_set) * props("mu", t_set) / props("k", t_set)),
                   "Sc_C2H4_hot": float(props("mu", t_set) / (props("rho", t_set) * props("D_C2H4", t_set)))}
    return out


def _thomas(a, b, c, d):
    n = len(d)
    cp = np.zeros(n); dp = np.zeros(n)
    cp[0] = c[0] / b[0]; dp[0] = d[0] / b[0]
    for i in range(1, n):
        m = b[i] - a[i] * cp[i - 1]
        cp[i] = c[i] / m if i < n - 1 else 0.0
        dp[i] = (d[i] - a[i] * dp[i - 1]) / m
    x = np.zeros(n)
    x[-1] = dp[-1]
    for i in range(n - 2, -1, -1):
        x[i] = dp[i] - cp[i] * x[i + 1]
    return x


def hot_metrics(res: dict, t_set_c: float) -> dict:
    """Residence-time measures in the preheat zone (bulk and centerline)."""
    x = np.array(res["x_mm"]); tb = np.array(res["T_bulk_K"]); tc = np.array(res["T_center_K"])
    um = np.array(res["u_mean_m_s"]); uc = np.array(res["u_center_m_s"])
    t_set = t_set_c + 273.15
    dx = np.gradient(x) * 1e-3
    out = {}
    for d in (10.0, 25.0, 50.0):
        out[f"t_bulk_within_{d:.0f}K_s"] = float(np.sum((dx / um)[tb >= t_set - d]))
        out[f"t_center_within_{d:.0f}K_s"] = float(np.sum((dx / uc)[tc >= t_set - d]))
    inz = (x >= G.X_FURNACE_C - G.HEATED_HALF) & (x <= G.X_FURNACE_C + G.HEATED_HALF)
    out["t_bulk_in_heated_zone_s"] = float(np.sum((dx / um)[inz]))
    out["t_center_in_heated_zone_s"] = float(np.sum((dx / uc)[inz]))
    out["T_bulk_max_K"] = float(tb.max())
    out["T_bulk_outlet_K"] = float(tb[-1]); out["T_center_outlet_K"] = float(tc[-1])
    out["T_wall_outlet_K"] = float(res["T_wall_K"][-1])
    i_seal = int(np.argmin(np.abs(x - G.X_SEAL0)))
    out["T_wall_at_oring_end_K"] = float(res["T_wall_K"][i_seal])
    out["t_bulk_total_s"] = float(res["t_bulk_s"][-1])
    # transit from the heated-zone end to the outlet
    i_end = int(np.argmin(np.abs(x - (G.X_FURNACE_C + G.HEATED_HALF))))
    out["t_bulk_heated_end_to_outlet_s"] = float(res["t_bulk_s"][-1] - res["t_bulk_s"][i_end])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE.parent / "out"))
    ap.add_argument("--nr", type=int, default=40)
    ap.add_argument("--dx", type=float, default=0.25)
    args = ap.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    cases = []
    for q in (200.0, 322.0, 600.0, 1050.0, 1200.0):
        for t in (600.0, 750.0, 900.0, 1000.0):
            cases.append(("byuA", q, t))
    cases += [("byuB", 322.0, 750.0), ("infil", 389.4, 900.0), ("mit", 598.0, 650.0)]
    summary = []
    lines = []
    for comp, q, t in cases:
        res = march(comp, q, t, nr=args.nr, dx_mm=args.dx)
        m = hot_metrics(res, t)
        m.update({"case": f"{comp}-{q:g}sccm-{t:g}C", **{k: v for k, v in res["meta"].items() if k != "X"},
                  "X": res["meta"]["X"]})
        summary.append(m)
        n = len(res["x_mm"])
        stride = max(1, int(round(2.0 / args.dx)))           # every 2 mm
        for i in list(range(0, n, stride)) + ([n - 1] if (n - 1) % stride else []):
            lines.append([m["case"], comp, q, t] + [res[k][i] for k in ("x_mm", "zone", "T_wall_K", "T_center_K",
                         "T_bulk_K", "u_center_m_s", "u_mean_m_s", "t_bulk_s", "t_center_s", "rho_bulk_kg_m3")])
        print(f"{m['case']:26s} Re_hot {m['Re_hot']:5.1f} t_heated(bulk) {m['t_bulk_in_heated_zone_s']:.2f} s "
              f"t_within25K(bulk) {m['t_bulk_within_25K_s']:.2f} s (center {m['t_center_within_25K_s']:.2f}) "
              f"Tmax {m['T_bulk_max_K']-273.15:.0f} C  T_out bulk {m['T_bulk_outlet_K']-273.15:.0f} C "
              f"wall@O-ring {m['T_wall_at_oring_end_K']-273.15:.0f} C")
    hdr = ("case,composition,Q_sccm_0C_1atm,T_preheat_set_C,x_mm,zone,T_wall_K,T_centerline_K,T_bulk_K,"
           "u_centerline_m_s,u_mean_m_s,t_bulk_from_inlet_s,t_centerline_from_inlet_s,rho_bulk_kg_m3")
    with open(out / "profiles_marching.csv", "w") as f:
        f.write(hdr + "\n")
        for r in lines:
            f.write(",".join(f"{v:.6g}" if isinstance(v, float) else str(v) for v in r) + "\n")
    (out / "marching_summary.json").write_text(json.dumps(summary, indent=1))
    print("wrote", out / "profiles_marching.csv", out / "marching_summary.json")


if __name__ == "__main__":
    main()
