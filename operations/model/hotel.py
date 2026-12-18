"""How many coupons and carriers the sample hotel must hold, and what that does to its footprint.

    python operations/model/hotel.py

For every unstaffed stretch of the model year (BYU calendar, staffing.py) it counts the runs the cell can make
between the last restock before the stretch (4:30 pm) and the first after it (8:30 am), at each cycle time.
The hotel must hold that many fresh coupons on carriers, plus the carriers out at the growth tray and the
indenter. Footprints use ping A's hotel plate (design/robotics/cad/parts/hotel_rack/build.py: 4 x 6 pockets at
75 x 66 mm pitch, 17 mm margins, 1/2 in. 6061 plate). Writes operations/out/hotel.json and hotel.md.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from params import load  # noqa: E402
from staffing import DAY, Staffing  # noqa: E402

OUT = HERE.parent / "out"
PLATE = dict(nx=4, ny=6, pitch_x=75.0, pitch_y=66.0, margin=17.0, t=12.7)  # hotel_rack H
GAP_BETWEEN_PLATES = 20.0  # assumption: room for each plate's hinges and fiducial
AL_DENSITY = 2.70e-6       # kg/mm3, 6061


def plate_dims(nx, ny):
    return nx * PLATE["pitch_x"] + 2 * PLATE["margin"], ny * PLATE["pitch_y"] + 2 * PLATE["margin"]


def footprint_options(pockets: int):
    """Ways to lay out `pockets` with ping A's plate, as (along the bench) x (toward the robot) in mm.

    In ping A's cell the plate's x axis (334 mm, 4 pockets) points from the bench's back to its front, toward the
    docked robot, and its y axis (430 mm, 6 pockets) runs along the west bench (design/robotics/cad/model.py:
    bench_west spans x 0 to 750 mm, y 1,500 to 4,000 mm; the plate sits at x = 450 mm, y = 3,200 mm). Adding
    plates along the bench keeps the robot's reach into the bench the same.
    """
    opts = []
    n24 = math.ceil(pockets / 24)
    depth, along = plate_dims(4, 6)          # 334 toward the robot, 430 along the bench
    opts.append(dict(kind=f"{n24} copies of the 24-pocket plate side by side along the bench", plates=n24,
                     pockets=24 * n24, along_bench_mm=round(n24 * along + (n24 - 1) * GAP_BETWEEN_PLATES),
                     toward_robot_mm=round(depth), lids=n24, fiducials=n24))
    if n24 >= 2:
        rows = 2
        cols = math.ceil(n24 / rows)
        opts.append(dict(kind=f"{cols} x {rows} copies of the 24-pocket plate (two rows, one behind the other)",
                         plates=cols * rows, pockets=24 * cols * rows,
                         along_bench_mm=round(cols * along + (cols - 1) * GAP_BETWEEN_PLATES),
                         toward_robot_mm=round(rows * depth + GAP_BETWEEN_PLATES), lids=cols * rows,
                         fiducials=cols * rows))
    # one long plate: 4 pockets toward the robot, as many as needed along the bench
    nx = 4
    ny = math.ceil(pockets / nx)
    d, a = plate_dims(nx, ny)
    opts.append(dict(kind=f"one plate of {nx} x {ny} pockets", plates=1, pockets=nx * ny, along_bench_mm=round(a),
                     toward_robot_mm=round(d), lids=1, fiducials=1,
                     plate_mass_kg=round(a * d * PLATE["t"] * AL_DENSITY, 1)))
    return opts


def main():
    P = load()
    S = Staffing(P["year"])
    restock_eve = P["people"]["rounds"][1][0]   # 990 = 4:30 pm
    restock_morn = P["people"]["rounds"][0][0]  # 510 = 8:30 am
    in_proc = P["hotel"]["in_process"]
    cycles = P["cycle"]["scenarios"]
    gaps = []
    for a, b in S.gaps():
        a2 = a - (S.end - restock_eve)            # from the 4:30 pm restock
        b2 = b + (restock_morn - S.start)         # to the 8:30 am restock
        hours = (b2 - a2) / 60
        d0, d1 = S.date(a), S.date(b - 1)
        gaps.append(dict(start=str(d0), end=str(S.date(b)), hours=round(hours, 1),
                         runs={k: math.ceil((b2 - a2) / v) for k, v in cycles.items()}))
    gaps.sort(key=lambda g: -g["hours"])
    kinds = {}
    for g in gaps:
        h = g["hours"]
        k = ("overnight" if h < 20 else "weekend" if h < 70 else "three-day weekend" if h < 95
             else "four-day break" if h < 120 else "longer break")
        kinds.setdefault(k, []).append(g)
    need = {}
    for k, gs in kinds.items():
        g = max(gs, key=lambda x: x["hours"])
        need[k] = dict(count=len(gs), longest_hours=g["hours"], longest_from=g["start"], longest_to=g["end"],
                       pockets={c: g["runs"][c] + in_proc for c in cycles})
    base = P["cycle"]["base"]
    recs = {}
    for k in ("weekend", "three-day weekend", "four-day break", "longer break"):
        if k in need:
            n = need[k]["pockets"][base]
            carriers = 2 * n + in_proc
            recs[k] = dict(pockets=n, carriers_with_swap_set=carriers,
                           carriers_cost_usd=[carriers * 40, carriers * 120],
                           options=footprint_options(n))
    out = dict(year=P["year"], cycle_minutes=cycles, base=base, in_process=in_proc,
               restock_times=["8:30 am", "4:30 pm"], gaps_longest=gaps[:12], by_kind=need, recommend=recs,
               plate_24=dict(zip(("toward_robot_mm", "along_bench_mm"), [round(x) for x in plate_dims(4, 6)])),
               note=("Carriers: the hotel's pockets plus a swap set of the same size (a person swaps a whole set of "
                     "loaded carriers in and takes the tested ones away to unload, so the robot is locked out for "
                     "minutes, not hours) plus the two out at the growth tray and indenter. Carrier price: BOM R8, "
                     "$40 to $120 each."))
    OUT.mkdir(exist_ok=True)
    (OUT / "hotel.json").write_text(json.dumps(out, indent=1))
    L = [f"# Sample hotel sizing ({P['year']}, BYU calendar)", "",
         f"Runs between the 4:30 pm restock before an unstaffed stretch and the 8:30 am restock after it, plus the "
         f"{in_proc} carriers out at the growth tray and indenter. Cycle times: "
         + ", ".join(f"{k} {v} min" for k, v in cycles.items()) + f"; base case {base}.", "",
         "| Unstaffed stretch | How many in the year | Longest (h) | Dates | Pockets needed at "
         + " / ".join(cycles) + " |", "|---|---|---|---|---|"]
    for k, v in need.items():
        L.append(f"| {k} | {v['count']} | {v['longest_hours']} | {v['longest_from']} to {v['longest_to']} | "
                 + " / ".join(str(v["pockets"][c]) for c in cycles) + " |")
    L += ["", "| Hotel sized for | Pockets | Carriers (with a swap set) | Carrier cost | Footprint options (along the bench x toward the robot) |",
          "|---|---|---|---|---|"]
    for k, r in recs.items():
        fo = "; ".join(f"{o['kind']}: {o['along_bench_mm']} x {o['toward_robot_mm']} mm" for o in r["options"])
        L.append(f"| {k} | {r['pockets']} | {r['carriers_with_swap_set']} | ${r['carriers_cost_usd'][0]:,} to "
                 f"${r['carriers_cost_usd'][1]:,} | {fo} |")
    L += ["", f"Today's hotel: 24 pockets on one plate, {out['plate_24']['along_bench_mm']} mm along the bench x "
          f"{out['plate_24']['toward_robot_mm']} mm toward the robot.",
          "", "Longest unstaffed stretches:", ""]
    for g in gaps[:8]:
        L.append(f"- {g['start']} to {g['end']}: {g['hours']} h, " + ", ".join(f"{k} {v} runs" for k, v in g["runs"].items()))
    (OUT / "hotel.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
