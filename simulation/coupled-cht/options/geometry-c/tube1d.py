#!/usr/bin/env python3
"""Option C's 1D tube model with the geometry as design variables.

PR 87's model (`../c_gas1d.py`) solves one 50 x 44 mm fused-quartz tube through two MTI furnaces. This module keeps
its physics unchanged and lets the geometry vary:

- **the preheat tube's bore and wall:** a narrower tube through the preheat furnace, joined to the 2 in. growth tube
  by a reducer at the preheat furnace body's downstream end (a step in this model; a fused cone in the glass, about
  20 mm long, in a cool part of the tube);
- **the preheat furnace's heated length** (its vestibules, the insulated ends between the heater and the body's end,
  stay 120 mm unless set);
- **the gap between the furnaces:** today's two bodies 40 mm apart (heated zones 280 mm apart), the bodies butted
  (240 mm), custom bodies with 60 mm inner vestibules (120 mm), one multi-zone furnace (zones adjacent, a short
  transition between set points), or today's bodies with the bare tube between them and the bodies' facing ends held
  at a set temperature by heat tracing;
- **the wall-profile bracket:** each furnace's flat zone 50 mm shorter or longer on each side (PR 89's
  `profile_check.py`), the bodies' ends fixed.

Physics, as `../c_gas1d.py` (read its docstring): gray radiation and conduction across the air gap to the furnace
channel inside a body, natural convection and radiation to the room outside one, gray ring-to-ring radiation inside
the bore (exact view factors of a cylinder; each constant-bore section separately, its ends black discs at room
temperature at the couplings or at the neighboring section's wall temperature at the reducer), laminar convection to
the gas (Nu 3.66 with Hausen's entry term, the entry restarting at the reducer), axial conduction in the quartz, plug
flow of the gas. New here: the pressure drop (Hagen-Poiseuille on the local gas, plus the reducer's expansion loss)
and the flow-regime numbers of each section.

At today's geometry `solve()` gives back `c_gas1d.solve()` to rounding (`python tube1d.py check`).
"""
from __future__ import annotations

