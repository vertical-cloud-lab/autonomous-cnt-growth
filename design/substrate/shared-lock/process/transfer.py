#!/usr/bin/env python3
"""The shared load lock's transfer, step by step: pressures, times, the iron's surroundings, oxygen and water doses,
and runs a day against option A (issue 119, 2027-01-01).

Works from ../CONCEPT.md's sequence. Agent-proposed hand estimates; nothing is measured, drawn or quoted. Numbers
come from common.py (each with its source or marked as an assumption), the sputter module's outputs and
design/growth/options/cycle-time.json. Run with python3 (no third-party packages). Writes out/transfer.{json,md}.

    python3 design/substrate/shared-lock/process/transfer.py
"""
from __future__ import annotations

import json
import math

import common as c

# --- the lock pump and the bypass (pumps.py explains the choices) ---------------------------------------------------
# fast: Pfeiffer MVP 030-3 DC, 1.8 m3/h (30 L/min), 2.5 hPa without gas ballast (Pfeiffer data sheet PK T01 190, read
# 2027-01-01); slow: MVP 020-3 AC, 1.2 m3/h (20 L/min), 2 hPa (AJVS listing of PK T01 110 B, read 2027-01-01).
LOCK_PUMP = {"fast": dict(s0=0.50, p_ult=2.5), "slow": dict(s0=0.333, p_ult=2.0)}
# G40 today, as an alternative lock pump: Agilent IDP-3, 60 L/min at 60 Hz, 0.25 Torr (bom/bom.csv G40, fetched 2026-12-10)
G40_PUMP = dict(s0=1.0, p_ult=0.33)
P_CROSS = 4.0           # mbar: lock pump to bypass (Rob's 4 mbar)
P_HIGH = 100.0          # mbar: argon backfill of each dilution cycle (agent-proposed; near the fastest dilution per second)
P_OPEN = 0.05           # mbar: lock pressure at which the sputter gate may open (agent-proposed; see pumps.md)
Q_LIM = {"fast": 1.0, "slow": 0.69}    # mbar L/s through the bypass: half the HiPace 300 TC 110's argon rating (2 hPa l/s,
                                        # Pfeiffer leaflet read 2027-01-01; its manual asks for sealing gas above 50 %), or the
                                        # 41 sccm of argon the turbo already carries while sputtering
S_EFF = (255.0, 150.0)  # L/s: the turbo's argon speed at the coupon, clean to throttled by the cross (assumption)
FILL_SLPM = {"fast": 3.0, "slow": 2.0}  # purified argon fills: 3 slpm is the purifiers' maximum (Matheson Nanochem PuriFilter,
                                        # Entegris GateKeeper 70KF, read 2027-01-01); argon_transfer.py used 5 and 2
FLUSH_VOLUMES = 3       # lock volumes of argon flushed to the exhaust before the lid opens (agent-proposed)
FLUSH_SLPM = {"fast": 10.0, "slow": 5.0}  # UHP argon around the purifier (the flush only has to move gas out)
N_CYCLES = 3            # argon dilution cycles before the bypass (agent-proposed; see the dose table)

# Sputter chamber background while a coated coupon waits (assumption: unbaked, load-locked, water-dominated)
CH_O2 = (1e-9, 1e-8)    # mbar
CH_H2O = (1e-7, 1e-6)   # mbar

# Tube gas while the coupon moves in and heats, before hydrogen (assumption): the argon's impurities at the low end; at
# the high end 1 ppm more oxygen from seals and 10 ppm water, REQ-305's limit for starting a growth.
TUBE_EXTRA = dict(o2=(0.0, 1e-6), h2o=(0.0, 10e-6))
T_HOT_K = 1023.0
DELTA_STILL, DELTA_FLOW = 1.0, 0.5      # cm: still layer above the film (argon_transfer.py's 1 cm; 0.5 cm with flow, assumption)


def mv(mm, lo_mm_s, hi_mm_s):
    """Minutes for a move of mm at a speed between lo and hi mm/s: (fast, slow)."""
    return (mm / hi_mm_s / 60.0, mm / lo_mm_s / 60.0)


def lock_times(case, curtain=1.0, cycles=N_CYCLES, start="air", pump=None):
    """Step 3's pumping for one case: first pump-down, dilution cycles, bypass. Returns minutes and the lock gas's
    oxygen and water fractions when the bypass starts. curtain = fraction of room air left in the lock at lid close."""
    p = pump or LOCK_PUMP[case]
    v = c.V_LOCK
    t_first = c.pump_time(v, p["s0"], p["p_ult"], c.P_ROOM, P_CROSS)
    fill_s = v * P_HIGH / 1013.25 / FILL_SLPM[case] * 60.0
    t_cycle = fill_s + c.pump_time(v, p["s0"], p["p_ult"], P_HIGH, P_CROSS)
    r = P_CROSS / P_HIGH
    air = curtain if start == "air" else 0.0
    out = {}
    for grade, g in (("uhp", c.UHP), ("purified", c.PURIFIED)):
        x_air = air * r ** cycles
        out[grade] = dict(o2=c.ROOM_O2 * x_air + g["o2"] * (1 - x_air), h2o=c.ROOM_H2O * x_air + g["h2o"] * (1 - x_air))
    t_total = t_first + cycles * t_cycle
    q1h = c.Q1H[0] if case == "fast" else c.Q1H[1]
    # the walls' water in the gas when the bypass starts: their outgassing over the lock pump's speed at P_CROSS
    s_at = p["s0"] * (1 - p["p_ult"] / P_CROSS)
    x_wall = c.outgassing(t_total, q1h) / s_at / P_CROSS
    for grade in out:
        out[grade]["h2o"] += x_wall
    by = c.bypass(v, P_CROSS, P_OPEN, Q_LIM[case], q1h, t_start=t_total, line=c.BYPASS_LINE)
    return dict(first_min=t_first / 60, cycle_min=t_cycle / 60, cycles=cycles, pump_min=t_total / 60,
                bypass_min=by["seconds"] / 60, bypass_gas=by["gas_mbar_l"], bypass_wall=by["wall_mbar_l"],
                s_stage1=by["s_stage1"], orifice_mm=c.orifice_diameter_mm(by["s_stage1"]), gas=out, t_bypass_start=t_total,
                x_h2o_wall=x_wall)


