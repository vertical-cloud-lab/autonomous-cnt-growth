"""Write part.yaml from build.py (P, DATUMS), recon/sources.yaml and the fit outputs (recon/*.json).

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
       "FIT": "photo fits (recon/fit_views.py, plug_profile.py, side_residuals.py)", "EST": "agent estimate"}


def r(x, n=3):
    return None if x is None else round(float(x), n)


def main():
    b = load_build()
    src = yaml.safe_load(open(HERE / "sources.yaml"))
    rep = json.load(open(HERE / "fit_report.json"))
    plug = json.load(open(HERE / "plug_profile.json"))["_steps"]
    side = json.load(open(HERE / "side_residuals.json"))
    vg = json.load(open(HERE / "vggt_intrinsics.json"))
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
                      "source": SRC[code], "confidence": CONF[code], "note": note})

    pv = plug["per_view"]
    sv = {k: v for k, v in side.items()}
    fitted = [
        {"dimension": "body width (X)", "published": "24.4 (product sheet 0.96 in.)", "drawn": 23.238,
         "photo_fits": {v: sv[v]["width_mm"] for v in ("P1", "P2", "V2_6.5_vggt_f", "P3") if "width_mm" in sv.get(v, {})},
         "model": b.v("body_w"), "uncertainty": "+-0.07 (P1, P2, V2; P3 is the far, 3 px/mm view and reads 0.7 low)",
         "basis": "signed silhouette residuals on both long sides (recon/side_residuals.py); the sheet's 24.4 would show as +0.58 mm a side and is ruled out"},
        {"dimension": "body length (Z, without the boss)", "published": "57.2 (product sheet 2.25 in.; matches neither 54.0 nor 58.5 with the boss)", "drawn": 54.00,
         "photo_fits": {v: sv[v]["length_mm"] for v in ("P1", "P2", "V2_6.5_vggt_f", "P3") if "length_mm" in sv.get(v, {})},
         "model": b.v("body_len"), "uncertainty": "+-0.13", "basis": "rear and front face residuals"},
        {"dimension": "body height (Y)", "published": "14.7 (0.58 in.)", "drawn": 14.738, "photo_fits": None,
         "model": b.v("body_h"), "uncertainty": "exact (published)", "basis": "drawing; the photos see the top and bottom edges too rarely to test it"},
        {"dimension": "shaft diameter (method check)", "published": "9.525 (3/8 in.)", "drawn": 9.525,
         "photo_fits": {"P1": 9.463, "P2": 9.511, "V2_6.5": 9.212}, "model": 9.525, "uncertainty": "exact",
         "basis": "limb-to-limb in the calibrated views; P1 -0.6 %, P2 -0.15 %: the silhouettes carry no edge bias"},
        {"dimension": "ORP-LWD-47 barrel diameter (method check)", "published": "25.4 (1 in.)", "drawn": 25.4,
         "photo_fits": {"P3": 25.627}, "model": 25.4, "uncertainty": "exact", "basis": "limb-to-limb in P3 (+0.9 %)"},
        {"dimension": "FC plug knurled grip diameter", "published": None, "drawn": None,
         "photo_fits": {v: f"{pv[v]['value']['nut_grip_d']} +- {pv[v]['sigma']['nut_grip_d']}" for v in pv},
         "model": b.v("plug_nut_d"), "uncertainty": "+-0.16 (1.9 %)",
         "basis": "recon/plug_profile.py: r_exc + r_col outer limbs along each plug axis (a common pose error cancels), blurred step model; P1 and P2 combined, V2 as a check"},
        {"dimension": "FC plug nut length (receptacle neck to the step)", "published": None, "drawn": None,
         "photo_fits": {v: f"step at z = {pv[v]['value']['z_nut_rear']}" for v in pv},
         "model": b.v("plug_nut_len"), "uncertainty": "+-0.4", "basis": "step position in the same profiles; nut face placed at the receptacle neck"},
        {"dimension": "FC plug sleeve diameter", "published": None, "drawn": None,
         "photo_fits": {v: f"{pv[v]['value']['sleeve_d']} +- {pv[v]['sigma']['sleeve_d']}" for v in pv},
         "model": b.v("plug_sleeve_d"), "uncertainty": "+-0.07 (1.0 %)", "basis": "as above"},
        {"dimension": "FC plug sleeve length incl. taper (to the armor)", "published": None, "drawn": None,
         "photo_fits": {v: f"armor starts at z = {pv[v]['value']['z_armor_start']}" for v in ("P1", "P2")},
         "model": b.v("plug_sleeve_len"), "uncertainty": "+-2.0", "basis": "the taper is shorter than the 2.6 mm edge blur, so only its end is located"},
        {"dimension": "armored cable diameter", "published": None, "drawn": None,
         "photo_fits": {v: f"{pv[v]['value']['armor_d']} +- {pv[v]['sigma']['armor_d']}" for v in ("P1", "P2")},
         "model": b.v("cable_d"), "uncertainty": "+-0.12 (3 %, over the 2 % target: the cables leave the plug axis within a few mm)",
         "basis": "as above, the straight run just behind the sleeves"},
        {"dimension": "kit label on the top face (video unit SN ORP-000145)", "published": None, "drawn": None,
         "photo_fits": {"V2_6.5": "corners back-projected onto Y = 6.63: X -14.03/-13.79 to 5.28/4.52, Z -56.97/-57.49 to -14.01/-13.94"},
         "model": {"x": list(b.MARK_POS["kit_label_x"]), "z": list(b.MARK_POS["kit_label_z"]), "size": "43.2 x 18.8 x 0.1"},
         "uncertainty": "+-0.3", "basis": "four corners picked on a 3x crop of V2 at 0:06.5; it ends where the chamfer starts (Z -14.51)"},
        {"dimension": "engraving layout on the top face", "published": None, "drawn": None,
         "photo_fits": {"P1": "warning block Z -50.6 to -38.2, X -13.6 to 4.4; WARNING Z -34.75; wordmark Z -25.4 to -22.1, X -13.4 to 4.3; logo center (-4.0, -17.0), dia 7.5; port labels Z -56.9"},
         "model": {k: (list(v) if isinstance(v, tuple) else v) for k, v in b.MARK_POS.items() if not k.startswith("kit")},
         "uncertainty": "+-0.3 (positions), font and logo artwork are stand-ins", "basis": "top-hat filtered P1 pixels back-projected onto the top face (0.1 mm map)"},
        {"dimension": "standard shaft window (clear bore at the tip)", "published": None, "drawn": None,
         "photo_fits": {"P1": "dark bore ring at r 3.05 on the tip plane; the tip's outer edge at r 4.40 (drawn 4.38)"},
         "model": b.v("shaft_window_d"), "uncertainty": "+-0.3", "basis": "radial intensity profile on the tip plane"},
    ]

    views = []
    use = {"P1": "calibration, body width/length, plugs, engraving, shaft window",
           "P2": "calibration, body width/length, plugs",
           "P3": "calibration of the ORP-LWD-47 configuration; LWD diameter check",
           "V2_6.5": "calibration, plugs (check), kit label",
           "V2_6.5_vggt_f": "V2 with f from VGGT: body width/length",
           "V1_22.5": "weak: f runs toward orthographic; no dimensions taken",
           "V1_22.5_vggt_f": "weak even at VGGT's f; no dimensions taken",
           "P4": "check: the P3 photograph cropped differently (x1.1213), principal point at P4's center: f 734 px = 655 in P3 pixels (P3: 545)",
           "P4_pp_from_P3": "check: P4 with P3's principal point: f 628 px = 560 in P3 pixels (+2.8 %); Ocean's cut-out mask vs SAM 2"}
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
                   "(three product photos, two video frames) is calibrated against that model: SAM 2.1 or cut-out silhouettes, "
                   "a pinhole camera with the principal point at the image center, pose and f solved by contour least squares "
                   "(the model's occluding contour against the silhouette's signed distance field), f profiled over +-50 % with "
                   "the pose re-solved at each value. The calibrated views then measure what the drawings leave out: plug and "
                   "cable radii profiles along each plug axis, the label and engraving by back-projection onto the top face, "
                   "the window by a radial profile on the tip plane. Signed residuals along each body edge test the drawing "
                   "against the product sheet. VGGT-1B on five frames per video cross-checks the video focal lengths. "
                   "See RECONSTRUCTION.md."),
        "reconstruction": recon,
        "fitted": fitted,
        "views": views,
        "intrinsics": {
            "model": "pinhole, square pixels, principal point at the image center, no distortion",
            "video_vggt": {k: {"f_median_px": v["f_median_px"], "f_spread_px": v["f_spread_px"], "hfov_deg": v["hfov_deg"],
                               "frames": v["frames"]} for k, v in vg.items()},
            "agreement": "V2 0:06.5: silhouette IoU profile peaks at f = 1852 px, VGGT 1836 px; at VGGT's f IoU 0.973 and 1.28 px mean boundary error",
            "product_photos": ("f is not separable from the principal point in a single cut-out photo: P4 (the P3 photograph, cropped "
                               "and scaled 1.1213 by Ocean) fitted with its own center as principal point gives f = 655 px in P3 pixels, "
                               "with P3's mapped center 560 px, against P3's 545 px; IoU 0.970 to 0.972 in every case. The dimensions "
                               "do not depend on it (they come from the silhouettes, which fit equally well)."),
        },
        "targets": {"envelope and mating features (1 %)": "met: body, boss, shaft, receptacles, LWD barrel and collar are Ocean's drawn values; photos agree within 0.3 %",
                    "visible features (2 %)": "met for the plug grip (1.9 %) and sleeve (1.0 %); not met for the armor (3 %), taper length, front band, lens recess (estimates)",
                    "published dimensions exact": "yes: 23.238, 14.738, 9.525, 50.801, 66.530, 117.331, 25.400, 28.575, 98.370, 11.113"},
        "still_guessed": ["plug nut's plain front band (dia 9.3, 4.4 long): hidden by the body in every view; dia >= 9.0 forced by the M8 thread",
                          "sleeve taper length (2.0, bounded < 4)", "armor ridge pitch (1.3) and the ridges drawn as rings, not a helix",
                          "knurl flute count (40)", "radial hole in the sleeve (dia 1.1, on top)", "shaft window recess (0.6)",
                          "ORP-LWD-47 lens recess (3.0 +- 2): P3 resolves the bore wall but not its bottom edge",
                          "fonts and the logo (stand-ins at the measured positions and sizes)",
                          "bottom face: plain (never seen)", "cable route and minimum bend radius (50, not published)",
                          "working distance measured from the barrel face (Ocean gives WD 47 without its reference)"],
        "datums": {k: {kk: (list(vv) if isinstance(vv, tuple) else vv) for kk, vv in d.items()} for k, d in b.DATUMS.items()},
        "renders": {"still": "render.png", "turntable": "turntable.gif (640 x 360, every third frame of the 1280 x 720 clip on YouTube; RECONSTRUCTION.md gives the commands)"},
    }
    if yt:
        out["youtube"] = yt
    hdr = "# Written by recon/write_part_yaml.py from build.py, recon/sources.yaml and recon/*.json; edit those, not this file.\n"
    with open(PART / "part.yaml", "w") as fh:
        fh.write(hdr)
        yaml.safe_dump(out, fh, sort_keys=False, allow_unicode=True, width=120)
    print("wrote", PART / "part.yaml")


if __name__ == "__main__":
    main()
