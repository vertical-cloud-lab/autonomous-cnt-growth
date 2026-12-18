#!/usr/bin/env python3
"""Option C (hot-wall tube): 1D gas thermal history along the whole tube, from the inlet coupling (x = -800 mm) past
the coupon (x = 0) to the outlet coupling (x = +440 mm), for each preheat setting.

Model (one wall node and one gas node per 5 mm ring of the 50 x 44 mm fused-quartz tube):
- Outside the tube, inside a furnace body: gray radiation to the heater channel's wall plus conduction across the
  5 mm air gap (channel bore 60 mm, params.yaml); the channel's wall follows the furnace profile below.
- Outside the tube, between and beyond the furnace bodies: natural convection (Churchill and Chu, horizontal
  cylinder) and radiation to the room (295 K).
- Inside: gray diffuse radiation between all the bore's rings (exact ring-to-ring view factors of a cylinder from
  the coaxial-disc formula; the two end couplings are black discs at room temperature), laminar convection to the gas
  (Nu = 3.66 with the Hausen entry-length term), and axial conduction along the quartz wall.
- Gas: plug flow, energy only, properties of BYU recipe A from Cantera (props.py); residence time from the local
  density. The gas carries 15.35 mg/s, about 0.045 W/K, so it follows the wall within a few centimeters.

Furnace channel profile (the boundary the 3D case uses too): the set point over the heated length, then a cos^2 fall
to room temperature across the insulated body's end (from the heated zone's end to the body's end, 120 mm): the
heater coil stops at the heated zone's end and the vestibule wall is heated only by the hot zone, falling to near room
temperature at the end plug; the cos^2 has zero slope at both ends. This is agent-proposed: no measured profile of the
MTI OTF-1200X family was found here, and a thermocouple traverse would replace it (see README Limits).

    python options/c_gas1d.py            # writes options/out/c_gas1d_<setting>.csv and options/out/c_gas1d.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = ROOT.parents[1]
sys.path.insert(0, str(ROOT))
import props as P  # noqa: E402

OUT = HERE / "out"
SIGMA = 5.670374419e-8
T_ROOM = 295.15
PARAMS = yaml.safe_load((REPO / "design" / "growth" / "options" / "params.yaml").read_text())
OC = PARAMS["option_c"]
GAS = {"H2": 500, "C2H4": 700}                           # BYU recipe A (sccm)
SCCM = float(OC["gas"]["total_sccm"])
EPS_Q = P.EPS_OUT["quartz"]                              # 0.75, the coupled model's quartz (run 1)
EPS_CH = 0.85                                            # furnace channel (ceramic fiber), agent-proposed
DX = 5.0e-3


def furnace_profile(x_mm, xc, heated, body, t_set_K):
    """Channel wall temperature (K) of one furnace at positions x (mm); NaN outside its body."""
    s = np.abs(np.asarray(x_mm, float) - xc)
    a, b = heated / 2, body / 2
    T = np.full(s.shape, np.nan)
    T[s <= a] = t_set_K
    m = (s > a) & (s <= b)
    T[m] = T_ROOM + (t_set_K - T_ROOM) * np.cos(0.5 * np.pi * (s[m] - a) / (b - a)) ** 2
    return T


def channel(x_mm, t_pre_K, t_growth_K):
    """Channel temperature along x (K) and whether the tube is inside a furnace body there."""
    pf, gf = OC["preheat_furnace"], OC["growth_furnace"]
    T1 = furnace_profile(x_mm, pf["x_center"], pf["heated_length"], pf["body_length"],
                         t_pre_K if t_pre_K is not None else T_ROOM)
    T2 = furnace_profile(x_mm, gf["x_center"], gf["heated_length"], gf["body_length"], t_growth_K)
    inside = ~np.isnan(T1) | ~np.isnan(T2)
    T = np.where(~np.isnan(T2), T2, np.where(~np.isnan(T1), T1, T_ROOM))
    return T, inside


def air(T):
    """Air at 1 atm: conductivity (W/m K), kinematic viscosity (m2/s); Sutherland viscosity, k ~ T^0.81."""
    mu = 1.716e-5 * (T / 273.15) ** 1.5 * (273.15 + 110.4) / (T + 110.4)
    rho = 101325.0 * 0.028965 / (8.314462618 * T)
    k = 0.0241 * (T / 273.15) ** 0.81
    return k, mu / rho


def h_natural(Tw, D=50e-3):
    """Churchill and Chu, horizontal cylinder, air (Pr 0.70), film properties."""
    Tf = 0.5 * (Tw + T_ROOM)
    k, nu = air(Tf)
    Pr = 0.70
    Ra = 9.81 * (1.0 / Tf) * np.abs(Tw - T_ROOM) * D ** 3 / nu ** 2 * Pr
    Nu = (0.60 + 0.387 * Ra ** (1 / 6) / (1 + (0.559 / Pr) ** (9 / 16)) ** (8 / 27)) ** 2
    return Nu * k / D


def disc_vf(L, R):
    """View factor between two coaxial discs of radius R at distance L."""
    X = 2.0 + (L / R) ** 2
    return 0.5 * (X - np.sqrt(X * X - 4.0))


def ring_view_factors(edges, R):
    """F[i, j] between the bore's rings (edges: ring boundaries along the axis, m) and to the two end discs."""
    n = len(edges) - 1
    Ad = math.pi * R * R
    A = 2 * math.pi * R * np.diff(edges)
    # A_i F_ij = Ad [G(b_i; c_j, d_j) - G(a_i; c_j, d_j)] for j downstream of i, G(z0; c, d) = Fdd(c-z0) - Fdd(d-z0)
    a, b = edges[:-1], edges[1:]
    F = np.zeros((n, n))
    for i in range(n):
        j = np.arange(i + 1, n)
        c, d = a[j], b[j]
        G_b = disc_vf(c - b[i], R) - disc_vf(d - b[i], R)
        G_a = disc_vf(c - a[i], R) - disc_vf(d - a[i], R)
        F[i, j] = Ad * (G_b - G_a) / A[i]
    F = F + (F * A[:, None]).T / A[:, None]                      # reciprocity for upstream rings
    for i in range(n):
        F[i, i] = 1.0 - 2.0 * Ad * (1.0 - disc_vf(b[i] - a[i], R)) / A[i]
    # to the end discs (inlet at edges[0], outlet at edges[-1]): Ad F_d->ring / A_i
    f_in = Ad * (disc_vf(a - edges[0], R) - disc_vf(b - edges[0], R)) / A
    f_out = Ad * (disc_vf(edges[-1] - b, R) - disc_vf(edges[-1] - a, R)) / A
    return F, f_in, f_out, A


