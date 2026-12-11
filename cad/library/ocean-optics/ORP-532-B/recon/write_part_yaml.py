"""Write part.yaml from build.py (P, DATUMS), recon/sources.yaml, recon/dimension_checks.yaml and the fit outputs (recon/*.json).

    python recon/write_part_yaml.py

Edit those inputs, not part.yaml.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
PART = HERE.parent
sys.path.insert(0, str(HERE))
from mesh import load_build  # noqa: E402

CONF = {"CD": "high (printed on Ocean's drawing)", "CDm": "high (measured from the drawing's vectors, about 0.02 mm)",
        "STD": "high (connector standard)", "PS": "medium (product sheet or series page)",
        "FIT": "medium-high (fitted in calibrated photos)", "EST": "low (estimated, not measured)"}
SRC = {"CD": "CD_ORP-XXX / CD_ORP-LWD-47", "CDm": "CD_ORP-XXX / CD_ORP-LWD-47 vectors (recon/measure_drawings.py)",
       "STD": "IEC-61754-13", "PS": "product-sheet, series-page, lens-barrel-page",
       "FIT": "photo fits (recon/fit_views.py, plug_profile.py, plug_detail.py, side_residuals.py)", "EST": "agent estimate"}
SRC_PARAM = {"wd_lwd": "lens-barrel-page, brochure, applications-brochure", "wd_standard": "product-sheet",
             "cable_d": "fiber-technical-page (jacket table); P1 check, recon/armor_check.py",
             "shaft_window_recess": "P1, recon/window_recess.py"}


def r(x, n=3):
    return None if x is None else round(float(x), n)


def main():
    b = load_build()
    src = yaml.safe_load(open(HERE / "sources.yaml"))
    rep = json.load(open(HERE / "fit_report.json"))
    plug = json.load(open(HERE / "plug_profile.json"))["_steps"]
    side = json.load(open(HERE / "side_residuals.json"))
    vg = json.load(open(HERE / "vggt_intrinsics.json"))
    detail = json.load(open(HERE / "plug_detail.json"))
    cl = json.load(open(HERE / "closed_loop_width.json"))
    p5 = json.load(open(HERE / "p5_side_check.json"))
    dbv = json.load(open(HERE / "drawing_bottom_view.json"))
    ac = json.load(open(HERE / "armor_check.json"))
    wr = json.load(open(HERE / "window_recess.json"))
    sc = json.load(open(HERE / "shaft_check.json"))
    tf = json.load(open(HERE / "top_face_map.json"))
    wp = json.load(open(HERE / "window_profile.json"))
    yt = json.load(open(HERE / "youtube.json")) if (HERE / "youtube.json").exists() else {}

    sources = []
    for group in ("drawings", "documents", "photos", "video", "standards"):
        for s in src.get(group, []):
            e = {"id": s["id"], "kind": group[:-1] if group.endswith("s") else group, "what": s["what"], "url": s["url"]}
            for k in ("where", "gives", "sha256", "fetched", "confidence"):
                if k in s:
                    e[k] = s[k]
            sources.append(e)

    recon = []
    for name, (val, tol, code, note) in b.P.items():
        recon.append({"parameter": name, "value_mm": list(val) if isinstance(val, tuple) else val, "plus_minus_mm": tol,
                      "source": SRC_PARAM.get(name, SRC[code]), "confidence": CONF[code], "note": note})

    pv = plug["per_view"]
    sv = {k: v for k, v in side.items()}
    fitted = [
        {"dimension": "body width (X)", "published": "24.4 (product sheet 0.96 in.)", "drawn": 23.238,
         "photo_fits": {v: sv[v]["width_mm"] for v in ("P1", "P2", "V2_6.5_vggt_f", "P3") if "width_mm" in sv.get(v, {})},
         "model": b.v("body_w"), "uncertainty": "drawn (0.915 in.); the photos give 23.1 +- 0.4 after the closed-loop correction (P1 23.5, V2 22.7; P2 is the P1 photograph at 0.4 scale; P3, the far 3 px/mm view, is left out)",
         "closed_loop": {"sensitivity": cl["sensitivity"], "runs": [{k: r_[k] for k in ("view", "w_true", "width_reported_mm", "fit_f", "fit_iou")} for r_ in cl["runs"]]},
         "basis": "signed silhouette residuals on both long sides (recon/side_residuals.py). A re-fitted camera absorbs 78 to 84 % of a width change (recon/closed_loop_width.py), so the photos are consistent with the drawing and put the sheet's 24.4 about 3 sigma away, but do not rule it out on their own"},
        {"dimension": "body length (Z, without the boss)", "published": "57.2 (product sheet 2.25 in.; matches neither 54.0 nor 58.5 with the boss)", "drawn": 54.00,
         "photo_fits": {v: sv[v]["length_mm"] for v in ("P1", "P2", "V2_6.5_vggt_f", "P3") if "length_mm" in sv.get(v, {})},
         "model": b.v("body_len"), "uncertainty": "drawn; V2 gives 53.6 +- 0.2 after the closed-loop correction",
         "closed_loop": {"sensitivity": cl["length"]["sensitivity"], "runs": [{k: r_[k] for k in ("view", "w_true", "length_reported_mm", "fit_f", "fit_iou")} for r_ in cl["length"]["runs"]]},
         "basis": "rear and front face residuals; V2, with f fixed at VGGT's value, keeps 65 % of a length change (a 57.2 mm body would read 56.11, so the sheet's length is ruled out); P1, with f free, keeps 6.5 %"},
        {"dimension": "body height (Y)", "published": "14.7 (0.58 in.)", "drawn": 14.738, "photo_fits": None,
         "model": b.v("body_h"), "uncertainty": "exact (published)", "basis": "drawing; the photos see the top and bottom edges too rarely to test it"},
        {"dimension": "shaft diameter (method check)", "published": "9.525 (3/8 in.)", "drawn": 9.525,
         "photo_fits": {v: sc[v]["d_mean"] for v in ("P1", "P2", "V2_6.5", "V2_6.5_vggt_f")}, "model": 9.525, "uncertainty": "exact",
         "basis": (f"limb-to-limb in the calibrated views (recon/shaft_check.py); P1 {sc['P1']['error_pct']:+.2f} %, P2 (the same photograph at "
                   f"0.4 scale) {sc['P2']['error_pct']:+.2f} %: the photos carry no edge bias at the 1 % level; the video frame V2 reads "
                   f"{sc['V2_6.5']['error_pct']:+.1f} % with f free and {sc['V2_6.5_vggt_f']['error_pct']:+.1f} % at VGGT's f "
                   f"(sd along the shaft {sc['V2_6.5']['d_sd']} and {sc['V2_6.5_vggt_f']['d_sd']} mm)")},
        {"dimension": "bottom cover screws", "published": None, "drawn": "shown only in CD_ORP-XXX's second isometric (a raster image)",
         "photo_fits": {"CD_ORP-XXX isometric 2": "; ".join(f"{f['outline_centroid_px']} px, {f['difference_mm']} mm from the top screws' X and Z on the bottom face" for f in dbv["second"]["screw_check_in_best_view"])},
         "model": "two flush Phillips heads, Ø4.40, at the top screws' X and Z", "uncertainty": "+-0.15",
         "basis": dbv["reading"] + " Control: the first isometric fits a view from above (IoU " + str(dbv["first"]["hypotheses"][dbv["first"]["best"]]["iou"]) + ") and its top screws land within 0.09 mm."},
        {"dimension": "ORP-LWD-47 barrel diameter (method check)", "published": "25.4 (1 in.)", "drawn": 25.4,
         "photo_fits": {"P3": sc["P3"]["d_mean"]}, "model": 25.4, "uncertainty": "exact",
         "basis": f"limb-to-limb in P3 ({sc['P3']['error_pct']:+.2f} %, recon/shaft_check.py)"},
        {"dimension": "FC plug knurled grip diameter", "published": None, "drawn": None,
         "photo_fits": {v: f"{pv[v]['value']['nut_grip_d']} +- {pv[v]['sigma']['nut_grip_d']}" for v in pv},
         "model": b.v("plug_nut_d"), "uncertainty": "+-0.16 (1.9 %): fit +-0.05, P1's focal length +-0.13 (+-3 %; recon/plug_f_sensitivity.json), P1-P2 spread",
         "basis": "recon/plug_profile.py: r_exc + r_col outer limbs along each plug axis (a common pose error cancels), blurred step model; P1, with V2 as the independent check (P2 is P1's photograph at 0.4 scale: a resolution check)"},
        {"dimension": "FC plug nut length (receptacle neck to the step)", "published": None, "drawn": None,
         "photo_fits": dict({f"{vw} {k}": f"own profile, local fit: step at z = {x['nut_step']['z']} (window spread {x['nut_step']['window_spread']}, blur {x['nut_step']['blur_mm']})"
                             for vw in ("P1", "P2") for k, x in detail["per_plug_steps_local"][vw].items()},
                            **{f"P1 {k} (flat-level fit, superseded)": f"step at z = {x['z_step']}, blur {x['blur_mm']}" for k, x in detail["per_plug_steps_P1"].items()},
                            P5=f"far plug steps {p5['read_mm']['rear_face_to_nut_step']} behind the rear face (model {p5['model_mm']['rear_face_to_nut_step'][0]}); 1.25 mm/px"),
         "model": b.v("plug_nut_len"), "uncertainty": "+-0.5 (the collection nut is taken as seated; its front band is hidden)",
         "basis": ("recon/plug_detail.py local_steps(): a blurred step with a sloped level on each side, in a window around the step. "
                   "The flat-level fit had put the collection step at -80.56 with a 2.88 mm blur because that sleeve's profile slopes. "
                   "Modeled seated, as the collection plug; in P1 the excitation nut sits 3.6 mm further back (its knurl 3.5), nearly unscrewed")},
        {"dimension": "FC nut: plain front band and knurl", "published": None, "drawn": None,
         "photo_fits": {"P1 collection": "knurl z -76.5 to -67.0 between two chamfer highlights; plain band to the body; step 2.05 behind the knurl",
                        "P1 excitation": "knurl z -80 to -71, plain band forward of it (nut backed off); step 2.2 behind the knurl",
                        "P5": f"far plug's knurl {p5['read_mm']['rear_face_to_knurl']} mm behind the rear face; step 1.2 behind it (1.25 mm/px)"},
         "model": {"front_band": b.v("plug_nut_front_len"), "knurl": b.v("plug_knurl_len"), "rear_plain_ring": round(b.v("plug_nut_len") - b.v("plug_nut_front_len") - b.v("plug_knurl_len"), 2)},
         "uncertainty": "+-0.5 (band), +-0.7 (knurl), +-0.5 (ring)", "basis": "P1 pixels back-projected onto the model's stepped plug surface (recon/plug_detail.py); the ring is the nut length less the band and knurl"},
        {"dimension": "FC nut knurl flute count", "published": None, "drawn": None,
         "photo_fits": {f"P1 {k}": f"{x['knurl']['flutes_best']} (top three {x['knurl']['flutes_top3']})" for k, x in detail["per_plug"].items()},
         "model": int(b.v("plug_knurl_n")), "uncertainty": "+-2", "basis": "periodogram in theta of the unwrapped knurl, 0.5 mm slices; on the model's own render through P1's camera the method returns " + str(detail.get("closed_loop_on_render", {}).get("collection", {}).get("flutes_best")) + " for " + str(int(b.v("plug_knurl_n")))},
        {"dimension": "FC plug sleeve diameter", "published": None, "drawn": None,
         "photo_fits": {v: f"{pv[v]['value']['sleeve_d']} +- {pv[v]['sigma']['sleeve_d']}" for v in pv},
         "model": b.v("plug_sleeve_d"), "uncertainty": "+-0.12 (1.8 %): fit +-0.04, P1's focal length +-0.11", "basis": "as above"},
        {"dimension": "FC plug sleeve length incl. taper (to the armor)", "published": None, "drawn": None,
         "photo_fits": dict({f"{vw} {k}": f"step centers z {x['nut_step']['z']} to {x['armor_start']['z']} (local fits)"
                             for vw in ("P1", "P2") for k, x in detail["per_plug_steps_local"][vw].items()},
                            **{f"P1 {k} (flat-level fit with a taper)": f"armor from z {x['z_armor_start']}" for k, x in detail["per_plug_steps_P1"].items()},
                            P5=f"{p5['read_mm']['sleeve_len']} between step centers (1.25 mm/px; possibly a shorter connector body)"),
         "model": b.v("plug_sleeve_len"), "uncertainty": "+-1.0",
         "taper": {"model": b.v("plug_taper_len"), "uncertainty": "+-1.0",
                   "fit": {k: detail["taper_P1_collection"][k] for k in ("taper_len", "taper_sigma_fit", "taper_start_z", "armor_start_z", "blur_fixed_mm", "rms_profile_T_rms_armorstart")}},
         "basis": ("collection plug, its nut step (local fit) to its armor start (taper fit, plug_detail.json taper_P1_collection); the excitation's armor starts about 2.9 mm further back while its hole is level with the collection's, so its connector body is about 3 mm longer at the rear")},
        {"dimension": "sleeve hole", "published": None, "drawn": None,
         "photo_fits": {f"P1 {k}": (lambda h: f"z {h['z']}, theta {h['theta_deg']} deg, dark spot {h['z_extent']} long" if h else None)((x["sleeve_dark_blobs"] or [None])[0]) for k, x in detail["per_plug"].items()},
         "model": {"d": b.v("plug_hole_d"), "behind_step": b.v("plug_hole_from_step"), "theta_excitation": b.v("plug_hole_theta_excitation"), "theta_collection": b.v("plug_hole_theta_collection")},
         "uncertainty": "+-0.5 (d), +-0.7 (z), +-5 deg", "basis": "dark blobs on the unwrapped sleeves"},
        {"dimension": "armored cable diameter", "published": "5.0 (Ocean's jacket table: stainless-steel BX; fully interlocked BX 7.0, silicone monocoil 5.6)", "drawn": None,
         "photo_fits": {**{f"P1 {n}, own two outlines": f"{ac['photo'][n]['width']['D_median_mm']} (IQR {ac['photo'][n]['width']['D_iqr_mm'][0]} to {ac['photo'][n]['width']['D_iqr_mm'][1]}, {ac['photo'][n]['width']['n']} positions, z {ac['photo'][n]['width']['z_range'][0]} to {ac['photo'][n]['width']['z_range'][1]}, cable {abs(ac['photo'][n]['width']['tilt_deg'])} deg off the plug axis)" for n in ("excitation", "collection")},
                        "closed loop (model's render through P1's camera)": f"model {ac['model_cable_d']} reads {ac['closed_loop_render']['excitation']['width']['D_median_mm']} and {ac['closed_loop_render']['collection']['width']['D_median_mm']}",
                        "superseded: summed outer outlines (plug_profile.py)": {v: f"{pv[v]['value']['armor_d']} +- {pv[v]['sigma']['armor_d']}" for v in ("P1", "P2")}},
         "model": b.v("cable_d"), "uncertainty": "+-0.15 (3 %): P1 4.87 after the closed-loop correction; P1's focal length adds +-2.5 %",
         "basis": "recon/armor_check.py: gray level across each cable where it has white background on both sides, averaged over +-0.6 mm along it; edges at the 50 % crossings; corrected for the cable's tilt; scaled by the model cylinder's projected width at the same z. The summed outer outlines (4.00, the earlier value) cancel only a sideways drift common to both cables; near the boots the excitation cable sits 0.6 mm and the collection cable 0.3 mm inward, which both methods show"},
        {"dimension": "shaft window recess (window's front face behind the tip face)", "published": None, "drawn": None,
         "photo_fits": {"P1": f"far wall of the bore {wr['far_wall_width_px']} px wide along the projected axis at {wr['px_per_mm_of_depth']} px/mm: {wr['recess_mm']}"},
         "model": b.v("shaft_window_recess"), "uncertainty": "+-0.25 (part of the band may be an edge break at the bore's mouth: the near side, where no wall shows, has a dark band too)",
         "basis": "recon/window_recess.py: gray level along the projected shaft axis through the bore center; the band between the tip face's bore edge (photo 21.4 px, model 20.4) and the window"},
        {"dimension": "armor pitch", "published": None, "drawn": None,
         "photo_fits": {f"P1 {k}": f"{x['armor']['median_full_period']} (half period dominant in theta bands {x['armor']['half_period_bands']})" for k, x in detail["per_plug"].items()},
         "model": b.v("armor_pitch"), "uncertainty": "+-0.2", "basis": "periodogram in z of the unwrapped armor, 10 deg theta bands, 10 mm from 1.4 mm behind the armor start (z " + str(detail["per_plug"]["collection"]["armor"]["window_z"]) + "); two crests per period, as in interlocked armor; on the model's own render the method returns " + str(detail.get("closed_loop_on_render", {}).get("collection", {}).get("armor_median_full_period")) + " for " + str(b.v("armor_pitch"))},
        {"dimension": "kit label on the top face (video unit SN ORP-000145)", "published": None, "drawn": None,
         "photo_fits": {"V2_6.5": "corners back-projected onto Y = 6.63 (recon/top_face_map.py): " + "; ".join(f"X {x}, Z {z}" for x, z in tf["kit_label"]["corners_mm"])},
         "model": {"x": list(b.MARK_POS["kit_label_x"]), "z": list(b.MARK_POS["kit_label_z"]), "size": "43.2 x 18.8 x 0.1"},
         "uncertainty": "+-0.3", "basis": "four corners picked on a 3x crop of V2 at 0:06.5; it ends where the chamfer starts (Z -14.51)"},
        {"dimension": "engraving layout on the top face", "published": None, "drawn": None,
         "photo_fits": {"P1": "warning block Z -50.6 to -38.2, X -13.6 to 4.4; WARNING Z -34.75; wordmark Z -25.4 to -22.1, X -13.4 to 4.3; logo center (-4.0, -17.0), dia 7.5; port labels Z -56.9"},
         "model": {k: (list(v) if isinstance(v, tuple) else v) for k, v in b.MARK_POS.items() if not k.startswith("kit")},
         "uncertainty": "+-0.3 (positions), font and logo artwork are stand-ins", "basis": "top-hat filtered P1 pixels back-projected onto the top face (0.1 mm map)"},
        {"dimension": "standard shaft window (clear bore at the tip)", "published": None, "drawn": None,
         "photo_fits": {"P1": (f"dark bore ring at r {wp['dark_ring_r_mm']} on the tip plane (Ø{wp['window_d_from_ring_mm']}); the tip's "
                               f"outer rise at r {wp['outer_rise_steepest_r_mm']}, on the drawn chamfer ({wp['drawn_chamfer_r_mm'][0]} to {wp['drawn_chamfer_r_mm'][1]})")},
         "model": b.v("shaft_window_d"), "uncertainty": "+-0.3", "basis": "radial intensity profile on the tip plane (recon/window_profile.py)"},
    ]

    views = []
    use = {"P1": "calibration, body width/length, plugs, engraving, shaft window",
           "P2": "the P1 photograph at 0.400 scale (SIFT similarity, 0.30 px rms; recon/plug_detail.json): a resolution check, not an independent view",
           "P3": "calibration of the ORP-LWD-47 configuration; LWD diameter check",
           "V2_6.5": "calibration, plugs (check), kit label",
           "V2_6.5_vggt_f": "V2 with f from VGGT: body width/length",
           "V1_22.5": "weak: f runs toward orthographic; no dimensions taken",
           "V1_22.5_vggt_f": "weak even at VGGT's f; no dimensions taken",
           "P4": "check: the P3 photograph cropped differently (x1.122), principal point at P4's center: f 736 px = 656 in P3 pixels (P3: 546)",
           "P4_pp_from_P3": "check: P4 with P3's principal point: f 629 px = 561 in P3 pixels (+2.7 %); Ocean's cut-out mask vs SAM 2"}
    for k, v in rep.items():
        e = {"view": k, "source": v.get("image"), "size_px": v.get("size"), "principal_point_px": v.get("pp"),
             "f_px": r(v.get("f"), 1), "f_source": v.get("f_source", "silhouette IoU profile, then contour least squares with f free"),
             "f_interval_px": v.get("f_interval_iou_within_0.005"),
             "f_sigma_gauss_newton_px": r((v.get("contour") or {}).get("f_sigma_gn"), 1),
             "camera_center_mm": v.get("camera_center_mm"), "iou": v.get("iou"),
             "boundary_mean_px": v.get("boundary_mean_px"), "boundary_p90_px": v.get("boundary_p90_px"),
             "contour_rms_px": r((v.get("contour") or {}).get("rms_px"), 2),
             "keypoints": None if "keypoints" not in v else {"n": v["keypoints"]["n"], "rms_px_keypoint_only": r(v["keypoints"]["rms_px"], 2),
                                                               "f_keypoint_only_px": r(v["keypoints"]["f"], 1),
                                                               "rms_px_after_silhouette_fit": r(v.get("kp_rms_after_px"), 2)},
             "distortion": "none modeled (cut-out product photos; 1080p video, distortion not resolved)",
             "used_for": use.get(k, "")}
        views.append(e)

    out = {
        "part_number": "ORP-532-B",
        "vendor": "Ocean Optics",
        "vendor_slug": "ocean-optics",
        "manufacturer": "Ocean Optics",
        "description": "Raman probe, 532 nm, with its two stainless-armored fibers (FC/PC at the probe), and the ORP-LWD-47 non-contact long-working-distance lens barrel (BOM C22b option)",
        "link": "https://www.oceanoptics.com/accessories/fibers-and-probes/raman-probes/",
        "link_note": "Ocean's Raman-probe page lists the probes in its Available Items table; no per-part page (2026-12-10)",
        "price_usd": {"basis": "quote only", "date": "2026-12-10"},
        "used_in": ["design/in-situ C22b (option)"],
        "units": "mm",
        "frame": ("+Z along the probe's optical axis toward the sample; origin on that axis at the boss's front face, the shoulder "
                  "that the 3/8 in. shaft or the ORP-LWD-47 screws against (M7 x 0.5); +Y toward the top face (two screws, engraved "
                  "warning, COLLECTION / EXCITATION); +X = Y x Z, toward the body's straight (unchamfered) side. The previous "
                  "revision put the origin at the front of the shaft: points move by +50.80 mm in Z."),
        "configurations": {"barrel": {"lwd47": "ORP-LWD-47 on the boss (default; BOM C22b)", "standard": "the 2 in. shaft and 10 mm lens",
                                      "none": "boss bare"},
                           "markings": {"True": "engraved top face, as Ocean's photos", "label": "plus the white kit label of the video unit",
                                        "False": "none"},
                           "fibers": "two FC/PC plugs and a straight 120 mm stub of armored cable each (route the rest in the assembly)"},
        "vendor_cad": {"terms": "No STEP published (2026-12-10); Ocean publishes dimensioned customer drawings (vector PDFs), used here.",
                       "files": []},
        "drawing": {"url": "https://www.oceanoptics.com/wp-content/uploads/2026/05/CD_ORP-XXX.pdf",
                    "note": "probe; the barrel is CD_ORP-LWD-47 (https://www.oceanoptics.com/wp-content/uploads/2026/05/CD_ORP-LWD-47.pdf)"},
        "sources": sources,
        "method": ("Model built from Ocean's two vector drawings, edge by edge (recon/measure_drawings.py). Each reference view "
                   "(two product photographs, each published at two scales, and two video frames) is calibrated against that "
                   "model: SAM 2.1 or cut-out silhouettes, "
                   "a pinhole camera with the principal point at the image center, pose and f solved by contour least squares "
                   "(the model's occluding contour against the silhouette's signed distance field), f profiled over +-50 % with "
                   "the pose re-solved at each value. The calibrated views then measure what the drawings leave out: plug and "
                   "cable radii profiles along each plug axis; the knurl, armor pitch and sleeve holes from P1's pixels "
                   "back-projected onto the plug surfaces and unwrapped (recon/plug_detail.py); the label and engraving by "
                   "back-projection onto the top face; the window by a radial profile on the tip plane. Signed residuals along "
                   "each body edge test the drawing against the product sheet, and closed loops (the model rendered through a "
                   "fitted camera and measured again) give each method's sensitivity. VGGT-1B cross-checks the focal lengths, "
                   "and the brochure's small side-on photo (P5) the plug layout. See RECONSTRUCTION.md."),
        "reconstruction": recon,
        "fitted": fitted,
        "views": views,
        "intrinsics": {
            "model": "pinhole, square pixels, principal point at the image center, no distortion",
            "video_vggt": {k: {"f_median_px": v["f_median_px"], "f_spread_px": v["f_spread_px"], "hfov_deg": v["hfov_deg"],
                               "frames": v["frames"]} for k, v in vg.items()},
            "agreement": "V2 0:06.5: silhouette IoU profile peaks at f = 1852 px, VGGT 1836 px; at VGGT's f IoU 0.973 and 1.28 px mean boundary error",
            "product_photos": ("f is not separable from the principal point in a single cut-out photo: P4 (the P3 photograph, cropped "
                               "and scaled 1.122 by Ocean) fitted with its own center as principal point gives f = 656 px in P3 pixels, "
                               "with P3's mapped center 561 px, against P3's 546 px; IoU 0.969 to 0.972 in every case. The dimensions "
                               "do not depend on it (they come from the silhouettes, which fit equally well). P1 and P2 are one "
                               "photograph too (P2 = P1 x 0.400): their fits, made with different assumed principal points "
                               "(58 and 56 px apart in P1 pixels), give f within 1.2 % of each other."),
            "product_photos_vggt_single": {k.replace("_single", ""): vg[k]["f_median_px"] for k in vg if k.endswith("_single")},
            "product_photos_vggt_reading": json.load(open(HERE / "intrinsics_checks.json"))["reading"],
        },
        "cross_checks": {"P5_side_on": {k: p5[k] for k in ("source", "mm_per_px", "scale_from", "model_mm", "model_note",
                                                           "read_mm", "reading")},
                         "stored_cameras_on_final_geometry": json.load(open(HERE / "rescore_views.json"))},
        "targets": {"envelope and mating features (1 %)": "met: body, boss, shaft, receptacles, LWD barrel and collar are Ocean's drawn values; the photos are consistent with them (drawn diameters to 1 %, the body's width only to +-0.4 mm: closed-loop test)",
                    "visible features (2 %)": "met for the plug grip (1.9 %) and sleeve (1.8 %), counting P1's focal-length uncertainty; knurl, front band length, plain ring, taper, armor pitch and sleeve hole now fitted (5 to 30 %); armor diameter 3 % (Ocean's 5.0 mm jacket, P1 4.87 +- 0.15); not met for the front band diameter and lens recess (estimates)",
                    "published dimensions exact": "yes: 23.238, 14.738, 9.525, 50.801, 66.530, 117.331, 25.400, 28.575, 98.370, 11.113"},
        "still_guessed": ["plug nut's plain front band diameter (9.3): its limb is hidden by the body or the other plug in every view; dia >= 9.0 forced by the M8 thread (its length, 4.4, is fitted)",
                          "armor ridges drawn as rings (main groove and interlock lip); BX armor is a helically wound strip, so the real ridges are a helix of unknown hand: in P1 the outline notches are under 0.3 px, too shallow to show a helix's half-pitch offset between the two outlines (recon/armor_check.py). The pitch (2.45) is fitted",
                          "whether the plain ring behind the knurl (2.1 long; P1 2.05 and 2.2, P5 1.2) belongs to the nut or to the connector body",
                          "which connector set a new unit ships with: the product photographs show round sleeves with a hole and a 2.45 mm armor pitch (modeled); the unit in Ocean's 2026 video has hexagonal sleeves and a finer armor (2.0 mm in V2)",
                          "ORP-LWD-47 lens recess (3.0 +- 2): P3 resolves the bore wall but not its bottom edge (picks give 1.25 to 12.27 mm; recon/lwd_bore_picks.py)",
                          "fonts and the logo (stand-ins at the measured positions and sizes)",
"cable route and minimum bend radius (50, not published)",
                          "working distance measured from the barrel face (the drawing, the lens-barrel page and both brochures give WD 47 mm without its reference face)"],
        "datums": {k: {kk: (list(vv) if isinstance(vv, tuple) else vv) for kk, vv in d.items()} for k, d in b.DATUMS.items()},
        "renders": {"still": "render.png", "turntable": "turntable.gif (640 x 360, every third frame of a 1280 x 720 clip of the final geometry, commit in the caption; the clip on YouTube is an earlier render, see youtube.note; RECONSTRUCTION.md gives the commands)"},
    }
    if yt:
        out["youtube"] = yt
    # the drawing and spec-table dimensions that cad/library/check_dimensions.py checks (issue 48), hand-written
    fid = {"fidelity": {"dimension_checks": yaml.safe_load(open(HERE / "dimension_checks.yaml"))["dimension_checks"]}}
    hdr = "# Written by recon/write_part_yaml.py from build.py, recon/sources.yaml, recon/dimension_checks.yaml and recon/*.json; edit those, not this file.\n"
    with open(PART / "part.yaml", "w") as fh:
        fh.write(hdr)
        yaml.safe_dump(out, fh, sort_keys=False, allow_unicode=True, width=120)
        yaml.safe_dump(fid, fh, sort_keys=False, allow_unicode=True, width=120, default_flow_style=None)
    print("wrote", PART / "part.yaml")


if __name__ == "__main__":
    main()
