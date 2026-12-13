#!/usr/bin/env python3
"""Write part.yaml for the three Alicat MC parts from _mc.py, validation/*.json and design/growth/bom.csv
(prices, links and descriptions come from the BOM so the two cannot drift). Edit those, not part.yaml.

  python _write_yaml.py            # all three
It replaces the Alicat entries that cad/library/swagelok/_write_yaml.py used to write (removed there on this branch).
"""
from __future__ import annotations

import csv
import importlib.util
import json
import math
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import _mc  # noqa: E402

PARTS = {"MC-1SLPM-D-DB9M": ["G24", "G25", "G27"], "MC-2SLPM-D-DB9M": ["G26"], "MC-100SCCM-D-DB9M": ["G28"]}
SPEC = "https://documents.alicat.com/specifications/DOC-SPECS-MC-MID.pdf"

SOURCES = [
    {"id": "S1", "what": "Alicat DOC-SPECS-MC-MID rev 6 (July 2025), table and p. 2 drawing (vector artwork: 1808 paths, "
                         "five orthographic views read at 1 pt = 1 mm)", "url": SPEC},
    {"id": "S2", "what": "Alicat DOC-SPECS-MC-LOW, M-MID, MW-MID, MC-HIGH (same artwork family; meter body width 60.3)",
     "url": "https://documents.alicat.com/specifications/DOC-SPECS-M-MID.pdf"},
    {"id": "S3", "what": "Alicat operating manual DOC-MANUAL-MPL rev 2, pp. 9, 10, 60 (power jack or top connector; DB9M pinout)",
     "url": "https://documents.alicat.com/manuals/DOC-MANUAL-MPL.pdf"},
    {"id": "S4", "what": "Alicat store image MC-1SLPM-D (552 x 665 px), the one image for all 10 standard-configuration variants "
                         "(our three DB9M part numbers among them), so generic: mini-DIN, taller valve can",
     "url": "https://cdn.shopify.com/s/files/1/0353/2573/9139/products/MC-1SLPM-D_7b05c109-a0cd-4b98-968c-f429457100c1.png"},
    {"id": "S5", "what": "Alicat MC product image (600 x 600 px, alpha): DB-9 male on top (pasted in: the alpha channel has a "
                         "separate block there), short valve can",
     "url": "https://www.alicat.com/wp-content/uploads/2024/10/MC-prod-600px.webp"},
    {"id": "S6", "what": "Alicat MC family image (1200 x 653 px): mid-body MCs with DB-9s; two used for the DB-9's position",
     "url": "https://www.alicat.com/wp-content/uploads/2024/11/mc-model-prod-1200px.webp"},
    {"id": "S7", "what": "Instrumart MC image (928 x 990 px): locking-connector variant, short valve can",
     "url": "https://www.instrumart.com/assets/mc-series-2020.jpg"},
    {"id": "S8", "what": "Alicat gas controller group image (1200 x 602 px): three MCs seen nearly from the front; two DB-9 "
                         "units used for the DB-9's position (the third has a 15-pin connector)",
     "url": "https://www.alicat.com/wp-content/uploads/2025/06/gas-controller-group-prod-1200px.webp"},
    {"id": "V1", "what": "Alicat, 'How To - Connect Fitting and Check for Leaks' (2012, older housing), 1:16 to 3:30",
     "url": "https://www.youtube.com/watch?v=LzN7iJQWUos"},
    {"id": "V2", "what": "ART by ALFA unboxing (2024): current housing on a larger body; back label 2:39, top with mini-DIN "
                         "and DC jack 2:40 to 2:51 (square-on at 2:40 and 2:41), turned in hand 1:37 to 3:07 (structure from motion)", "url": "https://www.youtube.com/watch?v=J_Qvs3gdSlY"},
    {"id": "V3", "what": "Alicat, 'Tutorial - Rolamite Valve Swap' (2017): T-8 Torx housing screws, 9/64 in. hex valve screws",
     "url": "https://www.youtube.com/watch?v=7kTbmwezEU8"},
]


def r3(x):
    return round(float(x), 3)


IN = 25.4
TABLE = "Alicat DOC-SPECS-MC-MID rev 6 (July 2025) p. 2, DIMENSIONS table, row 100 SCCM - 20 SLPM"