def gas_tables(gas=None, sccm=None):
    """Gas properties and mass flow (kg/s); BYU recipe A at params.yaml's flow unless a mixture (sccm by species,
    or mole fractions with sccm) is given (options/sweep-c/ passes its cases' mixtures)."""
    gas = GAS if gas is None else gas
    p = P.gas_props(gas)
    mdot = P.mass_flow(gas, SCCM if sccm is None else sccm)
    return p, mdot


def solve(t_pre_C, t_growth_C=None, tube=None, n_outer=30, verbose=False, gas=None, sccm=None):
    """Steady wall and gas temperatures along the tube. Returns a dict of arrays (x in mm, temperatures in K)."""
    t_growth_C = OC["growth_furnace"]["setpoint"] if t_growth_C is None else t_growth_C
    tube = tube or OC["tube"]
    Ro, Ri = tube["od"] / 2e3, tube["id"] / 2e3
    x0, x1 = tube["x_inlet"] / 1e3, tube["x_outlet"] / 1e3
    edges = np.arange(x0, x1 + 1e-9, DX)
    xc = 0.5 * (edges[:-1] + edges[1:])
    n = len(xc)
    F, f_in, f_out, Ai = ring_view_factors(edges, Ri)
    Ao = 2 * math.pi * Ro * DX
    Awall = math.pi * (Ro ** 2 - Ri ** 2)
    Tch, inside = channel(xc * 1e3, None if t_pre_C is None else t_pre_C + 273.15, t_growth_C + 273.15)
    eps_eff = 1.0 / (1.0 / EPS_Q + (Ro / 0.030) * (1.0 / EPS_CH - 1.0))      # concentric cylinders, bore 60 mm
    p, mdot = gas_tables(gas, sccm)
    cp = lambda T: np.interp(T, p["T"], p["cp"])             # noqa: E731
    kg = lambda T: np.interp(T, p["T"], p["k"])              # noqa: E731
    mu = lambda T: np.interp(T, p["T"], p["mu"])             # noqa: E731
    rho = lambda T: np.interp(T, p["T"], p["rho"])           # noqa: E731
    kq = lambda T: np.interp(T, P.T3, P.MAT["quartz"]["k"])  # noqa: E731
    Di = 2 * Ri
    Re = 4 * mdot / (math.pi * Di * mu(600.0))
    eps_i = EPS_Q
    E_end = SIGMA * T_ROOM ** 4
    M = np.eye(n) - (1 - eps_i) * F                          # radiosity: (I - (1-e) F) J = e E + (1-e)(f_in + f_out) E_end
    Minv = np.linalg.inv(M)
    Tw = np.where(inside, Tch, T_ROOM + 20.0)
    Tg = np.full(n, T_ROOM)
    x_entry = xc - x0
    for outer in range(n_outer):
        # gas: exact exponential update per ring with Hausen's developing-flow Nusselt number
        Tg_new = np.empty(n)
        t_in = T_ROOM
        hin = np.empty(n)
        for i in range(n):
            Tm = 0.5 * (t_in + Tw[i])
            Pr = cp(Tm) * mu(Tm) / kg(Tm)
            Gz = Re * Pr * Di / max(x_entry[i], DX)
            Nu = 3.66 + 0.0668 * Gz / (1 + 0.04 * Gz ** (2 / 3))
            hin[i] = Nu * kg(Tm) / Di
            ntu = hin[i] * Ai[i] / (mdot * cp(Tm))
            t_out = Tw[i] + (t_in - Tw[i]) * math.exp(-ntu)
            Tg_new[i] = 0.5 * (t_in + t_out)                 # ring mean, for the wall's convection
            t_in = t_out
        Tg = Tg_new
        # wall: Newton on the ring balances
        for it in range(40):
            E = SIGMA * Tw ** 4
            J = Minv @ (eps_i * E + (1 - eps_i) * (f_in + f_out) * E_end)
            Qrad = Ai * eps_i / (1 - eps_i) * (E - J)            # net radiation leaving the bore face
            dQdE = (Ai * eps_i / (1 - eps_i))[:, None] * (np.eye(n) - Minv * eps_i)
            dE = 4 * SIGMA * Tw ** 3
            hn = h_natural(Tw)
            kgap, _ = air(0.5 * (Tw + Tch))
            hgap = kgap / (Ro * math.log(0.030 / Ro))
            q_out = np.where(inside, eps_eff * SIGMA * (Tch ** 4 - Tw ** 4) + hgap * (Tch - Tw),
                             hn * (T_ROOM - Tw) + EPS_Q * SIGMA * (T_ROOM ** 4 - Tw ** 4)) * Ao
            dq_out = np.where(inside, -4 * eps_eff * SIGMA * Tw ** 3 - hgap,
                              -hn - 4 * EPS_Q * SIGMA * Tw ** 3) * Ao
            K = kq(Tw) * Awall / DX
            cond = np.zeros(n)
            cond[1:] += K[1:] * (Tw[:-1] - Tw[1:])
            cond[:-1] += K[:-1] * (Tw[1:] - Tw[:-1])
            R = q_out - Qrad + hin * Ai * (Tg - Tw) + cond
            Jm = dQdE * (-dE)[None, :]
            Jm[np.diag_indices(n)] += dq_out - hin * Ai
            Jm[np.arange(1, n), np.arange(1, n)] -= K[1:]
            Jm[np.arange(1, n), np.arange(n - 1)] += K[1:]
            Jm[np.arange(n - 1), np.arange(n - 1)] -= K[:-1]
            Jm[np.arange(n - 1), np.arange(1, n)] += K[:-1]
            dT = np.linalg.solve(Jm, -R)
            dT = np.clip(dT, -200, 200)
            Tw = Tw + dT
            if np.max(np.abs(dT)) < 1e-4:
                break
        if verbose:
            print(outer, it, float(np.max(np.abs(dT))), float(Tg.max()))
        if outer > 2 and np.max(np.abs(Tg - Tg_prev)) < 1e-3:
            break
        Tg_prev = Tg.copy()
    # gas temperature at the ring faces (exit of each ring) for the history; residence time from the local density
    Tg_edge = np.empty(n + 1)
    Tg_edge[0] = T_ROOM
    for i in range(n):
        Tm = 0.5 * (Tg_edge[i] + Tw[i])
        ntu = hin[i] * Ai[i] / (mdot * cp(Tm))
        Tg_edge[i + 1] = Tw[i] + (Tg_edge[i] - Tw[i]) * math.exp(-ntu)
    Ab = math.pi * Ri ** 2
    dt = rho(Tg) * Ab * DX / mdot                              # s per ring
    t_edge = np.concatenate([[0.0], np.cumsum(dt)])
    return dict(x_mm=xc * 1e3, edges_mm=edges * 1e3, Tw=Tw, Tg=Tg, Tg_edge=Tg_edge, t_edge=t_edge, dt=dt,
                Tch=Tch, inside=inside, mdot=mdot, eps_eff=eps_eff, Re=Re, hin=hin, Qrad=Qrad, q_out=q_out)


