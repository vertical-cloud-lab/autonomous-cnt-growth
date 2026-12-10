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


def dim(name, value, unc, source, confidence):
    return {"name": name, "value_mm": r2(value), "uncertainty_mm": unc if isinstance(unc, str) else r2(unc),
            "source": source, "confidence": confidence}


def main(video_id: str = "iDwOWcwFxcA") -> None:
    S, J, RC, F = R("scale.json"), R("joint_disbal.json"), R("ring_circles.json"), R("p1_features.json")
    NW, DG, P7, V, MC = R("nw10_silhouette.json"), R("dog_azimuth.json"), R("p7_movement.json"), R("validation.json"), \
        R("model_check.json")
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
        dim("mounting holes X (-X pair; +X pair mirrored)", B.HOLES[0][0], 1.0, "measure_p1.py", "medium"),
        dim("mounting holes Y (front / back)", B.HOLES[0][1], 1.0, f"measure_p1.py (back hole at Y {B.HOLES[1][1]})", "medium"),
        dim("clamp block radial length", B.BLOCK_L, 0.8, "measure_p1.py front-left block corners", "medium"),
        dim("clamp block width", B.BLOCK_W, 0.6, "measure_p1.py (11.7 and 12.6)", "medium"),
        dim("clamp block height", B.BLOCK_H, 0.3, "measure_p1.py (9.04 and 8.82)", "medium"),
        dim("clamp block inner end from the cover axis", B.BLOCK_R_IN, 1.0, "measure_p1.py corners about the fitted axis", "medium"),
        dim("connector A axis Y / Z", B.CONN_YZ[0][0], "+-1.5 across the P1 ray; along it, Y -3.2 and Z +1.27 per mm of standoff "
            "(+-6.7 and +-2.7 at +-2.1 mm)", f"measure_p1.py on the plane {B.CONN_STANDOFF} mm off the -X face "
            f"(Z {B.CONN_YZ[0][1]}); fit_connector_standoff.py gives the slope", "low"),
        dim("connector B axis Y / Z", B.CONN_YZ[1][0], "as connector A; the A-B spacing (33.5) holds to +-1.5 at any standoff",
            f"measure_p1.py (Z {B.CONN_YZ[1][1]})", "medium"),
        dim("connector face diameter", B.CONN_FACE_D, 0.8, "measure_p1.py (16.9 and 17.4)", "medium"),
        dim("connector standoff from the -X face", B.CONN_STANDOFF, 2.1, "bounded by the plate thickness (13 mm bodies inside 18.93), "
            "centered on its mid-thickness; the silhouette cannot separate it (fit_connector_standoff.py)", "low"),
        dim("NW10 flange top center X", B.NW_XY[0], "+-17 along the P1 ray (0.35, 0.83, -0.43), +-1.5 across",
            f"fit_nw10_silhouette.py t {NW['t_best']} (IoU {NW['iou']}), constrained to clear the +X fitting", "low"),
        dim("NW10 flange top center Y", B.NW_XY[1], "see X", "fit_nw10_silhouette.py", "low"),
        dim("NW10 flange top below the mounting face", -B.Z_NW_TOP, "+-7 (along the ray)", "fit_nw10_silhouette.py", "low"),
        dim("NW10 tube outer diameter", B.NW_TUBE_D, 1.0, "tube-to-flange width ratio 0.444 in P1 times the published 30 mm", "medium"),
        dim("movement block width", B.MOVEMENT[0], 0.4, "measure_p7.py (P7 scaled by the 80 mm wires)", "high"),
        dim("movement block height", B.MOVEMENT[2], 0.5, "measure_p7.py", "high"),
        dim("lattice beam length", B.BEAM_L, 0.5, "measure_p7.py", "high"),
        dim("beam ends' center above the plate top", B.Z_BEAM - B.T, 0.5, "measure_p7.py", "high"),
        dim("beam depth at the end / at the pivot", B.BEAM_END_H, 0.4, f"measure_p7.py (pivot {B.BEAM_MID_H})", "medium"),
        dim("coil disc diameter", 2 * B.R_COIL, 0.4, "measure_p7.py", "high"),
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
               "note": "measured directly at 4.81 px/mm (wires 80 mm apart), so the IoU checks the model, not an independent fit"},
        "P3": {"what": "2011 underside close-up (EXIF 70 mm)", "iou": None,
               "note": "used for the flange disc, flange O-ring and clamp dogs, scaled by the 32 mm disc; no camera fitted"},
        "V1": {"what": "Zaragoza interview video, 2:42.6 to 2:50.2", "iou": None,
               "note": "a covered head on a wall bracket, about 150 px across and hand-held: watched, too small to fit"},
    }
    intr = {
        "P1": {"f_px": r2(J1["f"], 1), "f_sd_px": r2(J["P1_camera_sd"]["f"], 1), "cx": r2(J1["cx"], 1), "cy": r2(J1["cy"], 1),
               "pp_sd_px": [r2(J["P1_camera_sd"]["cx"], 1), r2(J["P1_camera_sd"]["cy"], 1)], "k1": 0.0, "image": "1881 x 1127 composite",
               "note": "no EXIF; the principal point has a 150 px prior at the head panel's center; square pixels"},
        "P2": {"f_px": r2(J2["f"], 1), "f_sd_px": r2(J["P2_camera_sd"]["f"], 1), "cx": J2["cx"], "cy": J2["cy"], "k1": 0.0,
               "image": "744 x 388", "hfov_deg": r2(2 * math.degrees(math.atan(372 / J2["f"])), 1),
               "note": "principal point at the image center; calibrated on 12 DISBAL edges"},
        "P7": {"model": "scaled orthographic", "px_per_mm": P7["px_per_mm"], "elevation_deg": P7["elevation_deg"],
               "note": "the movement block's back top edge is only 2 px narrower than its front edge"},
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
                  "view's camera and scored against SAM 2.1 masks.",
        "scale": {"k": r2(k, 4), "k_sd": r2(ksd, 4),
                  "basis": "scale_from_hangdowns.py: the published 80 mm hang-down spacing with the beam centered on the cover axis in X "
                           "(+-2 mm); k multiplies the DISBAL-calibrated scale of the joint fit",
                  "implication": "if the head in P2 stands on the DISBAL's table, the DISBAL in that photo measures k x 260 x 285 x 100 "
                                 "mm (251.5 x 275.6 x 96.7); or the head stands 3.3 % nearer the camera than the table contact implies"},
        "fitted_dimensions": dims,
        "reference_views": views,
        "intrinsics": intr,
        "datums": datums,
        "joints": [
            f"mounting: four M6 clearance holes {B.HOLE_D} mm through the {B.T} mm plate onto the user's bracket (P9, P11, P13 show "
            "brackets); the -X pair is measured, the +X pair mirrored",
            "hang-downs: an S35 glass socket seats on each fitting's black O-ring and is held by an S35 clip (S2); the glass tubes are the "
            "user's (not modeled)",
            "vacuum: NW10 (KF10) flange, sealing face down: centering ring and clamp to the pumping line",
            "electrical: two circular connectors on the -X face, cables to the DISBAL (balance and head temperature control, S2)",
            "cover: the cover and its base ring lift off once the four block screws are loosened; the head cover O-ring (S2) seals the "
            "ring's foot to the plate",
        ],
        "fidelity": {
            "published": [{"name": "hang-down spacing", "stated_mm": 80.0, "model_mm": r2(MC["published"]["hang_down_spacing_mm"], 3)},
                          {"name": "NW10 flange OD", "stated_mm": 30.0, "model_mm": MC["published"]["nw10_model_od_mm"]},
                          {"name": "NW10 bore", "stated_mm": 10.0, "model_mm": MC["published"]["nw10_bore_mm"]},
                          {"name": "S35 seat sphere", "stated_mm": 35.0, "model_mm": MC["published"]["s35_seat_sphere_d_mm"]}],
            "envelope_1pct": "plate 169.7 x 125.8 (+-0.6 % and +-0.7 %), height 79.9 (+-0.6 %), cover 118.9 (+-0.7 %): inside 1 %",
            "mating": "hang-down axes +-0.4 mm in Y and on the published 80 mm; S35 O-ring OD +-1.3 %; mounting holes +-1 mm (the +X pair "
                      "unseen); the NW10 port's position is the weak point: +-17 mm along one camera ray",
            "silhouettes": f"P1 IoU {vv['P1']['iou']} (cover {vv['P1']['iou_by_region']['cover']}), P2 {vv['P2']['iou']}, P7 movement "
                           f"{P7['iou_by_region']['movement']} and beam {P7['iou_by_region']['beam']}",
            "self_check": "recon/check_model.py: no interference above 0.5 mm3 in either state; published sizes exact",
        },
        "guessed": [
            "cover wall 4.15 mm and the band's role (the cover's rim rests on it); the ring's bore (100 mm)",
            "the block toes over the ring's flange (stepped in P7, depth not seen)",
            "the connector standoff (10.4 +- 2.1 mm, from the plate thickness) and the connector type (circular, DIN-style look); "
            "nothing behind the -X face",
            "the +X mounting holes and the back-right clamp block (mirrored, not seen)",
            "the S35 fitting below the O-ring (2.7 mm rounded end) and the hook wires' shape",
            "the movement block's depth (from the beam's Y and the cover axis) and everything inside it",
            "the NW10 tube length (follows the flange's fitted depth)",
        ],
        "not_faithful": "The movement is a block with the coil, beam, pivot strip and wires on its front face: the optical detector, "
                        "force coil internals, temperature control and wiring are not modeled. Labels and serial plates are not modeled.",
        "render": "render.png, render_open.png, render_underside.png and turntable.gif, made by recon/render.py; render.png's caption "
                  "names the commit of the model it shows",
        "youtube": {"video_id": video_id, "url": f"https://www.youtube.com/watch?v={video_id}", "privacy": "unlisted",
                    "title": "CI Precision MK2-M5 microbalance head: reconstruction from the maker's photos (render, final model)",
                    "uploaded": "2026-12-10",
                    "made_by": "recon/render.py clip at d1a736c (covered turntable, cover and ring lifting, movement turntable, underside; "
                               "17 s, 1280 x 720)",
                    "supersedes": {"video_id": "nTkYbxwiYeU", "made_by": "recon/render.py clip at 153f4e3",
                                   "why": "rendered before the P7 movement measurements (745ac89) and the connector standoff (d1a736c): "
                                          "rectangular beam arms, a movement block 1.7 mm taller, connectors 12 mm off the face; "
                                          "the upload token cannot delete or unlist it"},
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
