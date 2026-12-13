#!/usr/bin/env python3
"""Write ../part.yaml from build.py (parameters, sources, uncertainties, datums, envelopes) and views.json
(per-view IoU, reprojection and outline errors, cameras), plus the hand-written sections below.

    python fit/make_part_yaml.py      # CadQuery 2.8 on Python 3.12; run from the part folder or anywhere
"""
import importlib.util
import json
import sys
from dataclasses import asdict
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
PART = HERE.parent
spec = importlib.util.spec_from_file_location("otf_build_for_yaml", PART / "build.py")
B = importlib.util.module_from_spec(spec); sys.modules["otf_build_for_yaml"] = B; spec.loader.exec_module(B)
P0 = B.P()
G = B.geometry(P0)
VIEWS = json.load(open(HERE / "views.json"))


def flow(d):
    if not isinstance(d, (dict, list)):
        return json.dumps(d, ensure_ascii=False)
    return yaml.safe_dump(d, default_flow_style=True, width=100000, sort_keys=False, allow_unicode=True).strip()


def r1(x):
    return round(float(x), 1)


# which SRC entry documents each parameter of P
GROUPS = [("vent_", "vents"), ("recess_", "front_panel"), ("panel_depth", "front_panel"), ("ctrl_u", "front_panel"),
          ("ctrl_s", "front_panel"), ("ctrl_", "controller"), ("db9_", "front_panel"), ("btn_", "front_panel"),
          ("rocker_", "front_panel"), ("label_s", "front_panel"), ("hinge_", "hinge"), ("latch_", "latch"),
          ("tbox", "terminal_box"), ("conduit_d", "terminal_box"), ("estop_d", "estop"), ("screw_head_d", "endcap_screws"),
          ("liner_channel_d", "liner"), ("liner_", "liner"), ("cavity_", "liner"), ("coil_", "coils"), ("block_", "blocks"),
          ("foot_", "foot_h"), ("plate_t", "plate_top"), ("standoff_d", "standoff_h"), ("split_plate_", "split_plates"),
          ("tube_", "tube")]
AGENT = {"wall": "agent-proposed (typical sheet-metal gauge; not visible)",
         "endcap_r": "current front photo: small edge radius on the blue caps (the WSU unit's caps are rounder); agent-set 3 mm",
         "cavity_depth": "MTI module photo: about 70 mm total opening between the halves; agent-set 35 per half",
         "coil_d": "module photo and WSU open-lid frames; agent-set 7 mm (helix drawn as a rod)",
         "block_L": "agent-proposed (MTI gives no length for the 1 in. block)",
         "block_x": "agent-proposed: block centers at the liner ends (MTI: blocks at both ends of the chamber)"}


def dimensions():
    out = {}
    for k, v in asdict(P0).items():
        if k in B.SRC:
            src, conf = B.SRC[k]
        elif k in AGENT:
            src, conf = AGENT[k], "low"
        else:
            key = next((g for pre, g in GROUPS if k.startswith(pre)), None)
            src, conf = B.SRC.get(key, ("see build.py comment", "low"))
        if k in ("cavity_depth", "coil_d"):
            conf = "medium-low" if k == "cavity_depth" else "low"
        val = list(v) if isinstance(v, tuple) else v
        unc = B.UNCERTAINTY.get(k)
        d = {"value": val}
        if unc is not None:
            d["uncertainty"] = f"+/-{unc}"
        d.update({"source": src, "confidence": conf})
        out[k] = d
    return out


