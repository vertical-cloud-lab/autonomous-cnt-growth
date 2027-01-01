#!/usr/bin/env python3
"""Does option C with the shared lock and the sputter module on it fit the lab room? (issue 119)

Re-runs the e-beam fit's plan-view rules (design/substrate/catalyst-module/fit/: the lab plan's rules from
design/lab-layout/check_layout.py, the mobile robot's drives and the smallest-room search) with option C's footprint
replaced by the shared-lock model's (../cad/out/plan_boxes.json). Nothing in those files changes; this script swaps,
before it runs them:

- option C's module box: the old box (info_c.json, furnaces to the tube arm's motor) without the 150 mm hand-off shelf
  (the robot now takes the carrier from the lock's top), joined with the plan boxes of the lock, its pumps and the
  sputter module, each 40 mm larger for the T-slot frame; the whole drawn as one rectangle back to its deepest point
  (the sputter arm's motor), as the lab plan draws option C;
- nothing else: the sputter rack (the sputter fit's: 600 x 600 mm, 120 V, 914 mm clear in front) is not placed by
  this fit (the e-beam fit draws a rack only with its evaporator station). The room behind the furnaces (growth frame
  x -870 to 400 mm, y 400 to 1,590 mm, inside the module's rectangle) is the candidate spot, its front facing west;
  placing it is left open.

There is no separate sputter station any more: the robot serves the sputter chamber through the lock, at the growth
dock.

    /tmp/cadvenv/bin/python design/substrate/shared-lock/fit/fit.py

Agent-proposed throughout. Frame: the lab plan's (x east, y north, origin at the room's south-west inside corner).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE / "out"
EFIT = ROOT / "design" / "substrate" / "catalyst-module" / "fit"
sys.path.insert(0, str(EFIT))
import fit as FT  # noqa: E402
import arrangements as AR  # noqa: E402

PLAN = ROOT / "design" / "substrate" / "shared-lock" / "cad" / "out" / "plan_boxes.json"
SFIT = ROOT / "design" / "substrate" / "sputter-module" / "fit" / "fit.py"
POST = FT.POST
RACK = dict(w=600.0, d=600.0, h=900.0, src="the sputter fit's rack (design/substrate/sputter-module/fit/fit.py RACK)")
RACK_FRONT = 914.0
DC_CABLE = 4572.0
GROWTH_PARTS_SKIP = {"enclosure_east_wall"}


def footprint() -> dict:
    boxes = json.loads(PLAN.read_text())["boxes"]
    old = dict(x=(FT.C_X0, FT.C_X1), y=(FT.C_FACE, FT.C_Y1))
    x0, x1, y1 = old["x"][0], old["x"][1], old["y"][1]
    deep = ("", y1)
    for k, b in boxes.items():
        if k in GROWTH_PARTS_SKIP:
            continue
        x0, x1 = min(x0, b[0] - POST), max(x1, b[1] + POST)
        if b[3] + POST > y1:
            y1, deep = b[3] + POST, (k, b[3] + POST)
    return dict(x=(x0, x1), y1=y1, deepest=deep, old=old, gun_top_z=boxes["sp_gun"][5])


def main() -> int:
    t0 = time.time()
    F = footprint()
    old = dict(C_X0=FT.C_X0, C_X1=FT.C_X1, C_Y1=FT.C_Y1, C_BEHIND=FT.C_BEHIND, C_SHELF=FT.C_SHELF)
    # option C alone, as the lab plan has it (for comparison)
    found_c = AR.search(AR.c_alone, 6600.0, 5400.0)
    # the shared-lock module
    FT.C_X0, FT.C_X1 = F["x"]
    FT.C_Y1 = F["y1"]
    FT.C_BEHIND = FT.C_Y1 - FT.C_FACE
    FT.C_SHELF = 1.0                      # no shelf: the robot takes the carrier from the lock's top

    found = AR.search(AR.c_alone, 6600.0, 6400.0)
    pl, res, fails = AR.evaluate(AR.c_alone, found["L"], found["W"])
    today = {}
    _, rr, ff = AR.evaluate(AR.c_alone, 6000.0, 4650.0)
    today["shared lock"] = dict(n=len(rr), n_fail=len(ff), fails=sorted({f"{r['rule']}: {r['detail']}" for r in ff})[:8])
    # cable reach, estimated: a rack behind the furnaces (its center at growth-frame x 100, y 1,000 mm) to the gun's
    # top connector, along the floor and up the frame, plus 300 mm of slack
    run = abs(856.2 - 100.0) + abs(1000.0 - 468.3) + 1066.6 + F["gun_top_z"] + 300.0
    out = dict(generated_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), seconds=round(time.time() - t0),
               footprint_growth_frame=dict(x=[round(v) for v in F["x"]], y_face=FT.C_FACE, y_back=round(F["y1"]),
                                           deepest_part=F["deepest"][0], depth_behind_face=round(FT.C_BEHIND),
                                           option_c_depth_behind_face=round(old["C_BEHIND"])),
               smallest_room_option_c_alone=dict(L=found_c["L"], W=found_c["W"]),
               smallest_room_shared_lock=dict(L=found["L"], W=found["W"], area_m2=found["area_m2"]),
               rules=dict(n=len(res), n_fail=len(fails)), today_room_6000x4650=today,
               dc_cable_run_mm=round(run), dc_cable_mm=DC_CABLE, dc_cable_ok=run <= DC_CABLE,
               rack=RACK, rack_front_mm=RACK_FRONT, docks={k: [round(v, 1) for v in d] for k, d in pl.docks.items()})
    OUT.mkdir(exist_ok=True)
    (OUT / "fit.json").write_text(json.dumps(out, indent=1) + "\n")
    md = ["# Lab fit: option C with the shared lock and the sputter module", "",
          f"Generated by [`fit.py`](../fit.py) ({out['generated_utc']}). Agent-proposed; plan-view rules of the lab plan "
          "(design/lab-layout), nothing built.", "",
          f"- **Footprint** (growth frame): x {out['footprint_growth_frame']['x'][0]} to "
          f"{out['footprint_growth_frame']['x'][1]} mm; {out['footprint_growth_frame']['depth_behind_face']:,} mm behind "
          f"the robot's face line (option C alone: {out['footprint_growth_frame']['option_c_depth_behind_face']:,}); "
          f"the deepest part is `{F['deepest'][0]}`.",
          f"- **Smallest room, option C alone** (the lab plan today): {found_c['L'] / 1000:.3f} x {found_c['W'] / 1000:.3f} m.",
          f"- **Smallest room, shared lock and sputter module** (one station; the robot serves the sputter chamber "
          f"through the lock): {found['L'] / 1000:.3f} x {found['W'] / 1000:.3f} m ({found['area_m2']} m2), "
          f"{len(res) - len(fails)} of {len(res)} rules pass. Option A (a separate sputter module at its own station) "
          "needed 8.300 x 5.100 m (sputter fit).",
          "- **Sputter rack**: not placed by this fit (see the docstring); behind the furnaces is the candidate spot. "
          f"From there the DC cable runs about {run / 1000:.1f} m to the gun's connector (estimate), inside the 15 ft "
          "(4.57 m) cable.",
          f"- **Today's room (6.000 x 4.650 m)**: " + "; ".join(f"{k}: {v['n'] - v['n_fail']} of {v['n']} rules pass"
                                                             for k, v in today.items()) + ".", "",
          "## Rules at the smallest room", "", "| Rule | Result | Detail |", "|---|---|---|"]
    md += [f"| {r['rule']} | {'pass' if r['ok'] else 'FAIL'} | {r['detail']} |" for r in res]
    (OUT / "fit.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[:12]))
    for k, v in old.items():
        setattr(FT, k, v)
    return 0 if not fails else 1


if __name__ == "__main__":
    raise SystemExit(main())
