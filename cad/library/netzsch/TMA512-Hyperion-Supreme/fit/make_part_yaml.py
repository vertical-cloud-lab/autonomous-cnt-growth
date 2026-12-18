"""Assemble part.yaml for the TMA 512 reconstruction from the fit outputs (no hand-copied numbers).

Run: python fit/make_part_yaml.py  (writes part.yaml; rerun after fit.py, silhouette.py or any fit/v9_*.py)
"""
import json
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import geom  # noqa: E402
import build  # noqa: E402

fit = json.loads((HERE / "fit/fit_result.json").read_text())
sil = json.loads((HERE / "fit/silhouette.json").read_text())
v9 = json.loads((HERE / "fit/v9_hoist.json").read_text())
sfm = json.loads((HERE / "fit/sfm_check.json").read_text())
lift = json.loads((HERE / "fit/lift_track.json").read_text())
v9s = json.loads((HERE / "fit/v9_silhouette.json").read_text())
v9f = json.loads((HERE / "fit/v9_furnace.json").read_text())
h2b = json.loads((HERE / "fit/v2_h2box.json").read_text())
v7p = json.loads((HERE / "fit/v7_port.json").read_text())
caps = json.loads((HERE / "fit/caps_video.json").read_text())
lm = yaml.safe_load((HERE / "fit/landmarks.yaml").read_text())
p = geom.P()

# param -> (feature, what, class, kind) ; class: envelope | mating | visible ; kind: size | position
META = {
    "W": ("body", "body width (published 600; fitted free as a check)", "envelope", "size"),
    "D": ("body", "body depth (published 600; fitted free as a check)", "envelope", "size"),
    "h_foot": ("feet", "bench to the plinth's underside", "envelope", "size"),
    "z_plinth_top": ("plinth", "top of the dark plinth band", "visible", "position"),
    "Hb": ("body", "deck front edge (top of the front face)", "envelope", "size"),
    "deck_drop_back": ("body", "top cover's back edge below its front edge", "visible", "position"),
    "plinth_inset": ("plinth", "plinth set back from the body faces", "visible", "size"),
    "bar_h": ("light bar", "LED light bar height", "visible", "size"),
    "foot_dx": ("feet", "foot inset from the side faces", "mating", "position"),
    "foot_dy": ("feet", "foot inset from the front and back faces", "mating", "position"),
    "bz_w_top": ("bezel", "bezel width at its top", "visible", "size"),
    "bz_w_bot": ("bezel", "bezel width at its bottom", "visible", "size"),
    "bz_z_top": ("bezel", "bezel top", "visible", "position"),
    "bz_z_bot": ("bezel", "bezel bottom", "visible", "position"),
    "bz_prot": ("bezel", "bezel face in front of the panels", "visible", "size"),
    "scr_w": ("screen", "screen window width", "visible", "size"),
    "scr_h": ("screen", "screen window height", "visible", "size"),
    "scr_z_top": ("screen", "screen window top", "visible", "position"),
    "scr_tilt": ("screen", "screen lean-back angle (deg)", "visible", "angle"),
    "scr_recess": ("screen", "screen bottom edge behind the bezel face", "visible", "size"),
    "xs": ("measuring position", "active furnace housing axis x", "mating", "position"),
    "ys": ("measuring position", "active furnace housing axis y (behind the front face)", "mating", "position"),
    "mh_d": ("measuring head", "measuring head diameter", "visible", "size"),
    "mh_dx": ("measuring position", "sample (bore) axis right of the housing axis", "mating", "position"),
    "f_d_ring": ("SiC furnace", "white ring diameter", "visible", "size"),
    "f_d_band": ("SiC furnace", "dark band diameter", "visible", "size"),
    "f_z_bot": ("SiC furnace", "underside, closed", "mating", "position"),
    "f_h_ring_bot": ("SiC furnace", "lower ring height", "visible", "size"),
    "f_h_band": ("SiC furnace", "band height", "visible", "size"),
    "f_h_ring_top": ("SiC furnace", "upper ring height", "visible", "size"),
    "sic_cap_d": ("SiC furnace", "finned cap diameter", "visible", "size"),
    "sic_cap_h": ("SiC furnace", "finned cap height incl. lid", "envelope", "size"),
    "sic_cap_dx": ("SiC furnace", "cap axis right of the housing axis", "visible", "position"),
    "f2_dx": ("steel furnace", "parked axis, x from the active axis", "mating", "position"),
    "f2_dy": ("steel furnace", "parked axis, y from the active axis", "mating", "position"),
    "f2_d_ring": ("steel furnace", "white ring diameter", "visible", "size"),
    "f2_d_band": ("steel furnace", "dark band diameter", "visible", "size"),
    "f2_z_bot": ("steel furnace", "underside, parked", "visible", "position"),
    "f2_h_ring_bot": ("steel furnace", "lower ring height", "visible", "size"),
    "f2_h_band": ("steel furnace", "band height", "visible", "size"),
    "f2_h_ring_top": ("steel furnace", "upper ring height", "visible", "size"),
    "col_dx": ("H2Secure column", "column x from the active axis", "visible", "position"),
    "col_dy": ("H2Secure column", "column y from the active axis", "visible", "position"),
    "col_d": ("H2Secure column", "column diameter", "visible", "size"),
    "tw_dx": ("hoist tower", "tower center x from the active axis", "mating", "position"),
    "tw_dy": ("hoist tower", "tower center y from the active axis", "mating", "position"),
    "tw_w": ("hoist tower", "tower width (x)", "mating", "size"),
    "tw_d": ("hoist tower", "tower depth (y)", "mating", "size"),
    "tw_h_above_deck": ("hoist tower", "cap top above the deck", "envelope", "size"),
    "tw_cap_t": ("hoist tower", "dark cap thickness", "visible", "size"),
    "tb_h": ("hoist tower", "dark base block height", "visible", "size"),
    "tb_ext": ("hoist tower", "base block's extension to the right", "visible", "size"),
    "arm_dy0": ("hoist tower (Select)", "arm front end from the sample axis", "visible", "position"),
    "sel_dh": ("SiC furnace (Select)", "Select's lower ring reaches lower by", "visible", "position"),
    "gd_d": ("guard", "wire guard diameter", "visible", "size"),
    "gd_z": ("guard", "wire guard top", "visible", "position"),
    "kf_y": ("KF port", "KF port y on the left side", "mating", "position"),
    "kf_z": ("KF port", "KF port height", "mating", "position"),
    "kf_d": ("KF port", "clamp ring diameter", "mating", "size"),
    "seam_z0": ("body", "upper panel joint", "visible", "position"),
    "seam_z1": ("body", "lower panel joint", "visible", "position"),
}
TARGET = {"envelope": 1.0, "mating": 1.0, "visible": 2.0}


def rel_pct(name, val, sd, kind):
    if kind == "angle":
        return None
    ref = abs(val) if kind == "size" else 600.0
    return round(100 * sd / ref, 2) if ref else None