FIT_TABLE = [  # dimension, value, +/-, method and evidence (2026-12-10 run)
    ("chamber height ch_H", 223.0, 3.0, "MTI 5712 px front photo: 10 chamber corners back-projected through the silhouette-fitted camera (IoU 0.972) onto the known front and rear planes: top 116.9 to 119.5, bottom -104.7 to -107.2; free 24-corner fit 221.7 (T 118.0 +/- 1.5, S 103.7 +/- 2.1); WSU end cap by vanishing points 221.7 +/- 1.5 (older unit). Superseded: 216.4 (previous single-photo fit), WSU SfM-plane 212 to 214 (plane off by 5 deg), MTI's older drawing 230"),
    ("split above chamber bottom ch_split", 105.5, 2.0, "front photo: bottom-front corners 104.7 to 107.2 below the split (camera above); free fit 103.7 +/- 2.1"),
    ("top above split (ch_H - ch_split)", 117.5, 1.5, "front photo: top corners 116.9 to 119.5; free fit 118.0 +/- 1.5"),
    ("front bevel ch_chamfer", 21.0, 1.5, "24-corner fits 20.6 to 22.7; bevel's lower edge back-projected 94.5 to 98.0 below the top"),
    ("end-cap thickness endcap_t", 35.8, 0.9, "24-corner fit: cap-to-shell boundary at x = +/-129.2"),
    ("base width base_W", 350.0, 5.0, "MTI's 350 (dimension photo arrow along the base's front edge); front-photo base corners back-projected 347.7 to 350.2 apart (camera fitted with a 340 base) and 351.3 +/- 1.2 (final camera); silhouette IoU scan peaks near 345 on the front photo (flat within 0.002 from 340 to 350) and at 340 on MTI's closed photo (another version); the 96 mm DIN bezel suggests 343"),
    ("top above split, final camera", 119.2, 1.5, "top-rear corners back-projected through the final camera: 119.0 to 119.4 (model 117.5, inside ch_H's +/-3)"),
    ("base depth base_D", 390.0, 5.0, "MTI closed W 390 (arrow along the base's side); not independently measured"),
    ("tube axis above floor", r1(G["axis_z"]), 3.0, "plate 162.1 + standoff 14.9 + split 105.5; MTI open height 560 - 270 - 5 = 285; flanges in the front photo 286 (composited, weak)"),
    ("standoff gap standoff_h", 14.9, 4.0, "closed height 400 - 223.0 - 162.1; front photo gap about 12 to 15 mm"),
    ("base plate top plate_top", 162.1, 4.0, "earlier camera fit (unchanged)"),
    ("panel face lean front_incline_top", 24.0, 6.0, "earlier camera fit (11 deg)"),
    ("hinge axis behind rear face", 5.0, 3.0, "MTI open 440 / 560 against closed 390 / 400 (a + b = 7.2, a - b = 2.8)"),
    ("hinge axis above split", 0.0, 3.0, "same; hinges straddle the split on the rear face (module rear photo)"),
    ("lid rest angle (deg)", "90 to 104", 4.0, "MTI's open dimensions (440 deep, 560 high) fit 90 deg (model 442.7, 557.5); the silhouette of MTI's open photo fits 104 deg (102.3 before the update); WSU 0:20 to 1:06: the lid stays open by itself, no strut. The hinges alone would let it fall past 150 deg, so a stop holds it; not identified"),
    ("lid swept envelope", "573.9 high (at 70.5 deg); 442.7 to 500.5 deep at rest", 3.0, "model: lid vertices rotated 0 to 104 deg; the front bevel's lower edge passes over the hinge at 70.5 deg; at 104 deg the lid reaches y = 315.5, 110.5 behind the base and 500.5 from its front edge"),
    ("vent slots", "28 slots, 28 x 3 (2.7 dark core)", 1.0, "rectified top face of the front photo: 3 rows at y = 64.7, 9.8, -42.4 (+/-1.5), 10 columns at 15.8 pitch (15.5 to 16.1; +/-0.3), middle row skips the two center slots"),
    ("panel recess", "u 22.9 to 312.5 of 332, s 39 to 109", 2.0, "rectified panel face of the front photo (scaled to base_W)"),
    ("controller, DE-9, buttons, rocker", "see dimensions (fractions of the face)", 2.0, "rectified panel face: blob and edge fits; bezel 93.7 x 51.6 apparent"),
    ("liner halves", "R 95 x 280, 190 wide", 2.0, "MTI module photo and drawing (dimensioned)"),
    ("heating cavity", "85 wide x 200 long x 70 open", 5.0, "MTI drawing (85) and product page (200 heated); opening height from the module photo"),
    ("end-cap screw positions", "8 per end", 5.0, "WSU walk-around 3:50, one view, mapped through the cap's homography"),
]


def views():
    out = {}
    for k, v in VIEWS["views"].items():
        f = v["final"]; b = v["before_update"]; o = f["outline_external"]
        d = {"source": v["source"], "note": v["note"], "image_px": [v["W"], v["H"]],
             "camera": {"f_px": r1(f["f"]), "k1": f["k1"], "principal_point": [f["cx"], f["cy"]],
                        "distance_mm": r1(f["camera_distance_mm"]), "rvec": [round(x, 5) for x in f["rvec"]],
                        "tvec_mm": [r1(x) for x in f["tvec"]]},
             "iou": round(f["iou"], 4), "iou_before_update": round(b["iou"], 4),
             "outline_error": {"median_px": o["median_px"], "p90_px": o["p90_px"], "median_mm": o["median_mm"], "p90_mm": o["p90_mm"]}}
        if f.get("open_deg"):
            d["lid_angle_fitted_deg"] = r1(f["open_deg"])
        if "landmark_rms_px" in f:
            px_mm = f["f"] / f["camera_distance_mm"]
            d["landmarks"] = {"n": len(f["landmark_err_px"]), "names": sorted(f["landmark_err_px"]),
                              "rms_px_silhouette_camera": r1(f["landmark_rms_px"]),
                              "rms_mm_silhouette_camera": r1(f["landmark_rms_px"] / px_mm),
                              "rms_px_landmark_refit": r1(f["landmark_refit_rms_px"]),
                              "rms_mm_landmark_refit": r1(f["landmark_refit_rms_px"] / px_mm)}
            if "landmark_rms_px" in b:
                d["landmarks"]["rms_px_before_update"] = r1(b["landmark_rms_px"])
            if "iou_landmark_camera" in f:
                d["landmarks"]["iou_with_landmark_camera"] = round(f["iou_landmark_camera"], 4)
            if "landmark_method" in f:
                d["landmarks"]["method"] = f["landmark_method"]
        out[k] = d
    out["front"]["landmarks"]["without_outlier_R_bo_o"] = {"rms_px_silhouette_camera": 17.9, "rms_px_landmark_refit": 14.4, "rms_mm_refit": 3.0,
        "note": "R_bo_o (right bottom-front corner) sits behind the conduit and terminal-box shadow; the earlier free fit dropped it too"}
    out["close"]["landmarks"]["note"] = ("chamber bottom corners and base corners (bevel, split and cap-top edges did not fit: latch, labels, soft "
                                         "shading); the base corners are 11 to 13 mm off: this production version's panel face looks vertical, not inclined")
    out["open"]["landmarks"]["note"] = "the lower half's front face only (split and bottom corners, nearly coplanar, so the refit is low by construction)"
    out["wsu"]["landmarks"]["note"] = ("the four outer end-cap corners give 6.9 px after a landmark-only refit, but that camera's silhouette IoU is "
                                       "0.78, and the silhouette camera leaves them 59 px off: the WSU unit (2 in., 2021) has other proportions "
                                       "(its base is about as deep as the chamber, not 390), so it is a cross-version check only")
    return out