def fill_min(case, p_to=c.P_FILL):
    return c.V_LOCK * p_to / 1013.25 / FILL_SLPM[case] + 0.15     # plus a soft start through the diffuser (estimate)


def flush_min(case):
    return FLUSH_VOLUMES * c.V_LOCK * c.P_FILL / 1013.25 / FLUSH_SLPM[case]


def steps():
    """CONCEPT.md's steady-state run, with sub-steps. path: 'common' = on the tube's critical path in A too,
    'B' = on the tube's critical path in B only, 'cool' = the cool-down (critical unless a buffer slot takes it),
    'growth' = during the next growth (off the critical path)."""
    f, s = "fast", "slow"
    L = {k: lock_times(k) for k in (f, s)}
    cool_sled = (c.cool_min(750, 60, **_lumped(c.SLED), h_conv=c.H_CONV["helium"]),
                 c.cool_min(750, 60, **_lumped(c.SLED), h_conv=c.H_CONV["argon"]))
    gate, lid = (0.05, 0.10), (0.05, 0.17)
    tube_purge = (5 * c.V_TUBE / 5.0, 5 * c.V_TUBE / 2.0)      # 5 tube volumes (REQ-905) at 5 slpm (assumed purge line) or 2 (G26)
    wait = "coated N+1 waits in the sputter chamber, gate closed"
    S = [
        ("1.1", 1, "Growth N ends: flammable valves close; tube purged with argon, 5 tube volumes (REQ-905)", "0.9 bar Ar", tube_purge, "common", wait),
        ("1.2", 1, "Inner gate opens (purge done, lock at room pressure, other valves closed)", "0.9 bar Ar", gate, "B", wait),
        ("1.3", 1, "Tube arm travels in to the sled, unloaded, 856 mm at 15 to 30 mm/s (assumption)", "0.9 bar Ar", mv(856, 15, 30), "B", wait),
        ("1.4", 1, "Tube arm pulls forest N into the lock (cycle-time.md: out of the hot zone)", "0.9 bar Ar", (1.0, 2.0), "common", wait),
        ("1.5", 1, "Inner gate closes", "0.9 bar Ar", gate, "common", wait),
        ("2.1", 2, f"Argon flush to the exhaust, {FLUSH_VOLUMES} lock volumes at {FLUSH_SLPM[f]:g} or {FLUSH_SLPM[s]:g} slpm (overlaps 2.2)", "0.9 bar Ar, flowing", (flush_min(f), flush_min(s)), "cool", wait),
        ("2.2", 2, "Forest cools to 60 C on the sled (REQ-705; cycle_time.py, helium or argon fill)", "0.9 bar Ar", cool_sled, "cool", wait),
        ("2.3", 2, "Lid opens", "room air comes in", lid, "common", wait),
        ("2.4", 2, "Lift raises forest N clear of the tube sled (15 mm)", "room air", mv(15, 5, 20), "common", wait),
        ("2.5", 2, "Tube arm moves the empty sled 45 mm toward +x (spot 2 in the CAD)", "room air", mv(45, 10, 15), "common", wait),
        ("2.6", 2, "Lift raises forest N to the lid (about 110 mm)", "room air", mv(110, 10, 20), "common", wait),
        ("2.7", 2, "Robot takes forest N", "room air", (0.5, 1.0), "common", wait),
        ("2.8", 2, "Lid closes; tube arm brings the sled back under the lift", "room air", (lid[0] + 0.08, lid[1] + 0.13), "common", wait),
        ("3.1", 3, f"Lock pump: room pressure to {P_CROSS:g} mbar (soft start)", f"{c.P_ROOM:g} to {P_CROSS:g} mbar air", (L[f]["first_min"], L[s]["first_min"]), "B", wait),
        ("3.2", 3, f"Argon dilution: purified argon to {P_HIGH:g} mbar, pump to {P_CROSS:g} mbar, {N_CYCLES} times", f"{P_CROSS:g} to {P_HIGH:g} mbar",
         (L[f]["cycles"] * L[f]["cycle_min"], L[s]["cycles"] * L[s]["cycle_min"]), "B", wait),
        ("3.3", 3, f"Bypass into the sputter turbo, two-stage orifice, {P_CROSS:g} to {P_OPEN:g} mbar", f"{P_CROSS:g} to {P_OPEN:g} mbar",
         (L[f]["bypass_min"], L[s]["bypass_min"]), "B", "coated N+1 in the sputter chamber; the lock's gas flows past it"),
        ("3.4", 3, "Rate-of-rise check: bypass closed 15 to 30 s", f"about {P_OPEN:g} mbar", (0.25, 0.5), "B", wait),
        ("3.5", 3, "Sputter gate opens", f"{P_OPEN:g} mbar into the chamber", gate, "B", "coated N+1 in the sputter chamber, open to the lock"),
        ("3.6", 3, "Sputter arm brings N+1 over the tube sled, 468 mm at 10 to 20 mm/s", "lock and chamber, about 1e-5 mbar", mv(468, 10, 20), "B", "in the lock, under vacuum"),
        ("3.7", 3, "Lift takes N+1 off the sputter sled", "vacuum", mv(10, 5, 20), "B", "in the lock, under vacuum"),
        ("3.8", 3, "Sputter sled goes back past the gate (about 200 mm)", "vacuum", mv(200, 10, 20), "B", "in the lock, under vacuum"),
        ("3.9", 3, "Sputter gate closes", "vacuum", gate, "B", "in the lock, under vacuum"),
        ("3.10", 3, "Lift sets N+1 on the tube sled (overlaps 4.1)", "filling", (0.0, 0.0), "B", "in the lock"),
        ("4.1", 4, "Fill with purified argon to 0.9 bar (soft start, then 3 or 2 slpm)", "vacuum to 0.9 bar Ar", (fill_min(f), fill_min(s)), "B", "in the lock, argon"),
        ("4.2", 4, "Inner gate opens", "0.9 bar Ar", gate, "B", "in the lock, argon"),
        ("4.3", 4, "Tube arm pushes N+1 into the growth zone (cycle-time.md: into the hot zone)", "0.9 bar Ar", (1.0, 2.0), "common", "tube, flowing argon, heating"),
        ("4.4", 4, "Arm lets go and retracts; inner gate closes (overlaps the heat-up)", "0.9 bar Ar", (mv(856, 15, 30)[0] + 0.05, mv(856, 15, 30)[1] + 0.1), "growth", "tube, argon, heating"),
        ("4.5", 4, "Heat-up in argon until hydrogen starts (cycle-time.md: heat)", "tube", (2.0, 5.0), "common", "tube, argon, at growth temperature"),
        ("5.1", 5, f"Argon flush, {FLUSH_VOLUMES} lock volumes (the inner gate was open)", "0.9 bar Ar, flowing", (flush_min(f), flush_min(s)), "growth", "no iron in the lock"),
        ("5.2", 5, "Lid opens; robot sets bare N+2 on the raised lift; lid closes", "room air", (lid[0] * 2 + 0.5, lid[1] * 2 + 1.0), "growth", "no iron yet"),
        ("5.3", 5, f"Pump, {N_CYCLES} argon dilution cycles, bypass, rate-of-rise check", f"{c.P_ROOM:g} to {P_OPEN:g} mbar",
         (L[f]["pump_min"] + L[f]["bypass_min"] + 0.25, L[s]["pump_min"] + L[s]["bypass_min"] + 0.5), "growth", "no iron yet"),
        ("5.4", 5, "Gate opens; sputter sled in; lift sets N+2 in its pocket; sled to the sputter position; gate closes",
         "vacuum", (2 * gate[0] + mv(468, 10, 20)[0] * 2 + 0.03, 2 * gate[1] + mv(468, 10, 20)[1] * 2 + 0.1), "growth", "no iron yet"),
        ("5.5", 5, "Lock filled with argon to 0.9 bar, ready for step 1", "0.9 bar Ar", (fill_min(f), fill_min(s)), "growth", "no iron yet"),
        ("5.6", 5, "N+2 sputtered and read: argon set 1 min, pre-sputter 3 min, iron 1.5 to 2.4 min, ellipsometer 0.3 min (build.py)",
         "sputter chamber, 2.7e-3 mbar Ar", (1 + 3 + 1.5 + 0.33, 1 + 3 + 2.4 + 0.33), "growth", "iron being made, then waits"),
    ]
    return S, L


