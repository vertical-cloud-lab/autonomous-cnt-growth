#!/usr/bin/env python3
"""Option C, the whole tube over time: PR 87's 1D tube model (options/c_gas1d.py: one quartz wall node and one gas node
per 5 mm ring from the inlet coupling at x = -800 mm to the outlet coupling at +440 mm, ring-to-ring radiation in the
bore, Hausen convection, axial conduction, the furnace channels and the room outside) with the wall's heat capacity
added, stepped in time (implicit Euler, Newton on the ring balances each step). The gas stays quasi-steady (it holds
about 0.05 J/K per ring against the wall's 8 J/K).

What it gives that the 3D growth zone (x = -250 to +250) cannot: the tube's ends, where the KF50 couplings and their
FKM O-rings sit, over a heat-up, a day of runs and a cool-down, at every point in cases.py; and the gas entering the
3D domain over time.

Furnace program (both furnaces, each on its own set point; agent-proposed where the maker gives nothing):
- heat-up: the channel follows the controller's ramp (20 C/min, the recipe's heat step) from room temperature, then
  holds: T_ch(x, t) = T_room + (T_ch(x) - T_room) r(t);
- hold: r = 1;
- cool-down: the furnace off and closed, the channel falling toward the room as exp(-t / tau), tau = 45 min (agent
  estimate for a 1.2 kW split-tube furnace with fiber insulation, to be measured: no cooling curve of the OTF-1200X was
  found; opening the split lid shortens it).

    python options/transient-c/tube1d_t.py            # all points: out/tube1d/<point>.csv and out/tube1d/summary.json
"""
from __future__ import annotations

import json
import math
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OPT = HERE.parent
ROOT = OPT.parent
for p in (str(HERE), str(ROOT), str(OPT)):
    if p not in sys.path:
        sys.path.insert(0, p)
import cases as K  # noqa: E402
import c_gas1d as G1  # noqa: E402
import props as P  # noqa: E402

OUT = HERE / "out" / "tube1d"
SIGMA = G1.SIGMA
T_ROOM = G1.T_ROOM
TAU_COOL_S = 2700.0
RHO_Q = 2200.0                    # fused quartz, kg/m3 (props.MAT quartz)


def program(t, mode: str, T_set_K: float, ramp=20.0, tau=TAU_COOL_S):
    """r(t) for the furnace channel: 0 at room temperature, 1 at its set point."""
    if mode == "hold":
        return 1.0
    if mode == "ramp":
        t1 = (T_set_K - T_ROOM) / (ramp / 60.0)
        return min(1.0, t / t1)
    if mode == "cool":
        return math.exp(-t / tau)
    raise ValueError(mode)