dims = {}
for name, rec in fit["params"].items():
    feat, what, cls, kind = META[name]
    ratio = rec["sd"] / rec["prior_sd"]
    conf = "high" if ratio < 0.2 else "medium" if ratio < 0.5 else "low (prior-dominated)"
    sys_cam = abs(sfm["shift"].get(name, 0.0))
    total = round((rec["sd"] ** 2 + sys_cam ** 2) ** 0.5, 2)
    r = rel_pct(name, rec["value"], total, kind)
    model_val = geom.P().__dict__.get(name) if name not in ("seam_z0", "seam_z1") else p.seam_z[int(name[-1])]
    entry = {"feature": feat, "what": what, "value": round(float(model_val), 1), "sd_fit": rec["sd"],
             "sys_camera": round(sys_cam, 2), "sd": total,
             "prior": [rec["prior_center"], rec["prior_sd"]], "sd_over_prior": round(ratio, 2),
             "class": cls, "rel_sd_pct": r, "confidence": conf}
    if r is not None:
        entry["meets_target"] = bool(r <= TARGET[cls])
    if name in ("W", "D"):
        entry["value"] = 600.0
        entry["fitted_free"] = rec["value"]
        entry["note"] = "the model uses the published 600 mm exactly; the free fit agrees within its sd"
        entry["confidence"] = "published (S3), matched exactly"
        entry["fit_check"] = {"value": rec["value"], "sd": total}
        entry["sd"] = 0.0
        entry["rel_sd_pct"] = 0.0
        entry["meets_target"] = True
    dims[name] = entry

h = v9["hoist_travel"]; c = v9["lift_column"]; sa = v9["swivel_axis"]
dims["hoist_travel"] = {"feature": "hoist", "what": "furnace lift, raised minus closed underside", "value": h["value"],
                        "sd": h["sd"], "class": "envelope", "rel_sd_pct": round(100 * h["sd"] / h["value"], 2),
                        "confidence": "medium: the lift at which the carrier is turned (one frame)",
                        "source": "S5 0:09, fit/v9_hoist.py",
                        "full_travel_at_least": {"value": lift["lift_at_end_mm"]["value"], "sd": lift["lift_at_end_mm"]["sd"],
                                                 "source": "S5 13:47.9-13:56.3: the head rises at %.1f mm/s until the shot "
                                                           "ends (fit/lift_track.json)" % lift["lift_rate_mm_s"]},
                        "planning_value": {"value": p.travel_plan, "source": "S4: the TMA 402 opens 650 -> 900 mm"},
                        "meets_target": bool(100 * h["sd"] / h["value"] <= TARGET["envelope"])}
dims["lc_d"] = {"feature": "hoist", "what": "lift column diameter", "value": c["d"], "sd": c["d_sd"], "class": "visible",
                "rel_sd_pct": round(100 * c["d_sd"] / c["d"], 1), "meets_target": bool(100 * c["d_sd"] / c["d"] <= TARGET["visible"]),
                "confidence": "medium", "source": "S5 0:09"}
for name, what, sd, cls in [("sh_d", "sample holder tube, outer diameter", 1.5, "visible"),
                            ("sh_below_raised", "holder rim below the raised furnace's underside", 3.0, "mating"),
                            ("stub_d", "stainless neck under each furnace's bore, diameter", 1.0, "visible"),
                            ("stub_h", "that neck's length below the lower ring", 1.0, "visible")]:
    val = float(getattr(p, name))
    r = round(100 * sd / val, 1)
    dims[name] = {"feature": "sample_holder" if name.startswith("sh") else "furnace_necks", "what": what,
                  "value": val, "sd": sd, "class": cls, "rel_sd_pct": r, "meets_target": bool(r <= TARGET[cls]),
                  "confidence": "medium (one frame, scale from the furnace ring)", "source": "S5 7:50"}
for name, key, sub, cls in [("h2b_w", "W", "controller", "envelope"), ("h2b_d", "D", "controller", "envelope"),
                            ("h2b_h", "H_housing", "controller", "envelope"), ("zx_w", "W", "sensor", "visible"),
                            ("zx_d", "D", "sensor", "visible"), ("zx_h", "H", "sensor", "visible")]:
    rec = h2b[sub][key]
    r = round(100 * rec["sd"] / rec["value"], 1)
    dims[name] = {"feature": "h2secure_box", "what": ("H2Secure controller " if sub == "controller" else "ZIROX sensor box ")
                  + {"W": "width", "D": "depth", "H_housing": "housing height", "H": "height"}[key],
                  "value": rec["value"], "sd": rec["sd"], "class": cls, "rel_sd_pct": r, "meets_target": bool(r <= TARGET[cls]),
                  "confidence": "medium (one render, V2's fitted camera; its scale error is not propagated)",
                  "source": "S1 p.9, fit/v2_h2box.py"}
cc = caps["combined"]
for name, key, what in [("vid_cap1_d", "sic_cap_d", "SiC furnace's cap diameter"),
                        ("vid_cap1_h", "sic_cap_h", "SiC furnace's cap height, without the knob"),
                        ("vid_cap2_d", "second_cap_d", "second housing's cap diameter"),
                        ("vid_cap2_h", "second_cap_h", "second housing's cap height")]:
    rec = cc[key]
    r = round(100 * rec["sd"] / rec["value"], 1)
    dims[name] = {"feature": "furnace_caps_video_unit", "what": what + " (unit in the videos)", "value": rec["value"],
                  "sd": rec["sd"], "class": "visible", "rel_sd_pct": r, "meets_target": bool(r <= TARGET["visible"]),
                  "confidence": "medium" if name.startswith("vid_cap1") else "low (one far frame)",
                  "source": rec["sources"] + ", fit/caps_video.py"}
kr = v7p["clamp_ring_d"]
dims["kf_d"] = {"feature": "kf_port", "what": "left-side port: clamp ring outer diameter", "value": kr["value"], "sd": kr["sd"],
                "class": "mating", "rel_sd_pct": round(100 * kr["sd"] / kr["value"], 1),
                "meets_target": bool(100 * kr["sd"] / kr["value"] <= TARGET["mating"]),
                "confidence": "medium: KF25 (a KF40 clamp is 70 mm or more)",
                "source": "V7 (S5 13:43.6), fit/v7_port.py: vertical extent %.1f px at %.3f px/mm; the joint fit left it "
                          "at its prior (55 +/- 30)" % (sum(b - a for a, b in v7p["ring_px"].values()) / len(v7p["ring_px"]),
                                                       v7p["px_per_mm_at_port"])}
dims["swivel_axis"] = {"feature": "hoist", "what": "swivel axis (x, y)", "value": sa["value"], "sd": [9.0, 11.0],
                       "class": "mating", "confidence": "medium",
                       "note": "fit sd %s inflated by sqrt(chi2/dof) = 1.8 for the tension between the column x and "
                               "the parked SiC position (normalized residuals %s)" % (sa["sd"], sa["normalized_residuals"]),
                       "source": "S5 0:09, fit/v9_hoist.py"}

