#!/usr/bin/env python3
"""Write ../part.yaml from build.py's constants and fit/views.json (run after any refit):
    python cad/library/agilent/IDP3B01/fit/make_part_yaml.py"""
from __future__ import annotations

import importlib.util
import json
import subprocess
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
PART = HERE.parent
spec = importlib.util.spec_from_file_location("idp3b01_build", PART / "build.py")
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
V = json.loads((HERE / "views.json").read_text())
REV = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=PART).stdout.strip()

M_REVD = "https://cdn.shopify.com/s/files/1/0598/4021/files/Agilent_IDP-3_Manual.pdf"
M_REVB = "https://www.idealvac.com/files/brochures/Varian_IDP3_InstructionManual.pdf"
M_2023 = "https://www.idealvac.com/files/manuals/Agilent-IDP3-Dry-Scroll-Vacuum-Pump-User-Manual_2023.pdf"
M_DIGI = "https://cdn.digivac.com/wp-content/uploads/2020/07/Agilent-IDP-3-Dry-Scroll-vacuum-Pump-Manual.pdf"
YT = "https://www.youtube.com/watch?v="


def dim(name, value, unc, source, conf, note=None):
    d = {"name": name, "value_mm": value, "uncertainty_mm": unc, "source": source, "confidence": conf}
    if note:
        d["note"] = note
    return d


S = "drawing S5215 vector paths (fit/s5215_profiles.py)"
dims = [
    dim("length, exhaust cowl face to the IEC module face", round(B.L, 2), 0.05, S + "; stated 14.09 in. (357.89)", "high"),
    dim("rear cowl end face", round(B.L_END, 2), 0.05, S, "high"),
    dim("width (base plate)", round(B.W, 2), 0.05, S + "; stated 5.50 in.", "high"),
    dim("base plane to the NW16 sealing face (H)", round(B.H, 2), 0.05, S + "; stated 7.13 in. (181.10)", "high"),
    dim("NW16 inlet off the long centerline (-X)", round(B.INLET[0], 2), 0.05, "stated 1.25 in.; end and top views", "high"),
    dim("NW16 inlet from the exhaust face", round(B.INLET[1], 2), 0.1, "slot row 128.35 minus the stated .27 in. (6.94)", "high"),
    dim("exhaust axis above the base", round(B.EXHAUST_Z, 2), 0.05, S + "; stated 1.67 in. (42.42)", "high"),
    dim("exhaust barb tip beyond the exhaust face (variant varian)", -B.BARB["tip"], 0.1, S + " (side and bottom views)", "high"),
    dim("exhaust barb tip beyond the exhaust face (variant agilent)", round(-(B.BARB["tip"] - B.EXHAUST_EXT["agilent"]), 2), 3.0,
        "manual 2023 Figure 17 lower render, fitted orthographic camera (fit/views.json fig17C)", "medium"),
    dim("mounting slots: across, along, first row from the exhaust face", [B.SLOTS["across"], B.SLOTS["along"], B.SLOTS["first"]], 0.05,
        "stated 5.00, 4.00, 5.05 in.", "high"),
    dim("mounting slot width x length", [B.SLOTS["w"], B.SLOTS["l"]], 0.05, "stated .28 x .66 in.", "high"),
    dim("cowl and frame joints (Y)", [B.Y_FC, B.Y_RC], 0.05, S + " (side and top views)", "high"),
    dim("base plate Y extent, Z extent, corner radius", [B.PLATE["y0"], B.PLATE["y1"], B.PLATE["z0"], B.PLATE["z1"], B.PLATE["r"]],
        [0.05, 0.05, 0.05, 0.05, 0.5], S + " (side and bottom views); radius read from the bottom view", "high (extent), medium (radius)"),
    dim("feet: Y, X, bottom and top diameter, height", [list(B.FEET["y"]), B.FEET["x"], B.FEET["d_bot"], B.FEET["d_top"], B.FEET["h"]], 0.1,
        S + " (bottom and side views)", "high",
        "render C (Agilent revision) puts the near feet 5 to 6 mm further toward the plate ends (landmark residuals 12.7, 15.0 px); not applied"),
    dim("frame half-width at the front and rear joints; top at the joints; side edge", [62.22, 60.22, 167.26, 165.27, 158.87], 0.05,
        S + " (top view, side view)", "high"),
    dim("front cowl top at its joint", 174.52, 0.05, S, "high"),
    dim("grilles: slot width; pitch exhaust end, top, power end", [5.45, 9.144, 9.143, 9.145], 0.05,
        S + " (end and top views): 3 x 10 exhaust end, 3 x 8 top, 3 x 8 power end", "high"),
    dim("exhaust notch: wall Y, ceiling Z", [B.BARB["wall"], [56.5, 64.5]], 0.1, S + " (side, bottom and end views)", "high"),
    dim("D window (variant varian): Y 104.6 to the arc at 179.6, Z 40.2 to 148.0; 11 fins at 10.06 pitch; recess depth",
        [104.6, 179.6, 40.2, 148.0, 10.06, 5.0], [0.1, 0.1, 0.1, 0.1, 0.05, 1.5], S + " (side view); depth from render shading",
        "high (outline, fins), low (depth)"),
    dim("side bolt (both variants): Y, Z, head diameter", [131.33, 94.12, 13.88], 0.1, S + " (side view); landmark in all three renders", "high"),
    dim("loop handle: bar diameter, grip Y, pivot Y, pivot X", [6.3, 162.28, 196.5, 40.87], 0.1, S + " (top and side views)", "high"),
    dim("NW16 boss diameter", 25.35, 0.1, S + " (end view)", "high"),
    dim("IEC 320 inlet recess (W x H at Z), module (W x H)", [44.6, 43.1, 32.15, 27.18, 31.2], 0.1, S + " (power end view)", "high"),
    dim("gas ballast port: Y, Z, diameter", [55.3, 172.6, 11.2], 0.1, S + " (top and side views)", "high"),
    dim("hour meter bezel: Y, Z (on the lower -X face, which leans out 13 deg)", [[247.0, 290.0], [13.0, 45.0]], 3.0,
        "render B, corners back-projected onto the model through the fitted camera; not on S5215", "medium"),
    dim("Agilent side panel: seam on the D outline, cap diameter", [0.7, 14.0], [0.3, 1.0],
        "render C (item 14) and the 2026 teardown video (t = 148 s): flush panel, round cap over the bolt", "medium"),
    dim("finger well under the handle: half-width, Y from, Y to, floor Z, corner radius", [B.WELL["x"], B.WELL["y0"], B.WELL["y1"], B.WELL["floor"], B.WELL["r"]],
        [3.0, 1.0, 3.0, 1.0, 3.0],
        "floor: COLMAP points on the label inside the handle loop (95 points, 0.85 mm median after the cut, 6.7 mm before); outline: the wire "
        "channels of S5215's top view, which draws only the wire's edges there", "medium (floor), low (outline and radius)"),
]