def dimension_checks() -> list[dict]:
    """fidelity.dimension_checks (cad/library/check_dimensions.py): every dimension S1's table and mounting line state,
    and the standards the model is drawn to, each measured on build("drawing"). The stated values are the documents'
    numbers, typed here, never _mc's constants; _mc only places the near points on the faces meant."""
    M = _mc
    W, D, H, PY, PZ = M.W, M.D, M.H, M.PORT_Y, M.PORT_Z
    (x1, y1), (x2, y2) = M.HOLES
    rm = M.HOLE_MINOR / 2
    r_npt5 = M.NPT_FACE_D / 2 - 5.0 / 32                       # the port's taper envelope, 5 mm in from the face
    dx, dy = M.DB9_X, M.DB9_Y
    fw, fh, _ = M.DB9_FLANGE
    p1, p2 = dx - M.DB9_POST_PITCH / 2, dx + M.DB9_POST_PITCH / 2
    zt = H + M.DB9_POST_TOP - 1.0                               # inside the posts' tapped holes
    dsub = ("D-subminiature shell size E (DE-9) standard sizes as transcribed in _mc.py (DB9_FLANGE, DB9_SHELL, "
            "DB9_POST_PITCH, DB9_POST_AF); the standard (MIL-DTL-24308) was not opened in this run")

    def chk(name, stated, source, measure, tol=0.05, note=None):
        d = {"name": name, "stated_mm": round(stated, 4), "tol_mm": round(tol, 4), "source": source, "measure": measure}
        if note:
            d["note"] = note
        return d
    return [
        chk("overall width W (end face to end face)", 91.1, f"{TABLE}: W 91.1 mm (3.59 in.)",
            {"plane_gap": {"normal": [1, 0, 0], "near": [[0.0, 20.0, 3.0], [W, 18.0, 3.0]]}},
            note="the mm column is used: 3.59 in. is 91.19, rounded to 0.01 in.; the outlet-end plug (1.6 proud) is not part of W"),
        chk("overall depth D (front face to back face)", 26.7, f"{TABLE}: D 26.7 mm (1.05 in.)",
            {"plane_gap": {"normal": [0, 1, 0], "near": [[7.0, 0.0, 5.0], [7.0, D, 5.0]]}},
            note="the keys stand 0.25 proud of the front face and are not part of D"),
        chk("overall height H (bottom face to top face)", 103.3, f"{TABLE}: H 103.3 mm (4.07 in.)",
            {"plane_gap": {"normal": [0, 0, 1], "near": [[5.0, 10.0, 0.0], [45.0, 5.0, H]]}},
            note="the DB-9 stands 5.1 above the top face and is not part of H (the table's drawing shows the mini-DIN option)"),
        chk("process port height A (port axis above the bottom face)", 8.9, f"{TABLE}: A 8.9 mm (0.35 in.)",
            {"value": PZ}, note="no primitive measures an axis from a plane; the measured check is 'process port axis from the "
                                "bottom-front edge' below. The model's port point is DATUMS ports.inlet.point"),
        chk("process port from the front face B", 13.3, f"{TABLE}: B 13.3 mm (0.53 in.)",
            {"value": PY}, note="the table's own columns disagree: 13.3 mm against 0.53 in. (13.46). The model centers the port "
                                "in D (13.35; the drawing's vector art puts it at 13.33 to 13.38), the end of the 0.05 band"),
        chk("process port axis from the bottom-front edge, sqrt(A^2 + B^2)", math.hypot(8.9, 13.3),
            f"{TABLE}: A 8.9 and B 13.3 mm",
            {"axis_radius": {"near": [11.0, PY + M.PORT_DRILL_D / 2, PZ], "about": [1, 0, 0]}},
            note="derived from A and B; measured on the 7.47 bore beyond the thread, coaxial with the port"),
        chk("process port 1/8-27 NPT: taper 1 in 16 on diameter (included angle, deg)", 2 * math.degrees(math.atan(1 / 32)),
            "ASME B1.20.1 (taper 1:16 on diameter); port type from S1 p. 2, RANGE-SPECIFIC TECHNICAL DATA (1/8 in. NPT female)",
            {"cone_angle": {"near": [5.0, PY, PZ + r_npt5]}},
            note="degrees, not mm: the port is drawn as its thread's taper envelope"),
        {"name": "process port 1/8-27 NPT thread form (27 threads per in., pitch diameters E0 and E1)",
         "stated_mm": round(0.37476 * IN, 4), "tol_mm": 0.05,
         "source": "ASME B1.20.1, 1/8-27 NPT: E1 0.37476 in. (pitch diameter at the hand-tight plane)",
         "represented": False,
         "why": "threads are drawn as the 1:16 taper envelope (10.23 at the face, so a made-up male sits 0.05 clear), not as a "
                "thread form; there is no pitch-diameter surface to measure"},
        chk("mounting holes 8-32 UNC: tapped-hole minor diameter (class 2B, 0.1300 to 0.1389 in.)", (0.1300 + 0.1389) / 2 * IN,
            "S1 p. 1, MECHANICAL, Mounting holes: 2x 8-32 UNC threaded, 0.350 in. [8.89 mm] deep (100 SCCM - 20 SLPM); "
            "ASME B1.1 8-32 UNC-2B minor diameter 0.1300 to 0.1389 in.",
            {"cyl_d": {"near": [x1 + rm, y1, 4.0], "axis": [0, 0, 1]}}, tol=(0.1389 - 0.1300) / 2 * IN,
            note="the model draws the tap-drill bore (3.40), not the thread"),
        chk("mounting holes: thread depth 0.350 in.", 0.350 * IN,
            "S1 p. 1, MECHANICAL, Mounting holes: 2x 8-32 UNC threaded, 0.350 in. [8.89 mm] deep",
            {"value": M.HOLE_DEPTH}, note="no primitive measures a blind hole's depth (its floor is the drill point's cone); "
                                          "_mc.HOLE_DEPTH draws the bore to 8.89, then a 118 deg point"),
        chk("mounting hole (F, C): axis from the frame's z axis, sqrt((W - F)^2 + C^2)", math.hypot(91.1 - 3.8, 3.2),
            f"{TABLE}: W 91.1, F 3.8 (0.15 in.), C 3.2 mm (0.13 in.)",
            {"axis_radius": {"near": [x1 + rm, y1, 4.0], "about": [0, 0, 1]}},
            note="derived: the hole at x = W - F, y = C (the drawing's bottom view); with the next two checks it fixes C, E, F and G"),
        chk("mounting hole (G, E): axis from the frame's z axis, sqrt((W - G)^2 + E^2)", math.hypot(91.1 - 56.5, 23.5),
            f"{TABLE}: W 91.1, G 56.5 (2.23 in.), E 23.5 mm (0.93 in.)",
            {"axis_radius": {"near": [x2 + rm, y2, 4.0], "about": [0, 0, 1]}},
            note="derived: the hole at x = W - G, y = E"),
        chk("mounting holes: center to center, sqrt((G - F)^2 + (E - C)^2)", math.hypot(56.5 - 3.8, 23.5 - 3.2),
            f"{TABLE}: C 3.2, E 23.5, F 3.8, G 56.5 mm",
            {"axis_gap": {"near": [[x1 + rm, y1, 4.0], [x2 + rm, y2, 4.0]]}}, note="derived from C, E, F and G"),
        chk("electronics housing length along x (the M meter's body width)", 60.3,
            "Alicat DOC-SPECS-M-MID rev 6 (September 2024) p. 2, DIMENSIONS table, row 100 SCCM - 20 SLPM: W 60.3 mm (2.38 in.)",
            {"plane_gap": {"normal": [1, 0, 0], "near": [[M.X_H, 20.0, 80.0], [W, 20.0, 80.0]]}},
            note="the M meter is the same body without the valve block; its C, E, F, G and H match the MC's"),
        chk("DB-9 flange width", 30.81, dsub,
            {"plane_gap": {"normal": [1, 0, 0], "near": [[dx - fw / 2, dy, H + 0.4], [dx + fw / 2, dy, H + 0.4]]}}),
        chk("DB-9 flange height", 12.55, dsub,
            {"plane_gap": {"normal": [0, 1, 0], "near": [[p1 - 1.5, dy - fh / 2, H + 0.4], [p1 - 1.5, dy + fh / 2, H + 0.4]]}}),
        chk("DB-9 male shell outside width (wide side)", 16.92, dsub,
            {"bbox": {"axis": "x", "region": [p1 + 2.9, p2 - 2.9, 0.0, D, H + 1.5, H + M.DB9_SHELL_TOP]}}),
        chk("DB-9 male shell outside height", 8.36, dsub,
            {"bbox": {"axis": "y", "region": [p1 + 2.9, p2 - 2.9, 0.0, D, H + 1.5, H + M.DB9_SHELL_TOP]}}),
        chk("DB-9 jack posts: center to center", 24.99, dsub,
            {"axis_gap": {"near": [[p1 + 1.1, dy, zt], [p2 + 1.1, dy, zt]]}}),
        chk("DB-9 jack post hex across flats (3/16 in.)", 3 / 16 * IN, dsub,
            {"plane_gap": {"normal": [0, 1, 0], "near": [[p1, dy - M.DB9_POST_AF / 2, H + 2.0], [p1, dy + M.DB9_POST_AF / 2, H + 2.0]]}}),
    ]