class Tube:
    def __init__(self, point: dict, gas_sccm: dict):
        tube = G1.OC["tube"]
        self.Ro, self.Ri = tube["od"] / 2e3, tube["id"] / 2e3
        x0, x1 = tube["x_inlet"] / 1e3, tube["x_outlet"] / 1e3
        DX = G1.DX
        self.edges = np.arange(x0, x1 + 1e-9, DX)
        self.xc = 0.5 * (self.edges[:-1] + self.edges[1:])
        n = self.n = len(self.xc)
        self.F, self.f_in, self.f_out, self.Ai = G1.ring_view_factors(self.edges, self.Ri)
        self.Ao = 2 * math.pi * self.Ro * DX
        self.Awall = math.pi * (self.Ro ** 2 - self.Ri ** 2)
        self.Tp = None if point["Tp_C"] is None else point["Tp_C"] + 273.15
        self.Tf = point["Tf_C"] + 273.15
        self.Tch_ss, self.inside = G1.channel(self.xc * 1e3, self.Tp, self.Tf)
        self.eps_eff = 1.0 / (1.0 / G1.EPS_Q + (self.Ro / 0.030) * (1.0 / G1.EPS_CH - 1.0))
        sccm = sum(gas_sccm.values())
        X = {k: v / sccm for k, v in gas_sccm.items()}
        self.p, self.mdot = G1.gas_tables(X, sccm)
        self.Re = 4 * self.mdot / (math.pi * 2 * self.Ri * self._mu(600.0))
        self.M = np.eye(n) - (1 - G1.EPS_Q) * self.F
        self.Minv = np.linalg.inv(self.M)
        self.x_entry = self.xc - x0
        self.cap = RHO_Q * self.Awall * DX            # J/K per ring times cp
        eps_i = G1.EPS_Q
        self.dQdE = (self.Ai * eps_i / (1 - eps_i))[:, None] * (np.eye(n) - self.Minv * eps_i)

    def _cp(self, T):
        return np.interp(T, self.p["T"], self.p["cp"])

    def _k(self, T):
        return np.interp(T, self.p["T"], self.p["k"])

    def _mu(self, T):
        return np.interp(T, self.p["T"], self.p["mu"])

    def channel(self, r):
        return T_ROOM + (self.Tch_ss - T_ROOM) * r

    def gas(self, Tw):
        n = self.n
        Tg = np.empty(n)
        hin = np.empty(n)
        t_in = T_ROOM
        Di = 2 * self.Ri
        for i in range(n):
            Tm = 0.5 * (t_in + Tw[i])
            Pr = self._cp(Tm) * self._mu(Tm) / self._k(Tm)
            Gz = self.Re * Pr * Di / max(self.x_entry[i], G1.DX)
            Nu = 3.66 + 0.0668 * Gz / (1 + 0.04 * Gz ** (2 / 3))
            hin[i] = Nu * self._k(Tm) / Di
            ntu = hin[i] * self.Ai[i] / (self.mdot * self._cp(Tm))
            t_out = Tw[i] + (t_in - Tw[i]) * math.exp(-ntu)
            Tg[i] = 0.5 * (t_in + t_out)
            t_in = t_out
        return Tg, hin

    def step(self, Tw_old, r, dt, n_gas=2):
        """One implicit Euler step (dt=None: steady). Returns the new wall temperatures and the gas."""
        n, eps_i = self.n, G1.EPS_Q
        Tch = self.channel(r)
        E_end = SIGMA * T_ROOM ** 4
        Tw = Tw_old.copy()
        for _ in range(n_gas):
            Tg, hin = self.gas(Tw)
            for it in range(30):
                E = SIGMA * Tw ** 4
                J = self.Minv @ (eps_i * E + (1 - eps_i) * (self.f_in + self.f_out) * E_end)
                Qrad = self.Ai * eps_i / (1 - eps_i) * (E - J)
                dQdE = self.dQdE
                dE = 4 * SIGMA * Tw ** 3
                hn = G1.h_natural(Tw)
                kgap, _ = G1.air(0.5 * (Tw + Tch))
                hgap = kgap / (self.Ro * math.log(0.030 / self.Ro))
                q_out = np.where(self.inside, self.eps_eff * SIGMA * (Tch ** 4 - Tw ** 4) + hgap * (Tch - Tw),
                                 hn * (T_ROOM - Tw) + G1.EPS_Q * SIGMA * (T_ROOM ** 4 - Tw ** 4)) * self.Ao
                dq_out = np.where(self.inside, -4 * self.eps_eff * SIGMA * Tw ** 3 - hgap,
                                  -hn - 4 * G1.EPS_Q * SIGMA * Tw ** 3) * self.Ao
                Kc = np.interp(Tw, P.T3, P.MAT["quartz"]["k"]) * self.Awall / G1.DX
                cond = np.zeros(n)
                cond[1:] += Kc[1:] * (Tw[:-1] - Tw[1:])
                cond[:-1] += Kc[:-1] * (Tw[1:] - Tw[:-1])
                R = q_out - Qrad + hin * self.Ai * (Tg - Tw) + cond
                Jm = dQdE * (-dE)[None, :]
                Jm[np.diag_indices(n)] += dq_out - hin * self.Ai
                Jm[np.arange(1, n), np.arange(1, n)] -= Kc[1:]
                Jm[np.arange(1, n), np.arange(n - 1)] += Kc[1:]
                Jm[np.arange(n - 1), np.arange(n - 1)] -= Kc[:-1]
                Jm[np.arange(n - 1), np.arange(1, n)] += Kc[:-1]
                if dt is not None:
                    C = self.cap * np.interp(Tw, P.T3, P.MAT["quartz"]["cp"])
                    R = R - C * (Tw - Tw_old) / dt
                    Jm[np.diag_indices(n)] -= C / dt
                dT = np.clip(np.linalg.solve(Jm, -R), -150, 150)
                Tw = Tw + dT
                if np.max(np.abs(dT)) < 1e-3:
                    break
        return Tw, Tg

    def steady(self, r=1.0):
        Tw = np.where(self.inside, self.channel(r), T_ROOM + 20.0)
        for _ in range(12):
            Tw_new, Tg = self.step(Tw, r, None)
            if np.max(np.abs(Tw_new - Tw)) < 1e-3:
                Tw = Tw_new
                break
            Tw = Tw_new
        return Tw, Tg


def at(x_mm, xs, v):
    return float(np.interp(x_mm, xs * 1e3, v))


