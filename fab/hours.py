"""Shop hours per piece and per subsystem, and the fab BOM lines they become (PR 70, ping E).

Method from digital-alloy-lab's desktop-lpbf/fast-track/fab/hours.py (MIT, Vertical Cloud Lab), with its allowances
(tools.ALLOW) and this repo's $50/h shop rate (design/growth/bom.csv X2, design/mechanical/bom.csv XM1):

  CAM      0.5 h + 0.6 h per mill setup + 0.015 h per hole, +1 h when the piece is also turned; 0.25 h per lathe op
           (this folder's lathe programs are a start the shop reviews, not a finished program)
  setups   0.75 h per mill setup in a vise, 1.25 h for a blank over 200 mm; 0.5 h per lathe op. A batch (qty > 1)
           shares its setups and adds 5 min per extra piece per setup for loading
  machine  the posted programs' recount (feeds as programmed, rapids at 25.4 m/min) + 4.2 s per tool change + 12 s per
           tapped hole on the mill; lathe time from lathe.py (feed per rev at the spindle speed along each move, plus
           2 min per hand-tapping stop); times qty
  deburr   0.25 h a piece (+0.05 h for each extra), 1 h for a piece with a sealing face
  left     stock the voxel check finds left on a piece (over 1 cm3), which no posted program cuts: its volume at a
           cautious roughing rate (MRR below), plus 1 h of programming by hand
Low: 0.7 h of CAM a piece and 20 min a setup (DAL's low bound). High: 1.5 h a mill setup (2.0 h over 200 mm), 1.0 h a
lathe op, machine time x 1.3, and any piece the voxel or lathe check flags (gouge or unprogrammed floor) programmed
twice (CAM again).

    /tmp/cadvenv/bin/python fab/hours.py   -> fab/out/hours.csv, fab/out/hours.json, fab/bom-fab.csv
"""
from __future__ import annotations

import csv
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pieces as P  # noqa: E402
import tools as T  # noqa: E402

A = T.ALLOW
RATE = T.RATE_USD_H
OUT = HERE / "out"
SEAL = {"FP-26"}            # CF knife edges
# pieces whose machining another BOM line already prices as a made part (material and machining): their hours are
# listed for comparison but not added to the fab BOM, so nothing is counted twice
CARRIED = {"FP-19": "G93", "FP-20": "G77", "FP-21": "G94", "FP-22": "G94", "FP-23": "G94", "FP-24": "G93b",
           "FP-26": "C11", "FP-27": "C7", "FP-28": "C24", "FP-53": "R3", "FP-54": "R3", "FP-58": "R9", "FP-59": "R10"}
# hand work at BYU that design/growth/bom.csv X2 carried and that is not a machined piece here: counterbores and taps
# on the laser-cut decks and furnace platform, leg and T7 taps, door and enclosure cut-outs (estimate, h)
HAND_H = (6.0, 10.0, 16.0)
SUBSYS = {"growth": "growth", "insitu": "in-situ", "mechanical": "mechanical", "robotics": "robotics",
          "safety": "safety"}
LOAD_H = 5 / 60.0
# stock the posted programs leave on a piece (the voxel check's "left", over 1 cm3): features this CAM does not program
# (openings seen only from a side, curved surfaces such as FP-07's cradle, overhangs). Priced at a cautious roughing
# rate (cm3/min) plus an hour of programming by hand in FreeCAD, so the hours are not low by what the programs miss
MRR = {"6061": 8.0, "5052": 8.0, "PC": 8.0, "PEEK": 8.0, "Cu": 4.0, "steel": 3.0, "304": 2.0, "316": 2.0, "Mo": 1.0,
       "ceramic": 0.5}
LEFT_MIN_CM3 = 1.0
TRACE = {"growth": "REQ-309", "mechanical": "REQ-505;REQ-502", "in-situ": "REQ-505;REQ-502",
         "robotics": "REQ-309", "safety": "REQ-309"}   # as the X2 and XM1 lines they replace


def subsystem(pc):
    raw = pc.get("raw") or ""
    return SUBSYS.get(raw.split("__")[0], "integrated")


