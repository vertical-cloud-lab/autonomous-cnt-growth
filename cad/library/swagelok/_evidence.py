"""Evidence behind the Swagelok reconstructions: sources, per-feature values with uncertainty, and the
validation of each model against every reference view (catalog art, drawings, product photos).

The numbers were measured on 2026-12-10 in /tmp (Swagelok's catalog art and product photos are its copyright
and are never committed; they are cited here by URL and page). _write_yaml.py copies this into each part.yaml.

How the numbers were made (see RECONSTRUCTION.md):
- Vector cutaways (MS-01-140): polygons read from the PDF and mapped to mm by an orthographic camera with
  separate axial and radial scales (pt/mm), fitted to the table dimensions; a part's section in the art's
  plane is rasterized at 0.02 to 0.05 mm and compared: IoU, and the symmetric outline distance (RMS, p95).
- Raster drawings (500 or 600 dpi renders of the catalog page): silhouette mask, orthographic camera with
  two scales and an offset fitted by maximizing IoU (coarse grid, then Nelder-Mead).
- Product photos (1024 x 1024, swagelok.com): SAM 2.1 (hiera-small, box prompt) masks; a threshold mask
  bounds the mask uncertainty (IoU between the two). Camera: azimuth, elevation, roll, scale, image offset
  and 1/distance; the focal length f = scale x distance is profiled over distance (2000 to 200 mm) and the
  range within 0.002 IoU of the best is reported. No EXIF; distortion is not identifiable from a single
  silhouette and is taken as zero (studio product shots); the principal point is not separable from the
  image offset of the part's center (weak-perspective model) and is not reported.
- Reprojection error: symmetric distance between the model's and the reference's outlines, in pixels of
  the reference image and in mm through the fitted scale.
"""
from __future__ import annotations

CAT = "https://www.swagelok.com/downloads/webcatalogs/en"
PHOTO = "https://www.swagelok.com/assets/images/product_images/large/{}.jpg?impolicy=product"

DOCS = {
    "MS-01-140": (f"{CAT}/ms-01-140.pdf", "Swagelok MS-01-140 rev AJ (February 2026), Gaugeable Tube Fittings and Adapter Fittings"),
    "MS-13-151": (f"{CAT}/ms-13-151.pdf", "Swagelok MS-13-151 rev P (June 2025), An Installer's Pocket Guide for Swagelok Tube Fittings"),
    "MS-01-107": (f"{CAT}/ms-01-107.pdf", "Swagelok MS-01-107 rev W (October 2023), Tubing Data"),
    "MS-01-176": (f"{CAT}/ms-01-176.pdf", "Swagelok MS-01-176 rev N (December 2025), Check Valves"),
    "MS-01-92": (f"{CAT}/ms-01-92.pdf", "Swagelok MS-01-92 rev N (February 2026), Filters"),
    "MS-01-165": (f"{CAT}/ms-01-165.pdf", "Swagelok MS-01-165 rev P (January 2023), DP Series Diaphragm Valves"),
    "MS-01-142": (f"{CAT}/ms-01-142.pdf", "Swagelok MS-01-142 rev P (September 2025), Metering Valves, S, M, L and 31 Series"),
}


def doc(key: str, gives: str, confidence: str = "high", page: str = "") -> dict:
    url, what = DOCS[key]
    return {"what": what + (f", {page}" if page else ""), "url": url, "gives": gives, "confidence": confidence}


def photo(name: str, gives: str, confidence: str) -> dict:
    return {"what": f"Swagelok product image '{name}' (1024 x 1024, one three-quarter view on white; never committed)",
            "url": PHOTO.format(name), "gives": gives, "confidence": confidence}


IV = "https://www.idealvac.com/files/images/{}.jpg"
# Distributor stock photos state no size. The nut-scale scan sizes them: each nut's radial size is multiplied by g
# about its port axis and the pose refitted; against the 1/4 in. body, 1/4 in. proportions peak at g = 1.00,
# 3/8 in. at 1.08 and 1/2 in. at 1.16 (nut across flats over end-to-end length, MS-01-140 tables).


def iv_photo(name: str, page: str, gives: str, confidence: str) -> dict:
    return {"what": f"Ideal Vacuum (distributor) photo '{name}' on its {page} product page (740 x 740, size not stated; never committed)",
            "url": IV.format(name), "gives": gives, "confidence": confidence}


# ------------------------------------------------------------------------------------- the 1/4 in. joint
JOINT_SOURCES = [
    doc("MS-01-140", "D 0.60 in. (nut back face to tube stop, finger-tight), E 0.19 in. minimum bore, nut 9/16 in. hex x "
        "0.50 in.; every table value used exactly", "high", "dimension tables pp. 14-57"),
    doc("MS-01-140", "the joint cutaway (nut, front and back ferrules, camming mouth, tube stop, socket, 7/16-20 threads) "
        "as vector polygons, read exactly and mapped to mm", "high (calibrated, +-0.25 mm)", "p. 17 art"),
    doc("MS-01-140", "make-up: 1-1/4 turns from finger-tight for 1/4 in. and larger", "high", "p. 70"),
    {"what": "ASME B1.1 unified inch screw threads, 7/16-20 UNF class 2A/2B (the standard; no copy committed)", "url": "",
     "gives": "thread major and minor diameters (the body and nut threads are drawn as 60 deg rings on these)", "confidence": "high"},
    {"what": "Swagelok MS-05-62 (2004), tube fitting make-up note (via a distributor; read by a research subagent)", "url": "",
     "gives": "nut travel 0.050 in. per turn (= the 1.27 mm pitch) and 0.0625 in. at 1-1/4 turns: agrees with the model's 1.5875 mm advance",
     "confidence": "medium"},
    {"what": "US3103373A (Lennon and Zahuranec, 1963) and US7066496B2 (Williams and Bennett), two-ferrule fitting patents",
     "url": "https://patents.google.com/patent/US3103373A", "gives": "camming-mouth and ferrule angles; the patents prefer a 20 deg "
     "camming surface (40 deg included) where the p. 17 art measures 16.7 deg; the art is used (it is the product drawing), the "
     "conflict is recorded", "confidence": "medium (angles only)"},
]