def recon_features() -> list[dict]:
    M = _mc
    f = []

    def add(feature, value, source, confidence):
        f.append({"feature": feature, "value_mm": value, "source": source, "confidence": confidence})
    add("overall W x D x H", f"{M.W} x {M.D} x {M.H}", "S1 table (3.59 x 1.05 x 4.07 in.)", "high (published, exact)")
    add("process ports, 1/8-27 NPT female, A above the bottom, B from the front",
        f"A {M.PORT_Z}; B {M.PORT_Y}", "S1 table A 8.9 (0.35 in.); B 13.3 mm but 0.53 in. (13.46): the drawn center 13.33 to 13.38 and D/2 = 13.35 are used",
        "high (A exact; B within the table's own rounding)")
    add("port thread envelope: 1:16 taper on diameter, 10.23 at the face, 10 deep; 90 deg countersink to 11.0; 7.47 bore beyond",
        f"{r3(M.NPT_FACE_D)}; {M.NPT_DEPTH}", "ASME B1.20.1; S1 drawing (bold 7.47 circle); S4/S5 (bright countersink ring)", "medium")
    add("mounting holes: 2 x 8-32 UNC x 8.89 deep in the bottom face at (W-F, C) and (W-G, E)",
        [list(map(r3, h)) for h in M.HOLES], "S1 table C 3.2, E 23.5, F 3.8, G 56.5 (drawn 3.38, 23.49, 3.84, 56.68)", "high (published)")
    add("flow body: three stainless steel blocks (inlet end x 0..14.31, valve block ..30.84, main block ..91.1), 0.25 edge breaks",
        f"{r3(M.X_B1)}; {r3(M.X_H)}", "S1 front view segment lines; S5 photo (seams); S1 p. 1 wetted materials "
        "(302, 303, 304, 316L, 430FR stainless, no aluminum; the body's grade is not given)", "high (x), medium (edge break)")
    add("lower flow-body tier top (inlet and valve blocks; main-block seam 0.06 higher)", f"{r3(M.Z_BLK)}; {r3(M.Z_SEAM)}",
        "S4, S5 and S7 camera fits 17.55 +- 0.11, 17.58 +- 0.08 and 17.59 +- 0.08 (drawn 14.69): see fitted", "high (photo fits agree)")
    add("main block up to the housing (band), housing bottom", r3(M.Z_HB),
        "drawn 24.244 + DZ; the edge in S4, S5 and S7, bias-corrected: 27.13, 27.15, 27.09 (validation/label_bias.json)", "high")
    add("FLOW recess on the main block front: rounded rectangle, 0.2 deep, with the arrow and FLOW lettering engraved 0.1",
        {"recess": list(M.FLOW_RECESS), "arrow": M.FLOW_ARROW, "text": M.FLOW_TEXT},
        "S4, S5 and S7 back-projected on y = 0 with their validated cameras (validation/label_check.json), less each "
        "photo's bias fitted to edges of known position (validation/label_bias.json): means of the three (x) and of the "
        "two current units (z; S7's older label sits 4 mm lower)", "medium (+-0.5)")
    add("end-face socket screws in the flow body (head 4.27), inlet (y, z) and outlet (y, z)",
        {k: [[r3(a), r3(b)] for a, b in v] for k, v in M.END_SCREWS.items()},
        "y from S1 side views; z back-projected from S4 (outlet), S5 and S7 (inlet), less each end face's bias from its "
        "bottom edge and port center (validation/label_bias.json): lower 3.79, 3.75, 3.89, upper 13.94, 13.69, 14.17, "
        "symmetric about the port axis; the drawn 3.4 and 11.2 belong to the short tier",
        "medium-high (z +-0.25)")
    add("bottom square plate outline (seam), 12.95 square", [r3(v) for v in M.BOTTOM_PLATE], "S1 bottom view; V2 shows a plate there", "medium")
    add("valve can: diameter, axis x, flat toward the housing, top, cap seam 6.99 below the top, two socket screws on top",
        {"d": 2 * M.VALVE_R, "x": r3(M.VALVE_X), "flat_x": r3(M.VALVE_FLAT), "top": r3(M.VALVE_TOP), "screws": [[r3(a), r3(b)] for a, b in M.VALVE_SCREWS]},
        "S1 top and front views; top raised by DZ (S5 fit 56.32 +- 0.12). S4 shows a taller can (68.9): a variant", "high (d, x), medium-high (top)")
    add("housing: 60.26 x 26.7 x 76.14, vertical edges r 2.47, full-height channels front (1.02 deep) and back (1.09)",
        {"x": [r3(M.X_H), M.W], "z": [r3(M.Z_HB), M.H], "r": M.R_V, "channel_x": [r3(v) for v in M.CH_X]},
        "S1 front, top and side views (vector)", "high")
    add("face plate and back plate: rounded rectangles r 3.14 in the channels, flush with the faces",
        [r3(v) for v in M.PLATE], "S1 front and top views", "high")
    add("display window: rounded rectangle r 0.88, recess 0.4", [r3(v) for v in M.DISP],
        "S1 front view; validated by keypoints in S4, S5, S7 (rms 1.7 to 3.3 px). Recess depth guessed", "high (outline), low (depth)")
    add("six keys: rounded frustums 11.68 x 7.63 r 1.39 at the base to 11.00 x 6.84 r 1.14, 0.25 proud",
        {"x_left": [r3(v) for v in M.KEY_X0], "z_bottom": [r3(v) for v in M.KEY_Z0]}, "S1 front, top and side views", "high (outline), medium (0.25 proud)")
    add("logo key (backlight), 31.4 x 7.56, 0.1 proud", [r3(v) for v in M.LOGO_KEY], "S1 front view; proud height guessed", "high (outline), low (height)")
    add("Alicat Scientific mark printed on the face plate, drawn only with build(markings=True): red ALICAT wordmark with "
        "its swept block (12 traced pieces) over the logo key, white underline and SCIENTIFIC (cap 1.85) below; ink "
        f"{M.INK} proud of the logo key (parts() 'logo (red print)' #e2231a and 'logo (white print)' #f2f2f2)",
        {"red_bottom_left_xz": list(M.LOGO_AT), "red_extent": [42.89, 9.58], "underline_x": [39.2, 63.4],
         "scientific_x": [64.8, 79.35], "scientific_z0": 30.6},
        "S7 (nearly frontal) rectified onto the face plate by a homography from the six keys' corners (rms 0.13 mm, max 0.37); "
        "the red outline traced at 0.025 mm and simplified to 0.035 mm (../standards/logos.py alicat()); S5, Alicat's "
        "current image, shows the same mark; SCIENTIFIC set in Liberation Sans, fitted to the photo's width",
        "high (presence, colors, position +-0.3), medium (outline +-0.15; SCIENTIFIC's letter shapes)")
    add("top cap seam (rounded rectangle r 0.45)", [r3(v) for v in M.TOP_PANEL], "S1 top view", "high")
    add("DC power jack: bezel d 9.58, 6.4 bore, 2.0 center pin", [r3(v) for v in M.DC_JACK],
        "S1 top view; back-projected on three DB-9 units at 41.03 to 41.49 (validation/db9_check.json); "
        "S3 (2.1 mm center-positive plug)", "high (x), medium-high (bezel, pin)")
    add("housing end seams (y), Torx T8 screws (y, z) on both ends, lower inlet pair hidden by the valve",
        {"seam_y": M.END_SEAM_Y, "torx": {k: [[r3(a), r3(b)] for a, b in v] for k, v in M.TORX.items()}},
        "S1 side views (heights mapped between the tier top and H); V3 (T-8 Torx); lower inlet pair inferred by symmetry; "
        "S4 puts the outlet four within 0.2 mm (validation/label_check.json)",
        "high (outlet), medium (inlet lower pair)")
    add("outlet-end plug: spherical cap R 4.085, 1.6 proud, at (y, z)", [r3(M.DOME['y']), r3(M.DOME['z'])], "S1 front, top and side views; S4", "high")
    add("DB-9 male: center x, flange 30.81 x 12.55, D shell 16.92 x 8.36 (wide side toward the back), 9 pins, 4-40 jack posts 24.99 apart",
        {"x": M.DB9_X, "shell_top_above_H": M.DB9_SHELL_TOP, "posts_top_above_H": M.DB9_POST_TOP},
        "x: four DB-9 units in S6 and S8 (validation/db9_check.py: keypoint camera fits, post tops back-projected onto the "
        "connector's mid-plane, DC jack as a check), mean of the three whose jack lands on its drawn x (72.15, 71.13, 72.21); "
        "S5's connector is pasted in (66.4). Heights: S5 camera fit (4.58 and 5.10); the four real units' post tops 4.53 to 5.37 "
        "(mean 4.88 +- 0.10). "
        "D-sub standard sizes. The drawing shows the mini-DIN option with a connector window centered at 62.7",
        "medium (x +-0.7, heights +-0.3), low (which side the D's wide face is on)")
    return f