PAGE = ("MTI OTF-1200X-S product page (mtixtl.com/products/otf-1200x-s), DIMENSION tab, read 2026-12-10 through the lab "
        "Pi; as transcribed in part.yaml sources")
MOD_SIZE = "MTI heating-module drawing OTF1200_ModuleSize.jpg (cdn.shopify.com; opened 2026-12-11)"
MOD_DIM = "MTI module drawing OTF-1200X--S-dimension1.jpg, 'OTF-1200X-S Module Dimension' (cdn.shopify.com; opened 2026-12-11)"


def dimension_checks(env_o) -> list:
    """Issue 48: every dimension MTI states for this furnace (page, module drawings), checked on build("drawing")
    (closed, no tube) by cad/library/check_dimensions.py. MTI gives no tolerances: 0.05 mm. Near points follow the
    model's own parameters."""
    p, g = P0, G
    xe = p.ch_L / 2
    zb0 = g["floor"] + p.foot_h
    xl = p.liner_L / 2
    return [
        {"name": "base width (closed L)", "stated_mm": 350.0, "tol_mm": 0.05,
         "source": PAGE + " (350 x 390 x 400 mm, L x W x H, closed; the dimension photo's 350 arrow runs along the base's front edge)",
         "measure": {"plane_gap": {"normal": [1, 0, 0], "near": [[-p.base_W / 2, 100.0, -200.0], [p.base_W / 2, 100.0, -200.0]]}}},
        {"name": "base depth, lower front edge to the rear face (closed W)", "stated_mm": 390.0, "tol_mm": 0.05,
         "source": PAGE + " (390, along the base's side in the dimension photo)",
         "measure": {"bbox": {"axis": "y", "region": [-p.base_W / 2 + 5, p.base_W / 2 - 5, -400.0, 400.0, zb0, zb0 + 1.0]}}},
        {"name": "height, closed (floor to the lid top)", "stated_mm": 400.0, "tol_mm": 0.05, "source": PAGE,
         "measure": {"bbox": "z"}},
        {"name": "depth, lid open", "stated_mm": 440.0, "tol_mm": 0.05, "source": PAGE + " (350 x 440 x 560 mm, lid open)",
         "measure": {"value": r1(env_o[1])},
         "note": ("build('drawing') is closed; the value is the model's envelope with the lid at 90 deg (part.yaml derived). "
                  "Conflict: MTI's 440 x 560 put the hinge axis 5.0 behind the rear face and 2.2 above the split (fit_table); "
                  "the model draws it at the split (module rear photo), and MTI's open photo rests the lid at 104 deg")},
        {"name": "height, lid open (floor to the lid's front face)", "stated_mm": 560.0, "tol_mm": 0.05,
         "source": PAGE + " (350 x 440 x 560 mm, lid open)",
         "measure": {"value": r1(G["axis_z"] + P0.ch_D + P0.hinge_axis_back)},
         "note": "the model's casing height with the lid at 90 deg (part.yaml derived.open_envelope_90deg.H_casing); same hinge conflict as the open depth"},
        {"name": "chamber length (end-cap outer faces)", "stated_mm": 330.0, "tol_mm": 0.05, "source": MOD_SIZE + ": 330 mm",
         "measure": {"plane_gap": {"normal": [1, 0, 0], "near": [[-xe, -50.0, 60.0], [xe, -50.0, 60.0]]}}},
        {"name": "chamber depth (front to rear face)", "stated_mm": 270.0, "tol_mm": 0.05, "source": MOD_SIZE + ": 270 mm",
         "measure": {"plane_gap": {"normal": [0, 1, 0], "near": [[-xe + 15.0, g["ch_front"], 50.0], [-xe + 15.0, g["ch_rear"], 50.0]]}}},
        {"name": "chamber height (bottom to the lid top)", "stated_mm": 230.0, "tol_mm": 0.05, "source": MOD_SIZE + ": 230 mm",
         "measure": {"bbox": {"axis": "z", "region": [-xe + 5.0, -xe + 25.0, g["ch_front"] + 5.0, g["ch_rear"] - 5.0, g["ch_bot"] - 4.0, g["ch_top"] + 4.0]}},
         "note": ("Conflict: the drawing shows an older casing (labeled OTF-1200X, with the 2 in. module's 50 mm bore); the model's "
                  "223.0 +/- 3 is the four-view photo fit of the current 1 in. unit (fit_table, ch_H), which with the base's 162.1 "
                  "and the 14.9 gap gives the page's 400 closed height")},
        {"name": "end-cap bore (I.D)", "stated_mm": 50.0, "tol_mm": 0.05,
         "source": MOD_SIZE + ": I.D 50 mm (the 2 in. module; the 1 in. module's bore is not drawn)",
         "measure": {"cyl_d": {"near": [xe - 15.0, 0.0, p.endcap_bore_d / 2], "axis": [1, 0, 0]}}},
        {"name": "liner length", "stated_mm": 280.0, "tol_mm": 0.05, "source": MOD_DIM + ": 280mm",
         "measure": {"plane_gap": {"normal": [1, 0, 0], "near": [[-xl, 0.0, -60.0], [xl, 0.0, -60.0]]}}},
        {"name": "liner width (each half; rounded outer profile)", "stated_mm": 190.0, "tol_mm": 0.05, "source": MOD_DIM + ": 190mm",
         "measure": {"cyl_d": {"near": [0.0, 0.0, -p.liner_half_h], "axis": [1, 0, 0]}}},
        {"name": "liner half height", "stated_mm": 95.0, "tol_mm": 0.05,
         "source": "MTI module photo KSL1100XSfinal_dimen.jpg (module page): each half 95 tall; as transcribed in part.yaml sources",
         "measure": {"bbox": {"axis": "z", "region": [-xl + 1.0, xl - 1.0, -p.liner_D / 2 + 1.0, p.liner_D / 2 - 1.0, -100.0, 0.0]}}},
        {"name": "heating cavity width", "stated_mm": 85.0, "tol_mm": 0.05, "source": MOD_DIM + ": 85mm",
         "measure": {"plane_gap": {"normal": [0, 1, 0], "near": [[0.0, -p.cavity_w / 2, -20.0], [0.0, p.cavity_w / 2, -20.0]]}}},
        {"name": "tube channel through the liner ends", "stated_mm": 25.0, "tol_mm": 0.05, "source": MOD_DIM + ": 25mm",
         "measure": {"cyl_d": {"near": [xl - 20.0, 0.0, -p.liner_channel_d / 2], "axis": [1, 0, 0]}},
         "note": "issue 48: was drawn 26 (25 + an agent-added clearance); now the drawing's 25, a zero-clearance fit on the 25.0 tube (MTI's tube tolerance is +/-0.5)"},
        {"name": "heated zone (cavity length)", "stated_mm": 200.0, "tol_mm": 0.05,
         "source": "MTI OTF-1200X-S product page: heating zone 8 in. (200 mm), single zone; as transcribed in part.yaml sources",
         "measure": {"plane_gap": {"normal": [1, 0, 0], "near": [[-p.heated_L / 2, -30.0, -20.0], [p.heated_L / 2, -30.0, -20.0]]}},
         "note": "the heated length is drawn as the liner cavity's length; MTI's 8 in. is 203.2, its metric 200 is used"},
        {"name": "shipped tube outside diameter", "stated_mm": 25.0, "tol_mm": 0.05,
         "source": "MTI OTF-1200X-S product page: 1 in. option, 25 mm OD x 20.5 mm ID x 450 mm L quartz tube; as transcribed in part.yaml sources",
         "measure": {"value": p.tube_od},
         "note": "build('drawing') leaves the tube out (include_tube=False); cad/library/mti/TQ25D1000 measures the same section"},
        {"name": "shipped tube inside diameter", "stated_mm": 20.5, "tol_mm": 0.05,
         "source": "MTI OTF-1200X-S product page: 25 mm OD x 20.5 mm ID x 450 mm L; as transcribed in part.yaml sources",
         "measure": {"value": p.tube_id}},
        {"name": "shipped tube length", "stated_mm": 450.0, "tol_mm": 0.05,
         "source": "MTI OTF-1200X-S product page: 25 mm OD x 20.5 mm ID x 450 mm L; as transcribed in part.yaml sources",
         "measure": {"value": p.tube_L}},
    ]


