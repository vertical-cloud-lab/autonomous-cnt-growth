#!/usr/bin/env python3
"""Tables for the tube-section README, read from the result files so every number comes from its source.

    python summarize.py     # rewrites the block between the tables markers in README.md, and out/tables.md
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHT = HERE / "cht" / "out"
ST = HERE / "stress" / "out"
IM = HERE / "imaging" / "out"
NAMES = {"round_slots": "1 round tube (slots only)", "dflat": "2 round tube, inset polished windows",
         "rect": "3 rectangular, sharp corners", "rrect": "4 rounded rectangle (R12)",
         "sq_fused": "5 square section fused in (PR 87)", "round_noslot": "round tube, no slots (end-on view's gas)"}
ORDER = ["round_slots", "dflat", "rect", "rrect", "sq_fused", "round_noslot"]


def load(p: Path):
    return json.loads(p.read_text()) if p.exists() else None


def cht_table(tag="Tf750_Q1500_r1.4_poff") -> list[str]:
    L = ["| Section | Coupon center, °C | Spread over the coupon, K | Slot loss, W | Camera field, outer face, °C | "
         "Inner face, °C | Gas cross-section at the coupon, mm² | Mean gas speed, mm/s | Gas residence in the growth zone, s | "
         "Gas above 700 °C, mL | Last 200 iterations, K |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in ORDER:
        d = load(CHT / f"ts_{s}_{tag}.json")
        if not d:
            L.append(f"| {NAMES[s]} | pending | | | | | | | | | |")
            continue
        c, w, g = d["coupon_top"], d["window"], d["gas"]
        conv = max(abs(v) for v in d["convergence"]["coupon_change_last_200_it_K"])
        fo, fi = w["camera_field_outer_C"], w["camera_field_inner_C"]
        loss = "no slot" if d["slot_loss_W"] is None else f"{d['slot_loss_W']:.1f}"
        L.append(f"| {NAMES[s]} | {c['center_C']:.1f} | {c['range_K']:.2f} | {loss} | "
                 f"{fo[0]:.0f} to {fo[1]:.0f} | {fi[0]:.0f} to {fi[1]:.0f} | {g['cross_section_mm2_at_coupon']:.0f} | "
                 f"{g['mean_axial_speed_mm_s_at_coupon']:.0f} | {g['residence_s_growth_zone']:.1f} | "
                 f"{g['volume_above_700C_L'] * 1e3:.0f} | {conv:.2f} |")
    return L


def corner_table(section="dflat") -> list[str]:
    L = ["| Furnace, °C | Flow, sccm | Coupon center, °C | Below set point, K | Spread, K | Camera field outer face, °C | "
         "Inner face, °C | Slot loss, W | Thermal stress, MPa | Vacuum plus heat, MPa (margin on 6.8) |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for tf, q in ((725, 1700), (775, 1700), (725, 1000), (775, 1000), (750, 1500)):
        d = load(CHT / f"ts_{section}_Tf{tf}_Q{q}_r1.4_poff.json")
        if not d:
            L.append(f"| {tf} | {q:,} | pending | | | | | | | |")
            continue
        c, w = d["coupon_top"], d["window"]
        fo, fi = w["camera_field_outer_C"], w["camera_field_inner_C"]
        st = load(ST / "corners" / f"{section}_Tf{tf}_Q{q}.json") if (tf, q) != (750, 1500) else load(ST / f"{section}.json")
        if st and "thermal+vacuum" in st["cases"]:
            th, tv = st["cases"]["thermal"], st["cases"]["thermal+vacuum"]
            g = tv.get("fine_mesh_max_MPa", tv["max_principal_MPa"])
            stx = f"{th.get('fine_mesh_max_MPa', th['max_principal_MPa']):.2f} | {g:.2f} ({6.8 / g:.2f})"
        else:
            stx = "pending | pending"
        L.append(f"| {tf} | {q:,} | {c['center_C']:.1f} | {c['offset_from_setpoint_K']:.1f} | {c['range_K']:.2f} | "
                 f"{fo[0]:.0f} to {fo[1]:.0f} | {fi[0]:.0f} to {fi[1]:.0f} | {d['slot_loss_W']:.1f} | {stx} |")
    return L


def stress_table() -> list[str]:
    L = ["| Section | Vacuum: largest tension, MPa (where) | Vacuum, camera field, MPa | 1 bar inside, camera field, MPa | "
         "Thermal (slot cold spot), MPa | Vacuum plus heat, MPa (where) | Margin on 6.8 MPa | Margin on 48 MPa |",
         "|---|---|---|---|---|---|---|---|"]
    for s in ["round_slots", "dflat", "rect", "rrect", "sq_fused"]:
        d = load(ST / f"{s}.json")
        if not d:
            L.append(f"| {NAMES[s]} | pending | | | | | | |")
            continue
        c = d["cases"]
        v, o, t, tv = c["vacuum"], c["overpressure"], c.get("thermal", {}), c.get("thermal+vacuum", {})

        def where(r):
            regions = [k[:-8] for k in r if k.endswith("_max_MPa") and k not in ("max_principal_MPa", "fine_mesh_max_MPa")]
            best = max(regions, key=lambda k: r.get(k + "_max_MPa", -1), default=None)
            return best.replace("_", " ") if best else ""

        def peak(r):  # within the fine mesh (|x| <= 40 mm) when recorded
            return r.get("fine_mesh_max_MPa", r.get("max_principal_MPa"))
        vmax = peak(v)
        vtxt = "compressive only" if vmax <= 0.01 else f"{vmax:.2f} ({where(v)})"
        tvm = peak(tv)
        gov = max(vmax, tvm or 0)
        L.append(f"| {NAMES[s]} | {vtxt} | {v.get('camera_field_max_MPa', 0):.2f} | {o.get('camera_field_max_MPa', 0):.2f} | "
                 f"{t.get('max_principal_MPa', float('nan')):.2f} | {tvm:.2f} ({where(tv)}) | {6.8 / gov:.2f} | {48 / gov:.1f} |"
                 if tvm is not None else f"| {NAMES[s]} | {vtxt} | | | | | | |")
    return L


def slice_table() -> list[str]:
    d = load(ST / "corner_slice.json")
    L = ["| Long section | Wall, mm | Corner radius outside / inside, mm | Vacuum: largest tension, MPa (where) | "
         "Vacuum, mid-flat inside, MPa | Vacuum, inside corner, MPa | Margin on 6.8 MPa | Clamped-strip hand check, MPa | "
         "1 bar inside: largest tension, MPa (where) | Allowable inside, kPa gauge | Change on the last mesh halving |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    if not d:
        return L + ["| pending | | | | | | | | | | |"]
    names = {"rect_3mm": "3 rectangle", "rect_4mm": "3 rectangle, 4 mm wall", "rect_5mm": "3 rectangle, 5 mm wall",
             "rrect_3mm": "4 rounded rectangle"}

    def at(uv, surf):
        u, v = uv
        return f"{surf}, " + ("middle of the corner radius" if abs(u - v) < 1.0 else "flat, next to the corner radius")
    for k, r in d["sections"].items():
        f = r["runs"][-1]
        ch = max(abs(r["change_last_halving_pct"]), abs(r.get("overpressure_change_last_halving_pct", 0.0)))
        over = (f"{f['overpressure_max_MPa']:.2f} ({at(f['overpressure_at_uv_mm'], f['overpressure_at_surface'])}) | "
                f"{r['allowable_gauge_kPa_at_design']:.0f}") if "overpressure_max_MPa" in f else " | "
        L.append(f"| {names.get(k, k)} | {r['wall_mm']:g} | {r['r_out_mm']:g} / {r['r_in_mm']:g} | "
                 f"{f['max_principal_MPa']:.2f} ({at(f['at_uv_mm'], f['at_surface'])}) | {f['mid_flat_max_MPa']:.2f} | "
                 f"{f['min_principal_MPa']:.0f} | {r['margin_design']:.2f} | {r['hand_clamped_strip_MPa']:.1f} | "
                 f"{over} | {ch:.1f} % |")
    return L


def frames_table() -> list[str]:
    fill = load(IM / "frames_f8_fill.json") or {"walls": {}}
    nar = load(IM / "frames_f8_bl0.5deg.json") or {"walls": {}}
    rows = [("S1_round", "1 round wall (slot cold spot)"), ("S2_dflat_polished", "2 inset polished windows"),
            ("flat_drawn_10um", "3, 4 flats as drawn, 10 µm thickness bow"), ("flat_polished", "5 polished square flats (and 3, 4 if polished)")]
    L = ["| Wall | Backlight | Edge width 10-90 %, forest / coupon, µm | Height noise (1σ, 8 frames), µm | "
         "Scale error, µm per mm of height | Front-tall minus back-tall, µm | Offset at zero height, µm |",
         "|---|---|---|---|---|---|---|"]
    for k, lab in rows:
        for name, src in (("fills the lens", fill), ("0.5° half-angle", nar)):
            r = src["walls"].get(k)
            if not r:
                continue
            L.append(f"| {lab} | {name} | {r['edge_forest_10_90_um']:.0f} / {r['edge_ref_10_90_um']:.0f} | {r['sd_h3_um']:.1f} | "
                     f"{r['bias_slope_um_per_mm']:.1f} | {r['front_minus_back_um']:.1f} | {r['bias_offset_um']:.1f} |")
    return L


def chief_table() -> list[str]:
    d = load(IM / "imaging.json")
    if not d:
        return ["(imaging.json missing)"]
    r = d["results"]
    rows = [("round@f/8", "round wall, 744 °C"), ("round_hot@f/8", "round wall with the slot cold spot"),
            ("flat_polished@f/8", "flat polished, 744 °C"), ("flat_polished_hot@f/8", "flat polished with the cold spot"),
            ("flat_drawn_2um@f/8", "flat as drawn, 2 µm bow"), ("flat_drawn_10um@f/8", "flat as drawn, 10 µm bow"),
            ("flat_drawn_25um@f/8", "flat as drawn, 25 µm bow"), ("round@f/10", "round wall, f/10"),
            ("flat_polished@f/10", "flat polished, f/10")]
    L = ["| Wall (f/8 unless noted) | Focus moves, mm | Edge of an in-focus object, 10-90 %, µm | Chief-ray smear of the coupon top over 13 mm of depth, µm | "
         "Thin-ray height bias at 1 / 3 / 6 mm, µm | Distortion after a line fit, µm |", "|---|---|---|---|---|---|"]
    for k, lab in rows:
        v = r.get(k)
        if not v:
            continue
        b = v["height_bias_flat_top_um"]
        L.append(f"| {lab} | {v['focus_shift_mm']:.2f} | {v['edge_10_90_um']:.1f} | {v['smear_coupon_top_um']:.0f} | "
                 f"{b['1mm']:.0f} / {b['3mm']:.0f} / {b['6mm']:.0f} | {v['distortion_after_line_um']:.1f} |")
    return L


def endon_table() -> list[str]:
    d = load(IM / "endon.json")
    if not d:
        return ["(endon.json missing)"]
    m = d["main"]
    L = [f"Gas field: `{m['case']}`.", "", "| Camera at | Edge shift at the coupon top, µm | Height error at 1 / 3 / 6 mm, µm | "
         "Shift range over the field, µm | Share from 100 to 250 mm from the coupon, µm |", "|---|---|---|---|---|"]
    for lab, key in (("downstream end (+x)", "camera_downstream_+x"), ("upstream end (-x)", "camera_upstream_-x")):
        r = m[key]
        far = sum(v for kk, v in r["shift_by_distance_from_coupon_um"].items() if kk in ("100-150mm", "150-200mm", "200-250mm"))
        L.append(f"| {lab} | {r['shift_at_coupon_top_um']:.0f} | {r['height_error_h1_um']:.1f} / {r['height_error_h3_um']:.1f} / "
                 f"{r['height_error_h6_um']:.1f} | {r['shift_range_over_field_um']:.0f} | {far:.0f} |")
    return L


def main() -> int:
    blocks = {"cht": cht_table(), "corners": corner_table(), "stress": stress_table(), "slice": slice_table(), "frames": frames_table(),
              "chief": chief_table(), "endon": endon_table()}
    md = []
    for k, L in blocks.items():
        md += [f"<!-- table:{k} -->"] + L + [f"<!-- /table:{k} -->", ""]
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "tables.md").write_text("\n".join(md))
    rd = HERE / "README.md"
    if rd.exists():
        s = rd.read_text()
        for k, L in blocks.items():
            a, b = f"<!-- table:{k} -->", f"<!-- /table:{k} -->"
            if a in s and b in s:
                i, j = s.index(a) + len(a), s.index(b)
                s = s[:i] + "\n" + "\n".join(L) + "\n" + s[j:]
        rd.write_text(s)
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