JOINT_RECON = [
    {"feature": "insertion D, tube stop to nut back face (finger-tight)", "value_mm": 15.24, "sd_mm": 0.0, "source": "MS-01-140 tables, 0.60 in.", "confidence": "high"},
    {"feature": "nut hex across flats x length", "value_mm": "14.29 x 12.70", "sd_mm": 0.0, "source": "MS-01-140, 9/16 in. x 0.50 in.", "confidence": "high"},
    {"feature": "nut front face from the stop (finger-tight)", "value_mm": 2.54, "sd_mm": 0.05, "source": "D - L; p. 17 art 2.57", "confidence": "high"},
    {"feature": "nut hex corners between the 30 deg chamfers (z from the stop)", "value_mm": "3.11 to 11.85", "sd_mm": 0.1, "source": "p. 17 art", "confidence": "high"},
    {"feature": "nut collar radius behind the hex, drive-cone shoulder, last thread ridge", "value_mm": "7.16; 12.62; 10.00", "sd_mm": 0.1, "source": "p. 17 art (7.16, 12.64, 10.00)", "confidence": "high"},
    {"feature": "body socket end face from the stop", "value_mm": 8.0, "sd_mm": 0.1, "source": "p. 17 art 8.03", "confidence": "high"},
    {"feature": "camming mouth half-angle, through (z 4.74, r 3.15)", "value_mm": "16.7 deg", "sd_mm": "1 deg", "source": "p. 17 art (patents prefer 20 deg: conflict recorded)", "confidence": "medium"},
    {"feature": "front ferrule: length, largest OD", "value_mm": "5.25; 9.24", "sd_mm": 0.08, "source": "p. 17 art polygon", "confidence": "high"},
    {"feature": "back ferrule: length, largest OD", "value_mm": "2.40; 9.32", "sd_mm": 0.08, "source": "p. 17 art polygon", "confidence": "high"},
    {"feature": "threads: 7/16-20 UNF, external 11.05 / 9.52, internal 11.20 / 9.75 (major / minor)", "value_mm": "1.27 pitch", "sd_mm": 0.05, "source": "ASME B1.1 2A/2B; drawn as rings, the nut's ridges in the body's grooves", "confidence": "high (diameters), cosmetic (rings, not a helix)"},
    {"feature": "thread runout behind the stop, relief radius", "value_mm": "-0.68; 4.65", "sd_mm": 0.15, "source": "p. 17 art", "confidence": "medium"},
    {"feature": "made up: nut advance 1-1/4 turns", "value_mm": 1.5875, "sd_mm": 0.0, "source": "MS-01-140 p. 70 x 1.27 mm pitch (MS-05-62 agrees)", "confidence": "high"},
]

JOINT_VALIDATION = {
    "reference": "MS-01-140 p. 17 joint cutaway (vector art)",
    "camera": {"model": "orthographic, two scales", "axial_pt_per_mm": 2.3974, "radial_pt_per_mm": 2.2804, "aspect": 1.051,
               "calibrated_on": "D 0.60 in. and nut L 0.50 in. (axial); nut 9/16 in. hex across corners, the 1/4 in. tube and the 7/16 in. thread (radial)",
               "residuals_mm": "D and L 0.02 to 0.03; across corners, tube OD and thread 0.02 to 0.10"},
    "components": [
        {"part": "nut", "iou": 0.943, "outline_rms_mm": 0.165, "outline_max_mm": 0.565, "outline_rms_px_at_art": 4.95},
        {"part": "front ferrule", "iou": 0.904, "outline_rms_mm": 0.049, "outline_max_mm": 0.08, "outline_rms_px_at_art": 1.47},
        {"part": "back ferrule", "iou": 0.913, "outline_rms_mm": 0.045, "outline_max_mm": 0.075, "outline_rms_px_at_art": 1.34},
        {"part": "body socket and stop (z > -2.4 from the stop)", "iou": 0.876, "outline_rms_mm": 0.105, "outline_max_mm": 0.24, "outline_rms_px_at_art": 3.16},
    ],
    "note": "Section in the plane through two hex corners. The ferrules' IoU is low only because they are thin: their outlines sit "
            "0.05 mm off the art, which is the deliberate 0.05 mm radial clearance (CLR) that keeps the tube, ferrules and body from "
            "touching in the model. The 'px_at_art' column is at 300 dpi.",
}


def _mask(agree: float) -> str:
    return f"SAM 2.1 hiera-small, box prompt; threshold mask vs SAM IoU {agree} (the threshold mask takes in the shadow)"


def _mask_pts(agree: float) -> str:
    return (f"SAM 2.1 hiera-small, 12 positive and 12 negative point prompts (a box prompt took the whole frame); "
            f"threshold mask vs SAM IoU {agree} (the threshold mask takes in the shadow halo)")