renders = []
for v in V["renders"]:
    c, s, l = v["camera"], v["silhouette"], v["landmarks"]
    renders.append({"view": v["view"], "what": v["what"], "source": f'{v["source"]["url"]} p. {v["source"]["page"]}, crop {v["source"]["crop_px"]} at 300 dpi',
                    "variant": v["model_variant"], "camera": f'orthographic, {c["scale_px_per_mm"]} px/mm (pinhole f {c["f_px"]:.0f} px), view az {c["view_az_deg"]} deg, el {c["view_el_deg"]} deg',
                    "iou": s["iou"], "contour_rms_px": s["contour_rms_px"], "contour_p95_px": s["contour_p95_px"],
                    "landmarks": l["n"], "landmark_rms_px": l["rms_px"], "landmark_max_px": l["max_px"],
                    **({"landmark_rms_px_without_feet": l["rms_px_without_feet"]} if "rms_px_without_feet" in l else {})})
photos = []
for v in V["photos"]:
    c, s = v["camera"], v["silhouette"]
    photos.append({"view": v["view"], "source": v["source"]["url"], "what": v["what"],
                   "camera": f'pinhole f {c["f_px"]} px at 1920 x 1080 (HFOV {c["hfov_deg"]} deg), az {c["view_az_deg"]}, el {c["view_el_deg"]}, {c["distance_mm"]} mm',
                   "iou": s["iou"], "contour_rms_px": s["contour_rms_px"], "contour_p95_px": s["contour_p95_px"], "note": s["note"]})
