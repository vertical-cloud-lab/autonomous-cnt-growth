"""Preheat furnace (MTI OTF-1200X-S, growth BOM G1): holding power, heat-up and cool-down.

Question: what does the furnace draw while it holds 650 to 1000 C all day, what does the morning
heat-up cost in time and energy, and how long does it stay hot after it is switched off (outage,
end of a campaign)? Informs REQ-302, REQ-310, REQ-932 (the furnace circuit), REQ-921 (safe state
after mains loss) and the room's heat load.

Model: 1-D radial transient conduction through the split alumina-fiber liner (finite volumes, k(T),
cp(T)), the heating coils and inner surface as one node at the cavity radius, a lumped double-wall
steel shell, and natural convection plus radiation to the room. End losses are a fraction of the
radial loss (uncertain). The controller follows the setpoint ramp, clipped to 0 to 1.2 kW.

Geometry from cad/library/mti/OTF-1200X-S/part.yaml (MTI's module drawing and product page): liner
halves 280 long with a rounded R 95 outer profile; heating cavity 85 wide x 70 open; heated zone 200;
chamber shell 330 x 270 x 223; 1.2 kW at 120 VAC; net weight about 18 kg (MTI manual, same family).

    python furnace.py --check        # analytic steady state, mesh and time-step convergence
    python furnace.py --table        # holding power, heat-up, cool-down (writes ../out/furnace_nominal.json)
"""
from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

SIGMA = 5.670374419e-8
T0 = 273.15
OUT = Path(__file__).resolve().parents[1] / "out"


@dataclass
class Furnace:
    r1: float = 0.0435        # equivalent cavity radius, m (85 x 70 mm cavity: same area as a 43.5 mm circle)
    r2: float = 0.095         # liner outer radius, m (R 95 profile)
    length: float = 0.28      # liner length, m
    rho: float = 300.0        # liner density, kg/m3 (vacuum-formed alumina-silica fiber, 250 to 400)
    k_factor: float = 1.0     # multiplies k(T) (0.8 to 1.25)
    end_frac: float = 0.30    # end losses as a fraction of the radial loss (0.15 to 0.50)
    c_inner: float = 900.0    # coils, cavity skin, quartz tube and thermal blocks, J/K (500 to 1500)
    a_shell: float = 0.45     # shell area to the room, m2 (330 x 270 x 223 box)
    c_shell: float = 5000.0   # steel shell heat capacity, J/K (about 10 kg)
    h_gap: float = 10.0       # liner outer surface to shell across the vented gap, W/m2/K (6 to 16)
    eps_shell: float = 0.85   # painted shell emissivity
    p_max: float = 1200.0     # W (MTI: 1.2 kW at 120 VAC)
    t_room_c: float = 22.0

    def k(self, tc):
        """Alumina-silica fiber board, W/m/K: 0.098 at 400 C, 0.128 at 600 C, 0.164 at 800 C, 0.205 at
        1000 C (mean temperature; typical of 1600-grade vacuum-formed boards, agent-proposed fit)."""
        return self.k_factor * (0.055 + 8e-5 * tc + 7e-8 * tc**2)

    @staticmethod
    def cp(tc):
        """Alumina-silica fiber, J/kg/K: about 800 at room temperature rising to about 1150 at 1000 C."""
        return 800.0 + 0.55 * tc - 2.0e-4 * tc**2


def h_out(f: Furnace, ts_k: float) -> float:
    """Shell to room: natural convection (about 1.32 (dT/L)^0.25 for a 0.25 m vertical plate) plus radiation."""
    tr = f.t_room_c + T0
    dT = max(ts_k - tr, 1e-6)
    hc = 1.32 * (dT / 0.25) ** 0.25
    hr = f.eps_shell * SIGMA * (ts_k**2 + tr**2) * (ts_k + tr)
    return hc + hr