import copy
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent          # options/geometry-c
OPT = HERE.parent                               # options
ROOT = OPT.parent                               # simulation/coupled-cht
REPO = ROOT.parents[1]
for _p in (str(ROOT), str(OPT), str(OPT / "sweep-c")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import props as P  # noqa: E402
import c_gas1d as G1  # noqa: E402

SIGMA, T_ROOM, DX = G1.SIGMA, G1.T_ROOM, G1.DX
EPS_Q, EPS_CH = G1.EPS_Q, G1.EPS_CH
EPS_TRACE = 0.90          # heat-tracing jacket's inner face (glass-fiber tape or a clamshell's liner), agent-proposed
TRACE_GAP_M = 1.0e-3      # air gap between the tube and a tracing jacket
OC = G1.OC
X_IN, X_OUT = float(OC["tube"]["x_inlet"]), float(OC["tube"]["x_outlet"])

# ------------------------------------------------------------------ geometry
# today's option C (design/growth/options/params.yaml): preheat heated zone -580 to -380 (body -700 to -260),
# growth heated zone -100 to +100 (body -220 to +220), one 50 x 44 mm tube from -800 to +440
TODAY = dict(
    name="today",
    pre_od=50.0, pre_id=44.0,            # preheat tube (mm); today's is the growth tube itself
    grow_od=50.0, grow_id=44.0,
    pre_heated=200.0,                    # preheat furnace heated length (mm)
    pre_vest_up=120.0, pre_vest_dn=120.0,
    grow_heated=200.0, grow_vest_up=120.0, grow_vest_dn=120.0,
    body_gap=40.0,                       # bare tube between the two bodies (mm)
    layout="two",                        # two | multizone
    transition=40.0,                     # multizone: width of the change between the zones' set points (mm)
    trace_C=None,                        # heat tracing of the bare gap and the bodies' facing ends (C), or None
    shift=0.0,                           # wall-profile bracket: flat zones +-shift mm each side, body ends fixed
    reducer_loss=True,
    reducer_x=None,                      # where the narrow preheat tube ends (mm); None: the preheat body's end
)


def geometry(**kw) -> dict:
    g = copy.deepcopy(TODAY)
    g.update(kw)
    return g


def furnaces(g: dict) -> list[dict]:
    """The furnace bodies along x (mm): heated zone [a, b], body [a - vest_up, b + vest_dn]. The growth zone stays
    centered on the coupon (x = 0); the preheat furnace moves with the gap."""
    s = float(g["shift"])
    ga = -g["grow_heated"] / 2.0
    gb = g["grow_heated"] / 2.0
    grow = dict(name="growth", a=ga - s, b=gb + s, body_a=ga - g["grow_vest_up"], body_b=gb + g["grow_vest_dn"])
    if g["layout"] == "multizone":
        # one body: zone 1 ends where the transition starts, zone 2 is the growth zone
        pb = ga - g["transition"]
        pa = pb - g["pre_heated"]
        pre = dict(name="preheat", a=pa - s, b=pb, body_a=pa - g["pre_vest_up"], body_b=None)
        return [pre, grow]
    pb_body = grow["body_a"] - g["body_gap"]
    pb = pb_body - g["pre_vest_dn"]
    pa = pb - g["pre_heated"]
    pre = dict(name="preheat", a=pa - s, b=pb + s, body_a=pa - g["pre_vest_up"], body_b=pb_body)
    return [pre, grow]


def _cos2(s, T0, T1):
    """cos^2 fall from T0 (s = 0) to T1 (s = 1), zero slope at both ends (c_gas1d's vestibule shape)."""
    return T1 + (T0 - T1) * np.cos(0.5 * np.pi * np.clip(s, 0.0, 1.0)) ** 2


def channel(g: dict, x_mm, t_pre_K, t_grow_K):
    """Channel (or jacket) temperature along x (K), whether the tube is enclosed there, and the enclosure's radius
    (m) and emissivity."""
    x = np.asarray(x_mm, float)
    T = np.full(x.shape, T_ROOM)
    inside = np.zeros(x.shape, bool)
    r_ch = np.full(x.shape, 0.030)
    e_ch = np.full(x.shape, EPS_CH)
    pre, grow = furnaces(g)
    tp = T_ROOM if t_pre_K is None else t_pre_K
    trace = None if g["trace_C"] is None else g["trace_C"] + 273.15
    if g["layout"] == "multizone":
        a1, b1 = pre["a"], pre["b"]
        a2, b2 = grow["a"], grow["b"]
        body_a, body_b = pre["body_a"], grow["body_b"]
        m = (x >= body_a) & (x <= body_b)
        inside |= m
        # upstream vestibule, zone 1, transition, zone 2, downstream vestibule
        T = np.where((x >= body_a) & (x < a1), _cos2((a1 - x) / max(a1 - body_a, 1e-9), tp, T_ROOM), T)
        T = np.where((x >= a1) & (x <= b1), tp, T)
        T = np.where((x > b1) & (x < a2), _cos2((x - b1) / max(a2 - b1, 1e-9), tp, t_grow_K), T)
        T = np.where((x >= a2) & (x <= b2), t_grow_K, T)
        T = np.where((x > b2) & (x <= body_b), _cos2((x - b2) / max(body_b - b2, 1e-9), t_grow_K, T_ROOM), T)
        return T, inside, r_ch, e_ch
    for f, tset in ((pre, tp), (grow, t_grow_K)):
        a, b, A, B = f["a"], f["b"], f["body_a"], f["body_b"]
        end_up = T_ROOM
        end_dn = T_ROOM
        if trace is not None:     # the bodies' facing ends are held at the tracing temperature
            if f["name"] == "preheat":
                end_dn = trace
            else:
                end_up = trace
        m = (x >= A) & (x <= B)
        inside |= m
        T = np.where((x >= A) & (x < a), _cos2((a - x) / max(a - A, 1e-9), tset, end_up), T)
        T = np.where((x >= a) & (x <= b), tset, T)
        T = np.where((x > b) & (x <= B), _cos2((x - b) / max(B - b, 1e-9), tset, end_dn), T)
    if trace is not None:
        m = (x > pre["body_b"]) & (x < grow["body_a"])
        T = np.where(m, trace, T)
        inside |= m
        r_ch = np.where(m, np.nan, r_ch)          # filled with the tube's radius + the gap in solve()
        e_ch = np.where(m, EPS_TRACE, e_ch)
    return T, inside, r_ch, e_ch


def bores(g: dict, xc_mm):
    """Outer and inner radius (m) of each ring; the reducer is a step at the preheat body's downstream end
    (multizone: at the start of the transition, inside the body)."""
    pre, grow = furnaces(g)
    x_red = pre["body_b"] if g["layout"] != "multizone" else pre["b"]
    if g.get("reducer_x") is not None:
        x_red = float(g["reducer_x"])
    narrow = (g["pre_id"] != g["grow_id"]) or (g["pre_od"] != g["grow_od"])
    up = (np.asarray(xc_mm) < x_red) if narrow else np.zeros(len(xc_mm), bool)
    Ro = np.where(up, g["pre_od"], g["grow_od"]) / 2e3
    Ri = np.where(up, g["pre_id"], g["grow_id"]) / 2e3
    return Ro, Ri, up, x_red


# ------------------------------------------------------------------ the solve
def _sections(up: np.ndarray) -> list[slice]:
    """Constant-bore runs of rings."""
    cuts = [0] + [i for i in range(1, len(up)) if up[i] != up[i - 1]] + [len(up)]
    return [slice(cuts[k], cuts[k + 1]) for k in range(len(cuts) - 1)]


def solve(g: dict, t_pre_C, t_grow_C, gas=None, sccm=None, n_outer=40, verbose=False) -> dict:
    """Steady wall and gas temperatures along the tube for geometry g (x in mm, temperatures in K)."""
    x_in = min(X_IN, 5.0 * math.floor((furnaces(g)[0]["body_a"] - 100.0) / 5.0))   # 100 mm ahead of the body
    edges = np.arange(x_in / 1e3, X_OUT / 1e3 + 1e-9, DX)
    xc = 0.5 * (edges[:-1] + edges[1:])
    n = len(xc)
    Ro, Ri, up, x_red = bores(g, xc * 1e3)
    secs = _sections(up)
    # radiation inside the bore, one block per section
    F = np.zeros((n, n))
    f_in = np.zeros(n)
    f_out = np.zeros(n)
    Ai = np.zeros(n)
    for s in secs:
        Fs, fi, fo, As = G1.ring_view_factors(edges[s.start:s.stop + 1], float(Ri[s.start]))
        F[s, s] = Fs
        f_in[s], f_out[s], Ai[s] = fi, fo, As
    Ao = 2 * math.pi * Ro * DX
    Awall = math.pi * (Ro ** 2 - Ri ** 2)
    A_link = np.minimum(Awall[:-1], Awall[1:])               # conduction across each ring face: the thinner wall
    Tch, inside, r_ch, e_ch = channel(g, xc * 1e3, None if t_pre_C is None else t_pre_C + 273.15, t_grow_C + 273.15)
    r_ch = np.where(np.isnan(r_ch), Ro + TRACE_GAP_M, r_ch)
    eps_eff = 1.0 / (1.0 / EPS_Q + (Ro / r_ch) * (1.0 / e_ch - 1.0))
    p, mdot = G1.gas_tables(gas, sccm)
    cp = lambda T: np.interp(T, p["T"], p["cp"])             # noqa: E731
    kg = lambda T: np.interp(T, p["T"], p["k"])              # noqa: E731
    mu = lambda T: np.interp(T, p["T"], p["mu"])             # noqa: E731
    rho = lambda T: np.interp(T, p["T"], p["rho"])           # noqa: E731
    kq = lambda T: np.interp(T, P.T3, P.MAT["quartz"]["k"])  # noqa: E731
    Di = 2 * Ri
    Re = 4 * mdot / (math.pi * Di * mu(600.0))               # c_gas1d's convention (viscosity at 600 K)
    eps_i = EPS_Q
    E_room = SIGMA * T_ROOM ** 4
    M = np.eye(n) - (1 - eps_i) * F
    Minv = np.zeros((n, n))
    for s in secs:
        Minv[s, s] = np.linalg.inv(M[s, s])
    Tw = np.where(inside, Tch, T_ROOM + 20.0)
    Tg = np.full(n, T_ROOM)
    # entry length from each section's start (c_gas1d: from the inlet)
    x_entry = np.empty(n)
    for s in secs:
        x_entry[s] = xc[s] - edges[s.start]
    Tg_prev = None
    for outer in range(n_outer):
        # end discs: room temperature at the couplings; the neighbor's wall at the reducer (lagged one iteration)
        E_in = np.full(n, E_room)
        E_out = np.full(n, E_room)
        for k, s in enumerate(secs):
            if k > 0:
                E_in[s] = SIGMA * Tw[s.start - 1] ** 4 if outer else SIGMA * Tw[s.start] ** 4
            if k < len(secs) - 1:
                E_out[s] = SIGMA * Tw[s.stop] ** 4
        Eext = f_in * E_in + f_out * E_out
        Tg_new = np.empty(n)
        t_in = T_ROOM
        hin = np.empty(n)
        for i in range(n):
            Tm = 0.5 * (t_in + Tw[i])
            Pr = cp(Tm) * mu(Tm) / kg(Tm)
            Gz = Re[i] * Pr * Di[i] / max(x_entry[i], DX)
            Nu = 3.66 + 0.0668 * Gz / (1 + 0.04 * Gz ** (2 / 3))
            hin[i] = Nu * kg(Tm) / Di[i]
            ntu = hin[i] * Ai[i] / (mdot * cp(Tm))
            t_out = Tw[i] + (t_in - Tw[i]) * math.exp(-ntu)
            Tg_new[i] = 0.5 * (t_in + t_out)
            t_in = t_out
        Tg = Tg_new
        for it in range(40):
            E = SIGMA * Tw ** 4
            J = Minv @ (eps_i * E + (1 - eps_i) * Eext)
            Qrad = Ai * eps_i / (1 - eps_i) * (E - J)
            dQdE = (Ai * eps_i / (1 - eps_i))[:, None] * (np.eye(n) - Minv * eps_i)
            dE = 4 * SIGMA * Tw ** 3
            hn = G1.h_natural(Tw, D=2 * Ro)
            kgap, _ = G1.air(0.5 * (Tw + Tch))
            hgap = kgap / (Ro * np.log(r_ch / Ro))
            q_out = np.where(inside, eps_eff * SIGMA * (Tch ** 4 - Tw ** 4) + hgap * (Tch - Tw),
                             hn * (T_ROOM - Tw) + EPS_Q * SIGMA * (T_ROOM ** 4 - Tw ** 4)) * Ao
            dq_out = np.where(inside, -4 * eps_eff * SIGMA * Tw ** 3 - hgap,
                              -hn - 4 * EPS_Q * SIGMA * Tw ** 3) * Ao
            kw = kq(Tw)
            K_up = np.zeros(n)
            K_dn = np.zeros(n)
            K_up[1:] = kw[1:] * A_link / DX               # ring i's link to i-1, at ring i's conductivity
            K_dn[:-1] = kw[:-1] * A_link / DX             # ring i's link to i+1
            cond = np.zeros(n)
            cond[1:] += K_up[1:] * (Tw[:-1] - Tw[1:])
            cond[:-1] += K_dn[:-1] * (Tw[1:] - Tw[:-1])
            R = q_out - Qrad + hin * Ai * (Tg - Tw) + cond
            Jm = dQdE * (-dE)[None, :]
            Jm[np.diag_indices(n)] += dq_out - hin * Ai
            Jm[np.arange(1, n), np.arange(1, n)] -= K_up[1:]
            Jm[np.arange(1, n), np.arange(n - 1)] += K_up[1:]
            Jm[np.arange(n - 1), np.arange(n - 1)] -= K_dn[:-1]
            Jm[np.arange(n - 1), np.arange(1, n)] += K_dn[:-1]
            dT = np.linalg.solve(Jm, -R)
            dT = np.clip(dT, -200, 200)
            Tw = Tw + dT
            if np.max(np.abs(dT)) < 1e-4:
                break
        if verbose:
            print(outer, it, float(np.max(np.abs(dT))), float(Tg.max()))
        if outer > 2 and Tg_prev is not None and np.max(np.abs(Tg - Tg_prev)) < 1e-3:
            break
        Tg_prev = Tg.copy()
    Tg_edge = np.empty(n + 1)
    Tg_edge[0] = T_ROOM
    for i in range(n):
        Tm = 0.5 * (Tg_edge[i] + Tw[i])
        ntu = hin[i] * Ai[i] / (mdot * cp(Tm))
        Tg_edge[i + 1] = Tw[i] + (Tg_edge[i] - Tw[i]) * math.exp(-ntu)
    Ab = math.pi * Ri ** 2
    dt = rho(Tg) * Ab * DX / mdot
    t_edge = np.concatenate([[0.0], np.cumsum(dt)])
    # pressure drop: fully developed laminar friction on the local gas (f Re = 64), plus Borda-Carnot at the reducer
    u = mdot / (rho(Tg) * Ab)
    dp = 32.0 * mu(Tg) * u / Di ** 2 * DX
    dp_red = 0.0
    if len(secs) > 1 and g.get("reducer_loss", True):
        i = secs[0].stop - 1
        u1, u2 = u[i], u[i + 1]
        dp_red = 0.5 * rho(Tg[i]) * (u1 - u2) ** 2
    Re_local = 4 * mdot / (math.pi * Di * mu(Tg))
    return dict(x_mm=xc * 1e3, edges_mm=edges * 1e3, Tw=Tw, Tg=Tg, Tg_edge=Tg_edge, t_edge=t_edge, dt=dt,
                Tch=Tch, inside=inside, mdot=mdot, eps_eff=eps_eff, Re=Re, Re_local=Re_local, hin=hin, Qrad=Qrad,
                q_out=q_out, Ri=Ri, Ro=Ro, up=up, x_red=x_red, u=u, dp=dp, dp_red=dp_red, props=p,
                furnaces=furnaces(g))


# ------------------------------------------------------------------ flow regime
def regime(r: dict, g: dict, t_pre_C) -> dict:
    """Flow-regime numbers of the preheat section (and the growth tube) at the preheat's hot gas."""
    p = r["props"]
    pre = r["furnaces"][0]
    x = r["x_mm"]
    m = (x >= pre["a"]) & (x <= pre["b"])
    out = {}
    for label, mask in (("preheat", m), ("growth_zone", (x >= -100) & (x <= 0))):
        if not mask.any():
            continue
        T = float(np.mean(r["Tg"][mask]))
        D = float(2 * r["Ri"][mask][0])
        rho = float(np.interp(T, p["T"], p["rho"]))
        mu = float(np.interp(T, p["T"], p["mu"]))
        k = float(np.interp(T, p["T"], p["k"]))
        cp = float(np.interp(T, p["T"], p["cp"]))
        u = r["mdot"] / (rho * math.pi * D * D / 4)
        Re = rho * u * D / mu
        Pr = cp * mu / k
        alpha = k / (rho * cp)
        nu = mu / rho
        # buoyancy: Gr on a 50 K wall-to-gas difference, Richardson Gr / Re^2
        Gr = 9.81 * (50.0 / T) * D ** 3 / nu ** 2
        # Taylor-Aris: binary diffusivity of C2H4 in the mixture ~ alpha (Lewis number near 1 in H2-rich gas)
        Dm = alpha
        D_eff = Dm + u * u * D * D / (192.0 * Dm)
        L = float(mask.sum() * DX)
        out[label] = dict(T_gas_C=T - 273.15, bore_mm=D * 1e3, u_m_s=u, Re=Re, Pr=Pr, entry_hydro_mm=0.05 * Re * D * 1e3,
                          entry_thermal_mm=0.05 * Re * Pr * D * 1e3, Gr=Gr, Ri=Gr / max(Re * Re, 1e-12),
                          radial_diffusion_s=(D / 2) ** 2 / alpha, residence_s=float(r["dt"][mask].sum()),
                          axial_peclet=u * L / D_eff, mach=u / math.sqrt(1.3 * 8.314 * T / 0.0158))
    out["dp_total_Pa"] = float(r["dp"].sum() + r["dp_red"])
    out["dp_preheat_section_Pa"] = float(r["dp"][r["up"]].sum()) if r["up"].any() else float(r["dp"][m].sum())
    out["dp_reducer_Pa"] = float(r["dp_red"])
    return out


def check() -> dict:
    """At today's geometry this model must give back c_gas1d.solve() (PR 87, PR 89) to rounding."""
    res = {}
    for tp in (None, 750.0):
        a = G1.solve(tp, 750.0)
        b = solve(geometry(), tp, 750.0)
        res["off" if tp is None else "750"] = dict(
            max_dTw_K=float(np.max(np.abs(a["Tw"] - b["Tw"]))), max_dTg_K=float(np.max(np.abs(a["Tg"] - b["Tg"]))),
            max_dt_s=float(np.max(np.abs(a["t_edge"] - b["t_edge"]))))
    ok = all(v["max_dTw_K"] < 1e-3 and v["max_dTg_K"] < 1e-3 and v["max_dt_s"] < 1e-6 for v in res.values())
    return dict(ok=ok, **res)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "check":
        print(json.dumps(check(), indent=1))