HEADER = """# MTI OTF-1200X-S compact split tube furnace, 1 in. tube option, 110 V (SKU OTF1200XS25V110). Units: mm.
# A reconstruction: MTI publishes no CAD for this furnace. Generated by fit/make_part_yaml.py from build.py and
# fit/views.json (2026-12-10, "Reconstruction 1 of 10"); edit those, not this file. Frame: origin on the tube
# axis at the center of the heated zone; +X along the tube (left to right seen from the control panel); +Y front
# (control panel, -Y) to rear (hinges, +Y); +Z up; the feet stand on z = -%.1f.
""" % G["axis_z"]


def main():
    d = B.datums(P0)
    env_c = B.envelope(0.0, P0)
    env_o = B.envelope(90.0, P0)
    doc = {}
    doc["vendor"] = "MTI Corporation"
    doc["manufacturer"] = "MTI Corporation"
    doc["part_number"] = "OTF-1200X-S"
    doc["sku"] = "OTF1200XS25V110"
    doc["bom_line"] = "design/growth/bom.csv G1 (qty 1); the TQ25D1000 tube is G2 (cad/library/mti/TQ25D1000)"
    doc["link"] = "https://mtixtl.com/products/otf-1200x-s?variant=44631001071864"
    doc["page_title"] = "Compact Split Tube Furnace (1200C) with 1\" or 2\" Quartz Tube & Vacuum Flanges - OTF-1200X-S"
    doc["read"] = "2026-12-10 (store JSON and images through the lab Pi's tunnel; MTI's site blocks the runner)"
    doc["frame"] = ("Origin on the tube axis at the center of the heated zone; +X along the tube, left to right seen from the "
                    "control panel; +Y from the front (control panel) to the rear (hinges); +Z up; the feet stand on z = -%.1f." % G["axis_z"])
    doc["cad_source"] = {
        "vendor_cad": "none (product, heating-module and accessory pages and MTI's downloads have no STEP or IGES; checked 2026-12-10)",
        "method": ("reconstruction: MTI's dimensioned drawings and page dimensions first; then a sub-pixel corner fit and plane "
                   "rectifications of MTI's 5712 px front photo (chamber, bevel, end caps, vents, panel); structure from motion "
                   "and VGGT on a 1080p walk-around of a real OTF-1200X-S (WSU) for intrinsics, end caps, screws and the lid; "
                   "MTI's module photo and drawing for the liner; MTI's FL25 drawings for the flanges; then a four-view silhouette "
                   "validation (SAM 2 masks, pose fits) that corrected the chamber height and base width"),
        "terms": "own reconstruction under the repo's license; no vendor file, photo or video frame is committed",
        "run_log": "RECONSTRUCTION.md (this folder); scripts and our measurements in fit/",
    }
    doc["sources"] = [
        {"url": "https://mtixtl.com/products/otf-1200x-s", "gives": "page dimensions 350 x 390 x 400 closed, 350 x 440 x 560 open; heated zone 200, uniform 60 at 600 C; 1 in. tube 25 x 20.5 x 450; 120 VAC 20 A 1.2 kW; options", "confidence": "high"},
        {"url": "https://cdn.shopify.com/s/files/1/0638/4664/6008/files/OTF1200XS25_5135aca2-2dc2-4628-8dbf-d09ee8130483.png?v=1782776188", "gives": "front photo of the 1 in. 110 V model, 5712 x 3808 (sha256 124dfd76): corners, bevel, end caps, vents, panel, labels, terminal box, conduit, E-stop; validation view 'front'", "confidence": "high"},
        {"url": "https://cdn.shopify.com/s/files/1/0638/4664/6008/files/OTF-1200X-S_dim_close_1.jpg?v=1757570343", "gives": "dimension tab, closed (350 arrow along the base's front edge, 390 along its side); another panel variant; validation view 'close'", "confidence": "high"},
        {"url": "https://cdn.shopify.com/s/files/1/0638/4664/6008/files/OTF-1200X-S_dim_open_1_ee6c4d02-588d-4c59-acbb-fad0e1677126.jpg?v=1757570343", "gives": "dimension tab, lid open (440 x 560): split plates, liner, hinges, lid rest angle; validation view 'open'", "confidence": "high"},
        {"url": "https://cdn.shopify.com/s/files/1/0638/4664/6008/files/OTF1200_ModuleSize.jpg?v=1706131697", "gives": "heating-module drawing: 330 x 270 chamber, I.D 50 mm end-cap bore (2 in. module), 230 tall (older casing)", "confidence": "high"},
        {"url": "https://cdn.shopify.com/s/files/1/0638/4664/6008/files/OTF-1200X--S-dimension1.jpg", "gives": "module drawing: liner 280 x 190, cavity 85, 25 mm channel for the 1 in. option", "confidence": "high"},
        {"url": "https://mtixtl.com/products/otf-1200x-s-module (image KSL1100XSfinal_dimen.jpg)", "gives": "liner halves 280 x 190 x 95 each, rounded outer profile, cavity, coil grooves", "confidence": "high"},
        {"url": "https://cdn.shopify.com/s/files/1/0638/4664/6008/files/OTF1200_ModuleB.jpg?ts=129549967951462500", "gives": "module rear: two butt hinges with 4 screws each, power inlet, vents", "confidence": "medium"},
        {"url": "https://mtixtl.com/products/fl-25", "gives": "FL25 flange pair, two drawings (cad/library/mti/FL25)", "confidence": "high"},
        {"url": "https://www.mse.ucr.edu/media/466/download", "gives": "MTI manual for the OTF-1200X-S50-LVT (same family): net weight 18 kg, tube and flange installation, gas and pressure warnings", "confidence": "medium"},
        {"url": "MTI howto-tube.pdf (linked from the product page)", "gives": "thermal blocks always at both ends of the chamber", "confidence": "medium"},
    ]
    doc["videos"] = [
        {"url": "https://www.youtube.com/watch?v=XrDaBlwhtCU", "what": "WSU lab walk-around of a real OTF-1200X-S (2 in. tube, 2021 build), 1080p handheld", "used": "0:20 to 1:06 lid open and resting without a strut; 3:50 (t = 230 s) end cap, screws, validation view 'wsu'; 154 frames at 2 fps for SfM (f = 1917.1 px, k1 = 0.0432, 1.21 px; 27,641 points) and VGGT-1B (f 1855 to 1925); 4:10 to 6:50 controller close-ups (telephoto, f about 3700 to 4400)"},
        {"url": "https://www.youtube.com/watch?v=Uo0_dhBIlvo", "what": "MTI product video", "used": "0:13 to 0:17 lid swing on the rear hinges after the latch; 0:30 to 0:50 panel"},
        {"url": "https://www.youtube.com/watch?v=5dPC63Se7fQ", "what": "end cap and flange (720p)", "used": "flange collar on the tube end, end-cap bore"},
        {"url": "https://www.youtube.com/watch?v=r3pVeXJMQyE", "what": "open split chamber", "used": "0:55 to 1:15 liner halves, channel, coils in grooves"},
        {"url": "https://www.youtube.com/watch?v=FY7RXo9pbNg", "what": "MTI tube-block animation", "used": "0:32 to 0:51 block placement at both ends"},
        {"url": "https://www.youtube.com/watch?v=0cgj1_bho5E", "what": "larger OTF-1200X", "used": "7:22 to 8:36 controller keys and their functions"},
    ]
    doc["intrinsics"] = {
        "wsu_walkaround_1080p": {"model": "SIMPLE_RADIAL, principal point at the center", "f_px": 1917.1, "k1": 0.0432, "method": "pycolmap SfM, 154 of 154 frames, 27,641 points, 1.21 px reprojection; second model with lid-open frames 209 of 211 frames, f 1909.1, k1 0.0359, 1.30 px", "cross_check": "VGGT-1B on 20 frames: f 1855 to 1925 (within 1.4 % of SfM's median)"},
        "wsu_telephoto_closeups": {"f_px": "about 3700 to 4425", "method": "SfM (4424.8) and VGGT (about 3700); weak because the panel is planar"},
        "mti_front_5712": {"f_px": r1(VIEWS["views"]["front"]["final"]["f"]), "k1": 0.0, "method": "silhouette pose fit with f free (landmark-only refit 4922; earlier free-shape fits 3955 to 5800 by subset); camera 1.02 m away (the top-rear edge 1488 px against the top-front 1904 px)"},
        "mti_dim_close_2400": {"f_px": r1(VIEWS["views"]["close"]["final"]["f"]), "method": "silhouette pose fit with f free from a look-at grid start"},
        "mti_dim_open_2400": {"f_px": r1(VIEWS["views"]["open"]["final"]["f"]), "method": "silhouette pose fit with f and the lid angle free"},
    }
    doc["fit_table"] = [{"dimension": a, "value": b, "uncertainty": f"+/-{c}", "method": m} for a, b, c, m in FIT_TABLE]
    doc["validation_views"] = views()
    doc["validation_method"] = VIEWS["method"] + " " + VIEWS["outline_method"] + "."
    doc["dimensions"] = dimensions()
    doc["derived"] = {
        "tube_axis_above_floor": {"value": r1(G["axis_z"]), "uncertainty": "+/-3"},
        "chamber_z_range": [r1(G["ch_bot"]), r1(G["ch_top"])],
        "closed_envelope_all": {"L": r1(env_c[0]), "W": r1(env_c[1]), "H": r1(env_c[2]), "note": "L includes the thermocouple connector (-X) and the terminal box and conduit loop (+X); MTI's 350 is the base"},
        "open_envelope_90deg": {"W": r1(env_o[1]), "H_with_latch_lever": r1(env_o[2]), "H_casing": r1(G["axis_z"] + P0.ch_D + P0.hinge_axis_back)},
    }
    doc["datums"] = {k: (list(v) if isinstance(v, tuple) else v) for k, v in d.items()}
    doc["features"] = [   # per-feature provenance and confidence
        {"feature": "split chamber, bevel, end caps", "source": "front photo corner fit and validation; module drawing 330 x 270", "confidence": "high (L, D, cap, bevel); medium-high (H)"},
        {"feature": "hinges (two butt hinges at x = +/-80) and axis", "source": "module rear photo; axis from MTI's open and closed dimensions; lid rest 104 deg from the open photo", "confidence": "medium"},
        {"feature": "no gas spring or strut", "source": "WSU 0:20 to 1:06 (lid stays open on its own), MTI open photo (only the hinges)", "confidence": "high"},
        {"feature": "draw latch", "source": "front and open photos (size from the fitted scale)", "confidence": "medium"},
        {"feature": "liner halves, cavity, channel", "source": "MTI module photo and drawing", "confidence": "high (envelope); medium-low (cavity depth)"},
        {"feature": "coils (4 per half) in grooves", "source": "module photo, WSU open-lid frames, r3pVeXJMQyE", "confidence": "medium (count, layout); low (size)"},
        {"feature": "thermal blocks", "source": "MTI page and howto-tube.pdf; size agent-proposed", "confidence": "low"},
        {"feature": "vent slots on the lid", "source": "rectified top face", "confidence": "high"},
        {"feature": "split plates (slotted stainless)", "source": "MTI open photo", "confidence": "medium"},
        {"feature": "end-cap screws, 8 per end", "source": "WSU 3:50", "confidence": "low"},
        {"feature": "front labels (DANGER, WARNING/CAUTION, MTI plate, OTF-1200X letters)", "source": "front photo at the fitted scale", "confidence": "medium"},
        {"feature": "control panel: recess, 96 x 48 controller with PV/SV and four keys, DE-9, Heating Off, Heating Ready, Power Indicator, rocker, legends", "source": "rectified panel face; WSU close-ups and 0cgj1_bho5E for the keys", "confidence": "high (positions); medium (sizes)"},
        {"feature": "base: inclined panel face, top plate with lip, feet, rear vents, IEC inlet", "source": "front photo fit; module rear photo", "confidence": "medium (base); low (feet, inlet)"},
        {"feature": "terminal box, conduit, E-stop (+X)", "source": "front photo, one view", "confidence": "low"},
        {"feature": "thermocouple connector on the -X lid cap", "source": "dimension photos (yellow connector)", "confidence": "medium"},
        {"feature": "FL25 flange pair with gauge and valves", "source": "cad/library/mti/FL25 (MTI drawings)", "confidence": "high (flanges); low (accessories)"},
    ]
    doc["pinned_down"] = [
        "Chamber 330 x 270 (drawing), 223 +/- 3 tall with the split 105.5 +/- 2 above its bottom (four-view validation); end caps 35.8 +/- 0.9; bevel 21 +/- 1.5.",
        "Base 350 x 390 footprint (MTI's arrows; the front photo agrees within 2 mm); closed height 400; open 440 x 560 reproduced (442.7, 557.5 to the casing).",
        "No gas spring: the lid rests open (90 to 104 deg) on two rear butt hinges and a stop; its sweep reaches 573.9 mm above the floor.",
        "Vent pattern (28 slots), panel layout, label positions, liner envelope and cavity width, heated and uniform zones.",
        "Silhouettes: IoU 0.972 on MTI's front photo (median outline error 0.8 mm), 0.945 and 0.927 on MTI's dimension photos, 0.922 on the older WSU unit.",
    ]
    doc["still_guessed"] = [
        "Tube-axis height 282.5 +/- 3: measure on arrival (the growth module's shims allow +/-4.5).",
        "The 1 in. module's end-cap bore (50 is the 2 in. drawing) and the cavity's opening height.",
        "Coil size and count per half, thermal-block length, sheet-metal gauge and the air gap inside the casing.",
        "Foot height and position, rear vents, power inlet, terminal box, conduit routing and E-stop (single view, low).",
        "End-cap screw positions (one view of an older unit, +/-5 mm).",
        "Which panel the delivered unit has: MTI's photos show two production versions (three pilot devices with an E-stop and terminal box, or two buttons without them); the model follows the 1 in. SKU's photo.",
    ]
    doc["not_faithful"] = [
        "No vendor CAD; dimensions not on MTI's drawings come from photos and one walk-around video.",
        "Corrugated conduit drawn smooth; controller and switches are generic shapes at the measured positions.",
        "Liner, coils and blocks are simplified solids (no steel can, no helix).",
        "The WSU unit's seam rises toward the rear (z/H 0.443 at the front, 0.563 at the rear); not modeled (current unit not checked).",
    ]
    photo = ("MTI front photo (sources, 5712 x 3808, sha256 124dfd76) at its fitted scale (5.64 px/mm): "
             "https://cdn.shopify.com/s/files/1/0638/4664/6008/files/OTF1200XS25_5135aca2-2dc2-4628-8dbf-d09ee8130483.png?v=1782776188")
    doc["reconstruction"] = [   # makers' markings, drawn only with build(markings=True); positions in each label's frame (mm from its bottom-left)
        {"feature": "DANGER label art (markings=True): black header band, white-rimmed red oval, white DANGER, four black lines (English, French)",
         "value_mm": "on the 81 x 46 label at x -128 to -47, z -48 to -2 (front face y = -135.3): band v 30.4 to 46; oval 40.5 x 10.9 at (40.15, 38.25), rim 0.6; DANGER cap 6.6, 32.8 wide; lines cap 2.9, baselines v 23.0, 17.0, 8.7, 2.7 from u 4.3; printed 0.02 thick",
         "source": photo, "confidence": "medium (layout +/-0.5); fonts are free stand-ins (Liberation Sans Bold, DejaVu Sans Condensed Bold)"},
        {"feature": "WARNING / CAUTION label art (markings=True): two framed panels, blue mandatory-action disc with a reader, red warning triangle, small header triangles, English and French text",
         "value_mm": "on the 91 x 60 label at x 31 to 122, z -64 to -4: panels u 2.1 to 90.0, v 30.9 to 57.4 and 1.9 to 27.4, icon column to u 30.4; disc r 11.0 at (16.3, 44.6); triangle 17.6 x 15.0 from (15.2, 8.0); headers cap 1.75 to 2.2, body cap 1.3 to 1.5 at the photo's baselines",
         "source": photo, "confidence": "medium (layout); low (pictogram drawn simplified, wording at this size)"},
        {"feature": "MTI badge on the lid plate (markings=True): three light hexagons with M, T, I; KJ GROUP tab; white MTI CORPORATION and www.mtixtl.com",
         "value_mm": "on the 79 x 17 plate at x -113 to -34, z 65 to 82: hexagons circumradius 3.9 at (6.9, 13.0), (3.7, 6.4), (11.2, 6.4), letters cap 3.2; tab u 0.4 to 15.1, v 0 to 2.4; MTI CORPORATION cap 3.3, 61.3 wide from u 17.3 (baseline 8.6); www.mtixtl.com cap 3.0, 52.3 wide from u 22.0 (baseline 3.3)",
         "source": photo, "confidence": "medium"},
        {"feature": "OTF-1200X letters on the lid (markings=True, in place of the plain letter box): chrome italic capitals on a black base",
         "value_mm": "cap 8.9, 86 wide, slant 15 deg, centered on x 37 to 123, z 17 to 30; letters 1.0 proud, base 0.6 wider and 0.6 proud",
         "source": photo, "confidence": "medium (size, position); low (relief heights; Liberation Sans Bold stretched 1.32x stands in for MTI's extended italic)"},
    ]
    doc["checks"] = {
        "interference": "python build.py --check: exact OpenCascade booleans over every pair closed, then the lid group against everything else at 15 to 104 deg (fitted rest angle) with the 450 mm tube, blocks and FL25 pair in place: none (pass, 2026-12-10)",
        "growth_model": "design/growth/cad/model.py run with the final part (--out /tmp, 2026-12-10 17:40 UTC): every furnace check passes (tube in the 26 mm channel, seal 100 mm from the cap, feet on 4.80 mm shims in a 0 to 9 mm range, platform 338 x 378 in the 349 x 610 offcut); its all-pairs interference check fails on 9 pairs, none a furnace part (cell_cross, HeatWave stage, gate valve, top port: other runs' parts)",
        "envelope": "python build.py prints the closed and 90 deg envelopes",
    }
    doc["fidelity"] = {"dimension_checks": dimension_checks(env_o)}
    doc["findings_for_integration"] = [
        "Chamber taller (223.0, was 216.4) and base wider (350, was 340 in this run's S4 model, 347.7 before); the tube axis is unchanged within 0.3 mm (282.5). The growth model was re-run with the final part (2026-12-10 17:40 UTC): all furnace checks pass (platform 338 x 378 in the 349 x 610 offcut, shims 4.80 mm); re-render the integrated assembly.",
        "IF-19 (lid sweep): update 571 high x 442 deep to the swept envelope: 573.9 mm above the floor during the swing (at 70.5 deg) and, at rest (90 to 104 deg, no gas spring), 442.7 to 500.5 mm from the base's front edge, reaching up to 110.5 mm behind the base's rear (y = 315.5 in this frame). Leave at least that behind the furnace; robot paths stay out, or the lid opens only in the service state (REQ-930). Measure the rest angle on arrival.",
        "Tube supports: keep the growth module's +/-4.5 mm shim range (axis 282.5 +/- 3) and measure the axis on arrival.",
        "FL25 pair (spares): seals 25 to 26 mm OD; MTI does not endorse flammable gas with these flanges; the growth module keeps its own seals.",
        "REQ-302 and RISK-310 (unchanged by this run): heated length 200 mm confirmed; with the TQ25D1000 (20.5 ID) at 1200 sccm the residence is 0.88 s at 750 C and 0.71 s at 1000 C, below REQ-302's 1 s, and MTI limits the tube to < 200 sccm.",
        "Safety: MTI's manual and the DANGER label: no flammable or explosive materials in the furnace; the H2 and C2H4 recipe needs the design-for-x review to state how the sealed tube, gas detection, purge and exhaust make it acceptable; cite these in the hazard register.",
        "Power: 120 VAC, 20 A, 50/60 Hz, single phase, 1.2 kW: a dedicated 20 A circuit; DE-9 RS-232 on the panel for the controller (MTS01 software) in the control BOM.",
        "Cooling: keep the 14.9 mm gap between the chamber and the base's top plate and the rear vents clear.",
        "BOM: G1 as is; FL25 ships with G1 (no separate line; spares here). FL25 seals 25 to 26 mm OD: the shipped 450 mm tube (25 OD) fits, and TQ25D1000 (G2, 25 +/- 0.5) fits only from 25.0 up, so the growth module keeps its own seal sized for 24.5 to 25.5.",
    ]
    doc["video"] = {"url": "https://www.youtube.com/watch?v=x97QjOqGftY", "id": "x97QjOqGftY", "privacy": "unlisted (preliminary)",
                    "what": "one turn closed with the 450 mm tube, blocks and FL25 pair; lid opening and closing; sections at x = 0 and y = 0",
                    "rendered_from": "build.py turntable() after the S5 update (ch_H 223.0, base_W 350)",
                    "superseded": "https://www.youtube.com/watch?v=GMMlsgx45PM (previous model)",
                    "playlist": "Autonomous CNT growth instrument: design progression (add by hand; the upload token cannot edit playlists)"}
    doc["build"] = {"script": "build.py",
                    "function": "build(source='auto', open_deg=0.0, include_tube=False, markings=False) -> (cadquery.Workplane, 'drawing'); assembly(open_deg, include_tube, flanges_on, markings); build_parts(open_deg, include_tube, flanges_on, markings) -> named parts with colors and groups (markings=True adds the label art, MTI's badge and the OTF-1200X letters); DATUMS / datums(); check_interference(); render(); turntable()",
                    "requires": "CadQuery 2.8 on Python 3.12 (see the cad-and-visualization skill)",
                    "render": "render.png (five views: closed with tube and flanges, open 90 deg, panel, two sections)"}
    text = HEADER + "\n"
    for k, v in doc.items():
        if k == "fidelity":   # one flow mapping per check, as the hand-written part.yaml files have them
            text += f"{k}:\n"
            for kk, vv in v.items():
                text += f"  {kk}:\n" + "".join(f"    - {flow(item)}\n" for item in vv)
        elif k in ("dimensions", "datums", "validation_views", "derived", "intrinsics", "cad_source", "checks", "video", "build"):
            text += f"{k}:\n"
            for kk, vv in v.items():
                text += f"  {kk}: {flow(vv) if isinstance(vv, (dict, list)) else flow(vv)}\n"
        elif isinstance(v, list):
            text += f"{k}:\n"
            for item in v:
                text += f"  - {flow(item)}\n"
        else:
            text += f"{k}: {flow(v)}\n"
        text += "\n" if isinstance(v, (dict, list)) else ""
    yaml.safe_load(text)
    (PART / "part.yaml").write_text(text)
    print("wrote", PART / "part.yaml", len(text.splitlines()), "lines")


if __name__ == "__main__":
    main()
