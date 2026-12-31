#!/usr/bin/env python3
"""Does the sputter module fit beside option C's growth module in the lab room? (issue 119)

Re-runs the e-beam evaporator's lab fit (design/substrate/catalyst-module/fit/: the lab plan's 31 plan-view rules
from design/lab-layout/check_layout.py, the mobile robot's drives, the smallest-room search, the `south_mid`
arrangement) with the sputter module in the evaporator's place. Nothing in those files is changed; this script swaps
in, before it runs them:

- the module's plan footprint, read from its CAD (cad/out/plan_boxes.json, written by cad/model.py in the loading
  pose: sled in the load lock, lid open, gate valve shut): frame, cross with the gun and the two ellipsometer arms,
  gate valve, load lock, transfer arm;
- its rack: the DC sputter supply and the vacuum, gauge, crystal-monitor and gas controllers, all on 120 V single
  phase, a smaller cabinet than the e-beam's (no 10 kV supply, no beam sweep);
- no high-voltage keep-out: the sputter supply's 1 kV output is a shielded cable into a grounded gun, and the gun's
  connector sits under an interlocked cover (RISK-208), so nothing radiates and the zone is the hardware itself;
- the DC cable's reach: a 15 ft HN-to-N cable (agent-proposed in place of SP16's 3 ft, which cannot reach the
  connector at the top of the gun from a floor-standing rack).

    /tmp/cadvenv/bin/python design/substrate/sputter-module/fit/fit.py           # check, search, write out/
    /tmp/cadvenv/bin/python design/substrate/sputter-module/fit/fit.py --quick   # check the found room only

Needs shapely and matplotlib (the cad-and-visualization skill's environment has both). Frame: the lab plan's (x east,
y north, origin at the room's south-west inside corner), millimeters. Agent-proposed throughout.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

from shapely.geometry import box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE / "out"
EFIT = ROOT / "design" / "substrate" / "catalyst-module" / "fit"
sys.path.insert(0, str(EFIT))
import fit as FT  # noqa: E402  the e-beam fit; its functions read FT's globals, which are swapped below
import arrangements as AR  # noqa: E402

PLAN_BOXES = ROOT / "design" / "substrate" / "sputter-module" / "cad" / "out" / "plan_boxes.json"
POST = FT.POST          # the T-slot frame stands 40 mm outside the hardware it carries (as the e-beam fit)
RACK = dict(w=600.0, d=600.0, h=900.0, mass_kg=110.0,
            src="agent-proposed: 19 in. rack cabinet 600 W x 600 D x about 900 H (16U) holding the PD500X2 DC supply "
                "(SP02), the turbo's OmniControl (SB35), the gauge controller (SB41), the crystal monitor (SB28), the "
                "argon flow controller's readout and the interlock box (SB54); all on 120 V single phase; mass an "
                "assumption")
RACK_FRONT = (914.0, "agent-proposed by analogy to NEC 110.26(A)(1): 36 in. clear in front of the supplies for "
                     "service while energized (0 to 150 V to ground, Condition 1; BYU Facilities to confirm)")
DC_CABLE = (4572.0, "agent-proposed: a 15 ft (4.57 m) HN-to-N cable from the PD500X2 to the gun, as long as the "
                    "e-beam's HV kit; SP16 lists the 3 ft one, which PR 114 marked 'confirm the length'")
NO_KEEPOUT = (0.0, "no keep-out zone beyond the hardware: no X-rays, and the 1 kV DC output is a shielded cable into a "
                   "grounded gun whose connector cover is interlocked (RISK-208)")


MIRROR = (False, "tried and rejected: the module built mirror-image (load lock toward the end the robot comes from) "
                 "puts the robot's VL-marker under the cross's ellipsometer arms")
DOCK_GAP = (700.0, "agent-proposed: the robot docks 700 mm from the load lock's face, not the evaporator's 500, so that "
                   "its lane clears the cross's two ellipsometer arms, which stand 355 mm proud of that face, by 50 mm "
                   "(the lab plan's lane clearance); the arm reaches 200 mm farther than at the evaporator, where it "
                   "used 684 of its 1,125 mm shoulder-to-wrist (catalyst-module/fit/out/reach.md)")


def _flip(bb):
    return [-bb[1], -bb[0]] + list(bb[2:])


def sputter_parts(refresh: bool = False) -> dict:
    """The module's plan boxes in its own frame (x along the sled's travel, +x toward the load lock), loading pose;
    with MIRROR, x is flipped so that +x points from the load lock to the cross."""
    d = json.loads(PLAN_BOXES.read_text())
    m = MIRROR[0]
    parts = {k: (_flip(v) if m else v) for k, v in d["loading"].items()}
    dep = {k: (_flip(v) if m else v) for k, v in d["parts"].items()}
    return dict(model="design/substrate/sputter-module/cad/model.py", config="loading: sled in the load lock, lid "
                "open, gate valve shut", frame=d["frame"] + ("; mirrored along x" if m else ""),
                z_center_above_floor=d["z_center_above_floor"], mirrored=m,
                tray_load_x=-d["pocket_x_load"] if m else d["pocket_x_load"], parts=parts, depositing=dep)


def sputter_local(E: dict, turbo_side: str = "robot") -> dict:
    """Plan footprint (robot on the -y side): the frame and cross with both ellipsometer arms, the gate valve and load
    lock, the transfer arm. The face the robot docks to is the load lock's."""
    b = E["parts"]
    if E.get("mirrored"):
        return _local_mirrored(E)
    cross_parts = ["frame", "cross", "end_flange_nx", "end_flange_ny", "end_flange_py", "se_head_ny", "se_head_py",
                   "se_window_ny", "se_window_py", "shutter_drive", "gauge_pkr", "capman", "argon_inlet", "turbo",
                   "gun_reducer", "vent_valve"]
    x0 = min(b[k][0] for k in cross_parts)
    x1 = b["gv_reducer"][1]
    y0 = min(b[k][2] for k in cross_parts)
    y1 = max(b[k][3] for k in cross_parts)
    cross = box(x0 - POST, y0 - POST, x1 + POST, y1 + POST)
    y_ll = max(-b["load_lock"][2], b["gate_valve"][3], b["load_lock"][3], -b["gate_valve"][2])
    ll = box(x1 + POST, -y_ll - POST, b["load_lock"][1] + POST, y_ll + POST)
    arm = b["transfer_arm"]
    tarm = box(arm[0], -FT.ARM_SUPPORT, arm[1], FT.ARM_SUPPORT)
    hw = unary_union([cross, ll, tarm])
    g = b["gun"]
    return dict(hardware=hw, face=-y_ll - POST, back=hw.bounds[3], x_min=hw.bounds[0], x_max=hw.bounds[2],
                feedthrough=((g[0] + g[1]) / 2, 0.0, E["z_center_above_floor"] + g[5] - 60.0),
                parts=dict(frame_cross=cross.bounds, frame_loadlock=ll.bounds, transfer_arm=tarm.bounds))