class Model:
    def __init__(self, f: Furnace, n: int = 30):
        self.f = f
        self.n = n
        # finite volumes, geometric spacing (finer near the hot face)
        g = 1.08
        w = g ** np.arange(n)
        edges = f.r1 + (f.r2 - f.r1) * np.concatenate([[0], np.cumsum(w)]) / w.sum()
        self.re = edges
        self.rc = 0.5 * (edges[1:] + edges[:-1])
        self.vol = math.pi * (edges[1:] ** 2 - edges[:-1] ** 2) * f.length
        self.T = np.full(n, f.t_room_c + T0)
        self.Ti = f.t_room_c + T0       # inner node (coils)
        self.Ts = f.t_room_c + T0       # shell node
        self.a_end = 1.0 + f.end_frac   # radial conduction scaled for the ends

    def fluxes(self, T, Ti, Ts):
        f = self.f
        tc = T - T0
        k = f.k(tc)
        L = f.length * self.a_end
        # conductance inner node -> first cell (half cell), between cells, last cell -> outer surface
        G_in = 2 * math.pi * L * k[0] / math.log(self.rc[0] / self.re[0])
        G = 2 * math.pi * L * 0.5 * (k[1:] + k[:-1]) / np.log(self.rc[1:] / self.rc[:-1])
        G_surf = 2 * math.pi * L * k[-1] / math.log(self.re[-1] / self.rc[-1])
        a_liner = 2 * math.pi * f.r2 * f.length * self.a_end
        G_gap = f.h_gap * a_liner
        # surface temperature of the liner from the series G_surf, G_gap
        Tsurf = (G_surf * T[-1] + G_gap * Ts) / (G_surf + G_gap)
        q_in = G_in * (Ti - T[0])
        q = G * (T[:-1] - T[1:])
        q_out = G_gap * (Tsurf - Ts)
        q_room = h_out(f, Ts) * f.a_shell * (Ts - (f.t_room_c + T0))
        return q_in, q, q_out, q_room

    def step(self, P, dt):
        """Backward Euler with conductances and capacities from the current state (semi-implicit),
        unknowns [coil node, n liner cells, shell]: one tridiagonal solve per step."""
        f = self.f
        n = self.n
        tc = self.T - T0
        k = f.k(tc)
        L = f.length * self.a_end
        G_in = 2 * math.pi * L * k[0] / math.log(self.rc[0] / self.re[0])
        G = 2 * math.pi * L * 0.5 * (k[1:] + k[:-1]) / np.log(self.rc[1:] / self.rc[:-1])
        G_surf = 2 * math.pi * L * k[-1] / math.log(self.re[-1] / self.rc[-1])
        G_gap = f.h_gap * 2 * math.pi * f.r2 * f.length * self.a_end
        G_o = 1.0 / (1.0 / G_surf + 1.0 / G_gap)
        tr = f.t_room_c + T0
        G_r = h_out(f, self.Ts) * f.a_shell
        C = np.concatenate([[f.c_inner], f.rho * f.cp(tc) * self.vol, [f.c_shell]])
        Gl = np.concatenate([[G_in], G, [G_o]])     # links between node j and j+1, j = 0..n
        N = n + 2
        diag = C / dt
        lower = np.zeros(N - 1)
        upper = np.zeros(N - 1)
        rhs = C / dt * np.concatenate([[self.Ti], self.T, [self.Ts]])
        rhs[0] += P
        for j in range(N - 1):
            g = Gl[j]
            diag[j] += g
            diag[j + 1] += g
            upper[j] -= g
            lower[j] -= g
        diag[-1] += G_r
        rhs[-1] += G_r * tr
        from scipy.linalg import solve_banded
        ab = np.zeros((3, N))
        ab[0, 1:] = upper
        ab[1] = diag
        ab[2, :-1] = lower
        x = solve_banded((1, 1), ab, rhs)
        self.Ti, self.T, self.Ts = x[0], x[1:-1], x[-1]
        return G_r * (self.Ts - tr)

    def loss_steady(self):
        q_in, q, q_out, q_room = self.fluxes(self.T, self.Ti, self.Ts)
        return q_room


def steady_power(f: Furnace, t_set_c: float, n: int = 30) -> dict:
    """Steady holding power by direct solution (Kirchhoff transform through the liner, then gap and shell)."""
    tr = f.t_room_c + T0

    def loss_given_surface(ts):
        # radial conduction with k(T): Q = 2 pi L_eff * integral(k dT) / ln(r2/r1)
        L = f.length * (1 + f.end_frac)
        x, w = np.polynomial.legendre.leggauss(24)
        Tlin = 0.5 * (t_set_c + T0 - ts) * x + 0.5 * (t_set_c + T0 + ts)
        phi = 0.5 * (t_set_c + T0 - ts) * np.sum(w * f.k(Tlin - T0))
        return 2 * math.pi * L * phi / math.log(f.r2 / f.r1)

    # unknowns: liner surface temperature Tsurf and shell Ts; solve by bisection on Tsurf
    a_liner = 2 * math.pi * f.r2 * f.length * (1 + f.end_frac)

    def resid(tsurf):
        Q = loss_given_surface(tsurf)
        ts = tsurf - Q / (f.h_gap * a_liner)
        return Q - h_out(f, ts) * f.a_shell * (ts - tr), Q, ts

    lo, hi = tr + 1e-3, t_set_c + T0 - 1e-3
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        r, _, _ = resid(mid)
        if r > 0:
            lo = mid
        else:
            hi = mid
    r, Q, ts = resid(0.5 * (lo + hi))
    return {"t_set_c": t_set_c, "p_hold_w": Q, "t_liner_surface_c": 0.5 * (lo + hi) - T0, "t_shell_c": ts - T0}


def simulate(f: Furnace, schedule, dt: float = 5.0, n: int = 30):
    """schedule: list of (duration_s, setpoint_c or None for off, ramp C/min). Returns time series."""
    m = Model(f, n)
    t, out = 0.0, []
    sp = f.t_room_c
    for dur, target, ramp in schedule:
        t_end = t + dur
        while t < t_end - 1e-9:
            if target is None:
                P = 0.0
            else:
                sp = min(target, sp + ramp / 60.0 * dt) if sp < target else target
                # ideal controller: power that brings the inner node to sp at the end of the step
                q_in, _, _, _ = m.fluxes(m.T, m.Ti, m.Ts)
                P = q_in + f.c_inner * (sp + T0 - m.Ti) / dt
                P = min(max(P, 0.0), f.p_max)
            m.step(P, dt)
            t += dt
            out.append((t, m.Ti - T0, P, m.Ts - T0, m.loss_steady()))
    return np.array(out)