def run_point(key: str, dt_ramp=20.0, dt_hold=60.0):
    point = K.POINTS[key]
    tube = Tube(point, point["pregrowth_sccm"])
    xs = tube.xc
    probes = {"inlet_coupling": G1.OC["tube"]["x_inlet"] + 2.5, "outlet_coupling": G1.OC["tube"]["x_outlet"] - 2.5,
              "x_m250": -250.0, "coupon_x0": 0.0, "x_p250": 250.0}
    rows = []
    # heat-up: both furnaces ramp together at 20 C/min from room temperature (gas on), then hold 2 h
    Tw = np.full(tube.n, T_ROOM)
    T_set = max(tube.Tf, tube.Tp or 0.0)
    t_ramp = (T_set - T_ROOM) / (K.HEAT_RAMP_C_PER_MIN / 60.0)
    t_end = t_ramp + 7200.0
    t = 0.0
    while t < t_end - 1e-9:
        dt = dt_ramp if t < t_ramp + 600.0 else dt_hold
        t += dt
        r = min(1.0, t / t_ramp)
        Tw, Tg = tube.step(Tw, r, dt, n_gas=1)
        if abs(t / 60.0 - round(t / 60.0)) < 1e-6:
            rows.append(dict(phase="heatup", t_s=t, r=r, **{k: at(v, xs, Tw) - 273.15 for k, v in probes.items()},
                             gas_m250_C=at(-250.0, xs, Tg) - 273.15))
    Tw_ss, Tg_ss = tube.steady(1.0)
    # cool-down (the gas switched to the argon purge, furnaces off and closed)
    tube_c = Tube(point, {"AR": 1000.0})
    t = 0.0
    while t < 4 * TAU_COOL_S - 1e-9:
        dt = dt_ramp if t < 1200.0 else dt_hold
        t += dt
        r = math.exp(-t / TAU_COOL_S)
        Tw, Tg = tube_c.step(Tw, r, dt, n_gas=1)
        if abs(t / 60.0 - round(t / 60.0)) < 1e-6:
            rows.append(dict(phase="cool", t_s=t, r=r, **{k: at(v, xs, Tw) - 273.15 for k, v in probes.items()},
                             gas_m250_C=at(-250.0, xs, Tg) - 273.15))
    hu = [r_ for r_ in rows if r_["phase"] == "heatup"]
    co = [r_ for r_ in rows if r_["phase"] == "cool"]

    def first(rs, key_, cond):
        for r_ in rs:
            if cond(r_[key_]):
                return r_["t_s"]
        return None

    ss = {k: at(v, xs, Tw_ss) - 273.15 for k, v in probes.items()}
    summ = dict(point=key, setting={k: point[k] for k in ("Q_sccm", "Tf_C", "Tp_C")}, ramp_min=round(t_ramp / 60, 1),
                steady_C=ss, heatup_max_C={k: max(r_[k] for r_ in hu) for k in probes},
                time_outlet_coupling_within_2K_of_steady_min=round(
                    (first(hu, "outlet_coupling", lambda v: v >= ss["outlet_coupling"] - 2.0) or float("nan")) / 60, 1),
                time_inlet_coupling_within_2K_of_steady_min=round(
                    (first(hu, "inlet_coupling", lambda v: v >= ss["inlet_coupling"] - 2.0) or float("nan")) / 60, 1),
                time_x0_within_2K_of_steady_min=round(
                    (first(hu, "coupon_x0", lambda v: v >= ss["coupon_x0"] - 2.0) or float("nan")) / 60, 1),
                cool_time_x0_below_100C_min=round((first(co, "coupon_x0", lambda v: v < 100.0) or float("nan")) / 60, 1),
                cool_time_x0_below_300C_min=round((first(co, "coupon_x0", lambda v: v < 300.0) or float("nan")) / 60, 1),
                tau_cool_min=TAU_COOL_S / 60)
    return rows, summ


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    import csv
    allsum = {}
    for key in K.POINTS:
        rows, summ = run_point(key)
        with open(OUT / f"{key}.csv", "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            for r_ in rows:
                w.writerow({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r_.items()})
        allsum[key] = summ
        print(json.dumps(summ), flush=True)
    meta = dict(model=__doc__.split("\n")[0], dx_mm=G1.DX * 1e3, dt_s="20 s in the ramp and the first 10 to 20 min, then 60 s", tau_cool_s=TAU_COOL_S,
                ramp_C_per_min=K.HEAT_RAMP_C_PER_MIN, fkm_limit_C=204.0,
                note="the couplings' own steel, clamp and O-ring are not modeled: the tube's end ring is their upper bound")
    (OUT / "summary.json").write_text(json.dumps(dict(meta=meta, points=allsum), indent=1) + "\n")


if __name__ == "__main__":
    main()