def _local_mirrored(E: dict) -> dict:
    """As sputter_local, for the mirrored module: transfer arm at -x, then the load lock, the gate valve, the cross."""
    b = E["parts"]
    cross_parts = ["frame", "cross", "end_flange_nx", "end_flange_ny", "end_flange_py", "se_head_ny", "se_head_py",
                   "se_window_ny", "se_window_py", "shutter_drive", "gauge_pkr", "capman", "argon_inlet", "turbo",
                   "gun_reducer", "vent_valve"]
    x1 = max(b[k][1] for k in cross_parts)
    x0 = b["gv_reducer"][0]
    y0 = min(b[k][2] for k in cross_parts)
    y1 = max(b[k][3] for k in cross_parts)
    cross = box(x0 - POST, y0 - POST, x1 + POST, y1 + POST)
    y_ll = max(-b["load_lock"][2], b["gate_valve"][3], b["load_lock"][3], -b["gate_valve"][2])
    ll = box(b["load_lock"][0] - POST, -y_ll - POST, x0 - POST, y_ll + POST)
    arm = b["transfer_arm"]
    tarm = box(arm[0], -FT.ARM_SUPPORT, arm[1], FT.ARM_SUPPORT)
    hw = unary_union([cross, ll, tarm])
    g = b["gun"]
    return dict(hardware=hw, face=-y_ll - POST, back=hw.bounds[3], x_min=hw.bounds[0], x_max=hw.bounds[2],
                feedthrough=((g[0] + g[1]) / 2, 0.0, E["z_center_above_floor"] + g[5] - 60.0),
                parts=dict(frame_cross=cross.bounds, frame_loadlock=ll.bounds, transfer_arm=tarm.bounds))