def piece_hours(pc, cam, lathe, sim, lchk):
    qty = pc["qty"]
    mill = cam.get("setups", []) if cam else []
    n_mill = len(mill)
    n_lathe = len(lathe["setups"]) if lathe else 0
    holes = sum(1 for s in mill for o in s["ops"] if o.get("kind") in ("drill", "helix"))
    taps = sum(1 for s in mill for o in s["ops"] if o.get("kind") == "drill" and " tap " in o["label"])
    tc = sum(s.get("tool_changes", 0) for s in mill)
    mill_min = sum(s["total_min"] for s in mill) + tc * A["tool_change_s"] / 60 + taps * A["tap_s_per_hole"] / 60
    lathe_min = sum(s["total_min"] for s in lathe["setups"]) if lathe else 0.0
    bb = cam.get("stock_part") if cam else None
    large = bool(bb) and max(bb[1] - bb[0], bb[3] - bb[2], bb[5] - bb[4]) > 200.0
    cam_h = ((A["cam_base"] + A["cam_per_setup"] * n_mill + A["cam_per_hole"] * holes +
              (A["cam_lathe"] if n_lathe else 0.0)) if n_mill else 0.0) + 0.25 * n_lathe
    su_h = n_mill * (A["setup_large"] if large else A["setup_vise"]) + n_lathe * A["setup_lathe"]
    load_h = (qty - 1) * (n_mill + n_lathe) * LOAD_H
    deb = (A["deburr_seal"] if pc["pid"] in SEAL else A["deburr"]) + A["deburr_extra"] * (qty - 1)
    mach_h = (mill_min + lathe_min) * qty / 60.0
    left = sim.get("left_thick_cm3", 0.0) if sim else 0.0
    left_h = 0.0
    if left > LEFT_MIN_CM3:
        left_h = left / MRR.get(pc["mat"], 2.0) / 60.0 * qty
        cam_h += 1.0
    exp = cam_h + su_h + load_h + mach_h + left_h + deb
    low = A["low_cam_per_part"] + A["low_setup"] * (n_mill + n_lathe) + load_h + mach_h + deb
    flagged = []
    if left > LEFT_MIN_CM3:
        flagged.append("voxel check: %.1f cm3 left that no program cuts (priced at %.0f cm3/min)" % (
            left, MRR.get(pc["mat"], 2.0)))
    if cam and cam.get("unprogrammed"):
        flagged.append("unprogrammed floor")
    if sim and sim.get("gouge_deep_cm3", 0) > 0.05:
        flagged.append("voxel check: %.2f cm3 gouge" % sim["gouge_deep_cm3"])
    if sim and sum(h["rapids_through_piece"] for h in sim.get("rapid_hits", [])) > 0:
        flagged.append("voxel check: rapids through the piece")
    if lchk and (lchk["gouge_outside_mm"] or lchk["gouge_inside_mm"] or lchk["left_outside_mm"] > 0.5):
        flagged.append("lathe check")
    high = (cam_h * (2 if flagged else 1) + n_mill * (A["high_setup_large"] if large else A["high_setup"]) +
            n_lathe * A["high_setup_lathe"] + load_h + (mach_h + left_h) * 1.3 + deb)
    return dict(pid=pc["pid"], name=pc["name"], subsystem=subsystem(pc), carried_by=CARRIED.get(pc["pid"], "fab"),
                qty=qty, mat=pc["mat"],
                process=pc["process"], stock=pc["stock"][2] if pc.get("stock") else "",
                mill_setups=n_mill, lathe_ops=n_lathe, holes=holes, taps=taps, large=large,
                mill_min_each=round(mill_min, 1), lathe_min_each=round(lathe_min, 1),
                cam_h=round(cam_h, 2), setup_h=round(su_h + load_h, 2), machine_h=round(mach_h, 2),
                deburr_h=round(deb, 2), left_cm3=round(left, 1), left_h=round(left_h, 2),
                low_h=round(low, 2), expected_h=round(exp, 2), high_h=round(high, 2),
                gcode=" ".join(s["gcode"].replace("gcode/", "") for s in (lathe["setups"] if lathe else []) + mill),
                flags="; ".join(flagged))