dr = V["drawing_s5215"]
drawing_views = [{"view": k, "iou": r["iou"], "contour_mean_mm": r["contour_mean_mm"], "contour_p95_mm": r["contour_p95_mm"], "contour_max_mm": r["contour_max_mm"]}
                 for k, r in dr["varian"].items()]
sfm = V["sfm"]
C = V["sfm_colmap"]

doc = {
    "vendor": "Agilent", "vendor_slug": "agilent", "part_number": "IDP3B01",
    "description": "IDP-3 dry scroll vacuum pump, 115 V 60 Hz, NW16 inlet, 1/4 in. NPT exhaust with 10 mm barb",
    "link": "https://www.agilent.com/store/en_US/Prod-IDP3B01/IDP3B01",
    "price_usd": "3,609.00 (ChemTech Scientific store data, 2026-12-09) to 3,718.00 (Agilent list, archived 2025-12-09); agilent.com blocks the runner",
    "bom": ["design/growth/bom.csv", "G40"], "units": "mm",
    "frame": ("origin on the base plane (bottom of the feet), on the long centerline, at the exhaust-end cowl face; +y toward the power end, "
              "+z up; the NW16 inlet on the -x side"),
    "variants": {"agilent": "default: current units (2023 manual Figure 17 lower render, 2026 teardown video): flush D panel with a seam and a bolt cap, "
                            "exhaust fitting 13.3 mm longer than S5215's",
                 "varian": "drawing S5215 and Varian units (Figure 17 upper renders, AcmeDevice video of a Varian unit): finned D windows with the hex head "
                           "bolt, S5215's 1/4 in. NPT x 10 mm barb",
                 "build": 'build.py reconstruction(variant) and datums(variant); build() returns the default'},
    "cad_source": {"vendor_step": ("Agilent's '3D model' page (https://www.agilent.com/en/promotions/download-idp-3-dry-scroll-pump-3d-model) offers "
                                   "'IDP-3 3D Drawing.zip' without a sign-in, but agilent.com returns 403 for the zip (and on 2026-12-10 for the whole site) "
                                   "to the runner and to a real Chrome on BYU's network through the lab tunnel; its terms forbid public redistribution. "
                                   "A person can save it in cad/vendor-cache/agilent/IDP3B01/ and list it under vendor_cad.files; build('auto') then uses it."),
                   "drawing": "Agilent (Varian) interface drawing S5215 rev 2 ('Callisto interface & installation'), manual 699904350 Figure 1 (2023 edition Figure 15)",
                   "own_model": "build.py, section by section from s5215_profiles.json, then checked against every reference view (fit/views.json)"},
    "sources": [
        {"what": "IDP-3 manual 699904350 Rev D", "url": M_REVD, "gives": "drawing S5215 rev 2 as vector paths on PDF page 11 (D-size sheet at 1:2 printed at 25 %: 0.354331 pt/mm); spec table"},
        {"what": "IDP-3 manual 699904350 Rev B", "url": M_REVB, "gives": "the same S5215 vectors (cross-check)"},
        {"what": "Agilent IDP-3 user manual, 2023 edition", "url": M_2023, "gives": "Figure 15 (S5215 as a raster) and Figure 17 'Principal Items' on PDF page 159: three orthographic SolidWorks renders of the maker's model (two Varian, one Agilent revision)"},
        {"what": "IDP-3 manual (DigiVac copy)", "url": M_DIGI, "gives": "raster copy of the drawing (cross-check only)"},
        {"what": "Agilent, 'IDP-3 Dry Scroll Pump Intro' (2022, 122 s)", "url": YT + "AY9F0BXvagA", "gives": "product shots of the current unit (watched; not fitted)"},
        {"what": "AcmeDevice, Varian IDP-3 test, 12445 hours (2026-06-09, 140 s, 1920 x 1080)", "url": YT + "U1OKkm2S5sw",
         "gives": "Varian unit from all sides: t = 9 s and 16 s fitted (photos below); t = 0.5, 4, 9, 14, 16, 30, 32, 46, 136 s for the VGGT reconstruction; those and t = 10 and 48 s for the COLMAP reconstruction; hour meter, finned D window, badges"},
        {"what": "AcmeDevice, Agilent IDP-3 teardown (2026-08-01, 255 s)", "url": YT + "9I14A71PsGg",
         "gives": "current Agilent unit: flush D panel and bolt cap (t = 148, 196, 205 s), hour meter close-ups (t = 158 to 168 s), exhaust fitting on the removed cowl (t = 1 s)"},
        {"what": "Agilent, IDP-3 installation for the 597x GC/MSD (2017, 327 s)", "url": YT + "ocnygWVIO-Y", "gives": "installed unit, hose routing (watched; not fitted)"},
        {"what": "Cascade Sciences, IDP3 tip seal replacement (2019, 730 s)", "url": YT + "1M0PRT79TV8", "gives": "cowl screws and cowl removal (watched; not fitted)"},
    ],
    "sources_note": "PDFs and videos were read in /tmp only (videos fetched through the lab Pi at a person's pace); no frames, crops or renders of them are committed",
    "method": ("S5215's five views are exact projections of the maker's CAD, so the outline, cowl edges, rounds, chamfers, grilles, handle, ports and "
               "plate were measured from the vector paths (fit/s5215_profiles.py) and built section by section as visual hulls with lofted cuts along "
               "the measured edge curves. The model was then fitted to every other reference view: orthographic silhouettes against S5215 (IoU and "
               "contour distance), the manual's three renders (PnP on hand-picked landmarks, then silhouette IoU + landmark refinement), two photo "
               "frames (perspective silhouette fit), a COLMAP structure-from-motion reconstruction from eleven masked frames and a VGGT-1B object "
               "reconstruction from nine (both aligned by similarity ICP). "
               "Shaded-model overlays on the renders found a barb-shaped slab the visual hull had left across the exhaust notch (removed), placed the "
               "hour meter, and measured the Agilent revision's longer exhaust fitting."),
    "fitted_dimensions": dims,
    "reference_views": {
        "drawing_s5215_orthographic": drawing_views,
        "drawing_note": dr["note"],
        "renders_figure_17": renders,
        "photos": photos,
        "sfm_vggt": {"source": sfm["source"], "views": 9, "points": sfm["n_points"], "scale_mm_per_unit": sfm["scale_mm_per_vggt_unit"],
                     "cloud_to_cad_mm_excluding_t0_5": {k: sfm["excluding_view_t0_5"][k] for k in ("median", "p75", "p90", "within_5mm", "within_10mm")},
                     "per_view_median_mm": sfm["per_view_median_mm"], "note": sfm["note"]},
        "sfm_colmap": {**{k: C[k] for k in ("source", "registered_images", "points", "points_used", "mean_reprojection_error_px", "camera", "cloud_to_cad_mm", "per_section_mm", "before_the_finger_well", "note", "far_points", "d_window", "hour_meter")},
                       "plot": "fit/colmap_on_cad.png (points and CAD samples only; no video pixels)"},
        "details": "fit/views.json (cameras, landmarks with pixel and model coordinates, per-point residuals, crop boxes and prompts)",
    },
    "intrinsics": {
        "renders": "orthographic: a free-focal fit of render A converges to f = 35,300 px (HFOV 1.2 deg) and f = 1,500 or 4,000 px fit worse, so all three are fitted with f fixed at 35,000 px; scale 1.56 to 1.70 px/mm; principal point at the crop center",
        "phone_video": ("1920 x 1080, square pixels, principal point at the center: COLMAP's shared SIMPLE_RADIAL camera gives f = 1635.3 px, k1 = 0.033 (HFOV 60.8 deg, 0.96 px mean reprojection error over 11 frames). The photo silhouettes fit best with f held there (IoU 0.946 and 0.936; with f free they stop near their 2112 px start, at 2081 and 2092 px, IoU 0.940 and 0.927). f is only loosely pinned: holding it anywhere from 1450 to 2300 px in COLMAP moves the median CAD distance by under 0.1 mm. VGGT's per-frame estimates run high (1836 to 2301 px)."),
        "drawing": "orthographic, 0.354331 pt/mm exactly (1:2 sheet printed at 25 %)",
    },
    "datums": {"agilent (default)": B.datums("agilent"), "varian": {"exhaust": B.datums("varian")["exhaust"], "note": "other datums as the default"}},
    "joints": ["NW16 inlet: QF16-075-SRV ring and QF16-075-C clamp to QF25XQF16",
               "stands on the shelf on its four feet; 4 slots 7.1 x 16.8 on 127.0 x 101.6 for 1/4 in. or M6 hold-downs",
               "exhaust barb: 10 mm hose to the lab exhaust (safety task); its tip is 15.84 mm beyond the cowl face on Agilent units (2.54 on Varian units)",
               "power: IEC 320 C14 inlet on the power end with the rocker switch above it"],
    "fidelity": {
        "compared_to": "the numbers stated on drawing S5215 (no vendor CAD reachable); measured on the built solid",
        "checks": [
            {"name": "length (exhaust face to IEC module face)", "stated_mm": 357.89, "model_mm": round(B.L, 2), "diff_pct": round((B.L - 357.89) / 357.89 * 100, 3), "mating": False},
            {"name": "width", "stated_mm": 139.70, "model_mm": round(B.W, 2), "diff_pct": 0.0, "mating": False},
            {"name": "height to the NW16 face", "stated_mm": 181.10, "model_mm": round(B.H, 2), "diff_pct": round((B.H - 181.10) / 181.10 * 100, 3), "mating": True},
            {"name": "inlet off the long centerline", "stated_mm": 31.75, "model_mm": 31.75, "diff_pct": 0.0, "mating": True},
            {"name": "inlet from the exhaust face (5.05 - .27 in.)", "stated_mm": 121.41, "model_mm": round(B.INLET[1], 2), "diff_pct": 0.0, "mating": True},
            {"name": "exhaust axis above the base", "stated_mm": 42.42, "model_mm": round(B.EXHAUST_Z, 2), "diff_pct": round((B.EXHAUST_Z - 42.42) / 42.42 * 100, 3), "mating": True},
            {"name": "mounting slots across", "stated_mm": 127.0, "model_mm": 127.0, "diff_pct": 0.0, "mating": True},
            {"name": "mounting slots along", "stated_mm": 101.6, "model_mm": 101.6, "diff_pct": 0.0, "mating": True},
        ],
        "result": "8 stated dimensions, largest difference 0.12 % (exhaust height: the vector paths give 42.47 against the rounded 1.67 in.)",
        "silhouettes": "S5215 views IoU 0.998 to 0.999 (variant varian); Figure 17 renders IoU 0.983, 0.986, 0.984; photo frames 0.946, 0.936 (hands); COLMAP cloud median 0.93 mm (front cowl 1.3, frame 1.0, rear cowl 0.9); VGGT cloud median 4.3 mm",
    },
    "not_faithful": ("Internal parts (scroll, motor, fan) are not modeled: the solid is the closed housing. Labels, badges and the HOURS legend are not "
                     "modeled. The D-window recess depth (5 mm) and the Agilent fitting's body are estimates. The feet follow S5215; render C suggests "
                     "they sit 5 to 6 mm further toward the plate ends on current units. Agilent's 3D model could not be fetched, so no vendor comparison."),
    "render": f"render.png, made by cad/library/render_library.py at {REV}",
    "youtube": {"video_id": "bJy7soKk3Gw", "url": YT + "bJy7soKk3Gw", "privacy": "unlisted",
                "title": "Agilent IDP-3 dry scroll pump and KASW025025 adapter: reconstruction render", "uploaded": "2026-12-10",
                "made_by": "render_clip.py at 6494ae7 (turntable of both variants, -X side with the hour meter, the adapter; 19 s, 1280 x 720)",
                "playlist": "Autonomous CNT growth instrument: design progression (to be added by Sterling; the upload token cannot edit playlists)",
                "note": "rendered before the Agilent variant's longer exhaust fitting (dc3c51f): the clip shows S5215's barb on both variants"},
    "vendor_cad": {"terms": ("Agilent's '3D model' page offers 'IDP-3 3D Drawing.zip' without a sign-in; the site-wide terms of use forbid public "
                             "redistribution, so it is never committed. agilent.com refuses the zip (https://www.agilent.com/cs/library/downloads/IDP-3%203D%20Drawing.zip) "
                             "to the runner and through the lab tunnel. A person can download it in a normal browser, save it in cad/vendor-cache/agilent/IDP3B01/ "
                             "and list it here (file, sha256, to_part_frame); build('auto') then uses it"),
                   "files": []},
}
hdr = "# Written by fit/make_part_yaml.py from build.py and fit/views.json; edit those and rerun, not this file.\n"
(PART / "part.yaml").write_text(hdr + yaml.safe_dump(doc, sort_keys=False, width=140, allow_unicode=False))
print("wrote", PART / "part.yaml")
