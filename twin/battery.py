"""Does charging ever hold the robot up? A check of the MiR250's battery against the robot's own events.

    python -m twin.battery            # proposed, evaporator and two cells (144 pockets), 1 year, seed 0 -> out/battery/

The engine books every robot task (transfers, docking, evaporator loading, metrology) as an event and docks the robot
on its charger after each run (ping A's S4), but it does not hold the robot back for charging. This replays the
battery through a year of those events: the state of charge falls while the robot works and rises while it sits
docked between tasks. If it never falls near the level that would force a charge, leaving the battery out of the
engine is safe.

Battery (design/robotics/bom.csv R1, MiR's MC250 sheet): 4.5 h of operation from 100 % to 10 %, so 20 % an hour
while working; 40 min from 20 % to 80 % on the MiR Charge 48V, so 90 % an hour. ASSUMPTIONS: the charge rate halves
above 80 % (the usual constant-voltage taper); the robot charges whenever it is not working (it parks on its charger,
design/robotics/cell/README.md); it would have to stop for a charge below 20 %.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BATTERY = dict(work_pct_per_h=90.0 / 4.5, charge_pct_per_h=60.0 / (40.0 / 60.0), taper_above_pct=80.0,
               taper_factor=0.5, must_charge_below_pct=20.0,
               source="design/robotics/bom.csv R1 (MiR MC250: 4.5 h operating time 100-10 %, 40 min charge 20-80 %); "
                      "the taper above 80 % and the 20 % floor are ASSUMPTIONS")


def charge(soc: float, hours: float, b=BATTERY) -> float:
    """Docked for ``hours`` from ``soc`` (percent)."""
    while hours > 1e-12 and soc < 100.0:
        fast = soc < b["taper_above_pct"]
        rate = b["charge_pct_per_h"] * (1.0 if fast else b["taper_factor"])
        cap = b["taper_above_pct"] if fast else 100.0
        dt = min(hours, (cap - soc) / rate)
        soc += rate * dt
        hours -= dt
    return min(soc, 100.0)


def replay(events, t0_h: float, t1_h: float, b=BATTERY) -> dict:
    """State of charge through the robot's events between t0_h and t1_h (merged where they overlap)."""
    iv = sorted((e["t0_h"], e["t1_h"]) for e in events if e["station"] == "robot" and e["t1_h"] > e["t0_h"]
                and t0_h <= e["t0_h"] < t1_h)
    merged = []
    for a, z in iv:
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], z)
        else:
            merged.append([a, z])
    soc, t, low, longest = 100.0, t0_h, 100.0, 0.0
    below = 0
    for a, z in merged:
        soc = charge(soc, a - t)
        soc -= b["work_pct_per_h"] * (z - a)
        longest = max(longest, z - a)
        low = min(low, soc)
        below += soc < b["must_charge_below_pct"]
        t = z
    work_h = sum(z - a for a, z in merged)
    return dict(lowest_pct=round(low, 1), times_below_floor=below, robot_work_h=round(work_h, 1),
                longest_task_min=round(longest * 60.0, 1), tasks=len(merged))


def main():
    from twin.campaign import run_one
    out = {}
    for case in ("proposed", "evaporator", "two_cells_hotel144"):
        s, f = run_one(case, "random", seed=0, years=1.0, record_events=True)
        out[case] = replay(f.events, f.ready_h, f.horizon_h)
        print(case, out[case])
    out["battery"] = BATTERY
    p = HERE / "out" / "battery" / "battery.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, indent=1) + "\n")
    print("wrote", p)


if __name__ == "__main__":
    main()