def check() -> dict:
    res = {}
    # 1. analytic steady state with constant k (k_factor scaled so k ~ constant): compare FV transient
    #    run to steady state against the series-resistance solution
    f = Furnace()
    fc = replace(f)
    fc.k = lambda tc: 0.12 + 0 * tc   # constant k
    tset = 750.0
    tr = f.t_room_c + T0
    # analytic: series of liner (ln), gap, shell-to-room (h_out depends on Ts: iterate)
    L = f.length * (1 + f.end_frac)
    R_lin = math.log(f.r2 / f.r1) / (2 * math.pi * L * 0.12)
    R_gap = 1 / (f.h_gap * 2 * math.pi * f.r2 * L)
    ts = tr + 30
    for _ in range(200):
        R_out = 1 / (h_out(f, ts) * f.a_shell)
        Q = (tset + T0 - tr) / (R_lin + R_gap + R_out)
        ts = tr + Q * R_out
    sim = simulate(fc, [(3 * 24 * 3600, tset, 1e9)], dt=20.0, n=40)
    res["analytic_constant_k"] = {"Q_analytic_W": Q, "Q_fv_W": float(sim[-1, 2]), "dev_pct": 100 * (sim[-1, 2] / Q - 1)}
    # 2. steady_power (Kirchhoff, k(T)) against the FV transient at steady state
    sp = steady_power(f, tset)
    sim = simulate(f, [(3 * 24 * 3600, tset, 1e9)], dt=20.0, n=40)
    res["kirchhoff_vs_fv"] = {"Q_kirchhoff_W": sp["p_hold_w"], "Q_fv_W": float(sim[-1, 2]),
                              "dev_pct": 100 * (sim[-1, 2] / sp["p_hold_w"] - 1)}
    # 3. mesh convergence: heat-up energy to 750 C at 10 C/min plus 1 h hold
    sched = [(int(728 / 10 * 60) + 3600, 750.0, 10.0)]
    conv = []
    for n in (10, 20, 40, 80):
        s = simulate(f, sched, dt=5.0, n=n)
        conv.append({"n": n, "E_kWh": float(np.sum(s[:, 2]) * 5.0 / 3.6e6), "P_end_W": float(s[-1, 2])})
    res["mesh_convergence"] = conv
    # 4. time-step convergence
    tconv = []
    for dt in (20.0, 10.0, 5.0, 2.0, 1.0):
        s = simulate(f, sched, dt=dt, n=30)
        tconv.append({"dt_s": dt, "E_kWh": float(np.sum(s[:, 2]) * dt / 3.6e6), "P_end_W": float(s[-1, 2])})
    res["timestep_convergence"] = tconv
    return res


def table(f: Furnace) -> dict:
    rows = [steady_power(f, t) for t in (650.0, 750.0, 850.0, 1000.0, 1100.0)]
    out = {"steady": rows}
    # morning heat-up to 750 C at 10 C/min (MTI's usual recommendation for quartz tubes; see README),
    # and at full power (ramp limited only by 1.2 kW)
    for label, ramp in (("10 C/min", 10.0), ("full power", 1e9)):
        s = simulate(f, [(4 * 3600, 750.0, ramp)], dt=5.0)
        t_reach = float(s[np.argmax(s[:, 1] >= 747.0), 0]) if np.any(s[:, 1] >= 747.0) else None
        # energy above the steady holding power over the first 4 h: the heat stored in the liner
        e_total = float(np.sum(s[:, 2]) * 5.0 / 3.6e6)
        out[f"heatup_{label}"] = {"t_reach_min": None if t_reach is None else t_reach / 60, "E_4h_kWh": e_total,
                                  "P_after_4h_W": float(s[-1, 2])}
    # cool-down after a long hold at 750 C (power off)
    s = simulate(f, [(2 * 24 * 3600, 750.0, 1e9), (24 * 3600, None, 0)], dt=10.0)
    off = s[s[:, 0] > 2 * 24 * 3600]
    t_off0 = 2 * 24 * 3600
    for thr in (400.0, 200.0, 100.0, 60.0):
        idx = np.argmax(off[:, 1] <= thr)
        out[f"cool_to_{thr:.0f}C_h"] = float((off[idx, 0] - t_off0) / 3600) if np.any(off[:, 1] <= thr) else None
    out["shell_max_c_at_750"] = float(s[s[:, 0] <= t_off0][-1, 3])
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
    if a.table:
        res["table"] = table(Furnace())
        print(json.dumps(res["table"], indent=1))
    if res:
        OUT.mkdir(exist_ok=True)
        (OUT / ("furnace_checks.json" if a.check and not a.table else "furnace_nominal.json")).write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
