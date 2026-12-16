#!/usr/bin/env python3
"""Does plug flow hold in the preheat? A laminar bound on the 1D model's single gas temperature (issue 84).

The 1D model (tube1d.py) gives the gas one temperature per 5 mm ring (Nu 3.66 with Hausen's entry term) and one
residence time (plug flow). In laminar flow the gas near the wall is hotter and slower and the core cooler and faster,
and in both preheat tubes the gas crosses the bore only about once while it is hot (radial diffusion takes 2.0 s of a
4.1 s stay in the 2 in. tube and 0.053 s of 0.058 s in the 10 mm tube). This script bounds what that does:

1. it solves the axisymmetric energy equation for fully developed laminar flow,
   rho u cp dT/dx = (1/r) d/dr (k r dT/dr), with rho u = 2 G (1 - (r/R)^2) (G the mass flux), from the inlet
   (x = -800 mm, gas at room temperature) to the preheat furnace body's downstream end (x = -260 mm), the wall held at
   the 1D model's wall temperature, axial conduction neglected (axial Peclet numbers 29 to 48), the feed's k and cp
   from Cantera (CRECK's transport data);
2. it checks that the mixing-cup temperature matches the 1D gas temperature (the Nusselt correlation's job);
3. it runs CRECK along each of N_R stream tubes with its own temperature and time (segregated flow: heat crosses the
   streamlines but species do not, which overstates the spread, since species diffuse about as fast as heat), mixes
   them by mass at x = -260 mm and carries the mixture through the 1D model's gap and growth zone to the catalyst;
4. it compares the gas at the catalyst with plug flow on the same rings, and turns the tar difference into an
   equivalent preheat set-point shift with the window sweep's tar-against-set-point curve for the same tube, flow and
   growth temperature (out/window_growth.csv).

The 2 in. tube's gas is also stirred by buoyancy (Richardson number 8 to 9), which this bound leaves out, so for it
the segregated result is an upper bound on the effect.

    python laminar_check.py      # out/laminar_check.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import downstream as DS  # noqa: E402
import common as CC  # noqa: E402

OUT = HERE / "out"
X_END_MM = -260.0          # the preheat furnace body's downstream end (the reducer in the narrow-tube cases)
N_R = 40                   # radial cells (stream tubes)
DX_MM = 0.25               # axial step of the energy march
CASES = {
    "10 mm, 100 mm heated, 900 C": ("win_D10L100_T900_F750_Q1300_s0", "D10L100"),
    "10 mm, 200 mm heated, 850 C": ("win_D10L200_T850_F750_Q1300_s0", "D10L200"),
    "2 in., 200 mm heated, 700 C (today)": ("win_D50L200_T700_F750_Q1300_s0", "D50L200"),
}
Q_SCCM, TF_C = 1300.0, 750.0
SPECIES = ("C2H4", "C2H2", "CH4", "C6H6", "C10H8", "H2")


def props_table(X: dict):
    """cp (J/kg/K), k (W/m/K) and density (kg/m3) of the feed against temperature, for interpolation."""
    g = DS.gas("creck")
    T = np.linspace(280.0, 1450.0, 118)
    cp, k, rho = [], [], []
    for t in T:
        g.TPX = t, DS.P_ATM, X
        cp.append(g.cp_mass)
        k.append(g.thermal_conductivity)
        rho.append(g.density)
    g.TPX = 300.0, DS.P_ATM, X
    return T, np.array(cp), np.array(k), np.array(rho), g.mean_molecular_weight


def thomas(a, b, c, d):
    n = len(d)
    cp_, dp_ = np.empty(n), np.empty(n)
    cp_[0], dp_[0] = c[0] / b[0], d[0] / b[0]
    for i in range(1, n):
        m = b[i] - a[i] * cp_[i - 1]
        cp_[i] = c[i] / m if i < n - 1 else 0.0
        dp_[i] = (d[i] - a[i] * dp_[i - 1]) / m
    x = np.empty(n)
    x[-1] = dp_[-1]
    for i in range(n - 2, -1, -1):
        x[i] = dp_[i] - cp_[i] * x[i + 1]
    return x


def march_energy(hist: dict, X: dict):
    """The laminar temperature field from the inlet to X_END_MM; returns per-ring stream-tube temperatures and times."""
    xr = np.asarray(hist["x_mm"])                      # ring centers, 5 mm apart
    Tw_ring = np.asarray(hist["wall_C"]) + 273.15
    bore = np.asarray(hist["bore_mm"]) / 1e3
    k_end = int(np.where(xr < X_END_MM)[0][-1])        # last ring inside the preheat section
    R = 0.5 * float(bore[0])
    assert np.allclose(bore[: k_end + 1], bore[0]), "the bore must be constant up to the preheat's end"
    Tt, cpt, kt, rhot, M = props_table(X)
    mdot = Q_SCCM * 1e-6 / 60.0 * DS.P_ATM / (DS.R_GAS * 273.15) * M / 1e3     # kg/s
    G = mdot / (math.pi * R * R)
    rf = np.linspace(0.0, R, N_R + 1)
    rc = 0.5 * (rf[1:] + rf[:-1])
    A = math.pi * (rf[1:] ** 2 - rf[:-1] ** 2)
    rhou = 2.0 * G * (1.0 - (rc / R) ** 2)
    m = rhou * A
    m *= mdot / m.sum()                                 # the stream tubes' mass flows, summing to the feed
    w = m / m.sum()
    dx = DX_MM / 1e3
    x0 = xr[0] - 2.5
    nsteps = int(round((xr[k_end] + 2.5 - x0) / DX_MM))
    T = np.full(N_R, 298.15)
    ring_T = np.zeros((k_end + 1, N_R))
    ring_t = np.zeros((k_end + 1, N_R))
    bulk = np.zeros(k_end + 1)
    for s in range(nsteps):
        x_mid = x0 + (s + 0.5) * DX_MM
        Tw = float(np.interp(x_mid, xr, Tw_ring))
        cp = np.interp(T, Tt, cpt)
        kc = np.interp(T, Tt, kt)
        kf = 0.5 * (kc[1:] + kc[:-1])
        C = m * cp / dx
        a = np.zeros(N_R)
        c = np.zeros(N_R)
        b = C.copy()
        d = C * T
        g_in = 2 * math.pi * rf[1:-1] * kf / (rc[1:] - rc[:-1])      # conductance of the interior faces, W/m/K
        b[:-1] += g_in
        c[:-1] -= g_in
        b[1:] += g_in
        a[1:] -= g_in
        k_w = float(np.interp(0.5 * (T[-1] + Tw), Tt, kt))
        g_w = 2 * math.pi * R * k_w / (R - rc[-1])
        b[-1] += g_w
        d[-1] += g_w * Tw
        T_new = thomas(a, b, c, d)
        Tm = 0.5 * (T + T_new)
        rho = np.interp(Tm, Tt, rhot)
        u = rhou / rho
        dt = dx / u
        T = T_new
        i = min(int((x_mid - x0) // 5.0), k_end)
        ring_T[i] += Tm * dt
        ring_t[i] += dt
        cpn = np.interp(T, Tt, cpt)
        bulk[i] = float((m * cpn * T).sum() / (m * cpn).sum())
    ring_T /= np.where(ring_t > 0, ring_t, 1.0)
    return dict(k_end=k_end, R_mm=R * 1e3, w=w, ring_T=ring_T, ring_t=ring_t, bulk_K=bulk,
                Tg_1d_K=np.asarray(hist["gas_C"][: k_end + 1]) + 273.15, x_mm=xr[: k_end + 1])


def mix_by_mass(comps: np.ndarray, w: np.ndarray) -> dict:
    g = DS.gas("creck")
    MW = g.molecular_weights
    Y = comps * MW
    Y /= Y.sum(axis=1, keepdims=True)
    Ym = (Y * w[:, None]).sum(axis=0)
    Xm = Ym / MW
    Xm /= Xm.sum()
    return {g.species_names[i]: float(v) for i, v in enumerate(Xm) if v > 1e-12}


def at_catalyst(hist: dict, X_start: dict, k0: int) -> dict:
    """Carry a composition from ring k0 (exclusive) to the coupon along the 1D history."""
    x = np.asarray(hist["x_mm"])
    Tg = np.asarray(hist["gas_C"]) + 273.15
    t = np.asarray(hist["t_s"])
    dt = np.diff(np.concatenate([[0.0], t]))
    i_c = int(np.where(x < 0)[0][-1])
    comp = DS.march_all("creck", X_start, Tg[k0 + 1: i_c + 1], dt[k0 + 1: i_c + 1])
    g = DS.gas("creck")
    return {s: float(comp[-1, g.species_index(s)] * 1e6) for s in SPECIES}


def equivalent_shift(tag: str, tar_ppm: float) -> float | None:
    """The preheat set point at which the 1D model gives this tar at the catalyst (same tube, flow, growth), minus
    the case's own set point: log-linear interpolation on the window sweep's 50 K grid."""
    import pandas as pd
    d = pd.read_csv(OUT / "window_growth.csv", usecols=["name", "Tp_C", "Tf_C", "Q_sccm", "x_C10H8_ppm"])
    d = d[d.name.str.startswith(f"win_{tag}_T") & d.name.str.endswith("_s0") & (d.Q_sccm == Q_SCCM) &
          (d.Tf_C == TF_C)].copy()
    d["Tp"] = pd.to_numeric(d.Tp_C, errors="coerce")
    d = d.dropna(subset=["Tp"]).sort_values("Tp")
    y = np.log(d.x_C10H8_ppm.values)
    Tp = d.Tp.values
    # below some set point the preheat adds no tar (it all comes from the growth zone), and far above the window
    # CRECK's tar falls again as it turns heavier: keep the rising part up to the peak
    kp = int(np.argmax(y))
    y, Tp = y[: kp + 1], Tp[: kp + 1]
    k = len(y) - 1
    while k > 0 and y[k - 1] < y[k]:
        k -= 1
    y, Tp = y[k:], Tp[k:]
    if len(y) < 2 or not (y[0] <= math.log(tar_ppm) <= y[-1]):
        return None
    return float(np.interp(math.log(tar_ppm), y, Tp))


def graetz_check(R=0.004, G=0.5, T_in=300.0, T_w=1000.0, L=0.4) -> float:
    """The solver's fully developed Nusselt number for a constant wall temperature (exact: 3.657), with constant
    properties (air-like k and cp) so only the discretization is tested."""
    k, cp = 0.05, 1500.0
    rf = np.linspace(0.0, R, N_R + 1)
    rc = 0.5 * (rf[1:] + rf[:-1])
    A = math.pi * (rf[1:] ** 2 - rf[:-1] ** 2)
    m = 2.0 * G * (1.0 - (rc / R) ** 2) * A
    dx = DX_MM / 1e3 / 4
    T = np.full(N_R, T_in)
    g_in = 2 * math.pi * rf[1:-1] * k / (rc[1:] - rc[:-1])
    g_w = 2 * math.pi * R * k / (R - rc[-1])
    Nu = float("nan")
    for _ in range(int(L / dx)):
        C = m * cp / dx
        a = np.zeros(N_R); c = np.zeros(N_R); b = C.copy(); d = C * T
        b[:-1] += g_in; c[:-1] -= g_in; b[1:] += g_in; a[1:] -= g_in
        b[-1] += g_w; d[-1] += g_w * T_w
        T = thomas(a, b, c, d)
        Tb = float((m * T).sum() / m.sum())
        if T_w - Tb < 1e-6 * (T_w - T_in):
            break
        q = g_w * (T_w - T[-1])
        Nu = q / (2 * math.pi * R * (T_w - Tb)) * 2 * R / k
    return Nu


def main() -> int:
    hists = {}
    for f in OUT.glob("*_histories.json"):
        hists.update(json.loads(f.read_text()))
    X = CC.mixture(1.4, 0.0, "Ar", 0.0)
    nu = graetz_check()
    print("solver check: fully developed Nu %.3f (exact 3.657)" % nu)
    res = dict(method=__doc__.split("\n")[0], N_R=N_R, dx_mm=DX_MM, x_end_mm=X_END_MM, Q_sccm=Q_SCCM, Tf_C=TF_C,
               feed=X, solver_check_Nu_fully_developed=nu, cases={})
    for label, (hname, tag) in CASES.items():
        h = hists[hname]
        e = march_energy(h, X)
        k = e["k_end"]
        hot = e["Tg_1d_K"] > 773.15
        dTb = np.abs(e["bulk_K"] - e["Tg_1d_K"])
        # plug flow on the same rings (the 1D model's own chemistry)
        Tg = np.asarray(h["gas_C"]) + 273.15
        dt1 = np.diff(np.concatenate([[0.0], np.asarray(h["t_s"])]))
        plug = DS.march_all("creck", X, Tg[: k + 1], dt1[: k + 1])
        g = DS.gas("creck")
        X_plug = {g.species_names[i]: float(v) for i, v in enumerate(plug[-1]) if v > 1e-12}
        # segregated stream tubes
        comps = np.array([DS.march_all("creck", X, e["ring_T"][:, j], e["ring_t"][:, j])[-1] for j in range(N_R)])
        X_seg = mix_by_mass(comps, e["w"])
        # the 2D field's own mixing-cup temperature, as one plug (separates the temperature error from segregation)
        cup = DS.march_all("creck", X, e["bulk_K"], dt1[: k + 1])
        X_cup = {g.species_names[i]: float(v) for i, v in enumerate(cup[-1]) if v > 1e-12}
        out = {}
        for nm, Xs in (("plug flow (1D)", X_plug), ("laminar, mixing-cup temperature as one plug", X_cup),
                       ("laminar, segregated stream tubes", X_seg)):
            pre = {s: Xs.get(s, 0.0) * 1e6 for s in SPECIES}
            cat = at_catalyst(h, Xs, k)
            out[nm] = dict(preheat_exit_ppm=pre, catalyst_ppm=cat)
        tp = float(hname.split("_T")[1].split("_")[0])
        for nm in out:
            sh = equivalent_shift(tag, out[nm]["catalyst_ppm"]["C10H8"])
            out[nm]["equivalent_set_point_C"] = sh
            out[nm]["equivalent_shift_K"] = None if sh is None else sh - tp
        wall_stream = e["ring_t"][:, -1].sum()
        core_stream = e["ring_t"][:, 0].sum()
        res["cases"][label] = dict(
            history=hname, bore_mm=2 * e["R_mm"], set_point_C=tp,
            mixing_cup_vs_1d_gas_K=dict(max_where_gas_above_500C=float(dTb[hot].max()) if hot.any() else None,
                                        at_preheat_exit=float(e["bulk_K"][-1] - e["Tg_1d_K"][-1])),
            hottest_ring_core_and_wall_stream_C=[float(e["ring_T"][:, 0].max() - 273.15),
                                                 float(e["ring_T"][:, -1].max() - 273.15)],
            hottest_1d_gas_C=float(e["Tg_1d_K"].max() - 273.15),
            time_inlet_to_preheat_exit_s=dict(plug=float(dt1[: k + 1].sum()), core_stream=float(core_stream),
                                             wall_stream=float(wall_stream)),
            results=out)
        i_max = int(np.argmax(np.where(hot, dTb, -1.0)))
        res["cases"][label]["mixing_cup_vs_1d_gas_K"].update(
            x_mm_of_max=float(e["x_mm"][i_max]), cup_C_there=float(e["bulk_K"][i_max] - 273.15),
            gas_1d_C_there=float(e["Tg_1d_K"][i_max] - 273.15),
            mean_abs_where_gas_above_500C=float(dTb[hot].mean()) if hot.any() else None)
        r = res["cases"][label]
        mc = r["mixing_cup_vs_1d_gas_K"]
        print("   largest cup-1D gap at x = %.0f mm: cup %.0f C, 1D %.0f C; mean |gap| above 500 C %.1f K"
              % (mc["x_mm_of_max"], mc["cup_C_there"], mc["gas_1d_C_there"], mc["mean_abs_where_gas_above_500C"]))
        print(label, "| cup-1D max dT (gas>500 C) %.1f K" % r["mixing_cup_vs_1d_gas_K"]["max_where_gas_above_500C"],
              "| hottest core/wall stream", [round(v) for v in r["hottest_ring_core_and_wall_stream_C"]],
              "1D", round(r["hottest_1d_gas_C"]))
        for nm, o in out.items():
            print("   %-46s C2H2 %7.0f  C6H6 %6.0f  tar %6.0f  CH4 %7.0f  C2H4 %7.0f ppm at the catalyst; shift %s K"
                  % (nm, o["catalyst_ppm"]["C2H2"], o["catalyst_ppm"]["C6H6"], o["catalyst_ppm"]["C10H8"],
                     o["catalyst_ppm"]["CH4"], o["catalyst_ppm"]["C2H4"],
                     None if o["equivalent_shift_K"] is None else round(o["equivalent_shift_K"])))
    (OUT / "laminar_check.json").write_text(json.dumps(res, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