def _lumped(d):
    return dict(heat_cap_j_k=d["heat_cap"], area_m2=d["area"])


def pace(S):
    """Critical-path minutes of B against A, and runs a day on load_lock_options.py's basis."""
    ct = c.load(c.ROOT / "design/growth/options/cycle-time.json")
    at = c.load(c.SPUTTER_OUT / "argon_transfer.json")
    ll = c.load(c.SPUTTER_OUT / "load_lock_options.json")
    base = ll["base_runs"]
    dry = at["dry_loading"]["minutes"]
    # A's steps that B replaces (cycle-time.md, option C column, and argon_transfer.py's dry loading)
    a_steps = [("robot places the carrier", (1.0, 2.0)), ("into the load lock, door shut", (1.0, 1.5)),
               ("purge: pump to 10 Torr and argon backfill", (3.0, 6.0)), ("dry loading's second cycle", tuple(dry)),
               ("unload: present on the shelf, robot picks", (1.0, 2.0)),
               ("cool to 60 C on the sled", (ct["c_cool_helium_min"], ct["c_cool_argon_min"]))]
    a_sum = [sum(x[1][i] for x in a_steps) for i in (0, 1)]

    def crit(filter_fn):
        return [sum(st[4][i] for st in S if filter_fn(st)) for i in (0, 1)]

    by_id = {st[0]: st for st in S}
    cool = [max(by_id["2.1"][4][i], by_id["2.2"][4][i]) for i in (0, 1)]
    b_only = crit(lambda st: st[5] == "B")
    unload = crit(lambda st: st[0] in ("2.3", "2.4", "2.5", "2.6", "2.7", "2.8"))

    def runs(added):
        return {k: 1440.0 / (1440.0 / base[k] + added[i]) for i, k in ((0, "fast"), (1, "slow"))}

    variants = {}
    # 1. as CONCEPT.md: cool-down on the sled, both lid openings
    b1 = [b_only[i] + unload[i] + cool[i] for i in (0, 1)]
    variants["B as drawn (cool on the sled, 3 dilution cycles)"] = b1
    # 1b. the same with G40 (the IDP-3 already in the BOM) as the lock pump: steps 3.1 and 3.2 shorten
    g40 = [lock_times(k, pump=G40_PUMP) for k in ("fast", "slow")]
    b1g = [b1[i] - by_id["3.1"][4][i] - by_id["3.2"][4][i] + g40[i]["first_min"] + g40[i]["cycles"] * g40[i]["cycle_min"]
           for i in (0, 1)]
    variants["B as drawn, IDP-3 (G40) as the lock pump"] = b1g
    # 2. the lift takes the carrier off the sled as soon as it is in the lock (agent-proposed): the carrier alone cools
    cc = (c.cool_min(750, 60, **_lumped(c.CARRIER), h_conv=c.H_CONV["helium"]),
          c.cool_min(750, 60, **_lumped(c.CARRIER), h_conv=c.H_CONV["argon"]))
    cool2 = [max(by_id["2.1"][4][i], cc[i]) for i in (0, 1)]
    b2 = [b_only[i] + unload[i] + cool2[i] for i in (0, 1)]
    variants["B, carrier lifted off the sled to cool"] = b2
    # 3. plus an argon curtain while the lid is open (assumption: 10 % of the room air left), one dilution cycle fewer
    dcyc = [lock_times(k)["cycle_min"] for k in ("fast", "slow")]
    b3 = [b2[i] - dcyc[i] for i in (0, 1)]
    variants["B, lifted off, argon curtain at the lid (2 cycles)"] = b3
    # 4. a 2-slot buffer (one lid opening a run, during growth): the hot forest parks on the second slot; the lock is
    # pumped from argon (no dilution cycles); lid, robot and cool-down leave the critical path
    buf = []
    for i, k in enumerate(("fast", "slow")):
        p = LOCK_PUMP[k]
        t_pump = c.pump_time(c.V_LOCK, p["s0"], p["p_ult"], c.P_FILL, P_CROSS) / 60
        park = (0.3, 0.6)[i]
        flush = by_id["2.1"][4][i]          # the inner gate was just open: flush before the lock pump runs
        buf.append(b_only[i] - by_id["3.1"][4][i] - by_id["3.2"][4][i] + t_pump + park + flush)
    variants["B, 2-slot buffer (one lid opening a run)"] = buf
    out = {}
    for k, v in variants.items():
        added = [v[i] - a_sum[i] for i in (0, 1)]
        out[k] = dict(b_minutes=v, added_vs_a=added, runs=runs(added))
    return dict(a_steps=a_steps, a_sum=a_sum, base_runs=base, cool_carrier_min=cc, variants=out,
                old_model=ll["options"]["B, one shared load lock"]["runs"])