def fitted_table(fits: dict) -> list[dict]:
    F = fits["fits"]
    db9 = {r["id"]: r for r in json.loads((HERE / "validation" / "db9_check.json").read_text())["results"]}
    s5, s4, sh, dr = F["S5_free"]["free_shape"], F["S4_free"]["free_shape"], F["S5_shift"]["free_shape"], F["S5_drawn"]["free_shape"]
    s7 = F["S7_free"]["free_shape"]
    lb = json.loads((HERE / "validation" / "label_bias.json").read_text())
    M = _mc

    def fmt(v):
        return f"{v[0]:.2f} +- {v[1]:.2f}" if isinstance(v, list) and len(v) == 2 and isinstance(v[1], float) and v[1] < 1 else v

    def row(dim, published, drawn, photos, model, unc, basis):
        photos = {k: fmt(v) for k, v in photos.items()} if photos else photos
        d = {"dimension": dim, "published": published, "drawn_S1": drawn, "photo_fits": photos, "model": model, "uncertainty": unc}
        if isinstance(published, (int, float)) and published:
            d["model_vs_published_pct"] = round(100 * (model - published) / published, 2)
        d["basis"] = basis
        return d
    return [
        row("overall width W", 91.1, 91.253, None, M.W, "exact", "table; the drawing's horizontal scale reference"),
        row("overall depth D", 26.7, 26.658, None, M.D, "exact", "table; the side views' scale reference"),
        row("overall height H (top face)", 103.3, 100.387, {"S5": s5["z_top"], "S4": s4["z_top"], "S7": s7["z_top"]}, M.H,
            "exact (103.3 mm and 4.07 in. bound it to 103.25 to 103.35)",
            "table; reproduced by raising everything above the lower tier by DZ = 2.913 (free photo fits 103.0 to 104.8)"),
        row("port height A", 8.9, 8.883, None, M.PORT_Z, "exact", "table (0.35 in.)"),
        row("port from the front B", 13.3, 13.33, None, M.PORT_Y, "+-0.05", "table 13.3 mm vs 0.53 in. (13.46); centered"),
        row("mounting C, E, F, G", "3.2, 23.5, 3.8, 56.5", "3.38, 23.49, 3.84, 56.68", None, "3.2, 23.5, 3.8, 56.5", "exact", "table (mm)"),
        row("lower tier top (z_fb)", None, 14.685, {"S5": s5["z_fb"], "S4": s4["z_fb"], "S7 (used in no earlier fit)": s7["z_fb"], "S5 shift model": round(14.716 + sh["dz"][0], 3)},
            r3(M.Z_BLK), "+-0.15", "photo fits; the drawing's tier is 2.9 short (the one correction to the drawing)"),
        row("housing bottom (z_ub)", None, 24.244,
            {"S5 shape fit": s5["z_ub"], "S4 shape fit": s4["z_ub"], "S7 shape fit": s7["z_ub"],
             **{f"{k} edge, less its bias": v["housing_bottom"]["z"] for k, v in lb["views"].items()}},
            r3(M.Z_HB), "+-0.2", "drawn + DZ; the edge between the black housing and the main block, back-projected on y = 0 and "
            "corrected for each photo's bias (validation/label_bias.json), agrees across the three photos to 0.06; the shape "
            "fits constrain this height only weakly"),
        row("housing height (z_top - z_ub)", None, 76.143, {"S5": round(s5["z_top"][0] - s5["z_ub"][0], 2), "S4": round(s4["z_top"][0] - s4["z_ub"][0], 2), "S7": round(s7["z_top"][0] - s7["z_ub"][0], 2), "SfM (V2)": [76.6, 0.5]},
            r3(M.H - M.Z_HB), "+-0.5", "drawn; SfM on video V2 gives 76.6 +- 0.5 (validation/sfm), S4 agrees within 0.3; S5 1.9 "
            "taller, but its free H, 104.8, contradicts the table"),
        row("valve can top (z_vt)", None, 53.229, {"S5": s5["z_vt"], "S7": s7["z_vt"], "S4 (taller can variant)": s4["z_vt"]}, r3(M.VALVE_TOP), "+-0.3",
            "drawn + DZ (S5 56.32 within 0.18)"),
        row("valve can diameter", None, 26.56, None, 2 * M.VALVE_R, "+-0.1", "drawn (top view circle)"),
        row("housing length along x", 60.3, 60.364, None, r3(M.W - M.X_H), "+-0.1", "S2 meter width 60.3; drawn 60.364 x SX"),
        row("display window (w x h)", None, "44.035 x 32.915", None, f"{r3(M.DISP[1] - M.DISP[0])} x {r3(M.DISP[3] - M.DISP[2])}", "+-0.1",
            "drawn; keypoint rms 1.7 px on S5 (0.4 mm)"),
        row("DB-9 center x", None, "62.72 (connector window, mini-DIN drawing)",
            {"S8 top-center unit (pose; jack ratio)": [db9["S8 top-center unit"]["db9_center_x"], db9["S8 top-center unit"]["db9_center_x_from_jack_ratio"]],
             "S8 lower-left unit (pose)": db9["S8 lower-left unit"]["db9_center_x"],
             "S6 right unit (silhouette fit; keypoints only)": [db9["S6 right unit"]["silhouette_fit"]["db9_center_x"], db9["S6 right unit"]["db9_center_x"]],
             "S6 middle unit (keypoints only)": db9["S6 middle unit"]["db9_center_x"],
             "S5 (connector pasted in; free fit, keypoints only)": [s5["x_db"][0], db9["S5"]["db9_center_x"]]},
            M.DB9_X, "+-0.7", "mean of the three units whose DC jack back-projects onto its drawn x (validation/db9_check.json); "
            "S5's connector is a pasted-in block, 5.4 mm left of the real units'"),
        row("DB-9 shell top above H", None, None, {"S5 free": s5["h_db"], "S5 shift": sh["h_db"]}, M.DB9_SHELL_TOP, "+-0.3", "S5 fits"),
        row("DB-9 jack post top above H", None, None,
            {"S5 free": s5["h_post"], "S5 shift": sh["h_post"],
             "real units, keypoint cameras (S6, S8; 8 posts)": round(sum(z - M.H for k, r in db9.items() if k.startswith(("S6", "S8 top", "S8 lower-left"))
                                                                       for z in r["post_top_z"]) / 8, 2)},
            M.DB9_POST_TOP, "+-0.3", "S5 fits (its connector is pasted in); the four real units' posts read 4.53 to 5.37, mean 4.88 +- 0.10"),
        row("flow-body end screws z (lower, upper)", None, "3.38, 11.18 (inlet); 3.18, 10.98 (outlet)",
            {f"{k.split()[0]} {'outlet' if '91.1' in k else 'inlet'}, less its bias": [v["lower_z"], v["upper_z"]]
             for k, v in lb["end_screws"].items() if k != "mean"},
            f"{M.END_SCREWS['inlet'][1][1]}, {M.END_SCREWS['inlet'][0][1]}", "+-0.25",
            "back-projected on the end faces, less each face's bias fitted to its bottom edge and port center "
            "(validation/label_bias.json); means 3.81 and 13.93, centered on the port axis (8.9)"),
        row("housing outlet end: Torx z (upper, lower), plug z", None, "99.42, 31.06; 50.70 (side view, heights mapped between the tier top and H)",
            {"S4 (less the face's bias: its top edge and bottom seam read 0.52 to 0.82 high)": [99.49, 30.88, 50.67]},
            "99.42, 31.06; 50.70", "+-0.2",
            "back-projected on x = 91.1 (validation/label_check.json); across the face the screws read y 8.77 to 9.00 and 17.46 "
            "(model 9.02, 17.68), the plug 13.34 (13.35)"),
        row("housing end seam y (inlet, outlet)", None, "12.785, 13.86",
            {"S4 outlet": [13.36, 13.46], "S7 inlet (end too dark to settle)": "12.8 to 15.3"}, "12.785, 13.86", "+-0.5",
            "left as drawn, within 2 % of D; S4 runs the outlet seam through the plug (y 13.35), and the drawn inlet seam "
            "mirrors the outlet one about mid-depth, so one side view may show it mirrored"),
        row("FLOW recess (x0, x1, z0, z1)", None, None,
            {("S7 (older label, 4 mm lower)" if k == "S7" else k): [v["recess"][c] for c in ("x0", "x1", "z0", "z1")]
             for k, v in lb["views"].items()},
            list(M.FLOW_RECESS[:4]), "+-0.5", "back-projected on y = 0 with the validated cameras (validation/label_check.json), "
            "less each photo's bias fitted to the block seam, outlet edge, tier seam and bottom edge (x: -0.04 to -0.88, "
            "z: +0.09 to +0.39; validation/label_bias.json); the means' spread is 0.06 to 1.6"),
    ]


