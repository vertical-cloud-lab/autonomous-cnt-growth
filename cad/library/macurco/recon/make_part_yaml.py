"""Write macurco/GD-6/part.yaml and macurco/OX-6/part.yaml from the model, the measurement record and the
validation results, so the numbers in part.yaml are the ones the model and the checks use.

    /tmp/cadvenv/bin/python cad/library/macurco/recon/make_part_yaml.py

Reads GD-6/build.py (parameters, DATUMS, PART_STYLE), recon/sources.yaml, recon/measurements.yaml and
recon/validation/*.json. Third-party photos, frames and video are cited by URL and timestamp only.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
FAM = HERE.parent
sys.path.insert(0, str(FAM.parent))
import libcad as L  # noqa: E402

M = L.load_module("macurco/GD-6")
SRC = yaml.safe_load((HERE / "sources.yaml").read_text())
MEAS = yaml.safe_load((HERE / "measurements.yaml").read_text())
VAL = json.loads((HERE / "validation" / "val_v3.json").read_text())
PHOTOS = json.loads((HERE / "validation" / "photos.json").read_text())
KP = json.loads((HERE / "validation" / "keypoints.json").read_text())
SWEEP = json.loads((HERE / "validation" / "depth_sweep_v2.json").read_text())
VAL_OLD = json.loads((HERE / "validation" / "val_old.json").read_text())
IN = 25.4


def r(x, n=3):
    if isinstance(x, (list, tuple)):
        return [r(v, n) for v in x]
    if isinstance(x, dict):
        return {k: r(v, n) for k, v in x.items()}
    if isinstance(x, float):
        return round(x, n)
    return x


def pct(model, ref):
    return round(100.0 * (model - ref) / ref, 2)


def dimension_checks(manual: str, metric: str) -> list:
    """fidelity.dimension_checks (cad/library/check_dimensions.py): the manual's size line and the wiring-device screw
    spacing, each measured on build("drawing"). The stated values are the documents' numbers, typed here; the model's
    constants only place the near points."""
    size = f"{manual} p. 6: 'Size: 4 1/2 x 4 x 2 1/8 in. ({metric})'"
    _, w_cm, d_cm = metric.replace(" ", "").removesuffix("cm").split("X")   # "11.4 X 11.4 X 5.3 cm" -> 11.4, 5.3
    zs = ((M.Z_BACK - M.T_FLANGE) + (M.Z_BACK + M.T_BASE - 0.8)) / 2   # mid-shank of the device screws (device_screws())
    return [
        {"name": "overall height, the housing's back (size line 4 1/2 in.)", "stated_mm": r(4.5 * IN, 4), "tol_mm": 0.05,
         "source": size, "measure": {"bbox": "y"},
         "note": "the housing tapers to 109.7 at its front face (bench SfM); the 104 plate is lower"},
        {"name": "overall width, the 4 in. square raised cover (size line 4 in.)", "stated_mm": r(4 * IN, 4), "tol_mm": 0.05,
         "source": size, "measure": {"bbox": "x"},
         "note": f"open conflict, kept as the manual states it: the '4 in.' reads as the 4S raised cover's trade size, and the "
                 f"plate is drawn at its measured 104.0 +/- 0.5 (side photos 104.1 and 104.2, bench 103.4 if centered; 4 in. covers "
                 f"are listed at 4.00 to 4.06 in.), 2.4 over (fidelity_note). The metric figure is {w_cm} cm. Measure a delivered unit"},
        {"name": "overall depth, flange back to front face (size line 2 1/8 in.)", "stated_mm": r(2.125 * IN, 4), "tol_mm": 0.05,
         "source": size, "measure": {"bbox": "z"}, "note": f"the metric figure is {d_cm} cm"},
        {"name": "device screws apart (6-32, 3 9/32 in.)", "stated_mm": r((3 + 9 / 32) * IN, 4), "tol_mm": 0.05,
         "source": "wiring-device mounting-screw spacing 3 9/32 in. (as transcribed in recon/measurements.yaml rear.device_screws; "
                   "the standard was not opened in this run)",
         "measure": {"axis_gap": {"near": [[1.7, r(M.DEV_SCREW_Y, 4), r(zs, 4)], [1.7, r(-M.DEV_SCREW_Y, 4), r(zs, 4)]]}}},
    ]


# ---------------------------------------------------------------- sources
def sources():
    out = []
    for d in SRC["documents"]:
        out.append(dict(id=d["id"], kind="document", what=d["what"], url=d["url"], gives=d["gives"],
                        confidence=d.get("confidence", "high")))
    for i, p in enumerate(SRC["photos"], 1):
        out.append(dict(id=f"photo-{i}", kind="photo (Macurco product page)", what=p["view"], url=p["url"],
                        gives=p["gives"], confidence="medium (474 x 338 px, near orthographic, perspective +/-1.5 mm off the reference plane)"))
    for v in SRC["video"]:
        out.append(dict(id=f"yt-{v['id']}", kind="video (fetched through the lab Pi, kept in /tmp)",
                        what=v.get("what", ""), url=v["url"], gives=v["gives"]))
    for i, s in enumerate(SRC["standards"], 1):
        out.append(dict(id=f"std-{i}", kind="trade standard", url=s["url"], gives=s["gives"], confidence="high"))
    return out


# ---------------------------------------------------------------- per-feature provenance
D = M.MEAS_TO_PART
F = []


def feat(feature, value, source, confidence, part=None):
    row = dict(feature=feature, value_mm=value, source=source, confidence=confidence)
    if part:
        row["model_part"] = part
    F.append(row)


feat("front face outline (width x height)", f"{M.W_FRONT} x {M.H_FRONT}",
     "yt-50c9_BTBOJA t 0-10.4 s: gradient-peak edges on the front-face plane of the bench SfM model, 5 views, keyboard scale; "
     "left -38.35, right 39.15, top 57.0, flat face ends -51.2 (measurement frame)", "high (+/-0.4 width, +/-0.7 height)", "cover")
feat("back outline (width x height)", f"{M.W_BACK} x {M.H}",
     "height: size line 4 1/2 in. (gd6-manual-2015 p. 6); width: same taper as the height, photo-9 (rear) 80-83",
     "high (height, published), medium (width +/-1.5)", "cover")
feat("side taper per side", f"{M.DRAFT:.2f} deg (derived)",
     "front 109.7 measured vs 114.3 published at the back over the 38.1 housing depth; photo-7 back/front 1.031 (3.3 +/- 1.5 deg)",
     "medium", "cover")
feat("housing depth (front face to housing back)", f"{M.D_HOUSING:.1f}",
     "size line 2 1/8 in. total minus the 5/8 in. plate raise; photo-7 and photo-8 39.2 and 39.8 (+/-1.5, perspective)", "medium-high", "cover")
feat("plan corner radius", f"R{M.R_PLAN}", "keyboard-scaled orthophoto of the bench unit, two clean top corners", "medium (+/-1.0)", "cover")
feat("front edge round-over", f"R{M.R_FRONT}", "lighter rim along the front edges in the orthophoto", "medium-low (+/-0.7)", "cover")
feat("wall thickness", f"{M.T_WALL}", "estimate (no section seen)", "low", "cover")
feat("dark window panel", f"{M.WIN['x1'] - M.WIN['x0']:.1f} x {M.WIN['y1'] - M.WIN['y0']:.1f}, R{M.WIN['r']}, "
     f"x {M.WIN['x0']:.2f} to {M.WIN['x1']:.2f}, y {M.WIN['y0']:.2f} to {M.WIN['y1']:.2f}",
     "SAM 2.1 mask on the 0.1 mm/px orthophoto (yt-50c9_BTBOJA t 7.23 s); photo-2 57 x 56", "high (+/-0.5)", "window_panel")
feat("status LED (power)", f"dia {M.LED['d']} at ({M.LED['x']:.2f}, {M.LED['y']:.2f})",
     "orthophoto (-23.6, 45.2) dia 3.9; photo-2 (-24.2, 44.9) dia 3.5 (measurement frame)", "high", "status_led")
feat("display digit field", f"{M.DISPLAY['w']} x {M.DISPLAY['h']} at ({M.DISPLAY['x']:.2f}, {M.DISPLAY['y']:.2f})",
     "photo-2 (OX-6 reads 20.9), red seven-segment digits relative to the window", "high (field); the reading shown is illustrative", "display_digits")
for k, (w, h, cx, cy) in M.TEXT.items():
    feat(f"printed graphic: {k}", f"{w} x {h} at ({cx:.2f}, {cy:.2f})",
         "half-contrast boxes on the orthophoto (+/-0.2)", "high (box), medium (font: DejaVu Sans stands in)", None)
feat("DO NOT PAINT (embossed)", f"{M.TEXT_DNP['w']} x {M.TEXT_DNP['h']} at ({M.TEXT_DNP['x']:.2f}, {M.TEXT_DNP['y']:.2f}), raised {M.TEXT_DNP['emboss']}",
     "orthophoto text rows and columns; photo-1 with its fitted camera (6.6 below the window). Corrected from y -20.3 after the photo side-by-side", "high (position), medium (font, emboss height)", "text_do_not_paint")
feat("printed rating text, left side wall (GD-6 only)",
     f"{len(M.SIDE_PRINT)} lines and marks, y {min(r[2] - r[4] / 2 for r in M.SIDE_PRINT):.1f} to {max(r[2] + r[4] / 2 for r in M.SIDE_PRINT):.1f}, z {min(r[3] - r[5] / 2 for r in M.SIDE_PRINT):.1f} to {max(r[3] + r[5] / 2 for r in M.SIDE_PRINT):.1f}; ETL ring dia {M.SIDE_PRINT_ETL['d']}",
     "photo-7 read at 4x (text); each line's box back-projected through photo-7's fitted camera onto the tapered wall (recon/val_photo_side_print.py, validation/side_print.json)",
     "high (text, line boxes +/-0.4); medium (font); one blurred French line left out; the OX-6's side print (photo-8) too faint, not drawn", "side_print")
feat("cover screw (one Phillips)", f"head dia {M.SCREW['d']} at ({M.SCREW['x']:.2f}, {M.SCREW['y']:.2f}), counterbore {M.SCREW['cb']} x {M.SCREW['depth']}",
     "Hough circle r 3.83 in the bench views; gd6-manual-2015 p. 12 and 17 ('the single screw in the middle of the front cover')",
     "high (position), medium (head), low (length)", "cover_screw")
feat("sensor vent grille", f"{M.GRILLE['n']} slots {M.GRILLE['l']} x {M.GRILLE['w']} at {M.GRILLE['pitch']} pitch, top slot at y {M.GRILLE['y_top']:.2f}",
     "orthophoto: slot centers -20.43, -23.93, -27.85, -31.61, -35.16 (measurement frame), stadium ends", "high (+/-0.2)", "cover")
feat("side vent slots", f"5 per side at y {', '.join(f'{v:.2f}' for v in M.SIDE_SLOTS['y'])}; {M.SIDE_SLOTS['w']} wide, "
     f"{M.SIDE_SLOTS['into_front']} into the front face, {M.SIDE_SLOTS['along']} along the side",
     "orthophoto (left side, unsmeared); photo-7 and photo-8 9.8 and 10.9 along the side", "high (positions), medium (depths)", "cover")
feat("bottom vent slots", f"5 at x {', '.join(f'{v:.2f}' for v in M.BOTTOM_SLOTS['x'])}; {M.BOTTOM_SLOTS['w']} wide, "
     f"{M.BOTTOM_SLOTS['into_front']} into the front face, {M.BOTTOM_SLOTS['along']} along the bottom",
     "orthophoto: slot tops at y -44.4 +/- 0.3; pitch 12.3", "medium (+/-1.5 across, +/-0.3 slot tops)", "cover")
feat("top wall", "no slots", "bench views and photo-5, photo-6 show none", "high", "cover")
feat("raised 4S cover (plate): flange", f"{M.FLANGE} square x {M.T_FLANGE}, corner R{M.R_FLANGE}",
     "photo-7 and photo-8 (H-scaled) 104.1 and 104.2; flange-plane orthophoto edge 51.5-51.7 from the center; std-1 (4.00 in. nominal)",
     "high (size), low (thickness)", "plate")
feat("raised 4S cover (plate): raise", f"{M.Z_BACK} (5/8 in.)", "photo-7, photo-8: 16.0 and 15.7; std-2 lists 5/8 in. raised one-device covers",
     "high", "plate")
feat("raised 4S cover: collar and opening", f"collar {M.COLLAR_BASE[0]} x {M.COLLAR_BASE[1]} at the flange, {M.COLLAR_TOP[0]} x {M.COLLAR_TOP[1]} at the raised face; "
     f"opening {M.OPENING[0]} x {M.OPENING[1]}", "photo-9 (rear) with a camera fitted to its silhouette: gradient peaks along 3 rows and 2 columns, corrected to each feature's depth (was 55.5 x 101 / 54 x 99 / 52 x 95)",
     "medium-high (opening +/-0.6, collar +/-0.8, rim +/-1.0)", "plate")
feat("box cover-screw slots (corner)", f"{M.SLOT_W} wide at (+/-{M.SLOT_C[0]}, +/-{M.SLOT_C[1]}), open to the side edges",
     "photo-9 7.2 and 8.4 from the corner; 4S boxes take #8-32 cover screws on a diagonal", "medium (+/-1.5)", "plate")
feat("device screws (housing to plate)", f"6-32 at y +/-{M.DEV_SCREW_Y} ({2 * M.DEV_SCREW_Y:.2f} apart)",
     "wiring-device standard 3 9/32 in.; photo-9 +42.3 / -40.5", "high (spacing), low (head)", "device_screws")
feat("keyhole recess and keyhole (housing back)", f"recess {M.KEYHOLE_RECESS['w']} x {M.KEYHOLE_RECESS['h']} x {M.KEYHOLE_RECESS['depth']} deep at y {M.KEYHOLE_RECESS['y']}; "
     f"head dia {M.KEYHOLE['d']} at y {M.KEYHOLE['y']}, slot {M.KEYHOLE['slot_w']} to y {M.KEYHOLE['y_top']}",
     "photo-9 with the fitted camera (head 9.1 x 8.9, center within 0.6 mm); gd6-manual-2015 p. 8 figure", "medium-high (outline), low (depth)", "base")
for k, p in M.PLUGS.items():
    feat(f"terminal plug {k.split('_')[1]} (pluggable, {M.PITCH_TB} mm pitch)", f"x {p['x'][0]} to {p['x'][1]}, y {p['y'][0]} to {p['y'][1]}, {p['n']} ways, {p['h']} above the housing back",
         "photo-9; gd6-manual-2015 p. 8 ('rear view with Modular Connectors': 4-way 4-20 mA and power, 5-way fan relay NC/COM/NO and alarm); "
         "yt-50c9_BTBOJA t 22-26 s and 29.5-37.2 s", "medium (footprint, pitch), low (height)", k)
feat("wiring access", f"field wires from the box through the plate opening {M.OPENING[0]} x {M.OPENING[1]} to the two plugs; 12-22 AWG",
     "macurco-6-12-install-2024", "high", "plate")
feat("housing back (base)", f"{M.T_BASE} thick, sized to the cover's inside at the back", "estimate", "low", "base")
feat("buttons under the cover", f"MENU/NEXT at {r(M.BUTTONS['button_menu_next'], 2)}, ENTER/TEST at {r(M.BUTTONS['button_enter_test'], 2)}, 6 mm tactile, blue caps",
     "yt-Ny-sYd2jNUs t 145 s (TX-6, same chassis); gd6-manual-2015 p. 13 figure", "medium (position +/-3), low (height)", "button_menu_next")
feat("board stack under the cover", f"PCB {M.PCB['w']} x {M.PCB['h']} x {M.PCB['t']} at z {M.Z_PCB:.2f}, four snap standoffs, power relay, signal relay, capacitor, header, sensor holder, center standoff for the cover screw, sensor and cap",
     "yt-Ny-sYd2jNUs t 110-170 s, yt-BPpNrOWH9Cc t 75-197 s, yt-50c9_BTBOJA t 58 s on", "medium (layout +/-3), low (heights, part types)", "pcb")
feat("4S box (accessory, not part of the detector)", "4 x 4 x 2 1/8 in., two #8-32 cover ears on a diagonal, 3/4 in. knockouts two per side",
     "gd6-manual-2015 p. 5 ('type 4S electrical box supplied by the contractor'); std-3 (RACO 232: 4.00 x 4.00 in., 2-1/8 in. deep; no knockout positions given)", "trade standard (size); generic (knockout positions)", "box_4s")


# ---------------------------------------------------------------- fitted dimensions vs published
FIT = [
    dict(dimension="height at the back (size line '4 1/2')", published=r(4.5 * IN), measured="photo-7 114.8 (slot-scaled); bench back edge not seen",
         model=r(M.H), uncertainty="exact (published)", model_vs_published_pct=pct(M.H, 4.5 * IN)),
    dict(dimension="plate (raised 4S cover) square (size line '4')", published=r(4 * IN), measured="104.0 +/- 0.5 (photo-7, photo-8, flange-plane orthophoto)",
         model=r(M.FLANGE), uncertainty="+/-0.5", model_vs_published_pct=pct(M.FLANGE, 4 * IN),
         note="the size line's 4 in. is the 4S cover's trade size; covers listed as 4 in. square run 4.00 in. (Hubbell 8772 sheet) to 4.06 in. (103.1, the Raco listing the first model used); this plate measures 103.4 (bench) to 104.2 (side photos)"),
    dict(dimension="total depth (size line '2 1/8')", published=r(2.125 * IN), measured="camera-fitted side photos 53.2 (photo-7) and 54.0 (photo-8), +/-1.5; earlier scaled-photo reading 55.4",
         model=r(M.D_TOTAL), uncertainty="exact (published); +/-0.8 from the 1/8 in. rounding", model_vs_published_pct=pct(M.D_TOTAL, 2.125 * IN)),
    dict(dimension="front face width", published=None, measured=f"{MEAS['front_outline']['width']['value']} +/- {MEAS['front_outline']['width']['sd']}",
         model=r(M.W_FRONT), uncertainty="+/-0.4 (0.5 %)"),
    dict(dimension="front face height", published=None, measured=f"{MEAS['front_outline']['height_front']['value']} +/- {MEAS['front_outline']['height_front']['sd']}",
         model=r(M.H_FRONT), uncertainty="+/-0.7 (0.6 %)"),
    dict(dimension="back width", published=None, measured="80-83 (photo-9); 82.0 +/- 1.5 by the taper", model=r(M.W_BACK), uncertainty="+/-1.5 (1.8 %)"),
    dict(dimension="plate raise", published="5/8 in. trade size (std-2)", measured="16.0, 15.7 (photo-7, photo-8)", model=r(M.Z_BACK), uncertainty="+/-0.5"),
    dict(dimension="housing depth", published="2 1/8 - 5/8 in. = 38.1", measured="38.2 (photo-7), 38.75 (photo-8) with the camera fitted and depth free; 39.2, 39.8 +/- 1.5 from the earlier scaled-photo reading", model=r(M.D_HOUSING), uncertainty="+/-1.0"),
    dict(dimension="side taper per side (deg)", published=None, measured="3.3 +/- 1.5", model=r(M.DRAFT, 2), uncertainty="+/-1.5 deg (back width only)"),
    dict(dimension="window panel width x height", published=None, measured="57.0 x 57.2 +/- 0.5", model=f"{M.WIN['x1'] - M.WIN['x0']:.1f} x {M.WIN['y1'] - M.WIN['y0']:.1f}", uncertainty="+/-0.5 (0.9 %)"),
    dict(dimension="window corners and cover screw (keypoints)", published=None, measured="reprojection 0.52-0.73 mm rms in 7 views", model="as drawn", uncertainty="+/-0.7"),
    dict(dimension="device screw spacing", published="3 9/32 in. = 83.34 (wiring-device standard)", measured="82.8 +/- 1.5 (photo-9)", model=r(2 * M.DEV_SCREW_Y, 2), uncertainty="exact (standard)"),
    dict(dimension="box cover-screw slot centers", published="#8-32 on a diagonal (4S)", measured="(+/-44.85, +/-43.6) +/- 1.5", model=r(list(M.SLOT_C)), uncertainty="+/-1.5"),
    dict(dimension="plate opening", published=None, measured="49.0 x 88.7 (photo-9, fitted camera)", model=r(list(M.OPENING)), uncertainty="+/-0.6"),
    dict(dimension="plate collar at the flange", published=None, measured="59.2 x 102.1 (photo-9, fitted camera)", model=r(list(M.COLLAR_BASE)), uncertainty="+/-0.8"),
    dict(dimension="plate raise (side photos, camera fitted with depth free)", published="5/8 in. trade size", measured="15.0 (photo-7), 15.3 (photo-8)", model=r(M.Z_BACK), uncertainty="+/-0.8"),
    dict(dimension="plug footprints (rear, px at 2.96 px/mm)", published=None, measured="4-way 48 x 69, 5-way 50 x 84 px", model="48.8 x 70.8, 48.9 x 85.6 px", uncertainty="+/-2 px (0.7 mm)"),
    dict(dimension="grille slot pitch", published=None, measured="3.68 +/- 0.1", model=M.GRILLE["pitch"], uncertainty="+/-0.1"),
    dict(dimension="bottom slot pitch", published=None, measured="12.3 +/- 0.3", model=12.3, uncertainty="+/-0.3"),
    dict(dimension="terminal block pitch", published="5.08 (0.2 in. pluggable blocks)", measured="consistent with 5.08 in photo-9", model=M.PITCH_TB, uncertainty="exact (standard)"),
]


# ---------------------------------------------------------------- validation per view
def views():
    rows = []
    kp = {k["view"]: k for k in KP}
    old = {v["view"]: v for v in VAL_OLD}
    for v in VAL:
        nm = v["view"]; t = float(nm[1:-4])
        k = kp[nm]
        rows.append(dict(
            id=f"bench-t{t:.3f}", source=f"yt-50c9_BTBOJA t {t:.2f} s (frame not committed)",
            camera="bench SfM pose; intrinsics bench_video_50c9_BTBOJA",
            iou_housing=v["housing"]["iou"], iou_housing_previous_model=old.get(nm, {}).get("housing", {}).get("iou"),
            iou_unit_with_plate=v["unit"]["iou"], iou_window=v["window"]["iou"],
            contour_rms_px=dict(housing=v["housing"]["contour_rms_px"], unit=v["unit"]["contour_rms_px"], window=v["window"]["contour_rms_px"]),
            keypoints="4 window corners + cover screw" if k["screw_err_px"] is not None else "4 window corners (screw not detected)",
            kp_rms_px=k["rms_px"], kp_rms_mm=k["rms_mm"], kp_px=dict(win_tl=k["window_corner_err_px"][0], win_tr=k["window_corner_err_px"][1],
                                                                       win_br=k["window_corner_err_px"][2], win_bl=k["window_corner_err_px"][3], screw=k["screw_err_px"]),
            mm_per_px=v["mm_per_px"], housing_edge_offset_mm=v["housing_edges_mm"],
            note="housing cut by the frame edge on the left; excluded from the ranges" if nm == "t009.600.jpg" else None,
        ))
        if rows[-1]["note"] is None:
            del rows[-1]["note"]
    return rows


def photo_views():
    ids = {p["url"]: f"photo-{i}" for i, p in enumerate(SRC["photos"], 1)}
    rows = []
    for n, v in PHOTOS.items():
        row = dict(id=ids.get(v["url"], n), photo=v["photo"], url=v["url"])
        if "excluded" in v:
            row["excluded"] = v["excluded"]; rows.append(row); continue
        s = v["silhouette_fit"]; j = v.get("joint_fit")
        row.update(image_px=v["image_px"], mask=v["mask"], iou_silhouette_fit=s["iou"], contour_rms_px=s["contour_rms_px"],
                   camera=dict(f_px=(j or s)["f_px"], distance_mm=(j or s)["distance_mm"], az_el_roll_deg=(j or s)["az_el_roll_deg"],
                               px_per_mm=(j or s)["px_per_mm_at_target"], principal_point="image center"))
        if j:
            row.update(iou_joint_fit=j["iou"], kp_fit_px=j["fit_keypoints_px"], kp_heldout_px=j["heldout_keypoints_px"],
                       kp_rms_px=j["kp_rms_px"], kp_rms_mm=j["kp_rms_mm"], heldout_rms_mm=j["heldout_rms_mm"])
        if "edge_offsets_mm" in v:
            row["edge_offsets_mm"] = v["edge_offsets_mm"]
        if "depth_free_fit" in v:
            d = v["depth_free_fit"]
            row["depth_free_fit"] = dict(total_depth=d["total_depth"], housing_depth=d["housing_depth"], plate_raise=d["plate_raise"],
                                         iou_vs_housing_depth=d["iou_vs_housing_depth"])
        rows.append(row)
    return rows


def sweep_summary():
    keys = sorted(SWEEP, key=float)
    out = {}
    for k in keys:
        if float(k) in (34.0, 36.0, 38.0, 39.5, 41.0):
            io = SWEEP[k]["iou"][:7]; b = SWEEP[k]["bottom_mm"][:7]
            out[f"housing_depth_{float(k):.1f}"] = dict(iou_mean_7_views=round(sum(io) / len(io), 4), bottom_edge_median_mm=sorted(b)[3])
    return out


def held_out():
    fs = json.loads((HERE / "validation" / "fit_shape.json").read_text())
    ft = json.loads((HERE / "validation" / "fit_tilt.json").read_text())
    h1 = fs["even"]["held_iou"] + fs["odd"]["held_iou"]; h2 = ft["even"]["held_iou"] + ft["odd"]["held_iou"]
    return (f"stage-4 fits on the previous mesh, even views fitted and odd views held out and vice versa: free depth, width and height "
            f"scale and in-plane pose at half resolution (fit_shape.json) held-out IoU {min(h1):.3f}-{max(h1):.3f}; width, offset and a "
            f"depth-direction tilt (fit_tilt.json) front width {ft['even']['W_front']} and {ft['odd']['W_front']} from either half, held-out IoU "
            f"{min(h2):.3f}-{max(h2):.3f}. They set the front outline (77.4 x 109.7); the final model's IoU per view is in views")


def datums(note_extra=None):
    d = r(M.DATUMS)
    if note_extra:
        d = json.loads(json.dumps(d))
        for k, v in note_extra.items():
            d[k]["note"] = v
    return d


METHOD = (
    "No CAD or dimensioned drawing exists, so the housing was rebuilt from the size line, Macurco's photos and six videos. "
    "Bench video yt-50c9_BTBOJA (phone, 1080 x 1920, GD-6 face up beside a keyboard): 36 frames, pycolmap SIFT structure from motion "
    "(cross-checked with ALIKED + LightGlue and VGGT-1B), self-calibrated intrinsics, metric scale from the keyboard's 19.05 mm key pitch "
    "(independent of the detector). A 0.1 mm/px orthophoto of the front-face plane and SAM 2.1 masks gave the front layout; gradient-peak edges "
    "on that plane in 5 views gave the front outline. Macurco's rear and side photos gave the raised cover, plugs, keyhole and depth split; "
    "the cover-off videos gave the board stack. The CadQuery model (GD-6/build.py) is fitted by parameters, not a mesh. "
    "Validation projects the model through each registered camera (rasterized triangles, holes filled) against SAM 2.1 masks: IoU, symmetric "
    "contour distance, per-edge signed offsets in front-plane mm, and keypoint reprojection (window corners from line fits to the mask sides, "
    "cover screw by Hough circle). Scripts: recon/val_*.py (they read /tmp data, since frames are never committed)."
)

NOT_FAITHFUL = [
    "Depth direction: the bench views are near-frontal, so silhouettes do not constrain depth (the sweep improves monotonically as the housing gets shallower). Depth follows the size line; the side photos agree within their perspective error.",
    "Bottom wall: the model's bottom outline projects 1.3-1.75 mm lower than the masks in every bench view (top, left and right edges within 0.5 mm). The plate's flange is displaced the same way and Macurco's three-quarter, side and rear photos show no bottom offset (bottom edges within 0.4 mm, other edges within 0.75 mm except one at -1.0), so it is attributed to the bench SfM model's depth direction.",
    "Wall thickness, base thickness, flange thickness, plug height and everything inside the cover except positions are estimates.",
    "Board-stack positions are from oblique video frames of other 6-series units (TX-6, CM-6) at +/-3 mm; GD-6's catalytic sensor is drawn as a generic can.",
    "Printed graphics use DejaVu Sans scaled into the measured boxes; the Macurco wordmark is not reproduced.",
    "Product photos are not orthographic (camera 470-600 mm away), so photo-only features carry about +/-1.5 mm (3 %) at depths away from their scale reference.",
]


def gd6():
    return {
        "part_number": "GD-6",
        "vendor": "Airgas",
        "vendor_pn": "AR0GD-6",
        "manufacturer": "Macurco",
        "description": "Fixed combustible gas detector, controller and transducer; catalytic sensor selectable methane, propane or hydrogen (set to hydrogen); 4-20 mA plus fan and alarm relays; 12-24 VAC or 12-32 VDC; mounts on a 4 in. square electrical box as its cover",
        "link": "https://www.airgas.com/product/Safety-Products/Monitors-%26-Calibration-Equipment/Gas-Monitors-%26-Sensors/p/AR0GD-6",
        "price_usd": {"low": 567.99, "high": 570.07, "basis": "search-snippet", "date": "2026-12-09", "note": "Kele GD6 570.07, Zoro G9476521 567.99 (BOM SF13); Airgas shows no price"},
        "used_in": ["design/safety SF13"],
        "units": "mm",
        "frame": "Origin at the center of the mounting face: the back of the 4S raised cover's flange, which seats on the front rim of a 4 in. square box. +Z out of the wall into the room, +Y up, +X to the right as seen from the room.",
        "family": "GD-6/build.py draws the Macurco 6-series housing family (VARIANTS: GD-6, OX-6, CM-6, TX-6 differ in printed model text and display reading only; same housing, plate, plugs and chassis layout).",
        "vendor_cad": {"terms": "Macurco publishes no CAD and no dimensioned drawing (both 2015 manuals, the 2024 6/12-series installation manual and the 2023 spec sheet checked 2026-12-10). Nothing in cad/vendor-cache.", "files": []},
        "drawing": {"url": "https://macurco.com/wp-content/uploads/2018/05/gd-6-usermannual.pdf",
                    "note": "GD-6 User Instructions p. 6: 'Size: 4 1/2 x 4 x 2 1/8 in. (11.4 X 11.4 X 5.3 cm)'; 'mounts on a standard 4x4 electrical box and becomes cover for the box'; p. 8 rear view; p. 13 board with the cover off"},
        "sources": sources(),
        "method": METHOD,
        "intrinsics": {
            "bench_video_50c9_BTBOJA": {
                "image_px": [1080, 1920], "model": "SIMPLE_RADIAL", "f_px": 1894, "f_sd_px": 5, "principal_point_px": [540, 960],
                "principal_point_note": "fixed at the image center", "k1": -0.002, "k1_sd": 0.010, "hfov_deg_long_side": 53.7,
                "from": MEAS["cameras"]["bench_video_50c9_BTBOJA"]["focal_px"]["from"],
            },
            "scale": {"mm_per_sfm_unit": 5.518, "sd_pct": 0.5, "from": "keyboard key pitch 19.05 mm (autocorrelation on the keyboard-plane orthophoto); reproduces the published 4 1/2 in. to -0.4 %"},
            "macurco_product_photos": "474 x 338 px; per-photo focal length, distance and pose fitted with the shape fixed (validation.photo_views[].camera); principal point at the image center, no distortion; front photos are near orthographic (f 3300-4200 px at 1.1-1.4 m), three-quarter views closer (f 1150-1470 px at 0.42-0.54 m), so f is loosely determined (+/-30 %)",
        },
        "reconstruction": F,
        "fitted": FIT,
        "validation": {
            "tool": "recon/val_validate_v1.py (silhouettes, edges) and recon/val_keypoints.py on 8 registered bench views; recon/val_depth_sweep_v2.py",
            "masks": "SAM 2.1 hiera-small, box plus positive and negative points (negatives on the plate), holes filled; 'housing' = cover with window and screw, 'unit' = housing plus plate and plugs",
            "summary": {
                "iou_housing": "0.960-0.975 (t000-t008); previous model (101.6 wide, no taper) 0.935-0.939",
                "iou_unit_with_plate": "0.963-0.970",
                "iou_window": "0.948-0.959",
                "kp_rms": "4.6-6.6 px = 0.52-0.73 mm (t000-t008); 9.6 px = 0.93 mm at t009",
                "housing_edge_offsets_mm": "left -0.25 to -0.51, right +0.14 to +1.05, top -0.13 to -0.47, bottom +1.28 to +1.75 (positive = model outside the mask)",
            },
            "views": views(),
            "photo_views": photo_views(),
            "photo_summary": MEAS["validation_photos"],
            "photo_independence": MEAS["validation_photos"]["independence"],
            "depth_sweep": sweep_summary(),
            "held_out_fit": held_out(),
        },
        "datums": datums(),
        "joints": [{"name": "cover", "type": "removable, slides along +Z", "travel_mm": 40,
                    "note": "remove the one Phillips screw (cover_screw datum); the cover pulls straight off the chassis; buttons are under it"}],
        "fidelity": {"checks": [
            {"feature": "height at the back", "drawing_mm": r(4.5 * IN), "model_mm": r(M.H), "diff_pct": pct(M.H, 4.5 * IN)},
            {"feature": "plate square ('4 in.', trade size)", "drawing_mm": r(4 * IN), "model_mm": r(M.FLANGE), "diff_pct": pct(M.FLANGE, 4 * IN),
             "note": "measured 104.0 +/- 0.5 (bench 103.4 if centered, side photos 104.1 and 104.2); 4 in. covers are listed at 4.00 (Hubbell 8772) to 4.06 in. (Raco)"},
            {"feature": "total depth", "drawing_mm": r(2.125 * IN), "model_mm": r(M.D_TOTAL), "diff_pct": pct(M.D_TOTAL, 2.125 * IN)},
            {"feature": "envelope X x Y x Z", "drawing_mm": "101.6 x 114.3 x 53.975 (size line, W x H x D)", "model_mm": "104.0 x 114.3 x 53.975 (plate width; housing 82.0 x 114.3 at the back, 77.4 x 109.7 at the front)"},
        ], "dimension_checks": dimension_checks("Macurco GD-6 User Instructions (gd-6-usermannual.pdf)", "11.4 X 11.4 X 5.3 cm")},
        "fidelity_note": "The size line's '4 in.' is the raised 4S cover's trade size; the plate measures 103.4 (bench) to 104.2 (side photos) and is drawn at 104.0, +2.4 % over the size line, the one row past 2 %. Height and depth match the size line exactly.",
        "not_faithful": NOT_FAITHFUL,
        "render": "render.png: xvfb-run -a python cad/library/render_library.py macurco/GD-6; colored stills, cover-off view and turntable: recon/render_views.py (recon/renders/)",
        "video": {"youtube_id": "sQc3EvQhZRg", "url": "https://www.youtube.com/watch?v=sQc3EvQhZRg", "privacy": "unlisted",
                  "playlist": "Autonomous CNT growth instrument: design progression",
                  "note": "turntable and cover lift, rendered at stage 4: depth 55.4 (now 53.975), collar 55.5 x 101 and opening 52 x 95 (now 59.2 x 102.1 and 49 x 88.7), DO NOT PAINT 7.8 mm low; the committed recon/renders/macurco_gd6_turntable.mp4 is the final geometry"},
    }


def ox6():
    return {
        "part_number": "OX-6",
        "vendor": "Kele",
        "vendor_pn": "OX6",
        "manufacturer": "Macurco",
        "description": "Fixed oxygen detector, controller and transducer; electrochemical O2 sensor, 4-20 mA plus two relays, alarm at 19.5 % O2; mounts on a 4 in. square electrical box as its cover",
        "link": "https://www.kele.com/product/sku?kid=OX6",
        "price_usd": {"low": 663, "high": 1275, "basis": "search-snippet", "date": "2026-11-22", "note": "BOM SF16 range from digital-alloy-lab's search extract; Kele blocked the research run (403) on 2026-12-10"},
        "used_in": ["design/safety SF16"],
        "units": "mm",
        "frame": "Same as macurco/GD-6: origin at the center of the mounting face (back of the 4S raised cover's flange), +Z into the room, +Y up.",
        "family": "Same housing as GD-6: OX-6/build.py loads GD-6/build.py with VARIANTS['OX-6'] (model text 'OX-6', display reading 20.9). All geometry, provenance, intrinsics and validation are in ../GD-6/part.yaml.",
        "vendor_cad": {"terms": "Macurco publishes no CAD and no dimensioned drawing (OX-6 manual checked 2026-12-10).", "files": []},
        "drawing": {"url": "https://macurco.com/wp-content/uploads/2018/05/ox-6-usermannual.pdf",
                    "note": "OX-6 User Instructions p. 6: 'Size: 4 1/2 x 4 x 2 1/8 in. (11.4 X 10.2 X 5.4 cm)', 4x4 box mounting; p. 8 rear view with the same modular connectors"},
        "sources": [s for s in sources() if s["id"] in ("ox6-manual-2015", "macurco-6-12-install-2024", "macurco-commercial-series-2023", "photo-2", "photo-4", "photo-6", "photo-8", "photo-9")]
                   + [{"id": "GD-6", "what": "every other source", "url": "../GD-6/part.yaml"}],
        "method": "Same model and validation as GD-6 (shared housing). OX-6-specific evidence: photo-2 (OX-6 front: same window, LED, grille and slots; display 20.9), photo-6 and photo-8 (three-quarter and side: same depth split), ox6-manual-2015 (same size line and rear connectors).",
        "intrinsics": "see ../GD-6/part.yaml (bench video f 1894 +/- 5 px, k1 -0.002 +/- 0.010, 1080 x 1920; scale 5.518 mm per SfM unit +/- 0.5 %)",
        "reconstruction": [
            {"feature": "housing, plate, plugs, slots, window, LED, screw (shared)", "value_mm": "see ../GD-6/part.yaml", "source": "photo-2, photo-6, photo-8, ox6-manual-2015", "confidence": "high (same housing)"},
            {"feature": "model text", "value_mm": "'OX-6' in the GD-6 model-text box", "source": "photo-2", "confidence": "high"},
            {"feature": "display reading", "value_mm": "20.9 (O2 %) in the 19.8 x 7.1 digit field", "source": "photo-2", "confidence": "high"},
            {"feature": "O2 sensor under the cover", "value_mm": "drawn as the GD-6 sensor can", "source": "not seen for OX-6 (cover-off videos show TX-6 and CM-6)", "confidence": "low"},
        ],
        "fitted": "see ../GD-6/part.yaml (shared housing); OX-6 side photo (photo-8) housing depth 39.8 (GD-6 photo-7: 39.2) on the same 104 mm plate, within the fit's uncertainty",
        "validation": {"views": "the 8 bench views of ../GD-6/part.yaml (a GD-6); housing geometry identical",
                       "ox6_photo_check": "photo-2 LED (-24.2, 44.9) dia 3.5 and window 57 x 56 agree with the bench orthophoto within 0.5 (measurement frame)"},
        "datums": datums({"sensor_vent": L.load_module("macurco/OX-6").DATUMS["sensor_vent"]["note"]}),
        "joints": [{"name": "cover", "type": "removable, slides along +Z", "travel_mm": 40, "note": "same as GD-6"}],
        "fidelity": {"checks": [
            {"feature": "height at the back", "drawing_mm": r(4.5 * IN), "model_mm": r(M.H), "diff_pct": pct(M.H, 4.5 * IN)},
            {"feature": "plate square ('4 in.', trade size)", "drawing_mm": r(4 * IN), "model_mm": r(M.FLANGE), "diff_pct": pct(M.FLANGE, 4 * IN), "note": "OX-6 metric figure 10.2 cm; measured 104.0 +/- 0.5"},
            {"feature": "total depth", "drawing_mm": r(2.125 * IN), "model_mm": r(M.D_TOTAL), "diff_pct": pct(M.D_TOTAL, 2.125 * IN), "note": "OX-6 metric figure 5.4 cm"},
        ], "dimension_checks": dimension_checks("Macurco OX-6 User Instructions (ox-6-usermannual.pdf)", "11.4 X 10.2 X 5.4 cm")},
        "fidelity_note": "As GD-6: the size line's '4 in.' is the raised 4S cover's trade size; the plate is drawn at its measured 104.0 (+2.4 %, the one row past 2 %).",
        "not_faithful": ["The O2 sensor and its holder are drawn as GD-6's; the OX-6 board was not seen with the cover off."] + NOT_FAITHFUL[:4],
        "render": "render.png: xvfb-run -a python cad/library/render_library.py macurco/OX-6; colored stills in ../recon/renders/ox6_*.png",
    }


class _D(yaml.SafeDumper):
    def ignore_aliases(self, data):
        return True


def write(path: Path, data: dict, title: str):
    head = (f"# {title}: reconstruction record (generated by ../recon/make_part_yaml.py from the model, recon/measurements.yaml,\n"
            "# recon/sources.yaml and recon/validation/; edit those, then re-run). Millimeters. Third-party photos, frames and video are\n"
            "# cited by URL and timestamp, never committed.\n")
    path.write_text(head + yaml.dump(data, Dumper=_D, sort_keys=False, width=120, allow_unicode=False))
    yaml.safe_load(path.read_text())
    print("wrote", path)


if __name__ == "__main__":
    write(FAM / "GD-6" / "part.yaml", gd6(), "Macurco GD-6")
    write(FAM / "OX-6" / "part.yaml", ox6(), "Macurco OX-6")