def doses(S, L):
    """Oxygen and water reaching coated coupon N+1 from the end of its coating to the hydrogen step, per stage,
    for UHP argon as delivered and for purified argon. Exposure in langmuirs; in the 0.9 bar stages also the most
    that diffusion can bring to the film. Returns rows with (low, high) values."""
    by_id = {st[0]: st for st in S}
    rows = []
    # wait in the sputter chamber: from the end of 5.6 to the gate opening in the next run's 3.5
    growth = [by_id["4.5"][4][i] + 5 + 10 for i in (0, 1)]                         # heat, reduce, grow
    st5 = [sum(by_id[k][4][i] for k in ("5.1", "5.2", "5.3", "5.4", "5.6")) + by_id["4.4"][4][i] for i in (0, 1)]
    to_gate = [sum(st[4][i] for st in S if st[1] in (1, 2, 3) and st[0] not in ("2.1",) and st[0] <= "3.4" and st[0] != "3.10")
               for i in (0, 1)]
    wait_min = [max(growth[i] - st5[i], 0) + to_gate[i] for i in (0, 1)]
    for grade in ("uhp", "purified"):
        g = c.UHP if grade == "uhp" else c.PURIFIED
        r = []
        # 1. wait in the chamber (background; same for both grades)
        r.append(("Wait in the sputter chamber, gate closed (to the next run's 3.5)", wait_min, "vacuum",
                  [c.langmuir(CH_O2[0], wait_min[0] * 60), c.langmuir(CH_O2[1], wait_min[1] * 60)],
                  [c.langmuir(CH_H2O[0], wait_min[0] * 60), c.langmuir(CH_H2O[1], wait_min[1] * 60)], None, None))
        # 2. bypass: the lock's gas flows past the coupon; exposure = gas x fraction / S_eff
        o2, h2o = [], []
        for i, k in enumerate(("fast", "slow")):
            lt = L[k]
            x = lt["gas"][grade]
            s_eff = S_EFF[i]
            o2.append(c.langmuir(x["o2"] * P_CROSS * c.V_LOCK / s_eff, 1.0))
            h2o.append(c.langmuir((x["h2o"] * P_CROSS * c.V_LOCK + lt["bypass_wall"]) / s_eff, 1.0))
        r.append(("Bypass: the lock's gas into the sputter chamber", [by_id["3.3"][4][0], by_id["3.3"][4][1]], "vacuum", o2, h2o, None, None))
        # 3. gate opens and the exchange: lock walls' water through the gate (S about 200 L/s), the gas left at P_OPEN
        ex = [sum(by_id[k][4][i] for k in ("3.5", "3.6", "3.7", "3.8", "3.9")) for i in (0, 1)]
        o2, h2o = [], []
        for i, k in enumerate(("fast", "slow")):
            x = L[k]["gas"][grade]
            q1h = c.Q1H[i]
            t0 = L[k]["t_bypass_start"] + L[k]["bypass_min"] * 60
            q_w = c.outgassing(t0, q1h)
            o2.append(c.langmuir(x["o2"] * P_OPEN * c.V_LOCK / S_EFF[i], 1.0) + c.langmuir(CH_O2[i], ex[i] * 60))
            h2o.append(c.langmuir(q_w / 200.0, ex[i] * 60) + c.langmuir(x["h2o"] * P_OPEN * c.V_LOCK / S_EFF[i], 1.0))
        r.append(("Gate open, N+1 moved into the lock, gate closed", ex, "vacuum", o2, h2o, None, None))
        # 4. argon fill (average half the final pressure) and 5. the inner gate and the push into the tube
        fill = list(by_id["4.1"][4])
        wall_ppm = []
        for i, k in enumerate(("fast", "slow")):
            t0 = L[k]["t_bypass_start"] + (L[k]["bypass_min"] + ex[i]) * 60
            wall = c.outgassing(t0 + 60, c.Q1H[i]) * (fill[i] + by_id["4.2"][4][i]) * 60
            wall_ppm.append(wall / (c.P_FILL * c.V_LOCK))
        o2 = [c.langmuir(g["o2"] * c.P_FILL / 2, fill[i] * 60) for i in (0, 1)]
        h2o = [c.langmuir((g["h2o"] + wall_ppm[i] / 2) * c.P_FILL / 2, fill[i] * 60) for i in (0, 1)]
        arr_o2 = [c.diffusion_flux(g["o2"], c.P_FILL, c.T_ROOM_K, DELTA_FLOW, c.D_O2_AR) * 2 * fill[i] * 60 / 2 for i in (0, 1)]
        arr_h2o = [c.diffusion_flux(g["h2o"] + wall_ppm[i] / 2, c.P_FILL, c.T_ROOM_K, DELTA_FLOW, c.D_H2O_AR) * fill[i] * 60 / 2 for i in (0, 1)]
        r.append(("Argon fill of the lock to 0.9 bar", fill, "argon, rising to 0.9 bar", o2, h2o, arr_o2, arr_h2o))
        push = [by_id["4.2"][4][i] + by_id["4.3"][4][i] for i in (0, 1)]
        heat = list(by_id["4.5"][4])
        x_o2 = [g["o2"] + TUBE_EXTRA["o2"][i] for i in (0, 1)]
        x_h2o = [g["h2o"] + TUBE_EXTRA["h2o"][i] for i in (0, 1)]
        o2 = [c.langmuir(x_o2[i] * c.P_ROOM, push[i] * 60) for i in (0, 1)]
        h2o = [c.langmuir(x_h2o[i] * c.P_ROOM, push[i] * 60) for i in (0, 1)]
        arr_o2 = [2 * c.diffusion_flux(x_o2[i], c.P_ROOM, 600.0, DELTA_STILL, c.D_O2_AR) * push[i] * 60 for i in (0, 1)]
        arr_h2o = [c.diffusion_flux(x_h2o[i], c.P_ROOM, 600.0, DELTA_STILL, c.D_H2O_AR) * push[i] * 60 for i in (0, 1)]
        r.append(("Inner gate opens; pushed into the growth zone", push, "tube, flowing argon, warming", o2, h2o, arr_o2, arr_h2o))
        o2 = [c.langmuir(x_o2[i] * c.P_ROOM, heat[i] * 60) for i in (0, 1)]
        h2o = [c.langmuir(x_h2o[i] * c.P_ROOM, heat[i] * 60) for i in (0, 1)]
        arr_o2 = [2 * c.diffusion_flux(x_o2[i], c.P_ROOM, T_HOT_K, DELTA_STILL, c.D_O2_AR) * heat[i] * 60 for i in (0, 1)]
        arr_h2o = [c.diffusion_flux(x_h2o[i], c.P_ROOM, T_HOT_K, DELTA_STILL, c.D_H2O_AR) * heat[i] * 60 for i in (0, 1)]
        r.append(("In the hot zone before hydrogen (heat-up)", heat, "tube, argon, 750 C", o2, h2o, arr_o2, arr_h2o))
        rows.append((grade, r))
    return dict(wait_min=wait_min, rows=rows)


