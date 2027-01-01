#!/usr/bin/env python3
"""Heat between the stacked infiltration furnace (900 C) and option C's growth furnace (750 C) below it (issue 119).

Estimate, nothing measured. Agent-proposed. Questions:
  1. How warm are the two furnaces' outer surfaces that face each other?
  2. What crosses the gap by radiation and natural convection, and how warm does the hood's floor get?
  3. How much do the growth furnace's shell, its temperature control, and the side camera and lens change?
  4. Is a reflective or water-free shield needed?
  5. Side results the pace and the seals need: the hood's exhaust temperature, the loading-end cap's heat input, and
     how long the sample takes to cool in the tube after the furnace slides away.

Geometry from cad/model.py (layout() and its parts): the growth furnace's lid top (z = +117.5, x = -165..165,
y = -114..135) faces the upper stack's support plate (the hood's floor, 12.7 mm 6061, underside at z = +277.9,
x = -720..496, y = -560..-50), 160 mm above it and overlapping only its front 64 mm. The upper furnace stands on its
carriage above that plate; what faces down from it is its controller base, not the 900 C chamber, which sits on top
of the base (cad/library/mti/OTF-1200X-S). Shell temperatures come from the maker's claim and from run 5's furnace
model (simulation/power-utilities/out/furnace_nominal.json, read here).

    python design/growth/infiltration-stack/heat.py        # writes out/heat.md and out/heat.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "out"
SIG = 5.670374419e-8
T0 = 273.15
ROOM = 22.0                                   # run 5's room (furnace.py t_room_c)
RUN5 = ROOT / "simulation" / "power-utilities" / "out" / "furnace_nominal.json"

# ---------------------------------------------------------------- inputs (source or "estimate")
MTI_CLAIM = ("MTI OTF-1200X-S page: 'Double-layer steel structure and cooling fans to keep surface temperature "
             "<70°C' (plain fetch, simulation/structural/literature/findings_B.md)")
GEOM = dict(                                   # cad/model.py layout() and parts, option C's frame (mm)
    lid=dict(x=(-165.0, 165.0), y=(-114.0, 135.0), z=117.5),          # growth lid top (MTI chamber, 21 mm chamfer)
    floor=dict(x=(-720.0, 496.0), y=(-560.0, -50.0), z=277.9),        # hood floor underside
    base=dict(x=(-175.0, 175.0), y=(-185.0, 205.0)),                  # MTI base footprint about its tube axis
    y_u=-304.8, plate_t=12.7, plate_area=1.216 * 0.510,
    camera=(0.0, 375.0, -4.0),                                        # option C's camera body (y 356 to 395)
)
EPS_SHELL = 0.85                               # painted steel (run 5, furnace.py eps_shell)


def run5():
    d = json.loads(RUN5.read_text())["table"]["steady"]
    T = np.array([r["t_set_c"] for r in d])
    return (T, np.array([r["t_shell_c"] for r in d]), np.array([r["p_hold_w"] for r in d]))


def view_factor(A: dict, B: dict, n=40) -> float:
    """F(A -> B) for two horizontal rectangles, A facing up at z_A, B facing down at z_B > z_A (midpoint sums)."""
    xa = np.linspace(*A["x"], n + 1)
    ya = np.linspace(*A["y"], n + 1)
    xb = np.linspace(*B["x"], 2 * n + 1)
    yb = np.linspace(*B["y"], n + 1)
    ca = np.stack(np.meshgrid((xa[1:] + xa[:-1]) / 2, (ya[1:] + ya[:-1]) / 2), -1).reshape(-1, 2) / 1000
    cb = np.stack(np.meshgrid((xb[1:] + xb[:-1]) / 2, (yb[1:] + yb[:-1]) / 2), -1).reshape(-1, 2) / 1000
    dAb = (xb[1] - xb[0]) * (yb[1] - yb[0]) / 1e6
    h = (B["z"] - A["z"]) / 1000
    d2 = ((ca[:, None, :] - cb[None, :, :]) ** 2).sum(-1) + h * h
    return float((h * h / (math.pi * d2 ** 2) * dAb).sum(1).mean())


def coax_disks(r: float, L: float) -> float:
    R = r / L
    X = 1 + (1 + R * R) / (R * R)
    return 0.5 * (X - math.sqrt(X * X - 4))


def h_conv_up(dT: float, L: float = 0.25) -> float:
    """Hot surface facing up or a vertical plate in still air, W/m2/K (run 5's 1.32 (dT/L)^0.25 form)."""
    return 1.32 * (max(dT, 1e-6) / L) ** 0.25


def h_rad(T1c: float, T2c: float, eps: float) -> float:
    t1, t2 = T1c + T0, T2c + T0
    return eps * SIG * (t1 * t1 + t2 * t2) * (t1 + t2)


def plume_dT(Qc_kw: float, z_m: float, D_m: float) -> float:
    """Heskestad's plume centerline excess temperature (K) above an area source (far-field form; near field rough)."""
    z0 = -1.02 * D_m + 0.083 * Qc_kw ** 0.4
    return 25.1 * Qc_kw ** (2 / 3) * max(z_m - z0, 1e-3) ** (-5 / 3)


def floor_balance(T_lid, T_base, eps_floor_under, dT_plume, h_hood, F_lf, A_lid):
    """Steady temperature of the hood's floor plate (aluminum conducts: one node). Heat in: radiation from the growth
    lid's overlap, the growth furnace's warm air on the 64 mm strip it overlaps, and the upper furnace's base across
    the 24 mm rail gap (carriage plate at the base's temperature). Heat out: the hood's air on top and the room air
    under the rest; radiation to the room from the underside outside the lid's view."""
    A = GEOM["plate_area"]
    A_strip = 0.330 * 0.064                              # lid-overlap strip under the plate
    A_carr = 0.36 * 0.40                                 # carriage plate over the floor
    lo, hi = ROOM, 120.0
    for _ in range(80):
        T = 0.5 * (lo + hi)
        q_rad_lid = A_lid * F_lf * SIG * ((T_lid + T0) ** 4 - (T + T0) ** 4) / (1 / EPS_SHELL + 1 / eps_floor_under - 1)
        q_plume = 3.0 * A_strip * ((ROOM + dT_plume) - T)              # warm air under a plate: h about 3 (estimate)
        q_base = A_carr * SIG * ((T_base + T0) ** 4 - (T + T0) ** 4) / (1 / 0.85 + 1 / 0.1 - 1) \
            + A_carr * 0.026 / 0.024 * (T_base - T)                    # radiation (bare plate top) + conduction, air gap
        q_out = h_hood * (A - A_carr) * (T - ROOM) + 1.5 * (A - A_strip) * (T - ROOM) \
            + (A - A_strip) * eps_floor_under * SIG * ((T + T0) ** 4 - (ROOM + T0) ** 4)
        if q_rad_lid + q_plume + q_base - q_out > 0:
            lo = T
        else:
            hi = T
    return T, dict(rad_from_lid_W=q_rad_lid, warm_air_W=q_plume, from_upper_base_W=q_base, out_W=q_out)


def cool_time(T_start=900.0, T_end=60.0, C=285.0, A=0.055, D=0.05, eps=0.9, h_extra=0.0) -> float:
    """Minutes for the tube section the furnace just left (350 mm of 50 x 44 mm quartz, 255 J/K) and the sled, carrier
    and coupon inside it (about 30 J/K), one lump, to cool by radiation and natural (plus any forced) convection."""
    T, t, dt = T_start, 0.0, 1.0
    while T > T_end and t < 7200:
        h = h_rad(T, ROOM, eps) + 1.32 * ((T - ROOM) / D) ** 0.25 + h_extra
        T -= h * A * (T - ROOM) / C * dt
        t += dt
    return t / 60.0


def main() -> int:
    OUT.mkdir(exist_ok=True)
    Tset, Tsh, Ph = run5()
    shell750, shell900 = float(np.interp(750, Tset, Tsh)), float(np.interp(900, Tset, Tsh))
    p750, p900 = float(np.interp(750, Tset, Ph)), float(np.interp(900, Tset, Ph))
    lid, fl = GEOM["lid"], GEOM["floor"]
    A_lid = (lid["x"][1] - lid["x"][0]) * (lid["y"][1] - lid["y"][0]) / 1e6
    F_lf = view_factor(lid, fl)
    # the camera's view of the hood floor (a small sphere at the camera body): solid angle / 4 pi, lower bound on the
    # sky it loses; the chamber of the upper furnace is above the floor and hidden from it
    cx, cy, cz = GEOM["camera"]
    xs = np.linspace(*fl["x"], 121)
    ys = np.linspace(*fl["y"], 61)
    X, Y = np.meshgrid((xs[1:] + xs[:-1]) / 2, (ys[1:] + ys[:-1]) / 2)
    dA = (xs[1] - xs[0]) * (ys[1] - ys[0])
    r2 = (X - cx) ** 2 + (Y - cy) ** 2 + (fl["z"] - cz) ** 2
    F_cam = float(((fl["z"] - cz) / np.sqrt(r2) * dA / r2).sum() / (4 * math.pi))
    # growth furnace's warm air: run 5's holding power leaves the shell; assume 55 to 75 % of it by convection
    Qc = (0.55 * p750 / 1000, 0.75 * p750 / 1000)
    z_gap = (fl["z"] - lid["z"]) / 1000
    dT_cl = (plume_dT(Qc[0], z_gap, 0.30), plume_dT(Qc[1], z_gap, 0.30))
    cases = {
        "low": dict(T_lid=shell750, T_base=30.0, eps=0.10, dT_pl=0.3 * dT_cl[0], h_hood=8.0),
        "nominal": dict(T_lid=0.5 * (shell750 + 70.0), T_base=35.0, eps=0.10, dT_pl=0.5 * dT_cl[1], h_hood=5.0),
        "high": dict(T_lid=70.0, T_base=45.0, eps=0.85, dT_pl=dT_cl[1], h_hood=3.0),
    }
    res = {}
    for k, c in cases.items():
        Tf, parts = floor_balance(c["T_lid"], c["T_base"], c["eps"], c["dT_pl"], c["h_hood"], F_lf, A_lid)
        # change in the growth lid's loss: the overlap's sky goes from the room (ROOM) to the plate (Tf)
        dQ_rad = A_lid * F_lf * SIG * ((Tf + T0) ** 4 - (ROOM + T0) ** 4) / (1 / EPS_SHELL + 1 / c["eps"] - 1)
        dQ_conv = 0.10 * h_conv_up(c["T_lid"] - ROOM) * 0.330 * 0.064 * (c["T_lid"] - ROOM)   # plume capped: 10 % (est.)
        dQ = dQ_rad + dQ_conv
        h_sh = h_conv_up(shell750 - ROOM) + h_rad(shell750, ROOM, EPS_SHELL)
        dT_shell = dQ / (h_sh * 0.45)                                  # run 5's shell area 0.45 m2
        # the camera: radiation from the plate over its view share, into a 60 x 45 x 40 mm body (about 0.013 m2) that
        # runs at about 30 C from its own 2 to 3 W; its rise is the extra flux over its own loss coefficient
        q_cam = F_cam * 0.9 * SIG * ((Tf + T0) ** 4 - (ROOM + T0) ** 4)
        dT_cam = q_cam / (h_conv_up(8.0, 0.05) + h_rad(30.0, ROOM, 0.9))
        res[k] = dict(inputs=c, T_floor_C=round(Tf, 1), floor_heat_W={kk: round(v, 2) for kk, v in parts.items()},
                      dQ_growth_W=round(dQ, 2), dQ_frac_pct=round(100 * dQ / p750, 2), dT_growth_shell_K=round(dT_shell, 2),
                      dT_camera_K=round(dT_cam, 3))
    # the upper furnace's heat into the hood's exhaust
    hood = {cfm: round(p900 / (1.2 * 1005 * cfm * 0.000471947), 1) for cfm in (50, 100, 150)}
    # the loading-end cap: radiation down the 44 mm bore from the heated zone (200 mm, centered 314 mm from the cap's
    # face) plus conduction along the 284 mm alumina rod from the sled at 900 C
    L1, L2 = (464.0 - 250.0) / 1000, (464.0 - 50.0) / 1000
    F_cap = coax_disks(0.022, L1) - coax_disks(0.022, L2)
    q_cap_rad = F_cap * math.pi * 0.022 ** 2 * SIG * ((900 + T0) ** 4 - (60 + T0) ** 4)
    q_rod = 12.0 * math.pi / 4 * 0.010 ** 2 * (900 - 60) / 0.284          # 10 mm alumina rod (model.py), k about 12 W/m/K averaged (est.)
    T_cap = ROOM + (q_cap_rad + q_rod) / (10.0 * 0.012)                    # 0.012 m2 of cap and bracket, h about 10
    # cooling of the sample after the furnace slides away (lumped; quartz passes near-IR, so this is an upper bound)
    t_cool = dict(still_air=round(cool_time(), 1), hood_air_h10=round(cool_time(h_extra=10.0), 1),
                  to_200C_then_shelf=round(cool_time(T_end=200.0), 1))
    out = dict(shell_C=dict(growth_750_run5=round(shell750, 1), upper_900_run5=round(shell900, 1), mti_claim="<70",
                            upper_base_bottom="30 to 45 (estimate: the controller base under the chamber)"),
               holding_W=dict(growth_750=round(p750, 1), upper_900=round(p900, 1)),
               view_factors=dict(lid_to_floor=round(F_lf, 4), camera_to_floor=round(F_cam, 4),
                                 cap_to_heated_zone=round(F_cap, 4)),
               plume_centerline_dT_K_at_floor=[round(v, 1) for v in dT_cl], cases=res, hood_exhaust_rise_K=hood,
               cap=dict(rad_W=round(q_cap_rad, 2), rod_W=round(q_rod, 2), T_est_C=round(T_cap, 0)),
               cool_minutes=t_cool)
    (OUT / "heat.json").write_text(json.dumps(out, indent=1) + "\n")
    n, lo_, hi_ = res["nominal"], res["low"], res["high"]
    md = [
        "# Heat between the stacked furnaces (generated by `heat.py`; do not edit)", "",
        "**Estimate, nothing measured. Agent-proposed.** Inputs with their sources are in `heat.py`; cases low, "
        "nominal and high bracket the unknowns (lid top temperature, the upper base's underside, the plate's finish, "
        "the growth furnace's warm air, the hood's air speed).", "",
        "## Answers", "",
        f"1. **Surfaces.** Growth furnace at 750 C: shell {shell750:.0f} C (run 5's lumped model; {MTI_CLAIM}), so its "
        f"lid top is taken as {shell750:.0f} to 70 C. Upper furnace at 900 C: shell {shell900:.0f} C (run 5, "
        "interpolated), but what faces down is its controller base, taken as 30 to 45 C (no data). Between them sits the "
        "hood's floor, a 12.7 mm aluminum plate, 160 mm above the growth lid and overlapping only its front 64 mm "
        f"(view factor lid to plate {F_lf:.3f}).",
        f"2. **Across the gap.** The plate settles at {lo_['T_floor_C']} to {hi_['T_floor_C']} C (nominal "
        f"{n['T_floor_C']} C): it takes {n['floor_heat_W']['rad_from_lid_W']} W by radiation from the growth lid, "
        f"{n['floor_heat_W']['warm_air_W']} W from the growth furnace's warm air on the strip it overlaps and "
        f"{n['floor_heat_W']['from_upper_base_W']} W from the upper base (nominal). The growth furnace's plume "
        f"centerline is {dT_cl[0]:.0f} to {dT_cl[1]:.0f} K above the room at the plate's height (Heskestad's form, "
        "rough this close), but the plume's center is 60 mm behind the plate's edge.",
        f"3. **Growth furnace.** Its loss changes by {lo_['dQ_growth_W']} to {hi_['dQ_growth_W']} W of "
        f"{p750:.0f} W ({lo_['dQ_frac_pct']} to {hi_['dQ_frac_pct']} %), its shell by {lo_['dT_growth_shell_K']} to "
        f"{hi_['dT_growth_shell_K']} K: smaller than what a 0.5 K change in room temperature does (about "
        f"{0.5 * (h_conv_up(shell750 - ROOM) + h_rad(shell750, ROOM, EPS_SHELL)) * 0.45:.1f} W). The controller holds "
        "its thermocouple; the sample's offset from it moves by the same fraction of that offset, well under 0.1 K for "
        "a few kelvin of offset (estimate). The plate's mass (about 21 kg of aluminum, time constant about 30 min) "
        "smooths the upper furnace's slides and morning warm-up into slow drifts. **Side camera and lens:** the upper "
        "furnace's chamber is above the plate and hidden from them; the plate fills "
        f"{100 * F_cam:.1f} % of the camera's sky, raising it by {lo_['dT_camera_K']} to {hi_['dT_camera_K']} K. The "
        "lens keeps option C's 46.5 mm standoff to the growth furnace.",
        "4. **Shield: none needed.** The hood's floor already is the shield and stays within a few kelvin of the room. "
        "Leave its underside bare aluminum (emissivity about 0.1; the low and nominal cases) rather than painted "
        "(the high case uses 0.85). No water. Keep the upper base's electronics out of the growth furnace's vent air: "
        "the plate does that as drawn.",
        f"5. **Side results.** The upper furnace's {p900:.0f} W (run 5 at 900 C) warms the hood's exhaust by "
        f"{hood[150]} K at 150 cfm, {hood[100]} K at 100 cfm and {hood[50]} K at 50 cfm. The loading-end cap takes "
        f"{q_cap_rad:.1f} W by radiation down the bore (view factor {F_cap:.4f}) and {q_rod:.1f} W along the rod, "
        f"about {T_cap:.0f} C: the cap's O-ring is fine, but the loading end cannot hold MTI's ceramic thermal block "
        "(the sled passes), so the coupling's O-ring, 100 mm from the end cap, runs hotter than in MTI's kit: measure. "
        f"After the furnace slides away, the tube section and sample cool to 60 C in about {t_cool['still_air']:.0f} min "
        f"in still air, {t_cool['hood_air_h10']:.0f} min with the hood's air moving over the tube (h + 10 W/m2/K), or "
        f"reach 200 C in {t_cool['to_200C_then_shelf']:.0f} min (lumped; quartz passes near-IR, so the sample itself "
        "cools faster). That sets most of the upper tube's cycle (README, pace).", "",
        "## Cases", "", "| Case | Lid top (C) | Upper base (C) | Plate underside emissivity | Warm air at the strip (K) | "
        "Hood air h (W/m2/K) | Plate (C) | Growth loss change (W) | Growth shell (K) | Camera (K) |",
        "|---|---|---|---|---|---|---|---|---|---|"]
    for k, r in res.items():
        c = r["inputs"]
        md.append(f"| {k} | {c['T_lid']:.1f} | {c['T_base']:.0f} | {c['eps']:.2f} | {c['dT_pl']:.1f} | {c['h_hood']:.0f} | "
                  f"{r['T_floor_C']} | {r['dQ_growth_W']} | {r['dT_growth_shell_K']} | {r['dT_camera_K']} |")
    md += ["", "## Open (needs a measurement)", "",
           "- The MTI lid top's temperature at 750 C with its fans, and the vent air's temperature and flow (IR "
           "thermometer and a thermocouple on a stacked pair, or on the bench furnace BYU has).",
           "- The MTI base's underside at 900 C, and whether its controller tolerates the growth furnace's warm air if "
           "the plate is shortened.",
           "- The growth furnace's thermocouple while the upper furnace warms up, holds and slides (a one-day stacked "
           "test before the frame is frozen).",
           "- The loading-end coupling's O-ring temperature at 900 C with no thermal block in the bore.",
           "- The sample's cooling time in the tube after the slide (sets the upper tube's cycle), and air ingress into "
           "the parked hot zone while the cap is open with argon flowing out (an O2 reading at the hot zone).", ""]
    (OUT / "heat.md").write_text("\n".join(md) + "\n")
    print(json.dumps({k: out[k] for k in ("shell_C", "view_factors", "hood_exhaust_rise_K", "cap", "cool_minutes")}, indent=1))
    for k, r in res.items():
        print(k, r["T_floor_C"], r["dQ_growth_W"], r["dT_growth_shell_K"], r["dT_camera_K"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