views = {}
for vid in lm["views"]:
    cam = fit["cameras"][vid]
    s = sil[vid]
    views[vid] = {
        "source": s["source"],
        "config": s["config"], "h2_option": s["h2"],
        "intrinsics": {"f_px": cam["f_px"], "fov_h_deg": cam["fov_h_deg"], "cx": cam["cx"], "cy": cam["cy"],
                       "k1": cam.get("k1", 0.0), "model": "pinhole, principal point at the image center, one radial term"},
        "pose": {"azimuth_deg": cam["azimuth_deg"], "elevation_deg": cam["elevation_deg"],
                 "camera_center_mm": cam["camera_center_mm"]},
        "reprojection": {"n_obs": cam["n_obs"], "rms_px": cam["rms_px"], "max_px": cam["max_px"],
                         "worst": [w[1] for w in cam["worst"][:3]]},
        "silhouette": {"reference": "alpha channel of the brochure render" if s["reference"] == "alpha"
                       else "SAM 2.1 hiera-small mask (score %.3f)" % s["sam2_score"],
                       "iou": s["iou"], "outline_mean_px": s["outline_mean_px"], "outline_p95_px": s["outline_p95_px"],
                       "outline_mean_mm": s["outline_mean_mm"], "px_per_mm_at_sample_axis": s["px_per_mm_at_sample_axis"],
                       "reference_sha256": s["reference_sha256"]},
    }
views["V7"]["config_note"] = ("the unit in S5, so its silhouette uses the 'video' layout (IoU %.4f; 0.9731 with the "
                              "render's steel furnace parked, same frame and mask). The joint fit's landmarks do not "
                              "depend on the layout except one limb of the parked furnace's lower ring (Ø158.2 vs "
                              "Ø160.0 mm)" % sil["V7"]["iou"])
vsw, rsw = build.swivel_geometry(p, "video"), build.swivel_geometry(p)
v9r = v9s["render_layout_per_focal_length"]
views["V9"] = {"source": "S5 youtu.be/vyrlophdTXE at 0:09 (raised and swapped), 1920 x 1080 px",
               "use": "hoist travel, lift column, parked SiC furnace, swivel axis, the raised furnace's size (not in "
                      "the joint fit: the carrier is lifted and the furnaces turned)",
               "intrinsics": {"f_px": "1500..3000 (solved per value; near-planar target, so f is not pinned)",
                              "cx": 960, "cy": 540, "k1": 0},
               "reprojection": {"n_obs": 10, "rms_px": [r["pose_rms_px"] for r in v9["per_focal_length"]],
                                "per_f": v9["per_focal_length"]},
               "silhouette": {"reference": "SAM 2.1 hiera-small mask (score %.3f) in the ROI u %d..%d, v %d..%d; the "
                                           "floor under the body excluded" % (v9s["sam2_score"], *v9s["roi_uv"]),
                              "model_state": "raised %.1f mm and swapped, config 'video' (the unit in the frame: the "
                                             "second furnace a SiC-type housing mounted like the first, both with the "
                                             "caps measured on the real unit; fit/v9_silhouette.py)" % v9s["lift_mm"],
                              "iou": {k: r["iou"] for k, r in v9s["per_focal_length"].items()},
                              "iou_above_deck": {k: r["iou_above_deck"] for k, r in v9s["per_focal_length"].items()},
                              "outline_mean_px": {k: r["outline_mean_px"] for k, r in v9s["per_focal_length"].items()},
                              "outline_p95_px": {k: r["outline_p95_px"] for k, r in v9s["per_focal_length"].items()},
                              "px_per_mm_at_sample_axis": v9s["px_per_mm_at_sample_axis"],
                              "frame_sha256": v9s["frame_sha256"],
                              "render_layout": {"what": "config 'supreme': the S1 p.1 render's concentric steel furnace "
                                                        "swapped onto the sample axis",
                                                "iou": {k: r["iou"] for k, r in v9r.items()},
                                                "iou_above_deck": {k: r["iou_above_deck"] for k, r in v9r.items()}},
                              "finding": "the carrier tower lifts but does not turn: with the tower turned with the "
                                         "furnaces the IoU at f = 2000 px was 0.79 (it fills sky left of the column "
                                         "where the frame shows none); with it only lifted, %.2f. The unit's second "
                                         "furnace is a SiC-type housing mounted like the first, and both caps are the "
                                         "real unit's (fit/caps_video.py): IoU %.3f against %.3f for the render's "
                                         "layout at f = 2000 px (above the deck %.3f against %.3f), higher at every "
                                         "focal length tried. The layout alone, with the render's caps, gave 0.890 "
                                         "(0.825 above the deck; fit/v9_silhouette.json at 1715cbb)" % (
                                             v9r["2000"]["iou"], v9s["per_focal_length"]["2000"]["iou"], v9r["2000"]["iou"],
                                             v9s["per_focal_length"]["2000"]["iou_above_deck"], v9r["2000"]["iou_above_deck"]),
                              "remaining_misfit": "the hose between the furnaces and its fittings are not modeled; "
                                                  "f is not pinned (IoU %.3f at 1500 px to %.3f at 3000 px)" % (
                                                      v9s["per_focal_length"]["1500"]["iou"],
                                                      v9s["per_focal_length"]["3000"]["iou"])}}

datums = build.datums(p)
ok, checks = build.run_checks(p, verbose=False)