def dilution_table():
    """Oxygen left in the lock's gas when the bypass starts, and the bypass's oxygen exposure, against the number
    of dilution cycles (fast case, purified argon), with and without an argon curtain at the lid."""
    out = []
    for curtain in (1.0, 0.1):
        for n in range(0, 5):
            lt = lock_times("fast", curtain=curtain, cycles=n)
            x = lt["gas"]["purified"]["o2"]
            out.append(dict(curtain=curtain, cycles=n, o2_ppm=x * 1e6, pump_min=lt["pump_min"],
                            bypass_o2_L=[c.langmuir(x * P_CROSS * c.V_LOCK / s, 1.0) for s in S_EFF]))
    return out


def option_a_and_link():
    """Option A (air between the modules, DEC-207 dry loading) and the old vacuum link (PR 114), same measures."""
    res = c.load(c.SPUTTER_OUT / "results.json")
    air = [s["air_max"] for s in res["schedule"] if s.get("air_max") and s["coupons"] == 1 and s["speed"] == "fast"]
    air_min = (min(air), max(air))
    a = dict(air_minutes=air_min,
             o2_L=[c.langmuir(c.ROOM_O2 * 1013.25, m * 60) for m in air_min],
             h2o_L=[c.langmuir(c.ROOM_H2O * 1013.25, m * 60) for m in air_min],
             note="the film oxidizes through in room air (catalyst README: about 15 min for 1 nm, de los Arcos et al. 2009 as "
                  "Edison reads it); then A's tube lock is pumped twice to 1 Torr and filled with argon (argon_transfer.py)")
    link = dict(vacuum_L=300.0, note="options.py: 5 min at 1e-6 Torr in the turbo-pumped link, mostly water in an unbaked "
                                      "chamber; then the tube's load lock is filled with argon and the stages from the fill on "
                                      "are the same as B's")
    return dict(a=a, link=link)


def flammables():
    """Hydrogen and ethylene that could reach the lock when the inner gate opens (estimates for safety.md).
    The tube gas crosses the open 4 in. gate by diffusion and stirring: c0 x A x 2 sqrt(D t / pi) for diffusion alone
    (D of H2 in Ar about 0.8 cm2/s, estimate), doubled for stirring by the arm and sled (assumption)."""
    area = math.pi * 5.0 ** 2                        # cm2, 100 mm bore
    t_open = [(0.05 + 0.48 + 1.0 + 0.05) * 60, (0.1 + 0.95 + 2.0 + 0.1) * 60]      # steps 1.2 to 1.5
    litres = [area * 2 * math.sqrt(0.8 * t / math.pi) / 1000 for t in t_open]
    litres = [litres[0], 2 * litres[1]]
    f_mix = 0.5                                     # flammable share of the growth gas (assumption, upper end)
    purge = math.exp(-5)                            # 5 tube volumes, well mixed (REQ-905)
    flush = math.exp(-FLUSH_VOLUMES)
    rows = []
    for case, tube in (("tube purged (5 volumes, REQ-905)", f_mix * purge), ("tube not purged (interlock failed)", f_mix)):
        lock = [tube * l / c.V_LOCK for l in litres]
        rows.append(dict(case=case, tube=tube, lock=lock, after_flush=[x * flush for x in lock]))
    return dict(exchanged_l=litres, rows=rows, lfl=dict(h2=0.04, c2h4=0.027))


def main():
    c.OUT.mkdir(exist_ok=True)
    S, L = steps()
    P = pace(S)
    D = doses(S, L)
    dil = dilution_table()
    AL = option_a_and_link()
    # does step 5's lock work fit in the growth? (it must end before step 1.2 of the next run)
    by_id = {st[0]: st for st in S}
    growth = [by_id["4.5"][4][i] + 15 + by_id["1.1"][4][i] for i in (0, 1)]
    lock5 = [by_id["4.4"][4][i] + sum(by_id[k][4][i] for k in ("5.1", "5.2", "5.3", "5.4", "5.5")) for i in (0, 1)]
    FL = flammables()
    data = dict(flammables=FL, inputs=dict(v_lock=c.V_LOCK, v_sputter=c.V_SPUTTER, p_room=c.P_ROOM, p_fill=c.P_FILL, p_cross=P_CROSS,
                            p_high=P_HIGH, p_open=P_OPEN, q_lim=Q_LIM, s_eff=S_EFF, lock_pump=LOCK_PUMP, fill_slpm=FILL_SLPM,
                            flush_volumes=FLUSH_VOLUMES, flush_slpm=FLUSH_SLPM, n_cycles=N_CYCLES, uhp=c.UHP, purified=c.PURIFIED,
                            chamber_o2=CH_O2, chamber_h2o=CH_H2O, tube_extra=TUBE_EXTRA, q1h=c.Q1H,
                            z_o2_per_L=c.Z_O2, z_h2o_per_L=c.Z_H2O, o_per_nm_fe=c.O_PER_NM_FE),
                lock_times=L, steps=[dict(id=s[0], concept_step=s[1], action=s[2], lock=s[3], minutes=s[4], path=s[5], iron=s[6]) for s in S],
                pace=P, doses=D, dilution=dil, a_and_link=AL, step5_fits=dict(growth_min=growth, lock_work_min=lock5))
    (c.OUT / "transfer.json").write_text(json.dumps(data, indent=1, default=float) + "\n")
    write_md(data, S)
    v = P["variants"]
    print("runs a day (fast, slow):", {k: [round(x, 1) for x in d["runs"].values()] for k, d in v.items()})