# swap the evaporator out of the e-beam fit
FT.OUT = OUT
AR.OUT = OUT
FT.evap_parts = sputter_parts
FT.evap_local = sputter_local
FT.RACK = RACK
FT.RACK_FRONT = RACK_FRONT
FT.HV_CABLE = DC_CABLE
FT.HV_ZONE = NO_KEEPOUT
_build, _check = FT.build_fit, FT.check_fit
RENAME = {"HV keep-out 500 mm: only the evaporator's own trips enter it":
          "Sputter module's hardware: only its own trips come near it (no keep-out zone: no X-rays)",
          "rack front 914 mm clear (208 V three-phase supply)": "rack front 914 mm clear (120 V supplies)",
          "HV and filament cables reach (15 ft kit)": "DC cable reaches the gun (15 ft HN to N, agent-proposed)"}


def build_fit(p=None):
    pl = _build(p)
    F = pl.fixtures
    if "evap_hardware" in F:
        z_top = json.loads(PLAN_BOXES.read_text())["parts"]["gun"][5] + FT.evap_parts()["z_center_above_floor"]
        F["evap_hardware"].z = (0.0, round(z_top))
        F["evap_hardware"].label = ("Sputter module: frame, cross, gun in its nipple, ellipsometer heads, gate valve, "
                                    "load lock, transfer arm")
    if "evap_rack" in F:
        F["evap_rack"].label = "Sputter rack: DC supply, turbo, gauge, crystal monitor and gas controllers"
    if "evap_chiller" in F:
        F["evap_chiller"].label = "Chiller for the gun and turbo: PolyScience DuraChill 1.4 kW"
    return pl


def check_fit(pl, quick=False):
    out = _check(pl, quick=quick)
    for r in out:
        if r["rule"] in RENAME:
            r["rule"] = RENAME[r["rule"]]
            r["detail"] = (r["detail"].replace("feedthroughs", "connector").replace("HV", "DC")
                           .replace("from the evaporator", "from the sputter module"))
        r["detail"] = r["detail"].replace("evaporator (its own frame", "sputter module (its own frame")
    return out


FT.build_fit, FT.check_fit = build_fit, check_fit


def south_mid(L, W, **kw):
    """The e-beam fit's south_mid with the sputter module: the robot docks DOCK_GAP from the load lock's face, and
    bench S2 (with the door) moves east until its VL-marker and bench clear the module's VL-marker zone, which the
    shorter module no longer pushes out of the way."""
    p = AR.south_mid(L, W, **kw)
    p["evap_dock_gap"] = DOCK_GAP[0]
    pl = _build(p)
    zx1 = FT.LY.marker_front_zone(pl.docks["evaporator"]).bounds[2]
    s2_marker_x0 = p["x_a"] - 837.0                    # arrangements.py: S2's VL-marker spans x_a - 837 to x_a - 720
    s2_bench_x0 = p["x_a"] - FT.LY.DEFAULTS["s2_west"]
    shift = max(0.0, zx1 + 1.0 - min(s2_marker_x0, s2_bench_x0))
    if shift:
        p["x_a"] += shift
        p["door_x"] += shift
    return p