doc = {
    "vendor": "NETZSCH-Geraetebau GmbH",
    "model": "TMA 512 Hyperion Supreme",
    "part_number": "TMA 512 Hyperion Supreme with the SiC furnace and the H2Secure box (NETZSCH's order code is not public)",
    "bom_line": "M92 (option)",
    "link": "https://analyzing-testing.netzsch.com/en/products/thermomechanical-analysis-tma/tma-512-hyperion-supreme",
    "status": "Reconstructed, rev A (2026-12-10): parametric CadQuery model fitted jointly to four reference views "
              "(two brochure renders, two video frames) plus one raised-state frame for the hoist; see RECONSTRUCTION.md.",
    "why_this_model": "M92 asks for pushrod penetration and 3-point bending from 1 mN to 4 N over 5 mm in up to 100 % "
                      "hydrogen. The Supreme reaches 4 N without added weights (the Select 3 N) and has the 5000 um range, "
                      "and with the SiC furnace and the H2Secure box it runs in hydrogen up to 100 % (S1 p.5, p.9).",
    "cad_source": {"level": "reconstruction",
                   "note": "No vendor CAD, drawing or site-preparation sheet is public. Nothing of NETZSCH's is committed: "
                           "PDFs are cited by URL and sha256, video frames by URL and timestamp."},
    "frame": "x to the instrument's right seen from the front, y from the body's front face toward the back, z up from "
             "the bench; origin on the bench at the body's left-right center, in the plane of the front face. mm.",
    "published": {"W": 600.0, "D": 600.0, "H": 650.0, "mass_kg": 86.0, "source": "S3 p.25",
                  "matched": "W and D exactly (model inputs); H only as a consistency bound (height_conflict)"},
    "sources": [
        {"id": "S1", "what": "NETZSCH brochure, TMA 512 Hyperion Series, English (0426), 25 pages",
         "url": "https://analyzing-testing.netzsch.com/_Resources/Persistent/c/c/7/a/cc7aeb35bec3058eecf40f9c45b0a077ad7a534a/TMA_512_Hyperion_en_web.pdf",
         "sha256": "09893a4b50b284e1f0a78fbf0f0afb11336a1c282e65f91ff23fa1932f7bde82",
         "gives": "p.1 cover render (view V1: Supreme, SiC furnace active, steel furnace parked; the image's alpha "
                  "channel is the silhouette), p.9 render (view V2: Select with the H2Secure set-up: gas column, H2Secure "
                  "box with the ZIROX H2/O2 sensor, H2 supply), features and options. p.9 text: H2 \"is connected to the "
                  "special H2 gas inlet on the rear of the TMA with integrated safety valves\"; \"TMA exhaust gas flow is "
                  "monitored for H2 and O2 concentrations\"; the H2Secure Box is a \"central communication box to control "
                  "signals and allow or restrict gas flows\". p.5: vacuum-tight connections; the Supreme has one MFC, "
                  "upgradable to four gases",
         "confidence": "high for features and proportions (vendor renders); renders can differ from shipped units"},
        {"id": "S1-de", "what": "the same brochure in German (the link on BOM line M92)",
         "url": "https://analyzing-testing.netzsch.com/_Resources/Persistent/1/6/4/f/164f0cae5deb700bb483008c2362609674575889/TMA_512_Hyperion_de_web.pdf",
         "sha256": "d4cd190216d8c96c618d8b9b31c0ca7444915a495be4079d4188c18def67616f", "gives": "same renders"},
        {"id": "S2", "what": "NETZSCH Technical Specifications, TMA 512 Hyperion Series (one page)",
         "url": "https://analyzing-testing.netzsch.com/_Resources/Persistent/2/7/b/0/27b0844f8d0f882719b0891d0e441676585e8f03/Technical_Specifications_en_TMA_512_Hyperion_Series.pdf",
         "sha256": "584de137562693df07956c0a842574abe585b9079e118746c9281aac57b6a9e7",
         "gives": "top-loading design, double motorized hoist (Supreme), force and displacement ranges; no dimensions"},
        {"id": "S3", "what": "NETZSCH Japan, TMA Series brochure (2026-07), 32 pages, Japanese",
         "url": "https://analyzing-testing.netzsch.com/_Resources/Persistent/9/a/f/e/9afe13dc3cdbc1600876275288f018080b41374d/TMA%20Series_jp_P32_202607_web.pdf",
         "sha256": "a6dce0a489686f9b3e373d0237c66ea6a5ff1d00d17789e227031ddccaed42c1",
         "gives": "p.25 TMA 512 Select/Supreme table: W x D x H 600 x 600 x 650 mm, 86 kg (the only published size)",
         "confidence": "high for W and D; H is not defined (furnace closed? which furnace? cap?)"},
        {"id": "S4", "what": "NETZSCH Japan, TMA 402 F1/F3 Hyperion catalog (2021-04-01), distributor copy",
         "url": "https://www.endokagaku.co.jp/catalog/wp-content/uploads/2024/08/netzsch_TMA402F1_F3_Hyperion_catalog.pdf",
         "sha256": "05a232c96a90064c56ba1113d81e99d08f02fb4a929d128698e697040c15fa0c",
         "gives": "predecessor: 600 x 700 x 650 (900) mm, 83 kg, i.e. 250 mm more with the furnace open (the hoist "
                  "travel prior, now replaced by S5 0:09)", "confidence": "context only"},
        {"id": "S5", "what": "YouTube, NETZSCH Analyzing & Testing: \"Maximum Versatility, Minimal Effort - Discover the New "
                             "TMA 512 Hyperion Series by NETZSCH\" (2025-07-03, 14:14, 1920 x 1080, 50 fps)",
         "url": "https://www.youtube.com/watch?v=vyrlophdTXE",
         "fetched": "through the lab Pi (blocked-site-search); frames and audio kept in /tmp only",
         "timestamps": {
             "0:09": "raised and swapped: steel furnace (black hose) over the sample, SiC furnace parked left, lift column "
                     "under the carrier (view V9: hoist travel, column, swivel axis)",
             "7:36-7:40": "closed with the steel furnace active: its lower ring sits just above the deck inside the wire guard",
             "7:45": "transcript: \"I just have to move up the furnace and then swivel it to the right and then we have the "
                     "silicon carbide furnace which becomes active\" (lift, then swivel)",
             "7:46-7:54": "the swivel by hand at full lift: white carrier tower, dark lift column under it, both furnaces with "
                          "finned caps, thin sample holder under the active position",
             "7:50": "SiC furnace raised over the sample: the holder tube (Ø15 +/- 1.5) with its rim 40 +/- 3 mm under the "
                     "furnace's underside, the pushrod's dark tip about 6 mm above the rim, and a stainless neck "
                     "(Ø28.2 x 25.4 +/- 1 mm) under each furnace's bore; scale from the furnace ring",
             "13:43.6": "b-roll, front-left close-up of the body (view V7)",
             "13:47.9-13:56.3": "b-roll, the hoist rising at a steady rate until the shot ends (fit/lift_track.json)",
             "13:45": "b-roll, base and plinth detail"},
         "confidence": "high (real unit); frame-to-frame lens changes, so each frame gets its own camera"},
        {"id": "S6", "what": "YouTube, NETZSCH Analyzing & Testing: \"The NETZSCH TMA 512 Hyperion(R): Measuring both the "
                             "Thermal and the Mechanical Properties\" (2025-07-30, 2:08, 1920 x 1080, 25 fps)",
         "url": "https://www.youtube.com/watch?v=voRa1muFE5o",
         "fetched": "through the lab Pi; frames in /tmp only",
         "timestamps": {"0:06": "Select, front three-quarter", "0:21": "Select with the H2Secure column",
                        "0:24": "Select, furnace detail", "1:50.5": "Select, front-left three-quarter (view V8)"},
         "confidence": "high (real unit)"},
        {"id": "S7", "what": "NETZSCH, Accessories for DIL and TMA (English catalog)",
         "url": "https://analyzing-testing.netzsch.com/_Resources/Persistent/f/8/b/e/f8bef0ac0bf88ff5e226383e720a46e098577bba/Accessories_DIL_TMA_E.pdf",
         "sha256": "df213d1856076c38c6350904ae7db89eb2d8827af940bfc61767353381180789",
         "gives": "sample holder families (fused silica, alumina) for context; no TMA 512 dimensions"},
        {"id": "S8", "what": "YouTube, NETZSCH Analyzing & Testing: \"The Latest in Simultaneous Thermal Analysis (STA) - "
                             "H2Secure - Measurements in a Hydrogen Atmosphere\" (6:20)",
         "url": "https://www.youtube.com/watch?v=M6xtjjmioGc", "fetched": "through the lab Pi; frames in /tmp only",
         "timestamps": {"3:18-3:36": "\"Set up H2Secure\" on the STA 509 Jupiter (same housing family): 1 hydrogen gas "
                                     "supply (a cabinet beside the instrument), 2 optimized gas path (a column with an arm "
                                     "over the furnace), 3 continuous monitoring, 4 the H2Secure Box beside the instrument"},
         "confidence": "context: the same H2Secure set-up on another NETZSCH instrument"},
        {"id": "S9", "what": "YouTube, NETZSCH Analyzing & Testing: \"H2 Secure by NETZSCH - Your Hydrogen partner in thermal "
                             "analysis\" (0:32)",
         "url": "https://www.youtube.com/watch?v=ZHfM9qoDs3w", "fetched": "through the lab Pi; frames in /tmp only",
         "timestamps": {"0:07-0:20": "an STA from the rear: \"Gas inlet with magnetic safety valves\" on the rear panel, "
                                     "\"Defined gas path\", \"Real-time monitoring of H2/O2 concentrations\""},
         "confidence": "context only (an STA, not the TMA 512)"},
        {"id": "S10", "what": "YouTube, NETZSCH Analyzing & Testing: \"NETZSCH TECH TALK Summer 2025\" (34:32, TMA 512 from "
                              "19:20)", "url": "https://www.youtube.com/watch?v=vs441l8hyrs",
         "fetched": "through the lab Pi, 480p; frames in /tmp only",
         "timestamps": {"21:00-21:40": "operating principle: furnace, sample, pushrod, force sensor and actuator, "
                                       "displacement transducer (schematic)",
                        "23:00-23:40": "holder with the green sample container",
                        "27:01-27:07": "the raised furnaces turned by hand; both housings SiC-sized with finned caps, the "
                                       "second with the black hose; the tower stays",
                        "30:20": "the H2Secure set-up (as S1 p.9)", "33:40": "\"LabV-ready\" badge"},
         "confidence": "high (real unit), low resolution"},
        {"id": "X1", "what": "NETZSCH Japan TMA 512 brochure ver1.0 (Japanese): NOT a size source",
         "url": "https://analyzing-testing.netzsch.com/_Resources/Persistent/d/1/e/c/d1ece5e21f5bc51238aed4eaab62fd794dcb6a2b/TMA_512_Hyperion_ver1.0_jp_P32_%E9%80%81%E4%BB%98%E7%94%A8.pdf",
         "note": "its p.27 \"240 x 430 x 815.5 mm, 40 kg\" belongs to the TMA 4000 SE/SA; search engines attribute it to the TMA 512"},
    ],
    "facts": {
        "design": {"value": "top-loading", "source": "S2"},
        "furnace_hoist": {"value": "double, motorized (Supreme); single, motorized on the Select (double optional)", "source": "S2"},
        "furnaces": {"value": "steel -150 to 1000 C; IC with Intracooler -70 to 450 C; SiC RT to 1500/1600 C; copper -150 to "
                              "500 C and water vapor RT to 1250 C (Supreme only)", "source": "S1 p.4"},
        "furnace_change": {"value": "with two furnaces, changing to the second one takes a few minutes", "source": "S1 p.5"},
        "force": {"value": "0.001 N to 4 N without added weights (Select: 3 N); resolution < 0.01 mN", "source": "S2"},
        "measuring_ranges": {"value": "500 um (+/-250 um) at 0.125 nm; 5000 um (+/-2500 um) at 1.25 nm", "source": "S2"},
        "modes": {"value": "expansion, penetration, 3-point bending, tension", "source": "S2"},
        "sample_3pb": {"value": "length 24 mm, width 5 mm, free bending length 5, 10 or 20 mm", "source": "S1 p.7"},
        "sample_tension": {"value": "length 30 mm, width 6 or 8 mm, thickness 1 mm", "source": "S1 p.7"},
        "sample_holders": {"value": "fused silica to 1100 C, alumina to 1600 C", "source": "S2"},
        "hydrogen": {"value": "up to 100 % H2 with the SiC furnace and the H2Secure box; H2 from a generator or cylinder to the "
                              "special H2 gas inlet with rated safety valves; exhaust monitored for H2 and O2", "source": "S1 p.5, p.9"},
        "atmospheres": {"value": "inert, oxidizing, reducing, vacuum; vacuum-tight; MFC for up to four gases on the Supreme",
                        "source": "S1 p.5, S2"},
        "gas_connections": {"value": "vacuum-tight; the H2 inlet with integrated safety valves is on the rear; the TMA's "
                                     "exhaust is monitored for H2 and O2 (in the p.9 render a tube runs from the H2/O2 "
                                     "sensor to the left-side port); the Supreme has one MFC, upgradable to four gases",
                            "source": "S1 p.5, p.9"},
        "data_platform": {"value": "badged \"LabV-ready\" (a laboratory data platform); whether that gives command access "
                                   "(REQ-511) is not stated", "source": "S10 33:40"},
        "interface": {"value": "touch display that starts a measurement prepared in Proteus; LED light bar shows the status",
                      "source": "S1 p.4, p.6"},
    },
    "method": {
        "summary": "Joint least-squares fit of about 60 dimensions and four pinhole cameras (focal length, pose, k1 on video "
                   "frames) to %d hand-measured points, edge lines, cylinder limbs and one-sided bounds (fit/fit.py, "
                   "fit/landmarks.yaml), with "
                   "weak priors from a first reading of the sources and the published 600 x 600 mm footprint. Then a silhouette "
                   "check: the CadQuery model tessellated and projected through each fitted camera, compared with the render's "
                   "alpha mask or a SAM 2.1 mask (fit/silhouette.py). The raised state comes from a separate pose fit to S5 0:09 "
                   "(fit/v9_hoist.py), checked by its own silhouette (fit/v9_silhouette.py); the holder and necks from "
                   "S5 7:50." % sum(c["n_obs"] for c in fit["cameras"].values()),
        "joint_fit": {"dof": fit["dof"], "normalized_residual_sd": fit["residual_sd_norm"], "views": list(fit["cameras"].keys())},
        "uncertainty": "sd = sqrt(sd_fit^2 + sys_camera^2). sd_fit is from the Jacobian, scaled by max(1, chi2/dof); "
                       "sys_camera is the largest shift when V7's intrinsics are tied to the SfM self-calibration "
                       "(fit/sfm_check.py, three variants).",
        "sfm": {"what": "COLMAP on 44 frames of the V7 shot (S5 13:43.6 to 13:47.9), shared SIMPLE_RADIAL camera",
                "result": sfm["sfm"], "landmark_fit_V7": sfm["baseline"]["V7"],
                "variants": {k: {"residual_sd_norm": v["residual_sd_norm"], "V7": v["V7"]} for k, v in sfm["variants"].items()},
                "verdict": "the SfM focal length (2710 to 2728 px) is 13 %% below the landmark fit's 3134 px; tying V7 to it "
                           "raises the joint residual SD from %.2f to %.2f to %.2f, so the landmark cameras are kept and "
                           "the spread is carried as sys_camera" % (sfm["baseline"]["residual_sd_norm"],
                                                                   min(v["residual_sd_norm"] for v in sfm["variants"].values()),
                                                                   max(v["residual_sd_norm"] for v in sfm["variants"].values()))},
    },
    "views": views,
    "fitted_dimensions": dims,
    "derived": {
        "sample_axis_xy": [round(build.sample_axis(p)[0], 1), round(p.ys, 1)],
        "highest_point_closed": round(build.bbox(build.build_parts(p, "closed")).zmax, 1),
        "highest_point_raised": round(build.bbox(build.build_parts(p, "raised")).zmax, 1),
        "highest_point_raised_planning": datums["overhead_clearance"]["z"],
        "swapped_parking_axis": datums["swapped_parking_axis"]["point"],
        "left_overhang_swapped": round(-300.0 - build.bbox({k: v for k, v in build.build_parts(p, "swapped").items()
                                                             if k.startswith("f1_")}).xmin, 1),
    },
    "features": {
        "body": {"provenance": "W, D published (S3); heights and panel joints fitted (V1, V2, V7, V8)", "confidence": "high"},
        "bezel_and_screen": {"provenance": "fitted in all four views; the 7 in. 16:9 screen (155 x 87 active) cross-checks scale",
                             "confidence": "high"},
        "light_bar": {"provenance": "fitted height (V1, V7)", "confidence": "high"},
        "plinth_and_feet": {"provenance": "plinth fitted (V7, V8); foot positions fitted but feet are small in every view",
                            "confidence": "medium"},
        "kf_port": {"provenance": "left side, position fitted in V7 and V8. On the video unit it is closed by a KF blank in "
                                  "a wing-nut clamp (S5 13:43.6), ring %.1f +/- %.1f mm: KF25 (fit/v7_port.py). In V2 "
                                  "(S1 p.9) the H2/O2 sensor's tube ends on it (the model's port projects onto the tube's "
                                  "fitting), so it is most likely the gas outlet" % (v7p["clamp_ring_d"]["value"],
                                                                                     v7p["clamp_ring_d"]["sd"]),
                    "confidence": "medium (position, size) / low (function)"},
        "h2secure_box": {"provenance": "S1 p.9 render through V2's fitted camera (fit/v2_h2box.py): controller %.1f x %.1f x "
                                       "%.1f mm on 12 mm feet, ZIROX sensor box %.1f x %.1f x %.1f on top, edge RMS %.2f and "
                                       "%.2f px, silhouette IoU %.2f in its region; tube to the left-side port. Its place "
                                       "beside the TMA is the render's" % (
                                           h2b["controller"]["W"]["value"], h2b["controller"]["D"]["value"],
                                           h2b["controller"]["H_housing"]["value"], h2b["sensor"]["W"]["value"],
                                           h2b["sensor"]["D"]["value"], h2b["sensor"]["H"]["value"],
                                           h2b["controller"]["rms_px"], h2b["sensor"]["rms_px"], h2b["silhouette"]["iou"]),
                         "confidence": "medium (size) / guessed (place, tube length)"},
        "side_buttons": {"provenance": "V7 only", "confidence": "low"},
        "sic_furnace": {"provenance": "rings, band and finned cap fitted in V1, V2, V7, V8; eccentric to its bore by "
                                      "mh_dx (cap and measuring head agree: 9.5 and 9.3 +/- 1.3 mm)", "confidence": "high"},
        "steel_furnace": {"provenance": "parked position fitted (V1, V7), heights from the S1 render (V1); its diameter is "
                                        "prior-dominated; top valve from the S1 render. The unit in the videos has a "
                                        "second SiC-type housing instead, with a finned cap and a black hose "
                                        "(second_furnace_on_the_real_unit; config 'video')",
                          "confidence": "medium (position) / low (diameter, top fittings, which furnace a unit ships with)"},
        "furnace_necks": {"provenance": "stainless neck under each furnace's bore, Ø28.2 x 25.4 mm (S5 7:50); hollow, "
                                        "so the holder passes when the furnace closes", "confidence": "medium"},
        "measuring_head": {"provenance": "dark cylinder under the closed furnace, limbs in V1 (the S1 render); with the "
                                         "furnace raised at S5 7:50 the real unit shows the stainless flange and the holder, "
                                         "not this dark housing", "confidence": "medium (render) / low (real unit)"},
        "wire_guard": {"provenance": "V1, V8 and S5 7:40", "confidence": "medium"},
        "hoist_tower": {"provenance": "white tower, dark cap and base block fitted in V2, V7, V8; width bounded by V1 (hidden)",
                        "confidence": "medium"},
        "select_arm": {"provenance": "V2, V8 (front end prior-dominated)", "confidence": "low"},
        "h2secure_column": {"provenance": "V2 (Select with H2Secure), S6 0:21: the \"optimized gas path\" (S1 p.9). Modeled "
                                          "on the Select only: at its Select position it would stand in the Supreme's swing "
                                          "(the parked SiC furnace overlaps it by 610 cm3 when swapped), and no source "
                                          "shows the Supreme's H2Secure gas path", "confidence": "medium (Select)"},
        "furnace_caps_video_unit": {"provenance": "config 'video': slotted stainless caps without the render's dark lid, "
                                                  "measured in S5 7:50 and S10 27:07 (SiC furnace) and V9 (both), "
                                                  "fit/caps_video.py; centered on their housings",
                                    "confidence": "medium (SiC furnace's) / low (second housing's, one far frame)"},
        "hoist_kinematics": {"provenance": "travel, lift column and swivel axis from S5 0:09; lift-then-swivel from S5 7:45; "
                                           "the tower lifts with the furnaces but does not turn (V9 silhouette); the "
                                           "furnaces are turned by hand (S5 7:46-7:54, S10 27:01-27:07). Swap %.1f deg "
                                           "about (%.1f, %.1f) for the render layout; %.1f deg about (%.1f, %.1f) for the "
                                           "unit in the videos, whose second housing lands where the first sits "
                                           "closed" % (rsw["swap_deg"], *rsw["axis"], vsw["swap_deg"], *vsw["axis"]),
                             "confidence": "medium"},
        "sample_holder": {"provenance": "Ø15 fused-silica tube whose rim sits 40 mm under the raised furnace (z %.1f), "
                                        "pushrod Ø4 with a Ø7 dark tip 6 mm above the rim (S5 7:50); the length below "
                                        "the flange and the 3-point bending fixture are not seen" % (p.f_z_bot + p.hoist_travel - p.sh_below_raised),
                          "confidence": "medium (diameter, rim height) / guessed (length, fixtures)"},
        "rear_panel_and_gas_inlets": {"provenance": "the rear is not seen in any source: modeled as nothing. S1 p.9 puts "
                                                    "the H2 inlet with its safety valves on the rear; the purge and "
                                                    "protective gas inlets (one MFC, up to four gases on the Supreme), "
                                                    "coolant and power are not shown (datum h2_inlet)",
                                      "confidence": "guessed (positions)"},
    },
    "datums": datums,
    "checks": {"all_pass": bool(ok), "rows": checks},
    "height_conflict": "At the published 600 mm width, the fitted heights put the highest point (hoist cap and SiC cap knob) "
                       "at %.1f mm, %.1f %% above S3's 650 mm. Either 650 is measured to the furnace's top ring (602 mm) or "
                       "body + something shorter, or the published size is rounded (the screen cross-check reads W as about "
                       "580 to 585 mm). The model keeps W = 600 and reports the conflict; build.py checks only that 650 lies "
                       "between the top ring and the highest point. Measured from the plinth's underside (without the 27 mm leveling "
                       "feet) the top is at %.1f mm, 1.5 %% from 650: the likeliest reading. On the unit in the videos "
                       "(config 'video', with its smaller caps) the highest point is the hoist tower's cap, %.1f mm, or "
                       "%.1f mm from the plinth's underside, %.1f %% from 650." % (build.bbox(build.build_parts(p, "closed")).zmax,
                                                                         100 * (build.bbox(build.build_parts(p, "closed")).zmax / 650 - 1),
                                                                         build.bbox(build.build_parts(p, "closed")).zmax - p.h_foot,
                                                                         build.bbox(build.build_parts(p, "closed", config="video")).zmax,
                                                                         build.bbox(build.build_parts(p, "closed", config="video")).zmax - p.h_foot,
                                                                         100 * ((build.bbox(build.build_parts(p, "closed", config="video")).zmax - p.h_foot) / 650 - 1)),
    "second_furnace_on_the_real_unit": {
        "source": "S5 0:09 (V9), fit/v9_furnace.py: limbs and profile edges of the furnace raised over the sample; "
                  "S10 27:04 shows the same pair of SiC-sized housings on NETZSCH's demonstration unit",
        "measured": {k: v9f[k] for k in ("band_d", "ring_d", "h_ring_bot", "h_band", "h_ring_top", "axis_x")},
        "compare": v9f["compare"],
        "reading": "its heights match the SiC housing (75.2/118.9/71.6 mm, within 1.2 sd) and not the S1 render's steel "
                   "furnace (61.4/105.5/64.5 mm, 2.3 to 4.7 sd off); the diameters are within 1 sd of the SiC housing. "
                   "Its axis is at x = %.1f +/- %.1f, left of the sample axis (%.1f), as an eccentric housing like the "
                   "SiC furnace's would sit. build.py models this unit as config 'video': the second housing is the "
                   "first's parts turned by the swap about the swivel axis, so the swap puts its axis at x = %.1f "
                   "(%.1f sd from the measurement; the render layout's concentric steel furnace lands at %.1f, %.1f sd). "
                   "V9's silhouette IoU at f = 2000 px rises from %.3f to %.3f (above the deck %.3f to %.3f), higher at "
                   "every focal length; V7, which shows only the parked furnace's lower ring, is indifferent (0.9731 "
                   "to %.4f). The default config 'supreme' keeps the render's steel furnace, because which furnaces a "
                   "unit ships with is NETZSCH's option; a second furnace of the SiC type adds about 42 mm to the "
                   "steel furnace's height and its finned cap stands higher still. Which furnace is inside the "
                   "video unit's second housing is not stated." % (
                       v9f["axis_x"]["value"], v9f["axis_x"]["sd"], v9f["compare"]["model_axis_x_swapped"],
                       v9f["compare"]["video_model_axis_x_swapped"],
                       abs(v9f["compare"]["video_model_axis_x_swapped"] - v9f["axis_x"]["value"]) / v9f["axis_x"]["sd"],
                       v9f["compare"]["model_axis_x_swapped"],
                       abs(v9f["compare"]["model_axis_x_swapped"] - v9f["axis_x"]["value"]) / v9f["axis_x"]["sd"],
                       v9r["2000"]["iou"], v9s["per_focal_length"]["2000"]["iou"], v9r["2000"]["iou_above_deck"],
                       v9s["per_focal_length"]["2000"]["iou_above_deck"], sil["V7"]["iou"]),
        "caps": "the real unit's caps are slotted stainless cylinders without the render's dark lid "
                "(fit/caps_video.py): the SiC furnace's Ø%.1f +/- %.1f x %.1f +/- %.1f mm with a dark knob (S5 7:50, "
                "S10 27:07, V9), the second housing's Ø%.1f +/- %.1f x %.1f +/- %.1f mm without one (V9), against the "
                "render's Ø%.1f x %.1f mm with its lid. The second housing's cap is centered on it in x (%.1f +/- %.1f "
                "mm, V9); the SiC cap shows %.1f and %.1f mm left of its ring's center from the front left (S5 7:50, "
                "S10 27:07), an offset whose direction on the housing those views do not resolve, so the model "
                "centers both" % (cc["sic_cap_d"]["value"], cc["sic_cap_d"]["sd"], cc["sic_cap_h"]["value"],
                                  cc["sic_cap_h"]["sd"], cc["second_cap_d"]["value"], cc["second_cap_d"]["sd"],
                                  cc["second_cap_h"]["value"], cc["second_cap_h"]["sd"], p.sic_cap_d, p.sic_cap_h,
                                  cc["second_cap_off_x"]["value"], cc["second_cap_off_x"]["sd"],
                                  -caps["sic_cap_S5"]["cap_center_in_image_mm"], -caps["sic_cap_S10"]["cap_center_in_image_mm"]),
        "model": "config 'video' (build.build_parts(p, state, config='video')); STEP "
                 "out/TMA512_video_raised_swapped_recon_revA.step; out/states.png, lower row",
        "confidence": "medium"},
    "needed": [
        "NETZSCH's installation or site-preparation sheet: external dimensions, mass, height with the furnace raised, rear "
        "panel connections (H2 inlet, purge and protective gas, vacuum, coolant, power) and service clearances.",
        "Whether S5 0:09 shows the end of the hoist travel (the TMA 402 predecessor opens 250 mm, S4).",
        "The H2Secure box's tube length to the TMA, and the Supreme's H2Secure gas path (only the Select's is shown).",
        "Whether the furnace swivel can be driven (S5 7:46-7:54 turns it by hand) and held part way, for robot loading "
        "(datum loading_corridor).",
        "A dimensioned view or CAD of the measuring head and the 3-point bending holder.",
        "Whether the hydrogen rating extends to hydrocarbons (C2H2, C2H4) at growth temperature (BOM M92 note).",
        "Whether Proteus can start a stored method from a command line or API once a robot has loaded the sample.",
    ],
    "automation_notes": [
        "The hoist is motorized: software can lift the furnace about 200 mm (S5 0:09) for a robot to load the sample; the "
        "furnaces then swivel about a column at the left rear, so the robot's approach must avoid the swing envelope (datums).",
        "Lifted 200.9 mm, the furnace over the sample still hangs over the holder: its neck is %.1f mm above the pushrod tip "
        "(%.0f mm with a 250 mm travel). Turned %.0f deg (part way), a vertical corridor of radius %.0f mm over the holder "
        "clears both furnaces (datum loading_corridor; at least 10 mm from %.0f to %.0f deg; with the video unit's two "
        "SiC-type housings, radius %.0f mm at %.0f deg, datum loading_corridor_video). In S5 7:46-7:54 and S10 "
        "27:01-27:07 the swivel is turned by hand; only the lift is motorized (S2). So a robot loading from above must turn the furnaces itself, or "
        "the hoist must lift further than seen; ask NETZSCH whether the swivel can be driven." % (
            (p.f_z_bot + p.hoist_travel - p.stub_h) - datums["sample_holder"]["pushrod_tip_z"],
            (p.f_z_bot + p.travel_plan - p.stub_h) - datums["sample_holder"]["pushrod_tip_z"],
            datums["loading_corridor"]["best_turn_deg"], datums["loading_corridor"]["clear_radius"],
            *datums["loading_corridor"]["turns_with_10mm_clear_deg"],
            datums["loading_corridor_video"]["clear_radius"], datums["loading_corridor_video"]["best_turn_deg"]),
        "With the steel furnace active the SiC furnace parks over the left side, %.0f mm beyond the body: keep that side clear "
        "of the robot and of neighbors." % (-300.0 - build.bbox({k: v for k, v in build.build_parts(p, "swapped").items()
                                                                 if k.startswith("f1_")}).xmin),
        "The 3-point specimen is 24 x 5 mm with a 5, 10 or 20 mm free length, so REQ-507 foils would be cut to that size.",
        "Hydrogen to 100 % covers a growth-gas check that the DMA 850 cannot do (its purge gases are air, N2, Ar and He).",
        "With H2Secure, plan bench space beside the TMA for the H2Secure box (%.0f x %.0f mm, %.0f mm tall with its sensor) "
        "and a place for the H2 generator or cylinder; the box's tube runs to the left-side port and the H2 line to the "
        "rear." % (h2b["controller"]["W"]["value"], h2b["controller"]["D"]["value"], h2b["sensor"]["top_z"]["value"]),
    ],
    "outputs": {
        "build": "build.py (CadQuery; python build.py --step --json)",
        "step": ["out/TMA512_supreme_closed_recon_revA.step", "out/TMA512_supreme_raised_recon_revA.step",
                 "out/TMA512_supreme_swapped_recon_revA.step", "out/TMA512_supreme_closed_h2_recon_revA.step",
                 "out/TMA512_select_closed_h2_recon_revA.step", "out/TMA512_video_raised_swapped_recon_revA.step"],
        "renders": ["render.png", "out/views.png", "out/states.png", "out/turntable.gif"],
        "fit": ["fit/fit.py", "fit/landmarks.yaml", "fit/fit_result.json", "fit/silhouette.py", "fit/silhouette.json",
                "fit/v9_hoist.py", "fit/v9_hoist.json", "fit/v9_silhouette.py", "fit/v9_silhouette.json",
                "fit/v9_furnace.py", "fit/v9_furnace.json", "fit/caps_video.py", "fit/caps_video.json", "fit/v2_h2box.py", "fit/v2_h2box.json", "fit/v7_port.py", "fit/v7_port.json", "fit/lift_track.json", "fit/sfm_check.py", "fit/sfm_check.json", "fit/measure.py",
                "fit/apply_fit.py", "fit/make_part_yaml.py"],
        "video": {"youtube_id": "YFbTELANdCY", "url": "https://www.youtube.com/watch?v=YFbTELANdCY", "privacy": "unlisted",
                  "rendered_at": "3de760e",
                  "supersedes": ["5I7HTiqa9GA (b5c4339: the tower turned with the furnaces; holder a placeholder)",
                                 "x5mMgsvByOk (preliminary cut, before the hoist refit)"],
                  "playlist": "Autonomous CNT growth instrument: design progression"},
    },
    # the published dimensions that cad/library/check_dimensions.py checks (issue 48), hand-written
    "fidelity": {"dimension_checks": yaml.safe_load((HERE / "fit/dimension_checks.yaml").read_text())["dimension_checks"]},
}