def write_md(d, S):
    f = c.fmt
    P, D, L = d["pace"], d["doses"], d["lock_times"]
    i = d["inputs"]
    M = ["# The shared load lock's transfer, step by step", "",
         "Generated by [`transfer.py`](../transfer.py) from [`../../CONCEPT.md`](../../CONCEPT.md)'s sequence. Agent-proposed hand "
         "estimates: nothing is measured, drawn or quoted. Each range is fast to slow (the low and high ends of every "
         "assumption together). Inputs and their sources are in [`common.py`](../common.py) and at the top of `transfer.py`.", "",
         f"Lock {i['v_lock']:g} L (CONCEPT.md's first estimate; every time here scales with it), sputter chamber {i['v_sputter']:g} L, "
         f"room {i['p_room']:g} mbar (Provo), lock filled to {i['p_fill']:g} mbar. Lock pump {i['lock_pump']['fast']['s0'] * 60:.0f} L/min to "
         f"{i['lock_pump']['fast']['p_ult']:g} mbar (fast, MVP 030-3) or {i['lock_pump']['slow']['s0'] * 60:.0f} L/min to {i['lock_pump']['slow']['p_ult']:g} mbar (slow, MVP 020-3); "
         f"crossover to the bypass at {i['p_cross']:g} mbar (Rob); sputter gate opens at {i['p_open']:g} mbar (agent-proposed, pumps.md); "
         f"bypass flow held to {i['q_lim']['fast']:g} or {i['q_lim']['slow']:g} mbar L/s.", "",
         "## 1. Steps, pressures and times", "",
         "Path: **common** = on the tube's critical path in option A too; **B** = on the critical path in B only; "
         "**cool** = the cool-down and the flush beside it (critical unless a buffer slot takes them); **growth** = during "
         "the next growth, off the critical path.", "",
         "| Step | Action | Lock | Minutes | Path | The iron |", "|---|---|---|---|---|---|"]
    for s in S:
        M.append(f"| {s[0]} | {s[2]} | {s[3]} | {c.rng(*s[4])} | {s[5]} | {s[6]} |")
    lf, ls = L["fast"], L["slow"]
    M += ["", f"Step 3's pumping: first pump-down {c.rng(lf['first_min'], ls['first_min'])} min, each dilution cycle "
          f"{c.rng(lf['cycle_min'], ls['cycle_min'])} min, bypass {c.rng(lf['bypass_min'], ls['bypass_min'])} min through a first "
          f"orifice of about {lf['orifice_mm']:.1f} to {ls['orifice_mm']:.1f} mm (argon, molecular conductance; set on the bench). "
          f"Step 5's lock work takes {c.rng(*d['step5_fits']['lock_work_min'])} min against {c.rng(*d['step5_fits']['growth_min'])} min "
          "of growth and tube purge, so it fits.", ""]
    # doses
    M += ["## 2. Oxygen and water reaching the iron (coupon N+1, from its coating to the hydrogen step)", "",
          "Exposure in langmuirs (1 L = 1e-6 Torr s): the gas's partial pressure times the time. In vacuum that is what "
          f"strikes the film: 1 L of O2 is {f(c.Z_O2)} molecules per cm2 and 1 L of water {f(c.Z_H2O)}. At 0.9 bar the film "
          "takes up oxygen faster than diffusion brings it, so the last columns give the most that diffusion can bring "
          f"(D = 0.2 cm2/s for O2 in argon scaled with T^1.75/p; a still layer of 0.5 cm in the lock, 1 cm in the tube), in "
          f"oxygen atoms per cm2 and as a share of the {f(c.O_PER_NM_FE)} O atoms per cm2 that turn 1 nm of iron into Fe2O3.", ""]
    for grade, rows in D["rows"]:
        name = "UHP argon as delivered (1 ppm O2, 1 ppm water)" if grade == "uhp" else "Purified argon (below 1 ppb, assumption)"
        M += [f"**{name}**", "", "| Stage | Minutes | Surroundings | O2 exposure (L) | Water exposure (L) | "
              "O2 that can reach the film, share of 1 nm Fe | Water that can reach it, share of 1 nm Fe |",
              "|---|---|---|---|---|---|---|"]
        tot = [[0, 0], [0, 0], [0, 0], [0, 0]]
        for st, mins, where, o2, h2o, ao, ah in rows:
            if ao is None:                  # vacuum: everything that strikes (sticking 1, an upper bound)
                so = [o2[j] * c.Z_O2 * 2 / c.O_PER_NM_FE for j in (0, 1)]
                sh = [h2o[j] * c.Z_H2O / c.O_PER_NM_FE for j in (0, 1)]
                tag = " (strikes)"
            else:                           # 0.9 bar: what diffusion can bring
                so = [ao[j] / c.O_PER_NM_FE for j in (0, 1)]
                sh = [ah[j] / c.O_PER_NM_FE for j in (0, 1)]
                tag = " (diffusion)"
            for k, v in enumerate((o2, h2o, so, sh)):
                tot[k] = [tot[k][j] + v[j] for j in (0, 1)]
            M.append(f"| {st} | {c.rng(*mins)} | {where} | {c.rng(*o2)} | {c.rng(*h2o)} | {c.rng(*so)}{tag} | {c.rng(*sh)}{tag} |")
        M.append(f"| **Sum** | | | **{c.rng(*tot[0])}** | **{c.rng(*tot[1])}** | **{c.rng(*tot[2])}** | **{c.rng(*tot[3])}** |")
        M.append("")
    M += ["The columns on the right are upper bounds: what could reach the film, not what reacts. On clean iron at room "
          "temperature oxygen sticks with a probability near 1 until a thin oxide forms, then far less; water adsorbs and "
          "partly splits to O and OH up to about a monolayer (about 0.08 of a 1 nm film's oxygen) and then slows. So the water "
          "columns above 0.1 mean \"enough water to cover the surface\", not \"oxidized 65 times over\".", "",
          "What it means:", "",
          "- **Vacuum is not oxygen-free.** The coupon waits {0} min in the sputter chamber (coated during the previous growth). "
          "Its background water (assumed 1e-7 to 1e-6 mbar, unbaked) gives hundreds to a couple of thousand langmuirs, more "
          "than any other vacuum stage: enough to cover the iron with O and OH. The vacuum link had the same. Shorter waits "
          "(coat just in time) or a better base pressure (a bake of the sputter chamber, a cold trap) are the levers.".format(c.rng(*D["wait_min"])),
          "- **The bypass carries the lock's leftover air past the waiting coupon.** Step 3 therefore dilutes the lock with "
          "argon before the bypass (table below). Undiluted, the bypass alone would give about 2e4 L of oxygen, enough to "
          "oxidize the film through; three cycles bring it to 1 to 2 L. The lock walls' water still comes along (tens to "
          "hundreds of langmuirs).",
          "- **At 0.9 bar the argon's oxygen decides.** UHP argon's 1 ppm is 760 L a second by exposure; diffusion caps what "
          "arrives at about half a monolayer a minute in still gas. Purified argon cuts both a thousandfold. Lock and fill "
          "together bring at most about 0.1 to 0.3 of a 1 nm film's oxygen with UHP argon, and 0.1 with purified argon (most "
          "of it from the vacuum wait).",
          "- **The tube's own gas dominates before hydrogen.** With 1 ppm more oxygen and 10 ppm water (REQ-305's start limit) "
          "the coupon can take up more oxygen in the hot zone in a few minutes than a 1 nm film holds, whatever path brought it. "
          "So \"never meets air\" is not \"stays metallic\": the iron may start the hydrogen step partly oxidized in A, in B and "
          "with the link alike. What B removes is the room air (21 % oxygen, 1 % water, hydrocarbons) and the minutes in it, "
          "which oxidize the film through.",
          "- **Whether any of this changes the forest is an open question.** Section 4 proposes the experiment.", ""]
    M += ["**Argon dilution before the bypass** (fast case, purified argon; oxygen exposure of the waiting coupon from the "
          "bypass alone):", "", "| Room air left at lid close | Cycles | O2 in the lock's gas (ppm) | Pumping before the bypass (min) | Bypass O2 exposure (L) |",
          "|---|---|---|---|---|"]
    for r in d["dilution"]:
        M.append(f"| {r['curtain'] * 100:.0f} % | {r['cycles']} | {f(r['o2_ppm'])} | {r['pump_min']:.1f} | {c.rng(*r['bypass_o2_L'])} |")
    M += ["", "An argon curtain while the lid is open (argon fed at the lock's bottom; it is heavier than air and the lid opens "
          "upward) might leave only 10 % of the room air: an assumption to measure with an oxygen sensor on the lock's vent "
          "line before relying on it.", ""]
    a, link = d["a_and_link"]["a"], d["a_and_link"]["link"]
    M += ["## 3. Against option A and the vacuum link", "",
          "| Path | Worst stage | O2 exposure (L) | Water (L) | The iron at the hydrogen step |", "|---|---|---|---|---|",
          f"| A: robot through room air (DEC-207 dry loading) | {c.rng(*a['air_minutes'])} min in room air (out/results.md, one carrier) | "
          f"{c.rng(*a['o2_L'])} | {c.rng(*a['h2o_L'])} | oxidized through, with adsorbed water and hydrocarbons; {a['note']} |",
          f"| Vacuum link (PR 114) | about 5 min in a turbo-pumped link | about {link['vacuum_L']:g} of all gases, mostly water | "
          f"(included) | as B from the argon fill on; {link['note']} |",
          "| B, UHP argon | the argon fill and the tube (section 2) | see section 2 | see section 2 | a few monolayers from the lock; "
          "the tube's gas can add up to a 1 nm film's worth |",
          "| B, purified argon | the wait and the tube's water | see section 2 | see section 2 | about a monolayer of O and OH from "
          "vacuum water; the tube decides the rest |", ""]
    # experiment
    n4 = lambda r: 15.7 * r ** 2      # noqa: E731  n per group, 80 % power, alpha 0.05 two-sided
    M += ["## 4. The open question and the experiment only the shared lock allows", "",
          "**Open question (needs an experiment):** does the oxygen and water the iron takes up before the hydrogen step change "
          "the forest (height, density, onset, spread between runs)? A model cannot settle it: the hydrogen step reduces the "
          "oxide, and what matters is the particles it leaves.", "",
          "**Round trip (B only).** Coat a coupon, read it with the ellipsometer, move it into the lock, hold it for t minutes, "
          "pump, bring it back to the sputter position and read it again at the same spot. A could not do this: its only hold is "
          "room air. Steps:", "",
          "1. Ellipsometer drift check: a coated coupon that never leaves the chamber, read every 5 min for an hour (the baseline "
          "for vacuum water alone).",
          "2. Holds in the lock: 0, 1, 3, 10 and 30 min in UHP argon, the same in purified argon, and 1 and 10 min in room air "
          "(lid open) as the A case; a vacuum hold at the lock's base pressure; films of 1 and 2 nm.",
          "3. Each hold read again in the chamber: the change in the ellipsometer's psi and delta (oxide on iron reads as a "
          "thinner metal film with a lower absorption). The bypass's own dose is a hold of zero minutes.",
          "4. Growth: pairs of coupons from the same target and day, one with no hold and one with a chosen hold, grown in random "
          "order in the same tube; forest height (side camera), mass (balance) and onset time compared.",
          f"5. Size: with a run-to-run spread of 5 % (Li et al. 2016 with moisture kept out) a 10 % height change needs about "
          f"{math.ceil(n4(0.5))} pairs a condition (two-sided, 80 % power); with 10 % spread, about {math.ceil(n4(1.0))}. "
          "About 10 conditions make 40 to 160 growths, one to four days at B's pace.", "",
          "If the holds change the ellipsometer's reading but not the forests, the purifier and the dilution cycles can be relaxed "
          "and the simpler path (A, or an argon box) is as good. If they change the forests, the shared lock is justified and "
          "purified argon becomes a requirement.", ""]
    # pace
    M += ["## 5. Runs a day against option A", "",
          "Basis: load_lock_options.py's. Option A makes {0:.1f} runs a day with the fast tube and {1:.1f} with the slow one "
          "(out/results.md, one robot, simulated). B's critical-path minutes replace A's {2}; runs a day = 1440 / (1440 / A's "
          "runs + the minutes B adds). The tube purge after growth (step 1.1) is in both and in neither's count; cycle-time.md "
          "leaves it out, so both paces are optimistic by the same amount.".format(
              P["base_runs"]["fast"], P["base_runs"]["slow"], ", ".join(f"{n} ({c.rng(*r)} min)" for n, r in P["a_steps"])), "",
          "| Variant | B's exchange (min) | Against A (min a run) | Runs a day, fast tube | slow tube |", "|---|---|---|---|---|"]
    for k, v in P["variants"].items():
        M.append(f"| {k} | {c.rng(*v['b_minutes'])} | {v['added_vs_a'][0]:+.1f} to {v['added_vs_a'][1]:+.1f} | "
                 f"{v['runs']['fast']:.0f} | {v['runs']['slow']:.0f} |")
    M += [f"| load_lock_options.py's old estimate (one long arm) | | | {P['old_model']['fast'][0]:.0f} to {P['old_model']['fast'][1]:.0f} | "
          f"{P['old_model']['slow'][0]:.0f} to {P['old_model']['slow'][1]:.0f} |", "",
          "**On the tube's critical path in B:** the tube purge (as in A), the arm's trip in to fetch the sled (B only: the "
          "inner gate must be shut during growth, so the arm cannot wait in the tube), the pull-out (as in A), the cool-down "
          "with the flush beside it, the lid, lift and robot pick, the whole of step 3 (pump-down, dilution cycles, bypass, "
          "rate-of-rise check, gate and sled moves) and step 4's argon fill and push. Step 5 and the coating overlap the growth.", "",
          f"- **The lock pump is on the critical path.** Step 3's pump-down and dilution cycles take the same pump's time every "
          f"run: with the IDP-3 that is already line G40 (60 L/min to 0.33 mbar) in place of a 20 to 30 L/min diaphragm pump, "
          f"B as drawn makes {P['variants']['B as drawn, IDP-3 (G40) as the lock pump']['runs']['fast']:.0f} runs a day "
          f"({P['variants']['B as drawn, IDP-3 (G40) as the lock pump']['runs']['slow']:.0f} slow), close to A. Its costs: tip-seal "
          "dust (exhaust side, but the pump must be isolated before the lock vents) and a flammable-gas allowance only below a "
          "quarter of the lower limit, which the flush provides (pumps.md (b), safety.md).",
          f"- **Lift the carrier off the sled at once.** The carrier alone (5.2 J/K against 45 for sled, post and carrier) cools "
          f"to 60 C in {c.rng(*P['cool_carrier_min'])} min instead of 7.4 to 17.2; then the flush, not the cool-down, sets step 2. "
          "The lift's prongs and the quartz take the heat (to check in the CAD and a bench test).",
          "- **A 2-slot buffer** (a shelf the lift can leave the hot forest on) takes the lid, the robot, the dilution cycles and "
          "the cool-down off the critical path: the robot swaps the cooled forest for the next bare coupon in one lid opening "
          "during growth. The cost: a freshly grown forest sits in the lock while it is pumped and while the sputter gate is "
          "open, the worst case for soot and for hydrocarbons reaching the waiting iron (safety.md section 2).",
          "- **The 10-sample rack** would do the same for up to ten runs: one lid opening and one set of dilution cycles per ten, "
          "4 to 7 hours without the robot (Rob's comment). Its lock is about 13 L, so each pump-down takes about 1.7 times "
          "longer, and up to nine finished forests share the lock with the coupon being moved every run: the soot and "
          "hydrocarbon concern of the buffer, nine times over, plus a heat shield between forests and fresh coupons.", ""]
    FL = d["flammables"]
    M += ["## 6. Hydrogen and ethylene that could reach the lock (estimates for safety.md)", "",
          f"When the inner gate opens for the forest (steps 1.2 to 1.5) about {c.rng(*FL['exchanged_l'])} L of the tube's gas crosses "
          "into the lock (diffusion through the 100 mm gate, D = 0.8 cm2/s for hydrogen in argon; doubled at the high end for "
          "the arm's stirring; estimates). The growth gas is taken as up to half hydrogen and ethylene (assumption). Lower "
          "flammable limits in air: hydrogen 4 %, ethylene 2.7 %.", "",
          "| Case | Flammable share in the tube when the gate opens | In the lock | After the 3-volume flush |", "|---|---|---|---|"]
    for r in FL["rows"]:
        M.append(f"| {r['case']} | {100 * r['tube']:.2g} % | {100 * r['lock'][0]:.2g} to {100 * r['lock'][1]:.2g} % | "
                 f"{100 * r['after_flush'][0]:.2g} to {100 * r['after_flush'][1]:.2g} % |")
    M += ["", "With the purge done the lock holds a few hundred ppm before the flush and tens after it, a few percent of the lower "
          "limit at most, and in argon with no oxygen. If the purge interlock failed, the lock could hold more than the lower "
          "limit in argon; the flush then brings it below the limit before the lid can open or the pump can run. Both are "
          "hardwired (safety.md).", ""]
    (c.OUT / "transfer.md").write_text("\n".join(M) + "\n")


if __name__ == "__main__":
    main()