def summarize(r, label):
    x, xe, Tge, te = r["x_mm"], r["edges_mm"], r["Tg_edge"], r["t_edge"]
    pf = OC["preheat_furnace"]
    lo, hi = pf["x_center"] - pf["heated_length"] / 2, pf["x_center"] + pf["heated_length"] / 2
    m = (r["x_mm"] > lo) & (r["x_mm"] < hi)
    tau_pre = float(r["dt"][m].sum())
    i0 = int(np.argmin(np.abs(xe - 0.0)))                     # the coupon's center
    hot = (r["Tg"] > 973.15) & (x < 0.0)
    T_at = lambda xx: float(np.interp(xx, xe, Tge) - 273.15)  # noqa: E731
    Tw_at = lambda xx: float(np.interp(xx, x, r["Tw"]) - 273.15)  # noqa: E731
    t_hot_any = float(r["dt"][(r["Tg"] > 973.15) & (x < 0)].sum())
    return dict(setting=label, mdot_kg_s=r["mdot"], Re=round(float(r["Re"]), 1), eps_eff=round(float(r["eps_eff"]), 3),
                preheat_zone_residence_s=round(tau_pre, 3), preheat_zone_mm=[lo, hi],
                gas_C_leaving_preheat_zone=T_at(hi), gas_C_at_x_m250=T_at(-250.0), gas_C_at_coupon=T_at(0.0),
                wall_C_at_x_m250=Tw_at(-250.0), wall_C_at_coupon=Tw_at(0.0),
                time_inlet_to_coupon_s=round(float(te[i0]), 2),
                time_above_700C_before_coupon_s=round(t_hot_any, 3),
                wall_C_at_outlet_coupling_x440=Tw_at(OC["tube"]["x_outlet"] - 2.5),
                gas_C_at_outlet_coupling_x440=T_at(OC["tube"]["x_outlet"]),
                wall_C_at_inlet_coupling_xm800=Tw_at(OC["tube"]["x_inlet"] + 2.5),
                wall_C_max_downstream_of_body_x220_440=float(r["Tw"][x > 220].max() - 273.15),
                wall_C_at_x=dict((str(v), Tw_at(v)) for v in (-700, -580, -380, -260, -240, -220, -100, 0, 100, 220,
                                                                 260, 300, 350, 400, 437.5)))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    res = {}
    for s in OC["preheat_furnace"]["setpoints"]:
        label = "off" if s in (None, False, "off") else f"{int(s)}"     # YAML reads a bare off as False
        r = solve(None if label == "off" else float(s))
        res[label] = summarize(r, label)
        rows = np.column_stack([r["x_mm"], r["Tch"] - 273.15, r["inside"].astype(int), r["Tw"] - 273.15,
                                r["Tg"] - 273.15, 0.5 * (r["t_edge"][:-1] + r["t_edge"][1:])])
        np.savetxt(OUT / f"c_gas1d_{label}.csv", rows, delimiter=",", fmt="%.4f",
                   header="x_mm,channel_C,inside_furnace,wall_C,gas_C,time_from_inlet_s", comments="")
        print(label, json.dumps({k: res[label][k] for k in ("preheat_zone_residence_s", "gas_C_at_x_m250",
                                                             "gas_C_at_coupon", "time_above_700C_before_coupon_s",
                                                             "wall_C_at_outlet_coupling_x440")}))
    meta = dict(model=__doc__.split("\n")[0], dx_mm=DX * 1e3, eps_quartz=EPS_Q, eps_channel=EPS_CH, T_room_K=T_ROOM,
                gas=GAS, sccm=SCCM, growth_setpoint_C=OC["growth_furnace"]["setpoint"],
                profile="set point over the heated length, cos^2 to room temperature at the body's end")
    (OUT / "c_gas1d.json").write_text(json.dumps(dict(meta=meta, results=res), indent=1) + "\n")


if __name__ == "__main__":
    main()