def main() -> int:
    rows = {r["id"]: r for r in csv.DictReader(open(ROOT / "design/growth/bom.csv", newline=""))}
    fits = json.loads((HERE / "validation" / "fits.json").read_text())
    val = json.loads((HERE / "validation" / "validation.json").read_text())
    prev = json.loads((HERE / "validation" / "validation_previous_model.json").read_text())
    recon = recon_features()
    table = fitted_table(fits)
    views = [{k: v[k] for k in ("id", "image_px", "f_px", "f_sd_px", "principal_point_px", "camera_distance_mm", "iou",
                                "kp_rms_px", "kp_max_px", "kp_px", "sil_rms_px", "sil_median_px", "excluded", "overrides")}
             for v in val["views"]]
    s5_prev = next(v for v in prev["views"] if v["id"] == "S5")
    for pn, boms in PARTS.items():
        spec = importlib.util.spec_from_file_location("b_" + pn.replace("-", "_"), HERE / pn / "build.py")
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        wp, used = m.build("auto")
        bb = wp.val().BoundingBox()
        r = rows[boms[0]]
        y = {
            "part_number": pn,
            "vendor": r["vendor"], "vendor_slug": "alicat", "manufacturer": r["manufacturer"],
            "description": f"{r['item']}: {r['spec']}",
            "link": r["link"],
            "price_usd": {"low": float(r["unit_low_usd"]), "high": float(r["unit_high_usd"]), "basis": r["price_basis"], "date": r["price_date"]},
            "used_in": [f"design/growth/bom.csv {b}" for b in boms],
            "mass_g": 544,
            "mass_note": ("Alicat's table (S1 p. 2): about 1.2 lb (about 0.5 kg) for 100 SCCM to 20 SLPM. The model is solid inside, "
                          "so its volume overstates the mass. The table's 10 to 50 SCCM row is a smaller body (84.8 x 26.7 x 99.0 mm, "
                          "A 8.5, about 1.1 lb) that this model does not cover."),
            "units": "mm",
            "frame": ("The datasheet's front view: x along the flow, 0 at the inlet end face (valve side), 91.1 at the outlet end; "
                      "y from the front (display) face 0 to the back 26.7; z from the bottom (mounting face) 0 to the top 103.3."),
            "vendor_cad": {"terms": ("No vendor STEP: Alicat's CAD page returned 404 (2026-12-10) and no MC model is published. "
                                     "Reconstruction from the vector drawing, calibrated photos and standards."), "files": []},
            "drawing": {"url": SPEC, "note": "Alicat DOC-SPECS-MC-MID rev 6 (July 2025), MC series mid-range body, dimensioned drawing p. 2 (vector)"},
            "sources": SOURCES,
            "method": ("Every feature read from the drawing's vector paths (1 pt = 1 mm; horizontals scaled to W and D). The drawing's "
                       "height (100.39) disagrees with the table (103.3): camera fits to three product photos (focal length, pose and "
                       "principal point free) show the lower flow-body tier 2.9 mm taller than drawn, so everything above it is raised "
                       "by DZ = 2.913; structure from motion on video V2 confirms the housing's drawn height (76.6 +- 0.5 against "
                       "76.14); VGGT on CPU agrees at the 5 to 10 % level. Features the drawing does not settle (end-screw heights, "
                       "FLOW label, housing bottom) are back-projected from the fitted photos and corrected for each photo's bias, "
                       "measured on edges of known position; the DB-9's position comes from four units in S6 and S8 (S5's "
                       "connector is pasted in). Validation: "
                       "each reference photo refitted with the final mesh (shape fixed). "
                       "See ../RECONSTRUCTION.md."),
            "reconstruction": recon,
            "fitted": table,
            "validation": {
                "tool": "_validate.py validation/views.json (photos not committed: their URLs are in sources and views.json)",
                "views": views,
                "previous_model_S5": {"iou": s5_prev["iou"], "kp_rms_px": s5_prev["kp_rms_px"], "sil_rms_px": s5_prev["sil_rms_px"]},
            },
            "intrinsics": {**{v["id"]: {"f_px": v["f_px"], "f_sd_px": v["f_sd_px"], "principal_point_px": v["principal_point_px"],
                                        "image_px": v["image_px"], "distortion": "none fitted (product photos)"} for v in val["views"]},
                           "V2 (video, pycolmap self-calibrated)": {
                               "f_px": {"back face and top model (28 images, 0.429 px)": 885.4, "front face model (34 images, 0.757 px)": 894.0},
                               "k1": {"back face and top model": -0.0060, "front face model": -0.0083}, "camera_model": "SIMPLE_RADIAL",
                               "principal_point_px": "fixed at the image center", "image_px": [1920, 1080],
                               "record": "validation/sfm/README.md"},
                           "V2 (VGGT-1B on CPU, not used)": {
                               "f_px_median_full_frames": 978, "f_px_range_full_frames": [969, 997],
                               "note": "7 to 10 % longer than pycolmap's; 1695 to 2015 px with the background blanked",
                               "record": "validation/sfm/vggt/README.md"}},
            "datums": json.loads(json.dumps(m.DATUMS, default=float)),
            "joints": ["Process ports: Swagelok SS-400-1-2 (1/8 NPT male) made up 7.39 mm into the tapered port, PTFE tape.",
                       "Mounting: 2 x 8-32 socket head screws from behind the panel through a 6061 spacer (G77) into the base holes (8.89 mm thread).",
                       "DB-9: female cable connector with 4-40 jack screws onto the two posts."],
            "fidelity": {"compared_to": "S1 table and drawing; photos S4, S5, S7", "source_used": used,
                         "result": [{"feature": "overall W", "catalog_mm": 91.1, "model_mm": r3(min(bb.xmax, _mc.W) - bb.xmin), "diff_pct": 0.0,
                                     "measured": "bbox X up to the outlet end face (the plug stands 1.6 proud)"},
                                    {"feature": "overall D", "catalog_mm": 26.7, "model_mm": r3(bb.ymax - max(bb.ymin, 0.0)), "diff_pct": 0.0,
                                     "measured": "bbox Y from the front face (keys stand 0.25 proud)"},
                                    {"feature": "overall H", "catalog_mm": 103.3, "model_mm": _mc.H, "diff_pct": 0.0,
                                     "measured": "top face (the DB-9 rises 5.1 above it)"}],
                         "bbox_mm": {"x": [r3(bb.xmin), r3(bb.xmax)], "y": [r3(bb.ymin), r3(bb.ymax)], "z": [r3(bb.zmin), r3(bb.zmax)]},
                         "visual": "silhouette and keypoint overlays per view kept in /tmp (third-party photos not committed)",
                         "dimension_checks": dimension_checks()},
            "not_faithful": ("Internal flow path, sensor and electronics not drawn; NPT threads drawn as their taper envelope; the printed "
                             "logo only with build(markings=True); the back label and display content left out; display recess, "
                             "logo-key height and DB-9 orientation guessed; "
                             "valve can drawn short (S1, S5, S7); the store's generic image (S4, mini-DIN) shows a taller can."),
            "render": f"render.png: python ../_render.py still render.png --label \"Alicat {pn} (reconstruction)\"",
        }
        hdr = "# Written by cad/library/alicat/_write_yaml.py from _mc.py, validation/*.json and design/growth/bom.csv; edit those, not this file.\n"
        (HERE / pn / "part.yaml").write_text(hdr + yaml.safe_dump(y, sort_keys=False, allow_unicode=True, width=110))
        print(pn, "bbox", y["fidelity"]["bbox_mm"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