def main():
    sims = {}
    if (OUT / "sim.json").exists():
        sims = {r["pid"]: r for r in json.loads((OUT / "sim.json").read_text())["pieces"]}
    rows = []
    for pc in P.PIECES:
        if pc["route"] != "BYU shop":
            continue
        cf = OUT / "cam" / (pc["pid"] + ".json")
        lf = OUT / "lathe" / (pc["pid"] + ".json")
        cam = json.loads(cf.read_text()) if cf.exists() else None
        lathe = json.loads(lf.read_text()) if lf.exists() else None
        rows.append(piece_hours(pc, cam, lathe, sims.get(pc["pid"]), lathe["check"] if lathe else None))
    keys = list(rows[0].keys())
    with open(OUT / "hours.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    tot = {}
    for r in rows:
        if r["carried_by"] != "fab":
            continue
        t = tot.setdefault(r["subsystem"], dict(pieces=0, parts=0, low_h=0.0, expected_h=0.0, high_h=0.0))
        t["pieces"] += 1
        t["parts"] += r["qty"]
        for k in ("low_h", "expected_h", "high_h"):
            t[k] = round(t[k] + r[k], 2)
    allt = {k: round(sum(t[k] for t in tot.values()), 2) for k in ("low_h", "expected_h", "high_h")}
    every = {k: round(sum(r[k] for r in rows), 2) for k in ("low_h", "expected_h", "high_h")}
    (OUT / "hours.json").write_text(json.dumps(dict(method=__doc__.split("\n\n")[1], rate_usd_h=RATE,
                                                    by_subsystem=tot, total_in_fab_bom=allt, total_every_piece=every,
                                                    hand_h=HAND_H, pieces=rows), indent=1))
    # the fab BOM: one line per subsystem, priced low-to-high at the shop rate
    cols = ["id", "subsystem", "item", "spec", "qty", "unit", "vendor", "vendor_pn", "manufacturer",
            "manufacturer_pn", "link", "unit_low_usd", "unit_high_usd", "price_basis", "price_date",
            "lead_time_days_low", "lead_time_days_high", "lead_time_basis", "status", "quote_ref", "alternative",
            "traces_to", "cad_part", "notes"]
    order = ["growth", "in-situ", "mechanical", "robotics", "safety", "integrated"]
    lines = []
    for i, s in enumerate([s for s in order if s in tot], 1):
        t = tot[s]
        pids = [r["pid"] for r in rows if r["subsystem"] == s and r["carried_by"] == "fab"]
        lines.append(dict(
            id="FB%d" % i, subsystem="fab", item="BYU machine shop hours, %s pieces" % s,
            spec="%d machined pieces (%d parts): %.1f h expected (%.1f to %.1f h) at $%.0f/h; CAM, setups, machine time "
                 "and deburr per piece in fab/out/hours.csv" % (t["pieces"], t["parts"], t["expected_h"], t["low_h"],
                                                                 t["high_h"], RATE),
            qty=1, unit="lot", vendor="BYU machine shop", vendor_pn="", manufacturer="", manufacturer_pn="",
            link="", unit_low_usd="%.0f" % (t["low_h"] * RATE), unit_high_usd="%.0f" % (t["high_h"] * RATE),
            price_basis="estimate", price_date="2026-12-12", lead_time_days_low=10, lead_time_days_high=30,
            lead_time_basis="estimate", status="candidate", quote_ref="", alternative="Xometry CNC quote per piece",
            traces_to=TRACE.get(s, ""), cad_part=" ".join(pids),
            notes="from fab/hours.py (DAL's allowances); with FB%d it replaces the hour guesses in design/growth/bom.csv X2 "
                  "and design/mechanical/bom.csv XM1. Pieces another line prices as a made part are not in it: %s" % (
                      len([x for x in order if x in tot]) + 1,
                      ", ".join("%s (%s)" % (r["pid"], r["carried_by"]) for r in rows
                                if r["carried_by"] != "fab" and r["subsystem"] == s) or "none")))
    lo_h, ex_h, hi_h = HAND_H
    lines.append(dict(
        id="FB%d" % (len(lines) + 1), subsystem="fab", item="BYU shop hand work on the laser-cut plates and panels",
        spec="counterbores and taps on the decks (G71, G71a) and furnace platform (G61), leg and T7 taps, door and "
             "enclosure cut-outs: %.0f h expected (%.0f to %.0f h) at $%.0f/h; the work design/growth/bom.csv X2 "
             "listed that is not a machined piece in fab/" % (ex_h, lo_h, hi_h, RATE),
        qty=1, unit="lot", vendor="BYU machine shop", vendor_pn="", manufacturer="", manufacturer_pn="", link="",
        unit_low_usd="%.0f" % (lo_h * RATE), unit_high_usd="%.0f" % (hi_h * RATE), price_basis="estimate",
        price_date="2026-12-12", lead_time_days_low=5, lead_time_days_high=15, lead_time_basis="estimate",
        status="candidate", quote_ref="", alternative="students in the lab with a drill press and taps",
        traces_to="REQ-309", cad_part="FP-11 FP-12 FP-15 FP-62 FP-63", notes="estimate; fab/README.md"))
    with open(HERE / "bom-fab.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(lines)
    for s in order:
        if s in tot:
            t = tot[s]
            print("%-11s %2d pieces %3d parts  %6.1f h (%5.1f to %6.1f h)  $%.0f to $%.0f" % (
                s, t["pieces"], t["parts"], t["expected_h"], t["low_h"], t["high_h"], t["low_h"] * RATE,
                t["high_h"] * RATE))
    print("total                          %6.1f h (%5.1f to %6.1f h)" % (allt["expected_h"], allt["low_h"],
                                                                         allt["high_h"]))


def put(text, tag, body):
    a, b = "<!-- %s -->" % tag, "<!-- /%s -->" % tag
    i, j = text.index(a) + len(a), text.index(b)
    return text[:i] + "\n" + body.rstrip() + "\n" + text[j:]


def readme_tables():
    """the machined, sheet and check tables in fab/README.md, from the outputs"""
    rd = HERE / "README.md"
    if not rd.exists():
        return
    rows = json.loads((OUT / "hours.json").read_text())["pieces"]
    sims = {r["pid"]: r for r in json.loads((OUT / "sim.json").read_text())["pieces"]} if (OUT / "sim.json").exists() \
        else {}
    T1 = ["| Piece | Qty | Material and stock | Process | Setups | Machine min each | Shop h, expected (low to high) "
          "| Cost in | G-code |", "|---|---:|---|---|---|---:|---:|---|---|"]
    T3 = ["| Piece | Voxel check: gouge cm3 (deepest mm), left cm3, rapids through | Operations that cut the piece "
          "| Lathe check |", "|---|---|---|---|"]
    for r in rows:
        lf = OUT / "lathe" / (r["pid"] + ".json")
        lat = json.loads(lf.read_text()) if lf.exists() else None
        gl = ", ".join("[%s](gcode/%s)" % (g.split("_")[-1].replace(".ngc", ""), g) for g in r["gcode"].split())
        su = []
        if r["lathe_ops"]:
            su.append("%d lathe" % r["lathe_ops"])
        if r["mill_setups"]:
            su.append("%d mill" % r["mill_setups"])
        T1.append("| [%s](setup_sheets/%s.md) %s | %d | %s; %s | %s | %s | %.1f | %.1f (%.1f to %.1f) | %s | %s |" % (
            r["pid"], r["pid"], r["name"], r["qty"], r["mat"], r["stock"].replace("|", "/"), r["process"],
            " + ".join(su), r["mill_min_each"] + r["lathe_min_each"], r["expected_h"], r["low_h"], r["high_h"],
            r["carried_by"], gl))
        sim = sims.get(r["pid"])
        vc, opsc = "", ""
        if sim:
            vc = "%.2f (%.1f), %.2f, %d" % (sim["gouge_deep_cm3"], sim["gouge_max_depth_mm"], sim["left_thick_cm3"],
                                            sum(h["rapids_through_piece"] for h in sim.get("rapid_hits", [])))
            hits = []
            for s_ in sim["setups"]:
                for op, v in sorted(s_.get("ops_cutting_piece", {}).items(), key=lambda kv: -kv[1]):
                    if v >= 0.05:
                        hits.append("%s %s (%.2f)" % (s_["setup"].split("_")[-1], op, v))
            opsc = "; ".join(hits[:3]) + (" and %d more" % (len(hits) - 3) if len(hits) > 3 else "")
        lc = ""
        if lat:
            c = lat["check"]
            lc = "gouge %.2f/%.2f mm, left %.2f/%.2f mm" % (c["gouge_outside_mm"], c["gouge_inside_mm"],
                                                          c["left_outside_mm"], c["left_inside_mm"])
        T3.append("| %s | %s | %s | %s |" % (r["pid"], vc or "(no mill setup)", opsc or "none", lc or ""))
    tot = json.loads((OUT / "hours.json").read_text())
    every, inbom = tot["total_every_piece"], tot["total_in_fab_bom"]
    T1 += ["", "All 39 pieces: %.0f h expected (%.0f to %.0f h). In the fab BOM (pieces no other line prices): %.0f h "
           "(%.0f to %.0f h), $%.0f to $%.0f, plus FB3's %.0f h of hand work (%.0f to %.0f h)." % (
               every["expected_h"], every["low_h"], every["high_h"], inbom["expected_h"], inbom["low_h"],
               inbom["high_h"], inbom["low_h"] * RATE, inbom["high_h"] * RATE, HAND_H[1], HAND_H[0], HAND_H[2])]
    T2 = ["| Piece | Qty | Process | Material | Size (mm) | Upload file | BOM |", "|---|---:|---|---|---|---|---|"]
    sp = OUT / "sheet_parts.json"
    if sp.exists():
        for r in json.loads(sp.read_text()):
            T2.append("| %s %s | %d | %s | %s | %s | [%s](%s) | %s |" % (
                r["pid"], r["name"], r["qty"], r["process"], r["material"],
                " x ".join("%.0f" % v for v in r["size_mm"]) + (" x %.2f" % r["thickness_mm"]
                                                                 if r["thickness_mm"] and len(r["size_mm"]) == 2 else ""),
                r["file"].split("/")[-1], r["file"], r["bom"]))
    text = rd.read_text()
    text = put(text, "table:machined", "\n".join(T1))
    text = put(text, "table:sheet", "\n".join(T2))
    text = put(text, "table:checks", "\n".join(T3))
    rd.write_text(text)


if __name__ == "__main__":
    main()
    readme_tables()