# makers' markings drawn only with build_parts(markings=True), hand-written (measured on NETZSCH's product render)
doc["reconstruction"] = [{'feature': 'Bezel lettering under the screen (build_parts(markings=True)): TMA 512 (bold), Hyperion (italic), NETZSCH (heavy wordmark), white print', 'value_mm': 'on the bezel face (y = -4.3), x across it, z up: TMA 512 x -129.0 to -77.3, baseline z 147.0, cap 8.8; Hyperion x -71.5 to -26.2, baseline 146.8, cap 8.7; NETZSCH x 77.3 to 133.4, baseline 145.5, cap 12.3; printed 0.02 thick', 'source': "NETZSCH product render https://analyzing-testing.netzsch.com/_Resources/Persistent/7/9/3/6/7936d0e6526bfbd85586ad010340b92f4043f66d/TMA_512_Hyperion_Select_Supreme_03-2000x1125-1600x900.webp (1600 x 900): the bezel's edges as the scale (407 px for 292.2 mm across, 50.5 px from the screen recess's bottom edge, z 171.8, to the bezel's, z 135.4), the edges' slope taken out", 'confidence': 'medium (+- 1.5 mm); low (typefaces: Liberation Sans Bold and Italic, DejaVu Sans Bold for the wordmark, each fitted to the measured width)'}]

hdr = ("# NETZSCH TMA 512 Hyperion Supreme (BOM M92): reconstruction rev A. Generated from fit/*.json and build.py by the\n"
       "# reconstruction run; prose fields are hand-written, the dimension checks are copied from fit/dimension_checks.yaml.\n"
       "# Third-party images are never committed: cite by URL and time.\n")
(HERE / "part.yaml").write_text(hdr + yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=118, default_flow_style=None))
print("part.yaml written,", len((HERE / "part.yaml").read_text().splitlines()), "lines; checks pass:", ok)