def plan_png(pl, plan, path, title):
    """arrangements.plan_png's figure, with the sputter module's names and no high-voltage keep-out."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ren = {"evap_hardware": "sputter module", "evap_rack": "sputter rack", "evap_chiller": "chiller"}
    fig, ax = plt.subplots(figsize=(11, 11 * pl.W / pl.L + 0.6), dpi=110)
    ax.add_patch(plt.Rectangle((0, 0), pl.L, pl.W, fill=False, lw=2.0, ec="0.2"))
    for n, z in pl.zones.items():
        if n == "hv_keepout":
            continue
        for g in (list(z.geoms) if hasattr(z, "geoms") else [z]):
            xs, ys = g.exterior.xy
            ax.plot(xs, ys, ls=(0, (3, 3)), lw=0.7, color="0.6")
    for g, polys in plan["groups"].items():
        emph = g in ren
        for poly in polys:
            xs, ys = zip(*poly)
            ax.fill(xs, ys, color="0.55" if g == "markers" else ("#f6c9a8" if emph else "0.86"),
                    ec="#d55e00" if emph else "0.3", lw=1.2 if emph else 0.8)
        if g in ("markers", "extinguisher_sign"):
            continue
        xs = [x for poly in polys for x, _ in poly]
        ys = [y for poly in polys for _, y in poly]
        ax.text((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, ren.get(g, g.replace("_", " ")), ha="center",
                va="center", fontsize=7 if emph else 6.5, color="0.1")
    for a_, b_, h, poses in pl.trips:
        ax.plot([q[0] for q in poses], [q[1] for q in poses], lw=0.6, color="#1f77b4", alpha=0.6)
    for n, d in pl.docks.items():
        xs, ys = FT.LY.footprint(*d).exterior.xy
        ax.plot(xs, ys, lw=1.0, color="#1f77b4")
        ax.text(d[0], d[1], f"dock\n{'sputter' if n == 'evaporator' else n}", ha="center", va="center", fontsize=6,
                color="#1f77b4")
    ax.axhline(pl.yc, lw=0.5, ls=":", color="0.4")
    ax.plot([pl.door[0], pl.door[1]], [0, 0], lw=4, color="white")
    ax.text((pl.door[0] + pl.door[1]) / 2, -170, "door", ha="center", fontsize=7)
    ax.text(pl.L / 2, -330, "orange: the sputter module, its rack and chiller; gray: other fixtures; dashed: clearance "
            "zones; blue: the robot's docks and drives; dotted: travel line", ha="center", fontsize=7, color="0.3")
    ax.set_xlim(-300, pl.L + 300)
    ax.set_ylim(-450, pl.W + 300)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("x (mm, east)")
    ax.set_ylabel("y (mm, north)")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    t0 = time.time()
    E = FT.evap_parts()
    loc = FT.evap_local(E)
    res = {}
    if a.quick:
        prev = json.loads((OUT / "fit.json").read_text())
        L, W = prev["smallest_room"]["south_mid"]["L"], prev["smallest_room"]["south_mid"]["W"]
        found = prev["smallest_room"]
    else:
        found = {"c_alone": AR.search(AR.c_alone, 6600.0, 5400.0), "south_mid": AR.search(south_mid, 8800.0, 5400.0)}
        L, W = found["south_mid"]["L"], found["south_mid"]["W"]
    pl, r, fails = AR.evaluate(south_mid, L, W)
    res["south_mid"] = r
    today = {}
    for name, fn in (("c_alone", AR.c_alone), ("south_mid", south_mid)):
        _, rr, ff = AR.evaluate(fn, 6000.0, 4650.0)
        today[name] = dict(n=len(rr), n_pass=len(rr) - len(ff), fails=sorted({f"{x['rule']}: {x['detail']}" for x in ff}))
    ebeam = json.loads((EFIT / "out" / "fit.json").read_text())
    e_sm = dict(zip(("L", "W"), ebeam["arrangement"]["room_mm"]))
    hw = loc["hardware"].bounds
    summ = FT.summary(pl, r)
    out = dict(generated_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), seconds=round(time.time() - t0),
               module=dict(source="cad/out/plan_boxes.json", footprint_mm=[round(hw[2] - hw[0]), round(hw[3] - hw[1])],
                           face_y=round(loc["face"], 1), back_y=round(loc["back"], 1),
                           gun_connector_z=round(loc["feedthrough"][2]),
                           rack=RACK, dc_cable=DC_CABLE, keepout=NO_KEEPOUT),
               smallest_room=found, ebeam_smallest_room=e_sm, today_room_6000x4650=today,
               arrangement=dict(name="south_mid", params={k: v for k, v in pl.params.items() if k != "trips"},
                                L=L, W=W, n_checks=summ["n_checks"], n_fail=summ["n_fail"]),
               checks=r, docks=summ["docks"], notes=summ["notes"])
    (OUT / "fit.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    plan = AR.plan_json(pl, OUT / "plan_fit.json")
    plan["layout"] = "fit_option_c_sputter_module"
    (OUT / "plan_fit.json").write_text(json.dumps(plan))
    plan_png(pl, plan, OUT / "plan_fit.png",
             f"Option C and the sputter module in a {L / 1000:.3f} x {W / 1000:.3f} m room: "
             f"{summ['n_checks'] - summ['n_fail']} of {summ['n_checks']} plan rules pass (agent-proposed)")
    md = ["# Lab fit: option C and the sputter module", "",
          f"Generated by [`fit.py`](../fit.py) ({out['generated_utc']}). Agent-proposed arrangement; plan-view rules, "
          "nothing built.", "",
          f"- **Module footprint** (frame, cross with both ellipsometer arms, gate valve, load lock, transfer arm): "
          f"{hw[2] - hw[0]:,.0f} x {hw[3] - hw[1]:,.0f} mm; the robot docks at the load lock's face.",
          f"- **Smallest room with option C alone**: {found['c_alone']['L'] / 1000:.3f} x {found['c_alone']['W'] / 1000:.3f} m.",
          f"- **Smallest room with option C and the sputter module** (`south_mid`: the module on the south wall "
          f"between benches S1 and S2): {L / 1000:.3f} x {W / 1000:.3f} m, {summ['n_checks'] - summ['n_fail']} of "
          f"{summ['n_checks']} rules pass." + (f" The e-beam evaporator needed {e_sm['L'] / 1000:.3f} x "
                                                f"{e_sm['W'] / 1000:.3f} m in the same arrangement." if e_sm else ""),
          f"- **Today's room (6.000 x 4.650 m)**: option C alone passes {today['c_alone']['n_pass']} of "
          f"{today['c_alone']['n']}; with the sputter module {today['south_mid']['n_pass']} of {today['south_mid']['n']}.",
          "", "## Rules at the smallest room", ""] + AR.rows_md(r) + [
          "", "## Inputs swapped into the e-beam fit", "",
          f"- Rack: {RACK['src']}.", f"- Rack front: {RACK_FRONT[1]}.", f"- DC cable: {DC_CABLE[1]}.",
          f"- Keep-out: {NO_KEEPOUT[1]}.", f"- Dock: {DOCK_GAP[1]}.", f"- Orientation: {MIRROR[1]}.", ""]
    if today["south_mid"]["fails"]:
        md += ["## What fails in today's room", ""] + [f"- {x}" for x in today["south_mid"]["fails"]] + [""]
    (OUT / "fit.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[:9]))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