# --------------------------------------------------------------------------------------- per-part evidence
EVIDENCE = {
    "swagelok/SS-400-3": {
        "sources": [
            doc("MS-01-140", "A 2.12 in., Ax 1.06 in., D 0.60, E 0.19, F 1/2 in. (Union Tee, -400-3)", "high", "p. 40 table"),
            doc("MS-01-140", "the tee body's cutaway (forged T, arm end faces, inner fillets, branch bore ending at the run)", "high (+-0.3 mm)", "p. 40 art"),
            photo("SS-810-3", "the forged shape and the flats (a 1/2 in. tee: proportions not used)", "low"),
            iv_photo("Swagelok-Tee-Union-1", "SS-400-3", "a silhouette check (supplementary view below); the nut-scale scan "
                     "fits 1/4 in. proportions, not 1/2 in.", "low to medium"),
            {"what": "Swagelok's STEP of SS-400-3 (TraceParts, Swagelok Company catalog, STEP AP214; issue 50). Cached for checks "
                     "only, never committed: see vendor_cad",
             "url": "https://www.traceparts.com/en/product/swagelok-company-union-tee-fractional-ss4003?CatalogPath=SWAGELOK_1244912171%3ASWAGELOK_COMPANY.070.130.010&Product=90-14122021-064789",
             "gives": "the arm end faces, the thread relief and lead-in, and a CAD-true nut (hex 0.064 mm under the catalog's); "
                      "a simplified envelope otherwise (no ferrules or thread form, tube socket line-to-line)", "confidence": "high"},
        ],
        "recon": [
            {"feature": "end to end A, nuts finger-tight", "value_mm": 53.85, "sd_mm": 0.13, "source": "MS-01-140 p. 40, 2.12 in.", "confidence": "high"},
            {"feature": "center to the branch nut's back face Ax", "value_mm": 26.92, "sd_mm": 0.13, "source": "MS-01-140 p. 40, 1.06 in.", "confidence": "high"},
            {"feature": "body flats F (thickness, and the arms' height)", "value_mm": 12.7, "sd_mm": 0.0, "source": "MS-01-140 p. 40, 1/2 in.", "confidence": "high"},
            {"feature": "center to each arm's end face", "value_mm": 9.144, "sd_mm": 0.0,
             "source": "Swagelok's STEP via TraceParts (issue 50; the p. 40 art read 8.3 +-0.3)", "confidence": "high"},
            {"feature": "inner fillet radius", "value_mm": 1.5, "sd_mm": 0.3, "source": "p. 40 art (section fit below); the STEP draws sharp corners", "confidence": "medium"},
            {"feature": "thread relief radius, to the tube stop's plane; 45 deg thread lead-in from there", "value_mm": 4.477, "sd_mm": 0.0,
             "source": "Swagelok's STEP via TraceParts (issue 50; the shared joint's p. 17 art reading is 4.65, to 0.98 behind the stop)", "confidence": "high"},
            {"feature": "nut across flats: 9/16 in. in the default (catalog SS-402-1 G); the file's in the CAD-true variant drawing(nut='cad')", "value_mm": "14.2875; 14.224", "sd_mm": 0.0,
             "source": "MS-01-140 (SS-402-1 G); Swagelok's STEP via TraceParts, whose hex is 0.064 mm smaller and whose collar matches its hex (issue 50)", "confidence": "high"},
            {"feature": "branch bore ends at the run's axis (far wall solid)", "value_mm": "-", "sd_mm": None, "source": "p. 40 art", "confidence": "high"},
        ],
        "views": [
            {"id": "MS-01-140 p. 40 art", "kind": "vector cutaway, body section in the T's plane (art polygons 298, 301, 302)",
             "camera": {"model": "orthographic, two scales", "sx_pt_per_mm": 2.2859, "sy_pt_per_mm": 2.2491, "aspect": 1.0163},
             "iou": 0.860, "outline_rms_mm": 0.212, "outline_p95_mm": 0.40,
             "note": "residual: the thread rings' phase against the art's drawn threads and the art's 0.4 mm narrower run bore. "
                     "Fitted with the 8.3 mm arms read from this art, before issue 50 took 9.144 from Swagelok's STEP"},
            {"id": "distributor photo Swagelok-Tee-Union-1 (supplementary)",
             "kind": "stock photo on the SS-400-3 product page, front view with the branch down; size not stated", "image_px": [740, 740],
             "camera": {"model": "perspective (weak)", "az_deg": 14.2, "el_deg": 4.54, "roll_deg": 1.76, "scale_px_per_mm": 12.927,
                        "f_px": "orthographic best (IoU within 0.001 for f >= 12,900 px)"},
             "nut_angles_deg": [4.0, 17.0, 45.0],
             "iou": 0.926, "outline_rms_px": 9.85, "outline_rms_mm": 0.762, "outline_p95_px": 24.07, "mask": _mask(0.960),
             "note": "supplementary, not used for any dimension. Each nut's angle about its axis was fitted (IoU 0.918 with the "
                     "nuts as modeled). Nut-scale scan: IoU 0.926 at g 1.00, 0.929 at 1.04, 0.924 at 1.08, 0.914 at 1.16, so "
                     "the photo fits a 1/4 in. tee better than a 1/2 in. one; 3/8 in. is not excluded by this view alone. "
                     "Residual: the branch nut reads larger than the weak-perspective model allows."},
        ],
    },
    "swagelok/SS-400-4": {
        "sources": [
            doc("MS-01-140", "A 2.12 in. both ways, D, E, F 1/2 in. (Union Cross, -400-4)", "high", "p. 46 table"),
            doc("MS-01-140", "no cross cutaway: the arms are the tee's (p. 40 art)", "medium", "p. 40 art"),
            photo("SS-810-4", "the forged cross shape (a 1/2 in. cross: proportions not used)", "low"),
            iv_photo("Swagelok-Cross-Union-1", "SS-400-4", "front view of a cross: silhouette check of the four arms "
                     "(supplementary view below); the nut-scale scan fits 1/4 in. proportions", "medium"),
            iv_photo("Swagelok-Cross-Unions-3", "SS-400-4", "three-quarter view of a cross: second silhouette check", "low to medium"),
        ],
        "recon": [
            {"feature": "end to end A, nuts finger-tight (both directions)", "value_mm": 53.85, "sd_mm": 0.13, "source": "MS-01-140, 2.12 in.", "confidence": "high"},
            {"feature": "body flats F", "value_mm": 12.7, "sd_mm": 0.0, "source": "MS-01-140, 1/2 in.", "confidence": "high"},
            {"feature": "center to each arm's end face; inner fillets", "value_mm": "8.3; 1.5", "sd_mm": 0.5,
             "source": "the tee's p. 40 art (no cross art); consistent with two distributor photos of a cross (IoU 0.93 and 0.90)", "confidence": "medium"},
        ],
        "views": [
            {"id": "MS-01-140 p. 40 art (tee)", "kind": "the tee's section stands in for the cross (same forging family, same A and F)",
             "camera": {"model": "orthographic, two scales", "sx_pt_per_mm": 2.2859, "sy_pt_per_mm": 2.2491},
             "iou": 0.860, "outline_rms_mm": 0.212, "outline_p95_mm": 0.40, "note": "inherited from SS-400-3; there is no cross art"},
            {"id": "distributor photo Swagelok-Cross-Union-1 (supplementary)",
             "kind": "stock photo on the SS-400-4 product page, the marked face seen about 25 deg off normal; size not stated", "image_px": [740, 740],
             "camera": {"model": "perspective (weak)", "az_deg": -0.8, "el_deg": 24.99, "roll_deg": 0.0, "scale_px_per_mm": 13.107,
                        "f_px": "orthographic best (IoU 0.002 lower at f 26,000 px)"},
             "nut_angles_deg": [8.0, 30.0, 56.0, 4.0],
             "iou": 0.929, "outline_rms_px": 12.08, "outline_rms_mm": 0.922, "outline_p95_px": 24.0, "mask": _mask_pts(0.937),
             "note": "supplementary, not used for any dimension. Nut angles fitted (IoU 0.922 with the nuts as modeled). "
                     "Nut-scale scan: IoU 0.929 at g 1.00 and 1.04, 0.918 at 1.08, 0.884 at 1.16: 1/4 in. proportions, not "
                     "3/8 or 1/2 in. The silhouette can't tell the camera above the face from below it (the cross is symmetric)."},
            {"id": "distributor photo Swagelok-Cross-Unions-3 (supplementary)",
             "kind": "stock photo on the SS-400-4 product page, three-quarter view with the arms on the diagonals (model turned 45 deg about Y first)",
             "image_px": [740, 740],
             "camera": {"model": "perspective (weak)", "az_deg": 15.61, "el_deg": 15.03, "roll_deg": 3.14, "scale_px_per_mm": 14.684,
                        "f_px": "orthographic best (IoU 0.003 lower at f 29,000 px)"},
             "nut_angles_deg": [3.0, 35.0, 0.0, 0.0],
             "iou": 0.900, "outline_rms_px": 18.21, "outline_rms_mm": 1.24, "outline_p95_px": 43.85, "mask": _mask_pts(0.901),
             "note": "supplementary, not used for any dimension. Nut-scale scan peaks at g 1.04 (IoU 0.902; 0.900 at 1.00, "
                     "0.897 at 1.08, 0.871 at 1.16). Residual: two nuts' brightest highlights merge with the white background, "
                     "and the mask loses part of their edges."},
        ],
    },
    "swagelok/SS-400-9": {
        "sources": [
            doc("MS-01-140", "A 1.06 in. center to nut back face, D, E, F 1/2 in. (Union Elbow, -400-9)", "high", "p. 33 table"),
            doc("MS-01-140", "the elbow body's cutaway (arm faces, back corner radius, drilled bores meeting at the corner)", "high (+-0.3 mm)", "p. 33 art"),
            photo("SS-810-9", "the forged shape (a 1/2 in. elbow: proportions not used)", "low"),
            iv_photo("Swagelok-90-Degree-Elbow-Union-3", "SS-400-9", "checked and not used: the nut-scale scan peaks at g 1.12 "
                     "(IoU 0.946, against 0.900 at 1.00), so the photo shows a larger elbow (3/8 or 1/2 in.)", "not used"),
        ],
        "recon": [
            {"feature": "center to each nut's back face A", "value_mm": 26.92, "sd_mm": 0.13, "source": "MS-01-140 p. 33, 1.06 in.", "confidence": "high"},
            {"feature": "body flats F", "value_mm": 12.7, "sd_mm": 0.0, "source": "MS-01-140 p. 33, 1/2 in.", "confidence": "high"},
            {"feature": "center to each arm's end face; back corner radius", "value_mm": "8.9; 6.35", "sd_mm": 0.3, "source": "p. 33 art (section fit below)", "confidence": "high"},
            {"feature": "bores drilled to the far side of each other (no through hole at the back corner)", "value_mm": "-", "sd_mm": None, "source": "p. 33 art", "confidence": "high"},
        ],
        "views": [
            {"id": "MS-01-140 p. 33 art", "kind": "vector cutaway, body section in the elbow's plane (art polygons 19 and 22)",
             "camera": {"model": "orthographic, two scales", "sx_pt_per_mm": 2.2396, "sy_pt_per_mm": 2.2287, "aspect": 1.0049},
             "iou": 0.872, "outline_rms_mm": 0.245, "outline_p95_mm": 0.40,
             "note": "residual: the thread rings' phase, and the art's drill-point cone in the bore corner (not modeled)"},
        ],
    },
    "swagelok/SS-400-1-2": {
        "sources": [
            doc("MS-01-140", "A 1.29 in. (thread end to nut back face), D, E, F 1/2 in. hex (Male Connector, -400-1-2)", "high", "p. 17 table"),
            doc("MS-01-140", "the male connector cutaway is a larger-NPT connector (its thread end is 21.6 mm from the stop, "
                "against 17.5 mm here): only its tube end (socket, stop, hex face) applies", "medium", "p. 17 art"),
            {"what": "ASME B1.20.1 general-purpose pipe threads, 1/8-27 NPT (the standard; no copy committed)", "url": "",
             "gives": "OD 0.405 in., L4 0.392 in. thread length, L1 0.180 in. hand-tight engagement, 1:16 taper", "confidence": "high"},
            {"what": "MS-13-151 p. 45 photo of a male connector (314 x 146 px side view; never committed), identified as the "
                     "sibling SS-400-1-4: its NPT is 0.81 of the nut's height (1/4 NPT 0.83, 1/8 NPT 0.62) and its body hex is as "
                     "tall as the 9/16 in. nut", "url": DOCS["MS-13-151"][0],
             "gives": "the shared tube end and the hex-face rule, checked on a built sibling (supplementary view below)", "confidence": "medium"},
        ],
        "recon": [
            {"feature": "thread end to nut back face A", "value_mm": 32.77, "sd_mm": 0.13, "source": "MS-01-140 p. 17, 1.29 in.", "confidence": "high"},
            {"feature": "body hex", "value_mm": 12.7, "sd_mm": 0.0, "source": "MS-01-140 p. 17, 1/2 in.", "confidence": "high"},
            {"feature": "1/8-27 NPT: OD, thread length L4, hand-tight L1", "value_mm": "10.29; 9.96; 4.57", "sd_mm": 0.0, "source": "ASME B1.20.1", "confidence": "high"},
            {"feature": "engagement when made up (L1 + 3 turns)", "value_mm": 7.39, "sd_mm": 0.94, "source": "ASME B1.20.1 practice, 2 to 3 turns past hand-tight", "confidence": "medium"},
            {"feature": "hex NPT-side face 7.30 behind the stop; tube-side face 2.48 behind it; neck radius", "value_mm": "7.30; 2.48; 4.75", "sd_mm": 0.5,
             "source": "p. 17 art of the 1/4 NPT sibling; the rule checked on the sibling's MS-13-151 p. 45 photo (IoU 0.952), which "
                       "puts the NPT-side face 0.2 to 0.3 mm further, at the thread start; carried over to the 1/8 NPT body (assumed)",
             "confidence": "medium"},
        ],
        "views": [
            {"id": "MS-01-140 p. 17 art (larger-NPT connector body)", "kind": "vector cutaway, body section; only the tube end is the same part",
             "camera": {"model": "orthographic, two scales", "axial_pt_per_mm": 2.3974, "radial_pt_per_mm": 2.2804},
             "iou": 0.59, "outline_rms_mm": 1.159, "outline_p95_mm": 2.72,
             "note": "the mismatch is the NPT end (a different size in the art); the tube end matches (see joint_validation)"},
            {"id": "MS-13-151 p. 45 photo (sibling SS-400-1-4, supplementary)",
             "kind": "catalog product photo, side view; fitted with a sibling built by the same rules (A 1.49 in., 9/16 in. hex, "
                     "1/4-18 NPT; built in /tmp, not committed)", "image_px": [314, 146],
             "camera": {"model": "perspective (weak)", "az_deg": 2.36, "el_deg": 18.39, "roll_deg": 0.75, "scale_px_per_mm": 7.293,
                        "f_px": "not identified (IoU within 0.002 from f 2,200 px to orthographic)"},
             "nut_angles_deg": [0.0],
             "iou": 0.952, "outline_rms_px": 2.12, "outline_rms_mm": 0.291, "outline_p95_px": 5.0,
             "mask": "SAM 2.1 hiera-small, box prompt; threshold mask (filled column by column: it loses the nut's blown-out face) vs SAM IoU 0.979",
             "note": "supplementary: checks the tube end and the hex-face rule SS-400-1-2 shares, not its NPT end. The elevation "
                     "stands in for both hexes' angle about the axis (the nut alone, freed, stays at 0). Residuals of about 2 px "
                     "(0.27 mm): the photo's hex runs up to the NPT thread, 0.2 to 0.3 mm past the 7.30 mm rule, and its nut sits "
                     "that much further out."},
        ],
    },
    "swagelok/SS-400-61": {
        "sources": [
            doc("MS-01-140", "A 2.27 in., D, E, F 5/8 in., panel hole 29/64 in., panel 0.06 to 0.40 in. (Bulkhead Union, -400-61)", "high", "p. 16 table"),
            doc("MS-01-140", "the bulkhead union cutaway: body hex, pilot collar, undercut, panel thread, locknut", "high (+-0.25 mm)", "p. 16 art"),
            {"what": "MS-13-151 p. 44 photo of a bulkhead union in a panel (397 x 143 px; never committed)", "url": DOCS["MS-13-151"][0],
             "gives": "silhouette check of the body, locknut and both nuts with a panel between", "confidence": "medium"},
            photo("SS-810-61", "the locknut's chamfers (a 1/2 in. part: proportions not used)", "low"),
        ],
        "recon": [
            {"feature": "end to end A, nuts finger-tight", "value_mm": 57.66, "sd_mm": 0.13, "source": "MS-01-140 p. 16, 2.27 in.", "confidence": "high"},
            {"feature": "body hex and locknut F", "value_mm": 15.88, "sd_mm": 0.0, "source": "MS-01-140 p. 16, 5/8 in.", "confidence": "high"},
            {"feature": "panel hole; panel thickness min / max", "value_mm": "11.51; 1.52 / 10.16", "sd_mm": 0.0, "source": "MS-01-140 p. 16, 29/64 in.; 0.06 / 0.40 in.", "confidence": "high"},
            {"feature": "body hex z range (panel face at -5.09)", "value_mm": "-10.60 to -5.09", "sd_mm": 0.25, "source": "p. 16 art", "confidence": "high"},
            {"feature": "pilot collar 11.43 dia (z -5.09 to -4.21), undercut r 4.62, panel thread z -2.38 to 9.85", "value_mm": "11.43; 4.62", "sd_mm": 0.25, "source": "p. 16 art", "confidence": "high"},
            {"feature": "locknut thickness", "value_mm": 5.62, "sd_mm": 0.25, "source": "p. 16 art", "confidence": "high"},
        ],
        "views": [
            {"id": "MS-01-140 p. 16 art (body)", "kind": "vector cutaway, body section (art polygon 19)",
             "camera": {"model": "orthographic, two scales", "sx_pt_per_mm": 2.3334, "sy_pt_per_mm": 2.2830, "center_pt": [139.314, 104.190]},
             "iou": 0.868, "outline_rms_mm": 0.183, "outline_p95_mm": 0.48},
            {"id": "MS-01-140 p. 16 art (locknut)", "kind": "vector cutaway, locknut section (art polygon 33)",
             "camera": {"model": "same as above"}, "iou": 0.816, "outline_rms_mm": 0.264, "outline_p95_mm": 0.44},
            {"id": "MS-13-151 p. 44 photo", "kind": "photo of the union through a panel; model posed with a 7.8 mm panel gap (the best of 0 to 7.8 mm tried)",
             "camera": {"model": "perspective (weak)", "az_deg": 3.49, "el_deg": -3.19, "roll_deg": -0.40, "scale_px_per_mm": 6.33,
                        "f_px": "not identified (orthographic best; IoU within 0.005 down to f 1,300 px)"},
             "image_px": [397, 143], "iou": 0.948, "outline_rms_px": 2.30, "outline_rms_mm": 0.364, "outline_p95_px": 5.0, "mask": _mask(0.974),
             "note": "panel gaps 0, 1.5, 3.0, 4.5 and 6.3 mm gave IoU 0.85 to 0.92: the photo's panel is about 8 mm thick"},
        ],
    },
    "swagelok/SS-4C-1_3": {
        "sources": [
            doc("MS-01-176", "A 2.35 in. (1/4 in. tube fitting ends), B 5/8 in. body hex, C 9/16 in. nut; cracking 1/3 psig, Cv 0.47", "high", "p. 11 table"),
            doc("MS-01-176", "the C series side view: body hexes, barrel, the groove where the halves screw together, cones", "high (+-0.3 mm)", "p. 11 drawing"),
            photo("SS-4C-1", "the same body and ends (1 psig spring): silhouette check", "high"),
        ],
        "recon": [
            {"feature": "end to end A, nuts finger-tight", "value_mm": 59.69, "sd_mm": 0.13, "source": "MS-01-176 p. 11, 2.35 in.", "confidence": "high"},
            {"feature": "body hex B; nut hex C", "value_mm": "15.88; 14.29", "sd_mm": 0.0, "source": "MS-01-176 p. 11, 5/8 and 9/16 in.", "confidence": "high"},
            {"feature": "body hexes |z| 7.15 to 11.8; barrel 15.75 dia", "value_mm": "7.15-11.8; 15.75", "sd_mm": 0.3, "source": "p. 11 drawing (fit below)", "confidence": "high"},
            {"feature": "joint groove |z| 6.76 to 7.15, root r 6.6; cone r 6.2 to 4.75 over 2.0", "value_mm": "6.6; 2.0", "sd_mm": 0.3, "source": "p. 11 drawing", "confidence": "medium"},
        ],
        "views": [
            {"id": "MS-01-176 p. 11 drawing", "kind": "side view, 500 dpi render of the page",
             "camera": {"model": "orthographic, two scales", "sx_px_per_mm": 17.9446, "sy_px_per_mm": 17.4911, "aspect": 1.0259},
             "iou": 0.974, "outline_rms_px": 3.31, "outline_rms_mm": 0.187, "outline_p95_px": 7.0},
            {"id": "photo SS-4C-1", "kind": "product photo, three-quarter view", "image_px": [1024, 1024],
             "camera": {"model": "perspective (weak)", "az_deg": 34.77, "el_deg": 13.36, "roll_deg": -3.55, "scale_px_per_mm": 15.67,
                        "f_px": 15671, "f_range_px": "6,200 to 31,000 (IoU within 0.002)", "distance_mm": 1000},
             "iou": 0.957, "outline_rms_px": 5.41, "outline_rms_mm": 0.345, "outline_p95_px": 11.4, "mask": _mask(0.859)},
        ],
    },
    "swagelok/SS-4FW-7": {
        "sources": [
            doc("MS-01-92", "A 2.15 in. (1/4 in. tube fitting ends), 1 in. body hexes, 0.187 in. bore; 7 micron element", "high", "p. 6 table"),
            doc("MS-01-92", "the FW side view: two body hexes, the welded waist, end cones", "high (+-0.3 mm)", "p. 6 drawing"),
            photo("SS-4FW-15", "the same body and ends (15 micron element): silhouette check", "high"),
        ],
        "recon": [
            {"feature": "end to end A, nuts finger-tight", "value_mm": 54.61, "sd_mm": 0.13, "source": "MS-01-92, 2.15 in.", "confidence": "high"},
            {"feature": "body hex across flats", "value_mm": 25.4, "sd_mm": 0.0, "source": "MS-01-92, 1 in.", "confidence": "high"},
            {"feature": "bore", "value_mm": 4.75, "sd_mm": 0.0, "source": "MS-01-92, 0.187 in.", "confidence": "high"},
            {"feature": "body hexes |z| 2.75 to 9.5; waist 24.0 dia; cone r 6.45 to 4.9 over 1.55", "value_mm": "2.75-9.5; 24.0", "sd_mm": 0.3, "source": "p. 6 drawing (fit below)", "confidence": "high"},
        ],
        "views": [
            {"id": "MS-01-92 p. 6 FW drawing", "kind": "side view, 500 dpi render of the page",
             "camera": {"model": "orthographic, two scales", "sx_px_per_mm": 15.9725, "sy_px_per_mm": 15.5231, "aspect": 1.0289},
             "iou": 0.969, "outline_rms_px": 4.16, "outline_rms_mm": 0.264, "outline_p95_px": 8.49},
            {"id": "photo SS-4FW-15", "kind": "product photo, three-quarter view", "image_px": [1024, 1024],
             "camera": {"model": "perspective (weak)", "az_deg": 25.04, "el_deg": -1.44, "roll_deg": -15.51, "scale_px_per_mm": 17.62,
                        "f_px": 7046, "f_range_px": "5,300 to 10,600 (IoU within 0.002)", "distance_mm": 400},
             "iou": 0.981, "outline_rms_px": 3.04, "outline_rms_mm": 0.172, "outline_p95_px": 6.08, "mask": _mask(0.873)},
        ],
    },
    "swagelok/SS-CHS8-1-3": {
        "sources": [
            doc("MS-01-176", "A 2.96 in. (1/2 in. tube fitting ends), B 1 in. body hexes; cracking 1/3 psig", "high", "p. 12 table"),
            doc("MS-01-176", "the CH side view: inlet and outlet hexes, barrel and step", "high (+-0.4 mm)", "p. 12 drawing"),
            doc("MS-01-140", "1/2 in. fitting: D 0.90 in., E 0.41 in., nut 7/8 in. hex x 0.69 in.", "high", "tables (-810-6, -812-1)"),
            {"what": "Swagelok Thread Size Guide (distributor PDF) and MS-CRD-0025 (CH series service)", "url": "",
             "gives": "1/2 in. fittings use 3/4-20 UNEF; CH body hex 1 in., nut 7/8 in. at 1/2 in.", "confidence": "high"},
            photo("SS-CHS4-1", "the CH family's look (1/4 in. body: proportions not used)", "low"),
        ],
        "recon": [
            {"feature": "end to end A, nuts finger-tight", "value_mm": 75.18, "sd_mm": 0.13, "source": "MS-01-176 p. 12, 2.96 in.", "confidence": "high"},
            {"feature": "body hexes B; nut hex x length", "value_mm": "25.4; 22.23 x 17.53", "sd_mm": 0.0, "source": "MS-01-176 p. 12; MS-01-140 -812-1", "confidence": "high"},
            {"feature": "insertion D; minimum bore E", "value_mm": "22.86; 10.41", "sd_mm": 0.0, "source": "MS-01-140, 0.90 and 0.41 in.", "confidence": "high"},
            {"feature": "inlet hex z -17.37 to -9.87, outlet hex 10.17 to 17.37; barrel 25.1 dia; step 23.5 dia", "value_mm": "7.5; 7.2; 25.1; 23.5", "sd_mm": 0.4, "source": "p. 12 drawing (fit below)", "confidence": "high"},
            {"feature": "hex faces 2.64 mm in front of the tube stops", "value_mm": 2.64, "sd_mm": 0.4, "source": "p. 12 drawing with D", "confidence": "medium"},
            {"feature": "1/2 in. joint: the 1/4 in. joint scaled by z' = 1.5 z, r' = 6.35 + 1.5 (r - 3.175); 3/4-20 UNEF rings", "value_mm": "-", "sd_mm": 0.4, "source": "no 1/2 in. cutaway read", "confidence": "medium"},
        ],
        "views": [
            {"id": "MS-01-176 p. 12 drawing", "kind": "side view, 500 dpi render of the page",
             "camera": {"model": "orthographic, two scales", "sx_px_per_mm": 13.2211, "sy_px_per_mm": 13.4243, "aspect": 0.9849},
             "iou": 0.966, "outline_rms_px": 5.35, "outline_rms_mm": 0.401, "outline_p95_px": 13.89},
        ],
    },
    "swagelok/SS-SS4": {
        "sources": [
            doc("MS-01-142", "B 2.04 in., A 2.34 in. (angle-pattern A minus D), E 0.38 in. handle, G 0.45 in. panel hole, N 0.92 in.", "high", "p. 5 table and drawing"),
            doc("MS-01-142", "S series maximum panel thickness 0.16 in. (4.1 mm)", "high", "p. 4 ordering information"),
            photo("SS-SS4", "the exact part: body block, bonnet, panel nut, knurled handle; silhouette check", "high"),
            photo("SS-SS4-VH", "the bonnet and panel nut from another angle (vernier handle variant)", "medium"),
        ],
        "recon": [
            {"feature": "end to end B, nuts finger-tight", "value_mm": 51.82, "sd_mm": 0.13, "source": "MS-01-142 p. 5, 2.04 in.", "confidence": "high"},
            {"feature": "flow centerline to the handle top A", "value_mm": 59.44, "sd_mm": 0.13, "source": "MS-01-142 p. 5, 2.34 in.", "confidence": "high"},
            {"feature": "handle diameter E; panel hole G; centerline to the panel's back face N", "value_mm": "9.65; 11.43; 23.37", "sd_mm": 0.13, "source": "MS-01-142 p. 5", "confidence": "high"},
            {"feature": "body block face 8.0 from the center; boss to z 9; neck 12.7 dia to 17.3", "value_mm": "8.0; 9.0; 12.7", "sd_mm": 0.5, "source": "photo fit and the p. 5 drawing", "confidence": "medium"},
            {"feature": "bonnet hex 9/16 in. to N; panel nut 9/16 in. x 4.6", "value_mm": "14.29; 4.6", "sd_mm": 0.8,
             "source": "photo, refitted with the panel nut's angle, size and height free: the size scan peaks at 9/16 in. "
                       "(IoU 0.926; 5/8 in. 0.919) with the nut 2.4 to 3.6 mm above the hex", "confidence": "medium"},
            {"feature": "handle: 36-groove straight knurl 17 long, cap 9 with a 2 mm edge fillet", "value_mm": "17; 9", "sd_mm": 1.0, "source": "photo", "confidence": "medium"},
            {"feature": "maximum panel thickness (sets the panel thread's length above the hex)", "value_mm": 4.06, "sd_mm": 0.13,
             "source": "MS-01-142 p. 4, S series 0.16 in. (was a 3.2 mm estimate); the photo's nut sits 2.4 to 3.6 mm above the hex, "
                       "below the limit", "confidence": "high"},
        ],
        "views": [
            {"id": "photo SS-SS4", "kind": "product photo, three-quarter view from above; model as built (panel nut 3.175 mm up, at its modeled angle)",
             "image_px": [1024, 1024],
             "camera": {"model": "perspective (weak)", "az_deg": 23.42, "el_deg": 26.35, "roll_deg": 0.07, "scale_px_per_mm": 13.673,
                        "f_px": "orthographic best (IoU 0.003 lower at f 27,000 px)"},
             "iou": 0.924, "outline_rms_px": 7.85, "outline_rms_mm": 0.574, "outline_p95_px": 16.0, "mask": _mask(0.888),
             "note": "residuals: the photo's panel nut reads larger than 9/16 in. (its angle: see the next view), and the "
                     "model's body block reaches lower"},
            {"id": "photo SS-SS4, panel nut refitted", "kind": "the same photo; the panel nut's angle about the bonnet axis, its "
                     "height above the hex (0 to 4.2 mm) and its size (radial scale g: 9/16 in. 1.00, 5/8 in. 1.11) fitted",
             "image_px": [1024, 1024],
             "camera": {"model": "perspective (weak)", "az_deg": 23.42, "el_deg": 26.35, "roll_deg": 0.07, "scale_px_per_mm": 13.673,
                        "f_px": "orthographic best (IoU 0.003 lower at f 27,000 px)"},
             "nut_angles_deg": [20.0],
             "iou": 0.926, "outline_rms_px": 7.7, "outline_rms_mm": 0.563, "outline_p95_px": 16.0, "mask": _mask(0.888),
             "note": "size scan on the final model, nut 3.175 mm up: IoU 0.925 at g 0.94, 0.926 at 1.00, 0.923 at 1.06, 0.919 at "
                     "1.11 (5/8 in.), 0.913 at 1.17. Height scan (on the model before its panel thread was lengthened to the "
                     "catalog's 4.06 mm panel): best IoU 0.919 at 0 mm (g 1.11), 0.924 at 1.6 (g 1.06 to 1.11), 0.926 at 2.4 "
                     "(g 1.00), 0.927 at 3.175 (g 1.00), 0.925 at 3.6, 0.923 at 4.2. A lower nut fits better when larger, but "
                     "the best fit overall is a 9/16 in. nut about 3 mm up."},
        ],
    },
}

