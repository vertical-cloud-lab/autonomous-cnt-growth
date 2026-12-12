"""Write ../part.yaml from build.py and results/*.json (CadQuery env). Edit those and rerun, not part.yaml.

    python recon/make_part_yaml.py [VIDEO_ID]"""
from __future__ import annotations

import importlib.util
import json
import math
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("mk2m5_build", HERE.parent / "build.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)


def R(name):
    return json.loads((HERE / "results" / name).read_text())


def r2(v, n=2):
    return round(float(v), n)


def pct(value, unc):
    return f"{100 * unc / value:.1f}"


def dim(name, value, unc, source, confidence):
    return {"name": name, "value_mm": r2(value), "uncertainty_mm": unc if isinstance(unc, str) else r2(unc),
            "source": source, "confidence": confidence}


def dimension_checks() -> list[dict]:
    """fidelity.dimension_checks (issue 48, item 3) for cad/library/check_dimensions.py: every dimension a source states
    (the S11 datasheet and the ISO-KF NW 10 flange it names, S16 and S17) with the drawing's tolerance (0.05 where none is
    given). stated_mm is always the source's number, never the model's; only the `near` points follow build.py so they
    stay on the faces they name."""
    x, y = B.NW_XY
    zs, zt = B.Z_NW_SEAL, B.Z_NW_TOP
    zb = (B.Z_JUNCTION + B.Z_ORING_TOP) / 2                   # middle of the S35 fitting body's cylinder

    def p(*v):
        return [round(float(c), 3) for c in v]
    s11 = "S11 (CI datasheet DataRM V1.0 Aug12), as transcribed in part.yaml sources"
    kf = "S16 (MKS Series 31 ISO-KF Fittings, Series 31_05/25) p. 2, Figure 1, NW 10 ISO-KF"
    metric = "metric flange (ISO 2861, DIN 28403): the drawing's mm value; "
    return [
        {"name": "hang-down spacing (two arms of radius 40)", "stated_mm": 80.0, "tol_mm": 0.05,
         "source": f"{s11}: 'ARM RADIUS 40 mm'",
         "measure": {"axis_gap": {"near": [p(B.XB + 40 + B.R_BALL, B.YB, zb), p(B.XB - 40 - B.R_BALL, B.YB, zb)],
                                  "axis": [0, 0, 1]}}},
        {"name": "NW10 flange outer diameter", "stated_mm": 30.0, "tol_mm": 0.05,
         "source": f"{s11}: 'Edwards NW10 flange fitting'; {kf}: 1.18 in. (30); S17 (Nor-Cal NW-10FL) Dim A 1.18 in.",
         "note": metric + "1.18 in. is 29.97",
         "measure": {"cyl_d": {"near": p(x + 15.0, y, (zs + zt) / 2), "axis": [0, 0, 1]}}},
        {"name": "NW10 rim thickness (sealing face to the start of the back taper)", "stated_mm": 3.0, "tol_mm": 0.05,
         "source": f"{kf}: .12 in. (3)",
         "note": metric + ".12 in. is 3.05 (Lesker's KF meshes: 3.048, kurt-j-lesker/_kf.py RIM). Measured as the height of "
                 "the flange's OD cylinder in a sliver at r 14.99 to 15.01, where the taper adds 0.003",
         "measure": {"bbox": {"axis": "z", "region": p(x + 14.99, x + 15.01, y - 0.05, y + 0.05, zs - 5, zs + 10)}}},
        {"name": "NW10 back taper, 15 deg from the face plane (cone included angle 150 deg)", "stated_mm": 150.0,
         "tol_mm": 0.05, "source": f"{kf}: 15 deg; S17 (Nor-Cal NW-10FL, NC0721A, p. 2): 15 deg",
         "note": "degrees, not mm: cone_angle gives the cone's included angle, 180 - 2 x 15",
         "measure": {"cone_angle": {"near": p(x + 11.8, y, zt + 3.2 * math.tan(math.radians(15.0)))}}},
        {"name": "NW10 face counterbore (centering-ring seat) diameter", "stated_mm": 12.0, "tol_mm": 0.05,
         "source": f"{kf}: .48 in. (12)", "note": metric + ".48 in. is 12.19",
         "measure": {"cyl_d": {"near": p(x + 6.0, y, zs + 1.25), "axis": [0, 0, 1]}}},
        {"name": "NW10 face counterbore depth", "stated_mm": 2.5, "tol_mm": 0.05, "source": f"{kf}: .10 in. (2.5)",
         "note": metric + ".10 in. is 2.54 (Lesker's KF16 meshes: 2.667, _kf.py CB_DEPTH)",
         "measure": {"plane_gap": {"normal": [0, 0, 1], "near": [p(x + 10.0, y, zs), p(x + 5.5, y, zs + 2.5)]}}},
        {"name": "NW10 bore (DN 10)", "stated_mm": 10.0, "tol_mm": 0.05,
         "source": "ISO 2861 nominal size DN 10 (S11 'NW10'), as transcribed in part.yaml fitted_dimensions",
         "note": "a nominal bore: S16 gives none for NW 10, and real stubs follow their tube (S17's NW-10FL: 0.380 in., 9.65)",
         "measure": {"cyl_d": {"near": p(x + 5.0, y, -27.0), "axis": [0, 0, 1]}}},
        {"name": "S35 socket sphere (seat) diameter", "stated_mm": 35.0, "tol_mm": 0.05,
         "source": f"{s11}: 'S35 greaseless O-ring joint'",
         "note": "the glass socket is the user's (S2) and not modeled: build.py's S35_R only places the sample_s35_seat and "
                 "counter_s35_seat datums, so the number is checked as stated",
         "measure": {"value": 2 * B.S35_R}},
    ]


def main(video_id: str = "ZTEqvWVmfxQ") -> None:
    S, J, RC, F = R("scale.json"), R("joint_disbal.json"), R("ring_circles.json"), R("p1_features.json")
    NW, DG, P7, V, MC = R("nw10_silhouette.json"), R("dog_azimuth.json"), R("p7_movement.json"), R("validation.json"), \
        R("model_check.json")
    P8, BD = R("p8_interior.json"), R("board.json")
    src = yaml.safe_load((HERE / "sources.yaml").read_text())
    k, ksd = S["k"], S["k_sd"]
    rel = ksd / k
    sd = J["params_sd"]

    def u(name, value):        # fit sd at the DISBAL scale, rescaled, plus the scale's own uncertainty
        return math.hypot(sd[name] * k, rel * abs(value))
    fs, fsd = S["fittings"], S["fittings_sd"]
    circ = RC["circles"]
    dims = [
        dim("hang-down spacing (sample to counterweight axis)", B.S_HANG, 0.0, "published: datasheet S11, arm radius 40 mm",
            "high (published)"),
        dim("NW10 flange outer diameter", B.NW10_OD, 0.0, "published: S11 'Edwards NW10 flange'; ISO 2861 KF10", "high (published)"),
        dim("NW10 bore", B.NW10_BORE, 0.0, "ISO 2861 KF10 nominal bore", "high (standard)"),
        dim("S35 socket sphere (seat) diameter", 2 * B.S35_R, 0.0, "published: S11 'S35 greaseless O-ring joint'", "high (published)"),
        dim("base plate width (X)", B.W, u("W", B.W), "joint fit of P1 and P2 (joint_fit.py) times k", "high"),
        dim("base plate depth (Y)", B.D, u("D", B.D), "joint fit of P1 and P2 times k", "high"),
        dim("base plate thickness", B.T, u("T", B.T), "joint fit of P1 and P2 times k", "high"),
        dim("cover outer diameter", 2 * B.R_COVER, 2 * u("Rc", B.R_COVER), "joint fit (limbs and top ellipse in both views)", "high"),
        dim("cover top above the mounting face", B.Z_COVER_TOP, u("Hc", B.Z_COVER_TOP), "joint fit (top ellipse in both views)", "high"),
        dim("cover axis X offset from the plate center", B.XC, u("xc", B.XC), "joint fit", "high"),
        dim("cover axis Y offset from the plate center", B.YC, 1.5, "fixed by the four clamp blocks' symmetry in P1 (joint_fit.py --yc)",
            "medium"),
        dim("cover lower edge above the plate top", B.Z_COVER_BOT - B.T, 0.3,
            f"ring_circles.json cover_bottom_edge {circ['cover_bottom_edge']['z_above_plate_top']} and joint fit h_ring "
            f"{r2(J['params']['h_ring'] * k)}", "high"),
        dim("base ring flange outer diameter", 2 * B.R_RING, 1.6, f"ring_circles.json: ring_top_outer R {circ['ring_top_outer']['R']}, "
            f"ring_bottom R {circ['ring_bottom']['R']}", "medium"),
        dim("base ring flange height above the plate", B.H_RING, 0.3, "ring_circles.json ring_top_outer z", "medium"),
        dim("band between flange and cover, diameter", 2 * B.R_SPIGOT, 1.3, "ring_circles.json spigot_bottom", "medium"),
        dim("head cover O-ring line at the ring's foot, outer radius", circ["gasket_outer"]["R"], circ["gasket_outer"]["R_sd"],
            "ring_circles.json gasket_outer (loose: 2.65 px rms); modeled as a 1.6 mm cord 0.5 mm proud", "low"),
        dim("hang-down axes, Y (both)", B.YB, math.hypot(fsd["yb"], rel * abs(B.YB)), "scale_from_hangdowns.py fit of the two fittings in P1",
            "high"),
        dim("hang-down axes, X center", B.XB, 2.0, "assumed on the cover axis (P7 shows the beam centered on the movement)", "medium"),
        dim("S35 fitting body diameter", 2 * fs["R_cyl"], 2 * fsd["R_cyl"] + 0.3, "P1 limbs", "high"),
        dim("S35 O-ring outer diameter", 2 * fs["R_or"], 2 * fsd["R_or"] + 0.3, "P1 limbs and arcs", "high"),
        dim("S35 cone-to-body junction below the mounting face", -fs["z_j"], 0.3, "P1 arcs", "high"),
        dim("S35 O-ring band top / bottom below the mounting face", -fs["z_ot"], 0.3, f"P1 arcs (bottom at {r2(-fs['z_ob'])})", "high"),
        dim("S35 flange disc diameter x thickness", B.DISC_D, 1.5, f"P3 close-up at the 80 mm scale (thickness {B.DISC_T})", "medium"),
        dim("flange O-ring gap (plate to disc)", B.DISC_GAP, 1.0, "P3 close-up", "medium"),
        dim("clamp dog claw length x width x height", B.DOG_R_OUT - B.DOG_R_IN, 1.5,
            f"P3 close-up scaled by the 32 mm disc ({B.DOG_W} x {B.DOG_H}); stud {B.DOG_STUD_D} at r {B.DOG_STUD_R}, "
            f"barrel nut {B.DOG_NUT_D} x {B.DOG_NUT_H}", "medium"),
        dim("clamp dog azimuth (deg, +X fitting's first dog from +X)", B.DOG_AZ, 15.0,
            f"fit_dog_azimuth.py: P1 silhouette IoU in the fitting boxes {DG['iou_fitting_boxes']}", "medium"),
        dim("mounting hole diameter (M6 clearance)", B.HOLE_D, 0.4, "measure_p1.py back-projection onto the plate top (7.13 and 7.46)",
            "medium"),
        dim("mounting holes X (-X pair; +X pair mirrored)", B.HOLES[0][0], 1.0,
            f"measure_p1.py; P8 shows the +X back hole at X {P8['mount_holes']['plus_x_back']['xy'][0]} (directly) or "
            f"{P8['mount_holes']['plus_x_back_relative_to_minus_x'][0]} (relative to the -X back hole), Y "
            f"{P8['mount_holes']['plus_x_back']['xy'][1]} or {P8['mount_holes']['plus_x_back_relative_to_minus_x'][1]}: the mirror "
            "holds to about 1 mm (measure_p8.py)", "medium"),
        dim("mounting holes Y (front / back)", B.HOLES[0][1], 1.0, f"measure_p1.py (back hole at Y {B.HOLES[1][1]})", "medium"),
        dim("clamp block radial length", B.BLOCK_L, 0.8, "measure_p1.py front-left block corners", "medium"),
        dim("clamp block width", B.BLOCK_W, 0.6, "measure_p1.py (11.7 and 12.6)", "medium"),
        dim("clamp block height", B.BLOCK_H, 0.3, "measure_p1.py (9.04 and 8.82)", "medium"),
        dim("clamp block inner end from the cover axis", B.BLOCK_R_IN, 1.0, "measure_p1.py corners about the fitted axis", "medium"),
        dim("connector A axis Y / Z", B.CONN_YZ[0][0], "+-1.5 across the P1 ray; along it, Y -3.2 and Z +1.27 per mm of standoff "
            "(+-3.2 and +-1.3 at +-1.0 mm)", f"measure_connectors.py: the face's ellipse fitted in P1 with its shape from the camera, "
            f"on the plane {B.CONN_STANDOFF} mm off the -X face (the first eye pick sat 5 px toward the barrel: Y was 43.07) "
            f"(Z {B.CONN_YZ[0][1]}); fit_connector_standoff.py gives the slope", "medium"),
        dim("connector B axis Y / Z", B.CONN_YZ[1][0], "as connector A; the A-B spacing (35.0) holds to +-1.5 at any standoff",
            f"measure_connectors.py (Z {B.CONN_YZ[1][1]}; the first eye pick gave Y 9.61)", "medium"),
        dim("connector face diameter", B.CONN_FACE_D, 0.4, "measure_connectors.py: the outer rim's image height over the camera's "
            "(15.7 and 16.0; the dark insert 14.1); the first reading, 17.1, took two points on one image column of the obliquely "
            "seen face", "medium"),
        dim("connector standoff from the -X face", B.CONN_STANDOFF, 1.0, "measure_connectors.py: both 13 mm bodies centered in the "
            "18.93 mm plate (inside it from 9.8 to 14.3); the flanges, where each axis meets the plate's face, read 12.1 and 12.9; "
            "the silhouette cannot separate it (fit_connector_standoff.py)", "medium"),
        dim("NW10 flange top center X", B.NW_XY[0], "+-17 along the P1 ray (0.35, 0.83, -0.43), +-1.5 across",
            f"fit_nw10_silhouette.py t {NW['t_best']} (IoU {NW['iou']}), constrained to clear the +X fitting; P11 and V1 (2:45.4) "
            "show a gas line dropping between the hang-downs on the sample side, as here, but hide the port behind that fitting, so "
            "neither narrows the band", "low"),
        dim("NW10 flange top center Y", B.NW_XY[1], "see X", "fit_nw10_silhouette.py", "low"),
        dim("NW10 sealing face below the mounting face", -B.Z_NW_SEAL, "+-7 (along the ray)",
            "fit_nw10_silhouette.py: flange top 51.75 plus the 3.28 rim back-projected in P1 (the vacuum_port datum)", "low"),
        dim("NW10 rim thickness (flange top 52.03 below the mounting face)", B.NW_RIM, 0.0,
            "ISO-KF NW 10: MKS ISO-KF data sheet Figure 1, .12 in. (3); P1's back-projection gave 3.28 +-1", "high (standard)"),
        dim("NW10 face counterbore (centering-ring seat) diameter", B.NW_CB_D, 0.0,
            f"ISO-KF NW 10: MKS ISO-KF data sheet Figure 1, .48 in. (12), {B.NW_CB_DEPTH} (.10 in.) deep; not visible in the photos",
            "high (standard)"),
        dim("NW10 tube outer diameter", B.NW_TUBE_D, 1.0, "tube-to-flange width ratio 0.444 in P1 times the published 30 mm", "medium"),
        dim("movement block width", B.MOVEMENT[0], 0.4, "measure_p7.py: P7 across, scaled by the 80 mm wires and corrected for the "
            "block's face standing 7.45 mm behind them (perspective); P8 alone gives 61.8 +- 1", "high"),
        dim("movement block height", B.MOVEMENT[2], P8["block"]["sd"]["height"],
            "measure_p8.py: fitted to P8's SAM 2.1 mask through P1's camera (the first model had 48.5 from P7 at an assumed 3.8 deg tilt)",
            "high"),
        dim("movement block depth (an upright plate)", B.MOVEMENT[1], P8["block"]["sd"]["depth"],
            "measure_p8.py (the first model guessed 34.4)", "medium"),
        dim("movement block face Y", B.MOVEMENT_YF, P8["block"]["sd"]["front_y"], "measure_p8.py", "medium"),
        dim("movement block center X", B.MOVEMENT_XC, P8["block"]["sd"]["x_center"], "measure_p8.py (P7: -0.26)", "high"),
        dim("lattice beam length", B.BEAM_L, 0.5, "measure_p7.py", "high"),
        dim("beam ends' center above the plate top", B.Z_BEAM - B.T, 0.7,
            "measure_p7.py on P8's vertical scale, with the beam 7.45 mm in front of the block's face and P7's camera 0.2 m above the "
            "plate; P8's hooks give 30.4 and 31.5 directly", "high"),
        dim("beam depth at the end / at the pivot", B.BEAM_END_H, 0.4, f"measure_p7.py (pivot {B.BEAM_MID_H})", "medium"),
        dim("coil disc diameter", 2 * B.R_COIL, 0.4, "measure_p7.py", "high"),
        dim("coil disc center above the plate top", B.Z_COIL - B.T, 0.7, "measure_p7.py (disc face 4 mm proud of the block, guessed)",
            "medium"),
        dim("post at the counterweight side, base X", B.POSTS[0][0], P8["post_left"]["base_sd_xy"][0],
            f"measure_p8.py: base back-projected onto the plate top (Y {B.POSTS[0][1]} +- {P8['post_left']['base_sd_xy'][1]})", "medium"),
        dim("post at the sample side, base X", B.POSTS[1][0], P8["post_right"]["base_sd_xy"][0],
            f"measure_p8.py (Y {B.POSTS[1][1]} +- {P8['post_right']['base_sd_xy'][1]})", "medium"),
        dim("post diameter", B.POST_D, 0.5, f"measure_p8.py limbs ({P8['post_left']['diameter']} and {P8['post_right']['diameter']})",
            "medium"),
        dim("post height above the plate top", B.POST_H, P8["post_left"]["height_sd"],
            f"measure_p8.py ({P8['post_left']['height_above_plate']} and {P8['post_right']['height_above_plate']})", "medium"),
        dim("yellow board behind the block: left end X", BD["x_left"], BD["x_left_sd"],
            f"measure_board.py (right end {BD['x_right']} +- {BD['x_right_sd']}, width {BD['width']}): only a sliver above the "
            f"block's back-top edge is seen; P8's and P7's rows above that edge and the "
            f"ends (which slide with depth in P8, P1's camera being to the left, but not in P7) fit together, chi2 {BD['chi2']} for "
            f"{BD['dof']} dof", "medium"),
        dim("yellow board front face behind the block's back face", BD["behind_block_back_face_mm"], 1.2,
            f"measure_board.py (+-{BD['behind_sd']} from the fit, widened for the block center's +-0.4 that ties P7's X to P8's); "
            f"{BD['on_back_face_check']}; assumes P7's unit carries the same board", "medium"),
        dim("yellow board top below the block's top", BD["top_below_block_top_mm"], BD["top_sd"], "measure_board.py", "medium"),
        dim("sample hang-down hole at the plate top, X (a check, not used)", P8["hole_sample"]["xyz"][0], P8["hole_sample"]["sd_xy"][0],
            f"measure_p8.py: where the wire enters the plate, back-projected (Y {P8['hole_sample']['xyz'][1]} +- "
            f"{P8['hole_sample']['sd_xy'][1]}); the model has {B.XB + B.S_HANG / 2:.2f} and {B.YB}", "check"),
    ]
    J1, J2 = J["P1_camera"], J["P2_camera"]
    vv = V["views"]
    views = {
        "P1": {"what": "kit photo, covered head from the front left and above (fitted camera)",
               "reprojection_rms_px": vv["P1"]["reprojection_rms_px"], "reprojection_n": vv["P1"]["reprojection_n"],
               "reprojection_max_px": V["reprojection"]["P1"]["max_px"],
               "other_feature_fits_px": {"S35 fittings (scale_from_hangdowns.py)": r2(S["fittings_rms_px"]),
                                         "base circles (fit_ring_circles.py)": {n: c["rms_px"] for n, c in circ.items()},
                                         "NW10 arcs (scale_from_hangdowns.py)": r2(S["nw10_rms_px"])},
               "iou": vv["P1"]["iou"], "iou_by_region": vv["P1"]["iou_by_region"],
               "contour_mean_px": vv["P1"]["contour_mean_px"], "contour_p95_px": vv["P1"]["contour_p95_px"],
               "contour_mean_mm": vv["P1"]["contour_mean_mm"], "mask": "SAM 2.1 hiera-large, six part prompts joined (sam_masks.py)"},
        "P2": {"what": "head beside the DISBAL (fitted camera; DISBAL 260 x 285 x 100 mm calibrates it)",
               "reprojection_rms_px": vv["P2"]["reprojection_rms_px"], "reprojection_n": vv["P2"]["reprojection_n"],
               "reprojection_max_px": V["reprojection"]["P2"]["max_px"],
               "iou": vv["P2"]["iou"], "contour_mean_px": vv["P2"]["contour_mean_px"], "contour_p95_px": vv["P2"]["contour_p95_px"],
               "contour_mean_mm": vv["P2"]["contour_mean_mm"],
               "note": "the head stands on the sweep without its fittings in P2, so the underside parts are left out"},
        "P7": {"what": "cover-off front view of the movement (scaled orthographic camera)",
               "iou_by_region": P7["iou_by_region"], "reprojection_rms_px": None,
               "note": f"measured directly: {P7['px_per_mm']} px/mm across at the wires (80 mm apart), {P7['px_per_mm_vertical_at_face']} "
                       f"px/mm of height at the block's face (calibrated on P8's block), camera {P7['camera_to_face_mm']:.0f} mm from the "
                       f"face and {P7['camera_above_plate_mm']:.0f} mm above the plate; so the IoU checks the model, not an independent "
                       "fit. Scored like for like with SAM's prompts (block, coil, beam, strip); P7's unit has no posts"},
        "P8": {"what": "cover-off photo from P1's tripod (CI's 2023 products collage; the same frame as cielec.com's 2007 "
                       "microbalance_closup.jpg)",
               "camera": f"P1's camera followed by a similarity (scale {P8['registration_p8_to_p1']['scale']}, rotation "
                         f"{P8['registration_p8_to_p1']['rotation_deg']} deg; {P8['registration_p8_to_p1']['inliers']} SIFT inliers on the "
                         f"plate, connectors and fittings, {P8['registration_p8_to_p1']['median_residual_p1_px']} P1 px median residual)",
               "iou": vv["P8"]["iou"], "iou_by_region": vv["P8"]["iou_by_region"],
               "contour_mean_px": vv["P8"]["contour_mean_px"], "contour_p95_px": vv["P8"]["contour_p95_px"],
               "contour_mean_mm": vv["P8"]["contour_mean_mm"], "reprojection_rms_px": None,
               "mask": "SAM 2.1 hiera-large, nine part prompts joined (sam_masks.py)",
               "note": "the movement block's four free numbers were fitted to this mask (block IoU "
                       f"{P8['block']['iou_outside_beam_rows']} outside the beam's rows, {P8['block']['iou_previous_model']} for the first "
                       "model), so the movement region is partly a fit; the plate, posts, connectors and underside are not"},
        "P3": {"what": "2011 underside close-up (EXIF 70 mm)", "iou": None,
               "note": "used for the flange disc, flange O-ring and clamp dogs, scaled by the 32 mm disc; no camera fitted"},
        "V1": {"what": "Zaragoza interview video, 2:42.6 to 2:50.2", "iou": None,
               "note": "a covered head on a wall bracket, hand-held and uncalibrated (the plate is about 400 px across at 2:45.4): watched, not fitted; the NW10 port is hidden behind the sample-side fitting, its clip and the glassware"},
    }
    intr = {
        "P1": {"f_px": r2(J1["f"], 1), "f_sd_px": r2(J["P1_camera_sd"]["f"], 1), "cx": r2(J1["cx"], 1), "cy": r2(J1["cy"], 1),
               "pp_sd_px": [r2(J["P1_camera_sd"]["cx"], 1), r2(J["P1_camera_sd"]["cy"], 1)], "k1": 0.0, "image": "1881 x 1127 composite",
               "note": "no EXIF; the principal point has a 150 px prior at the head panel's center; square pixels"},
        "P2": {"f_px": r2(J2["f"], 1), "f_sd_px": r2(J["P2_camera_sd"]["f"], 1), "cx": J2["cx"], "cy": J2["cy"], "k1": 0.0,
               "image": "744 x 388", "hfov_deg": r2(2 * math.degrees(math.atan(372 / J2["f"])), 1),
               "note": "principal point at the image center; calibrated on 12 DISBAL edges"},
        "P7": {"model": "scaled orthographic with perspective corrections (measure_p7.py)", "px_per_mm_at_wires": P7["px_per_mm"],
               "px_per_mm_vertical_at_face": P7["px_per_mm_vertical_at_face"], "f_px": P7["f_px"],
               "camera_to_block_face_mm": P7["camera_to_face_mm"], "camera_above_plate_mm": P7["camera_above_plate_mm"],
               "elevation_deg": [P7["elevation_deg_at_block_top"], P7["elevation_deg_at_plate"]],
               "note": "the block's back top edge is 4 px narrower than its front top edge (294.5 of 298.5 px) over P8's block depth, "
                       "which sets the distance; a screw on the plate, 34 mm in front of the block in P8 and 45 px below it in P7, sets "
                       "the height; CI's web copy and the same photo in a 2021 thesis have the same aspect (check_p7_aspect.py), so the "
                       "copy is not stretched. The first reading assumed a 34.4 mm deep block and 3.8 deg"},
        "P8": {"model": "P1's camera (above) followed by a 2D similarity from P1's image to P8's",
               "similarity_p8_to_p1": [[r2(v, 5) for v in row] for row in P8["registration_p8_to_p1"]["S"]],
               "note": "P8 pixel -> P1 pixel: x1 = S[0] . (x8, y8, 1), y1 = S[1] . (x8, y8, 1)"},
        "P3": {"exif": "Canon EOS 5D Mark II, 70 mm, 36 x 24 mm sensor (3500 px: f = 6806 px)", "used": "2D scaling only"},
    }
    datums = {}
    for name, d in B.DATUMS.items():
        datums[name] = {"origin": [r2(v) for v in d["origin"]], "normal": [float(v) for v in d["normal"]], "note": d["note"]}
    out = {
        "vendor": "CI Precision", "vendor_slug": "ci-precision", "part_number": "MK2-M5 Head",
        "description": "Recording microbalance head (MK2 movement, 5 g capacity): covered aluminum head on a base plate, two S35 O-ring "
                       "hang-down fittings 80 mm apart, NW10 vacuum port, two cables to the DISBAL",
        "link": "https://www.ciprecision.com/products/recording-microbalances/",
        "price_usd": "quote only (the brochure gives dimensions and prices on request), 2026-12-10",
        "bom": ["design/in-situ/bom.csv", "C20 (option)"], "units": "mm",
        "frame": "origin at the center of the base plate's underside (the mounting face), +Z up, X along the plate's long side and the "
                 "balance beam (sample hang-down at +X, counterweight at -X), connectors on the -X face, +Y toward the plate's back",
        "states": {"covered": "build() / drawing(): as installed", "open": "drawing_open(): the cover with its base ring lifted 70 mm"},
        "cad_source": {"vendor_step": "none published", "drawing": "none published (S12: 'dimensions on request')",
                       "own_model": "build.py, every number traced below to a photo fit, a published value or a guess"},
        "sources": [{"id": s["id"], "what": s["what"], "url": s["url"], **({"gives": s["gives"]} if "gives" in s else {})}
                    for grp in ("documents", "photos", "video") for s in src[grp]],
        "sources_note": "Photos, PDFs and the video were read in /tmp only (fetch_sources.py re-downloads and checks them); no third-party "
                        "image, frame or crop is committed. Side-by-sides with the photos stayed in /tmp.",
        "method": "Two maker's photos were calibrated jointly: P2 from the DISBAL controller's published case (260 x 285 x 100 mm) and P1 with "
                  "it through the shared head (plate and cover edges, limbs and ellipses; 187 residuals, 0.88 px rms). The DISBAL-based "
                  "scale puts the two S35 fittings, fitted at the published 80 mm spacing, 3.3 % too deep, so the absolute scale comes from "
                  "the 80 mm spacing with the beam on the cover axis in X (k = 0.967 +- 0.0045 of the DISBAL scale). The cover axis is fixed "
                  "in Y by the four clamp blocks' symmetry. Holes, blocks, connectors and the NW10 port were back-projected onto the "
                  "plate's planes; the base of the cover was read from five fitted circles; the NW10 depth along its camera ray and the "
                  "clamp dogs' azimuth were fitted to SAM 2.1 silhouettes; the fitting details came from the 2011 close-up P3 and the "
                  "movement and beam from the cover-off view P7 (scaled by the 80 mm wires). The model was then projected through each "
                  "view's camera and scored against SAM 2.1 masks. The cover-off photo P8 turned out to be shot from P1's tripod (one "
                  "similarity maps its plate, connectors and fittings onto P1's), so P1's calibrated camera measures the interior too: "
                  "the movement block (an upright plate " f"{B.MOVEMENT[1]} mm thick), two posts and the sample hang-down hole; P7's heights were then "
                  "recalibrated on P8's block.",
        "scale": {"k": r2(k, 4), "k_sd": r2(ksd, 4),
                  "basis": "scale_from_hangdowns.py: the published 80 mm hang-down spacing with the beam centered on the cover axis in X "
                           "(+-2 mm); k multiplies the DISBAL-calibrated scale of the joint fit",
                  "implication": "if the head in P2 stands on the DISBAL's table, the DISBAL in that photo measures k x 260 x 285 x 100 "
                                 "mm (251.5 x 275.6 x 96.7); or the head stands 3.3 % nearer the camera than the table contact implies",
                  "check_p8": f"P8's sample-side plate hole back-projects to X {P8['hole_sample']['xyz'][0]} +- {P8['hole_sample']['sd_xy'][0]}, "
                              f"Y {P8['hole_sample']['xyz'][1]} +- {P8['hole_sample']['sd_xy'][1]} (model {B.XB + B.S_HANG / 2:.2f}, {B.YB}), "
                              "and both wires land within about 1 P8 px of the model's; at k = 1.0 each would sit about 2.6 P8 px "
                              "further in. Consistent with k = 0.967 to about 1 %."},
        "fitted_dimensions": dims,
        "reference_views": views,
        "intrinsics": intr,
        "datums": datums,
        "joints": [
            f"mounting: four M6 clearance holes {B.HOLE_D} mm through the {B.T} mm plate onto the user's bracket (P9, P11, P13 show "
            "brackets); the -X pair is measured, the +X pair mirrored (P8 confirms the back one to about 1 mm)",
            "hang-downs: an S35 glass socket seats on each fitting's black O-ring and is held by an S35 clip (S2); the glass tubes are the "
            "user's (not modeled)",
            "vacuum: NW10 (KF10) flange, sealing face down: centering ring and clamp to the pumping line",
            "electrical: two circular connectors on the -X face, cables to the DISBAL (balance and head temperature control, S2); "
            "V1 at 2:44.4 to 2:45.4 shows both plugs fitted, reaching roughly 30 to 45 mm past the -X face before the cables "
            "bend down (read by eye against the 169.7 mm plate, uncalibrated; the plugs are not modeled): allow about 80 mm on "
            "-X for the plugs and the cable bends",
            "cover: the cover and its base ring lift off once the four block screws are loosened; the head cover O-ring (S2) seals the "
            "ring's foot to the plate",
        ],
        "fidelity": {
            "published": [{"name": "hang-down spacing", "stated_mm": 80.0, "model_mm": r2(MC["published"]["hang_down_spacing_mm"], 3)},
                          {"name": "NW10 flange OD", "stated_mm": 30.0, "model_mm": MC["published"]["nw10_model_od_mm"]},
                          {"name": "NW10 bore", "stated_mm": 10.0, "model_mm": MC["published"]["nw10_bore_mm"]},
                          {"name": "S35 seat sphere", "stated_mm": 35.0, "model_mm": MC["published"]["s35_seat_sphere_d_mm"]}],
            "envelope_1pct": (f"plate {B.W:.1f} x {B.D:.1f} (+-{pct(B.W, u('W', B.W))} % and +-{pct(B.D, u('D', B.D))} %), "
                              f"height {B.Z_COVER_TOP:.1f} (+-{pct(B.Z_COVER_TOP, u('Hc', B.Z_COVER_TOP))} %), cover "
                              f"{2 * B.R_COVER:.1f} (+-{pct(B.R_COVER, u('Rc', B.R_COVER))} %): inside 1 %"),
            "mating": "hang-down axes +-0.4 mm in Y and on the published 80 mm; S35 O-ring OD "
                      f"+-{100 * (2 * fsd['R_or'] + 0.3) / (2 * fs['R_or']):.1f} % (the socket seats on the published 35 mm sphere, "
                      "which is exact); mounting holes +-1 mm (the +X pair "
                      "mirrored, the back one confirmed in P8); the NW10 port's position is the weak point: +-17 mm along one camera ray",
            "silhouettes": f"P1 IoU {vv['P1']['iou']} (cover {vv['P1']['iou_by_region']['cover']}), P2 {vv['P2']['iou']}, P8 (cover off) "
                           f"{vv['P8']['iou']}, P7 movement {P7['iou_by_region']['movement']} and beam {P7['iou_by_region']['beam']}",
            "self_check": "recon/check_model.py: no interference above 0.5 mm3 in either state; published sizes exact",
            "dimension_checks": dimension_checks(),
        },
        "guessed": [
            "cover wall 4.15 mm and the band's role (the cover's rim rests on it); the ring's bore (102 mm; at least 100.4 so the posts "
            "pass through it)",
            "the block toes over the ring's flange (stepped in P7, depth not seen)",
            "the connector type (nickel circular panel sockets with a threaded coupling and a flange; the 15.9 mm face suits an M16 "
            "series, not confirmed); "
            "nothing behind the -X face",
            "the +X front mounting hole and the back-right clamp block (mirrored, not seen; the +X back hole is seen in P8 and agrees with "
            "the mirror to about 1 mm)",
            "the S35 fitting below the O-ring (2.7 mm rounded end) and the hook wires' shape",
            "everything inside the movement block; how far the coil disc stands proud of it (4 mm)",
            "the yellow board's thickness (1.6 mm) and everything of it below the sliver seen above the block (modeled standing on "
            "the plate)",
            "the NW10 tube length (follows the flange's fitted depth)",
        ],
        "not_faithful": "The movement is a block with the coil, beam, pivot strip and wires on its front face: the pivot mechanism, the "
                        "strip's mounting, the optical detector, force coil internals, temperature control and wiring are not modeled; the "
                        "yellow board behind it is a plain 1.6 mm card. Labels and serial plates are not modeled.",
        "render": "render.png, render_open.png, render_underside.png and turntable.gif, made by recon/render.py; render.png's caption "
                  "names the commit of the model it shows",
        "youtube": {"video_id": video_id, "url": f"https://www.youtube.com/watch?v={video_id}", "privacy": "unlisted",
                    "title": "CI Precision MK2-M5 microbalance head reconstructed from the maker's photos (render, bd865ba)",
                    "uploaded": "2026-12-10",
                    "made_by": "recon/render.py clip at 83e1975, the model as at bd865ba (covered turntable, cover and ring lifting, "
                               "movement turntable, underside; 17 s, 1280 x 720)",
                    "differs_from_the_model": "the two connectors only, refitted after the clip (measure_connectors.py): standoff 10.4 to "
                                              "12.0 mm, face 17.1 to 15.85 mm, the front one 2.4 mm further toward -Y; render.png "
                                              "and the turntable show the refit",
                    "supersedes": [
                        {"video_id": "iDwOWcwFxcA", "made_by": "recon/render.py clip at d1a736c",
                         "why": "rendered before the cover-off measurements (8c4234c, bd865ba): a movement block 34.4 mm deep, no "
                                "posts or board, the beam 2.8 mm lower"},
                        {"video_id": "nTkYbxwiYeU", "made_by": "recon/render.py clip at 153f4e3",
                         "why": "rendered before the P7 movement measurements (745ac89) and the connector standoff (d1a736c): "
                                "rectangular beam arms, a movement block 1.7 mm taller"}],
                    "superseded_note": "the upload token cannot delete or unlist the superseded clips",
                    "playlist": "Autonomous CNT growth instrument: design progression (to be added by Sterling; the upload token "
                                "cannot edit playlists)"},
        "vendor_cad": {"terms": "CI publishes no CAD or drawing; nothing in cad/vendor-cache/ for this part", "files": []},
    }
    text = ("# Written by recon/make_part_yaml.py from build.py and recon/results/*.json; edit those and rerun, not this file.\n"
            + yaml.safe_dump(out, sort_keys=False, width=140, allow_unicode=False))
    (HERE.parent / "part.yaml").write_text(text)
    print(len(text.splitlines()), "lines")


if __name__ == "__main__":
    main(*sys.argv[1:])
