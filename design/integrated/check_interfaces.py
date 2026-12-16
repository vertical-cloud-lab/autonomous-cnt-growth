#!/usr/bin/env python3
"""Check the interfaces between the subsystems, from each subsystem's own model and records.

The ten kickoff tasks ran in parallel against placeholders, so the integration (issue 9) checks
what each one assumed about the others: the sample carrier and its transfer, ports and line of
sight, footprint and hand-off height, interlock signals, data streams and gas volume. Every number
comes from a subsystem's model parameters, BOM or document, read at run time, never copied here.

Each check has an id (IF-nn) that docs/interfaces.md explains. A check that fails for a reason
already listed in KNOWN_OPEN is reported as "open" and does not fail the run; any other failure,
and any listed check that now passes (so the list and docs/interfaces.md need updating), exits 1.

    /tmp/cadvenv/bin/python design/integrated/check_interfaces.py           # needs CadQuery (Python 3.12)
    /tmp/cadvenv/bin/python design/integrated/check_interfaces.py --plant-fault   # must exit 1

Writes design/integrated/out/interfaces.json (generated).
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "out"

# Mismatches found at integration (2026-12-09) that need a design decision, not a script edit. IF-05, IF-10 and
# IF-12 closed in the fidelity integration pass (2026-12-10): docs/interfaces.md section 2.
# Each one is explained, with options and an owner, in docs/interfaces.md.
KNOWN_OPEN = {
    "IF-01": "four carrier formats; one carrier standard needed (growth, robotics, mechanical, in-situ)",
    "IF-02": "no BOM line moves the carrier the last stretch into the cell (fork or load-lock transfer)",
    "IF-03": "hand-off height differs between the robot's tray and the growth cell's carrier seat",
    "IF-04": "the growth cell has one side window; shadow imaging needs a window opposite it",
    "IF-07": "more tools want the cell's single top port than it has",
    "IF-08": "the safety and robotics tasks drew different rooms (facility sets the real one)",
    "IF-11": "run-record keys the integrated hardware needs that control/data-format.md lacks",
    "IF-17": "the at-line station's parked punch sits over its seat, in the robot's top-down place (fix proposed "
             "and checked in design/robotics/cell: the seat on a load shuttle, DEC-714; not yet in the mechanical "
             "model)",
}


def load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def bom_rows(rel: str) -> list[dict]:
    with open(ROOT / rel, newline="") as fh:
        return list(csv.DictReader(fh))


def qty(r) -> float:
    try:
        return float(r["qty"])
    except ValueError:
        return 0.0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plant-fault", action="store_true",
                    help="shrink the growth viewport and drop a run-record key: passing checks must fail")
    a = ap.parse_args()

    g = load("growth_model", "design/growth/cad/model.py")
    ins = load("insitu_model", "design/in-situ/cad/model.py")
    mech = load("mech_model", "design/mechanical/cad/model.py")
    rob = load("robot_model", "design/robotics/cad/model.py")
    saf = load("safety_model", "design/safety/cad/model.py")

    gp, ip, mp, rp = g.Params(), ins.Params(), mech.Params(), rob.P
    parts = g.build(gp, envelopes=True)
    bb = {k: v["shape"].val().BoundingBox() for k, v in parts.items()}
    floor_z = bb["frame"].zmin
    window_r = bb["viewport_glass"].zlen / 2
    data_format = (ROOT / "control/data-format.md").read_text()
    if a.plant_fault:
        window_r = 4.0
        data_format = data_format.replace("height_um", "h")

    res: list[dict] = []

    def add(cid, name, ok, value, limit, source):
        res.append(dict(id=cid, check=name, ok=bool(ok), value=value, limit=limit, source=source))

    # IF-01 one carrier for every station
    carriers = {
        "growth": f"quartz {gp.carrier_wx:g} x {gp.carrier_wy:g} x {gp.carrier_t:g} mm, one {gp.sub_w:g} mm coupon",
        "robotics": f"quartz {rp['carrier_l']:g} x {rp['carrier_w']:g} x {rp['carrier_t']:g} mm, 25 mm substrate pocket",
        "mechanical": f"disc {mp.carrier_d:g} mm dia x {mp.carrier_t:g} mm on a kinematic base, {mp.substrate:g} mm chip",
        "in-situ": f"{ip.n_sub} substrates {ip.sub_x:g} x {ip.sub_y:g} mm on a {ip.stage_x:g} x {ip.stage_y:g} mm stage",
    }
    dims = {(gp.carrier_wx, gp.carrier_wy, gp.carrier_t), (rp["carrier_l"], rp["carrier_w"], rp["carrier_t"]),
            (mp.carrier_d, mp.carrier_d, mp.carrier_t)}
    add("IF-01", "one sample carrier for growth, in-situ, mechanical and robot", len(dims) == 1,
        "; ".join(f"{k}: {v}" for k, v in carriers.items()), "one format",
        "growth Params, robotics PARAMS, mechanical Params, in-situ Params")

    # IF-02 something moves the carrier from the robot's hand-off into the cell
    pat = re.compile(r"transfer arm|load[- ]?lock|linear transfer|transfer fork|magnetic transfer", re.I)
    movers = [f"{m}:{r['id']}" for m, rel in (("growth", "design/growth/bom.csv"), ("robotics", "design/robotics/bom.csv"))
              for r in bom_rows(rel) if qty(r) > 0 and pat.search(r["item"] + " " + r["spec"])]
    add("IF-02", "a BOM line carries the carrier between the robot's hand-off and the stage", bool(movers),
        ", ".join(movers) or f"none; the growth model assumes a fork travels {g.LOAD_TRAVEL:g} mm through the gate valve, "
        "the robotics model hands off to a tray the growth system pulls in", ">= 1 line",
        "design/growth/cad/model.py LOAD_TRAVEL; design/robotics/README.md section 4")

    # IF-03 hand-off height
    seat_growth = bb["carrier"].zmin - floor_z
    seat_robot = 1050.0 + 3.0 + rp["pad_h"]  # robotics stations(): tray top tz = 1050, +3, carrier on pads
    add("IF-03", "carrier seat height: robot tray vs growth stage (straight transfer)", abs(seat_growth - seat_robot) <= 2.0,
        f"growth {seat_growth:.1f} mm, robot tray {seat_robot:.1f} mm above the floor", "within 2 mm",
        "growth build() (frame and carrier), robotics stations() tray height and pad_h")

    # IF-04 an opposed window for the side-view backlight
    windows = [k for k in parts if "viewport_glass" in k]
    sides = {("+Y" if (bb[k].ymin + bb[k].ymax) > 0 else "-Y") for k in windows}
    add("IF-04", "windows on both sides of the forest for side-view shadow imaging (OPT-1)", sides == {"+Y", "-Y"},
        f"growth cell windows: {', '.join(sorted(sides))}; the -Y port carries the gate valve", "+Y and -Y",
        "growth build(); design/in-situ/options.md section 4 (camera and collimated backlight opposed)")

    # IF-05 lens working distance reaches past the viewport, filters and standoff
    fy = (bb["forest"].ymin + bb["forest"].ymax) / 2
    flange_face = bb["viewport_flange"].ymax - fy
    glass_t = bb["viewport_glass"].ylen
    n_glass = getattr(ip, "n_kodial", ip.n_fs)   # the G17 viewport (VPZL-450) is Kodial glass, not fused silica
    shift = glass_t * (1 - 1 / n_glass) + ip.kg3_t * (1 - 1 / ip.n_kg3) + ip.bp_t * (1 - 1 / ip.n_bp)
    lens_front = ip.lens_wd + shift
    need = flange_face + ip.filt_len + ip.min_standoff
    add("IF-05", "telecentric lens working distance reaches the forest through the growth viewport",
        lens_front >= need, f"lens front {lens_front:.1f} mm from the forest; needs {need:.1f} "
        f"(flange face {flange_face:.1f} + filters {ip.filt_len:g} + standoff {ip.min_standoff:g})",
        f">= {need:.1f} mm", "in-situ Params (lens_wd, filters, indices, min_standoff); growth build()")

    # IF-06 the field of view fits inside the window at the forest's height
    sub_top = bb["substrate"].zmax
    axis_z = sub_top - ip.bottom_margin + ip.fov_z / 2
    reach = abs(axis_z) + ip.fov_z / 2 + ip.lens_na * lens_front
    tall = ip.fov_z - ip.bottom_margin
    add("IF-06", "camera field (forest 0 to 6 mm) inside the growth viewport's clear aperture",
        reach <= window_r and tall >= ip.h_req,
        f"camera axis at z = {axis_z:.1f} mm; field reaches {reach:.1f} mm of a {window_r:.1f} mm aperture radius; "
        f"{tall:.1f} mm of forest in view", f"<= {window_r:.1f} mm and >= {ip.h_req:g} mm",
        "in-situ Params (fov_z, bottom_margin, lens_na, h_req); growth build() (substrate, viewport)")

    # IF-07 the single top port
    claim = []
    for r in bom_rows("design/in-situ/bom.csv"):
        if r["id"] in ("C20", "C22"):
            claim.append(f"in-situ {r['id']} ({'option' if qty(r) == 0 else 'baseline'})")
    m_insitu = [r for r in bom_rows("design/mechanical/bom.csv") if r["subsystem"] == "mechanical/in-situ" and qty(r) > 0]
    if m_insitu:
        claim.append(f"mechanical in-situ probe ({len(m_insitu)} lines, baseline)")
    top_ports = sum(1 for k in parts if k == "top_blank")
    add("IF-07", "tools that need the vertical port above the substrate vs ports", len(claim) <= top_ports,
        f"{top_ports} top port; claimed by {', '.join(claim)}", f"<= {top_ports} claimant",
        "growth build() (top_blank); design/in-situ/bom.csv C20, C22; design/mechanical/bom.csv")

    # IF-08 one room
    srx, sry, _ = saf.PARAMS["room"][0]
    add("IF-08", "the safety and robotics layouts use the same room",
        (srx, sry) == (rp["room_x"], rp["room_y"]),
        f"safety {srx / 1000:g} x {sry / 1000:g} m; robotics {rp['room_x'] / 1000:g} x {rp['room_y'] / 1000:g} m",
        "same room", "design/safety/cad/model.py PARAMS room; design/robotics/cad/model.py PARAMS room_x, room_y")
    # the chiller and its hoses stand on the floor beside the enclosure, not on the bench (growth groups/water.py,
    # fitted at step 95 as site plumbing; issue 84), so they don't count toward the bench's footprint
    on_bench = [b for k, b in bb.items() if k not in ("chiller", "water_hoses")]
    xs = max(b.xmax for b in on_bench) - min(b.xmin for b in on_bench)
    ys = max(b.ymax for b in on_bench) - min(b.ymin for b in on_bench)
    enc_r = (1800.0, 5000.0 - rob.FACE_Y)
    enc_s = saf.PARAMS["enclosure"][0][:2]
    fits = xs <= min(enc_r[0], enc_s[0]) and ys <= min(enc_r[1], enc_s[1])
    add("IF-09", "the growth bench fits both tasks' growth enclosures", fits,
        f"bench {xs:.0f} x {ys:.0f} mm; robotics enclosure {enc_r[0]:.0f} x {enc_r[1]:.0f}; safety {enc_s[0]} x {enc_s[1]}",
        "fits both", "growth build(); robotics stations(); safety PARAMS enclosure")

    # IF-10 interlock inputs: safety matrix vs control I/O list
    matrix = (ROOT / "design/safety/interlocks.md").read_text()
    inputs = sorted(set(re.findall(r"^\| `([a-z0-9_]+)` \|", matrix, re.M)))   # digits too (o2_room_ok)
    io = {r["signal"].strip() for r in bom_rows("control/io-list.csv")}
    missing = [s for s in inputs if s not in io]
    add("IF-10", "every safety-matrix input is in the control I/O list", not missing,
        f"{len(inputs)} inputs; missing from control/io-list.csv: {', '.join(missing) or 'none'}", "none missing",
        "design/safety/interlocks.md; control/io-list.csv")

    # IF-11 run-record keys for the integrated hardware
    need_keys = {
        "height_um": "in-situ height (OPT-1)",
        "stage_T_C": "growth stage heater (G11, G84)",
        "he_sccm": "growth He MFC (G27)",
        "o2mix_sccm": "growth 1 % O2 mix MFC (G28), the water source",
        "dewpoint": "growth hygrometer (G44)",
        "gate_closed": "growth gate valve position (G16)",
        "mass_ug": "in-situ mass during growth (C20, science-case configuration)",
        "probe_force": "mechanical in-situ probe force during growth (M02, M20)",
    }
    absent = [f"{k} ({why})" for k, why in need_keys.items() if k not in data_format]
    present_core = "height_um" in data_format
    add("IF-11", "control/data-format.md has a key for each integrated measurement and actuator", not absent,
        f"missing: {'; '.join(absent) or 'none'}", "none missing", "control/data-format.md section 4; the subsystem BOMs")
    add("IF-11b", "the run record carries the in-situ height stream", present_core,
        "height_um " + ("present" if present_core else "absent"), "present", "control/data-format.md")

    # IF-12 gas volume behind the purge time
    ri = gp.cross_tube_od / 2 - gp.cross_wall
    L = 2 * gp.cross_c2f
    v_cross = 3 * math.pi * ri ** 2 * L - 16 * ri ** 3 + 8 * (2 - math.sqrt(2)) * ri ** 3  # three orthogonal cylinders
    v_tube = math.pi * (gp.tube_id / 2) ** 2 * gp.tube_len
    v_gate = math.pi * (66.0 / 2) ** 2 * gp.gv_adapter_len + math.pi * (63.5 / 2) ** 2 * gp.gv_f2f
    v_exh = math.pi * (gp.kf40_od / 2 - 1.65) ** 2 * (gp.exh_adapter_len + gp.tee_len)
    v_top = math.pi * (gp.cf275_tube_od / 2 - 1.65) ** 2 * gp.nipple_len
    v_growth = (v_cross + v_tube + v_gate + v_exh + v_top) / 1e6
    sc = load("safety_calcs", "design/safety/safety_calcs.py")
    tube_id_mm, tube_len_m, dead_l = (sc.BASE[k][0] for k in ("tube_id_mm", "tube_len_m", "line_dead_volume_l"))
    v_safety = math.pi * (tube_id_mm / 2000) ** 2 * tube_len_m * 1000 + dead_l
    add("IF-12", "the purge calculation's gas volume covers the growth module's", v_safety >= v_growth + dead_l,
        f"safety calc {v_safety:.2f} L ({tube_id_mm:g} mm ID x {tube_len_m:g} m tube + {dead_l:g} L lines); growth module "
        f"about {v_growth + dead_l:.2f} L with the same lines "
        f"(cross {v_cross / 1e6:.2f}, preheat tube {v_tube / 1e6:.2f}, gate {v_gate / 1e6:.2f}, exhaust {v_exh / 1e6:.2f}, "
        f"top nipple {v_top / 1e6:.2f})", ">= growth volume",
        "design/safety/safety_calcs.py BASE (tube_id_mm, tube_len_m, line_dead_volume_l); growth Params (hand estimate)")

    # IF-17 room above the at-line seat for the robot's top-down place (found by animate_assembly.py's replay)
    A = mech.build(mp, "transfer")
    kb = A["kinematic_base"]["shape"].val().BoundingBox()
    cx, cy, top = (kb.xmin + kb.xmax) / 2, (kb.ymin + kb.ymax) / 2, kb.zmax
    hx = rp["carrier_w"] / 2 + 12.0  # carrier half-width plus a finger (8 mm) and 4 mm, across the grip
    hy = rp["carrier_l"] / 2 + 5.0
    approach = 100.0  # the robotics plan's last via is 100 mm above the seat (stations(), 'mechanical')
    lane = mech.box(cx - hx, cx + hx, cy - hy, cy + hy, top + 0.5, top + approach)
    skip = {"kinematic_base", "specimen_carrier", "substrate_atline", "forest_atline"}
    inside = sorted(n for n, d in A.items() if d["group"] == "atline" and n not in skip
                    and d["shape"].intersect(lane).val().Volume() > 1e-3)
    add("IF-17", "the at-line seat is open above for the robot's top-down place", not inside,
        f"parts within {2 * hx:.0f} x {2 * hy:.0f} mm over the seat, up to {approach:.0f} mm: {', '.join(inside) or 'none'}",
        "none", "mechanical build('transfer'); robotics P (carrier) and stations() vias; design/integrated/out/motion_check.md")

    # ---------- verdicts
    bad, newly_ok = [], []
    for r in res:
        if r["ok"]:
            r["status"] = "pass"
            if r["id"] in KNOWN_OPEN:
                newly_ok.append(r["id"])
        elif r["id"] in KNOWN_OPEN:
            r["status"] = "open"
        else:
            r["status"] = "FAIL"
            bad.append(r["id"])
    OUT.mkdir(exist_ok=True)
    if not a.plant_fault:
        (OUT / "interfaces.json").write_text(json.dumps(res, indent=1) + "\n")
    for r in res:
        print(f"{r['status']:5} {r['id']:6} {r['check']}: {r['value']}")
    for cid in newly_ok:
        print(f"ERROR {cid} passes now: close it in docs/interfaces.md and remove it from KNOWN_OPEN")
    n_open = sum(r["status"] == "open" for r in res)
    print(f"{len(res)} interface checks: {sum(r['ok'] for r in res)} pass, {n_open} open (docs/interfaces.md), "
          f"{len(bad)} unexpected failures")
    return 1 if bad or newly_ok else 0


if __name__ == "__main__":
    sys.exit(main())