DP_SOURCES = [
    doc("MS-01-165", "H 2.46 in. (6LVV-DPS4-), actuator 1.49 in. dia, 3.38 in. body bottom to actuator top, 0.44 in. flow centerline, "
        "lockout handle 3.73 / 4.07 in. open / locked, padlock hole 0.33 in., body 1.06 in. square with four M5 x 0.8 holes 0.25 in. deep on a 1.00 in. circle",
        "high", "p. 5 table and drawings"),
    doc("MS-01-165", "side-view outlines (pneumatic and lockout) read with a fitted camera: neck, plate, bonnet hex, ring, handle blocks", "high (+-0.5 mm)", "p. 5 drawings"),
    doc("MS-01-165", "options: -C normally closed, -O normally open, -CM-2 factory-assembled indicator switch, L integral lockout handle", "high", "p. 8"),
    photo("6LVV-DPS4-C", "the exact pneumatic valve: actuator cap seam, top fillet, air inlet and its two holes; silhouette check", "high"),
    photo("6LVV-DPLFR4-P", "the lockout handle (same handle, VCR ends): raised insert, side slot, lock plate", "medium"),
    photo("6LVV-DPLVR4-P", "the lockout handle from another angle (VCR ends)", "medium"),
    {"what": "Swagelok MS-02-494 (February 2025), DP indicator-switch kits (read by a research subagent)", "url": "",
     "gives": "-CM-2: single-pole single-throw switch, 1/4 A at 115 V (ac), 24 in. (61 cm) leads, jam nut; no dimensions", "confidence": "medium"},
]

DP_VIEWS_PNEU = [
    {"id": "MS-01-165 p. 5 pneumatic drawing", "kind": "side view, 600 dpi render; the drawing's VCR ends excluded (|x| > 13.6 mm below z 12)",
     "camera": {"model": "orthographic, two scales", "sx_px_per_mm": 10.2234, "sy_px_per_mm": 10.2269, "aspect": 0.9997},
     "iou": 0.986, "outline_rms_px": 2.28, "outline_rms_mm": 0.223, "outline_p95_px": 5.0},
    {"id": "photo 6LVV-DPS4-C", "kind": "product photo of the exact pneumatic valve, three-quarter view", "image_px": [1024, 1024],
     "camera": {"model": "perspective (weak)", "az_deg": 28.46, "el_deg": 10.15, "roll_deg": -0.46, "scale_px_per_mm": 9.375,
                "f_px": 9375, "f_range_px": ">= 9,000 (IoU within 0.001 out to orthographic)", "distance_mm": 1000},
     "iou": 0.976, "outline_rms_px": 4.11, "outline_rms_mm": 0.439, "outline_p95_px": 10.0, "mask": _mask(0.948)},
]
DP_VIEWS_LOCK = [
    {"id": "MS-01-165 p. 5 lockout drawing", "kind": "side view, 600 dpi render, handle closed and locked (top 92.2); VCR ends excluded (|x| > 13.6 mm below z 12)",
     "camera": {"model": "orthographic, two scales", "sx_px_per_mm": 10.2754, "sy_px_per_mm": 10.3472, "aspect": 0.9931},
     "iou": 0.969, "outline_rms_px": 5.15, "outline_rms_mm": 0.499, "outline_p95_px": 15.0,
     "note": "residual: the bonnet hex sits about 1 mm lower in this drawing than in the pneumatic one (the model follows the pneumatic drawing)"},
    {"id": "photo 6LVV-DPLFR4-P", "kind": "product photo of the same lockout handle on a valve with VCR ends (ends excluded on both sides: "
     "model |x| > 13.6 mm below z 12, and the photo's pixels where that region projects)", "image_px": [1024, 1024],
     "camera": {"model": "perspective (weak)", "az_deg": 22.46, "el_deg": 6.04, "roll_deg": -0.11, "scale_px_per_mm": 9.211,
                "f_px": "not identified (IoU 0.928 to 0.931 from f 1,800 px to orthographic)"},
     "iou": 0.931, "outline_rms_px": 14.08, "outline_rms_mm": 1.528, "outline_p95_px": 37.0, "mask": _mask(0.910),
     "note": "handle open. Conflict: the photo's open handle ends in a full-width rounded top with the padlock slot near it, where the "
             "model (drawn from the closed-and-locked drawing) has a narrower tapered tab above a block that stops at z 72.7. The upper "
             "11 mm of the open handle is uncertain (+-3 mm in width); its height (83.56) is the catalog's."},
]
