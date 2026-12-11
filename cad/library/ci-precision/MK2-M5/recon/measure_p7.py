"""Movement and beam from the cover-off front view P7 (CI's MK2-M5 product photo, 519 x 417 px).

P7 looks along +Y at the movement's face from about 0.9 m. Across, it is scaled by the two hang-down wires, 80 mm
apart (published arm radius 40 mm). Everything else comes from P8 (measure_p8.py: P1's calibrated camera with the
cover off), which gives the block's depth (11.7 mm), face Y and height, and the plate screw in front of it:
* perspective: the block's back top edge is 4 px narrower than its front top edge (294.5 of 298.5), so the camera is
  D = d (1 - n) / n from the block's face; parts nearer the camera than the face look larger by D / (D - dy);
* camera height H above the plate: from the screw on the plate 34 mm in front of the face, 45 px below the block;
* vertical scale: P8's block height calibrates P7's px per mm of height at the face (it includes cos el);
* heights of parts in front of the face (beam, strip, coil): up / (s_v * D / (D - dy)) + dy * tan(el), with el the
  line of sight at that height, atan((H - z) / (D - dy)).
CI's web copy and the same photo in a 2021 thesis (Fig. II-4) have the same aspect (check_p7_aspect.py), so the copy
is not stretched. The first reading (one scale, el 3.8 deg from a guessed 34.4 mm deep block) is kept in the output
under "superseded_orthographic". Picks are P7 pixels (x, y), made on 5x and 6x zooms; the wire positions are
sub-pixel minima of rows 310 and 320. Writes results/p7_movement.json.

With --iou MESH_DIR SAM_DIR (run in the CadQuery env, which reads build.py) it also projects build.py's open-state
model (cover and ring left out, as in P7) through this camera and scores it against SAM 2.1's masks of the movement
block and beam (validate_views.py style)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
S_HANG = 80.0
PICKS = {
    "wire_left_x": 76.0, "wire_right_x": 461.1,                     # rows 310 and 320
    "block_front_top_y": 118.5, "block_back_top_y": 107.5, "block_bottom_y": 351.5,
    "block_left_x": 119.75, "block_right_x": 418.25, "block_back_left_x": 121.5, "block_back_right_x": 416.0,
    "beam_left_x": 104.5, "beam_right_x": 432.5, "beam_top_y": 199.75, "beam_end_bottom_y": 233.5,
    "beam_inner_bottom_y": 262.0,
    "coil_left_x": 175.0, "coil_right_x": 363.0, "coil_center_y": 236.0,
    "strip_top_y": 135.0, "strip_bottom_y": 318.0, "strip_left_x": 255.0, "strip_right_x": 282.0,
    "strip_screw_y": [152.0, 183.0, 300.0],
}
YB_P1 = -18.29          # hang-down plane (P1 fit; P8's plate hole gives -18.4 +- 0.9)
COIL_PROUD = 4.0        # the coil disc stands proud of the block's face (P8 shows its near rim); depth guessed
SCREW_DROP_PX = 45.0    # plate screw (P7 (200, 396.5)) below the block's bottom edge (y 351.5)


def p8():
    return json.loads((HERE / "results/p8_interior.json").read_text())


def superseded(p):
    """The first P7 reading: one scale for both axes, el from a guessed 34.4 mm deep block."""
    s = (p["wire_right_x"] - p["wire_left_x"]) / S_HANG
    el = np.degrees(np.arcsin((p["block_front_top_y"] - p["block_back_top_y"]) / (34.4 * s)))
    c = np.cos(np.radians(el))

    def up(y):
        return round(float((p["block_bottom_y"] - y) / s / c), 2)
    return {"elevation_deg": round(float(el), 2), "movement_width": round((p["block_right_x"] - p["block_left_x"]) / s, 2),
            "movement_height": up(p["block_front_top_y"]),
            "beam_end_center_above_plate": up((p["beam_top_y"] + p["beam_end_bottom_y"]) / 2),
            "coil_center_above_plate": up(p["coil_center_y"]), "strip_z_above_plate": [up(p["strip_bottom_y"]), up(p["strip_top_y"])]}


def camera(p):
    P8 = p8()
    b = P8["block"]
    yf, d, h = b["front_y"], b["depth"], b["height"]
    s = (p["wire_right_x"] - p["wire_left_x"]) / S_HANG                       # px per mm across, at the wires
    wf = p["block_right_x"] - p["block_left_x"]
    wb = p["block_back_right_x"] - p["block_back_left_x"]
    n = (wf - wb) / wf
    D = d * (1 - n) / n                                                       # camera to the block's face (mm)
    dyw = yf - YB_P1                                                          # wires in front of the face
    s_face = s * (D - dyw) / D
    f_px = s_face * D
    dys = yf - P8["screw_on_plate"]["xyz"][1]
    H = SCREW_DROP_PX / (f_px * (1 / (D - dys) - 1 / D))                      # camera above the plate top (mm)
    sv = (p["block_bottom_y"] - p["block_front_top_y"]) / h                   # px per mm of height at the face
    return {"s": s, "D": D, "n": n, "s_face": s_face, "f_px": f_px, "H": H, "sv": sv, "yf": yf, "d": d, "h": h, "dys": dys}


def measure():
    p = PICKS
    c = camera(p)
    D, H, sv, yf = c["D"], c["H"], c["sv"], c["yf"]
    zb = p["block_bottom_y"]

    def mag(dy):                     # magnification of a part dy mm in front of the face, relative to the face
        return D / (D - dy)

    def up(y, dy=0.0):
        # untilted pinhole at height H, D from the face: row = zb - sv * mag * (z - H * dy / D) for a point dy in front
        # of the face (an earlier version subtracted dy * (H - z) / (D - dy), which read heights low by about z * dy / D)
        return round(float((zb - y) / (sv * mag(dy)) + H * dy / D), 2)

    def across(px, dy=0.0):
        return round(float(px / (c["s_face"] * mag(dy))), 2)
    dyb = yf - YB_P1
    out = {"px_per_mm_at_wires": round(c["s"], 4), "px_per_mm": round(c["s"], 4), "camera_to_face_mm": round(D, 0),
           "camera_above_plate_mm": round(H, 0), "f_px": round(c["f_px"], 0), "top_edge_narrowing": round(c["n"], 4),
           "px_per_mm_vertical_at_face": round(float(sv), 4),
           "elevation_deg_at_block_top": round(float(np.degrees(np.arctan((H - c["h"]) / D))), 2),
           "elevation_deg_at_plate": round(float(np.degrees(np.arctan(H / D))), 2),
           "from_p8": {"front_y": yf, "depth": c["d"], "height": c["h"], "screw_in_front_of_face_mm": round(c["dys"], 2)},
           "movement_width": across(p["block_right_x"] - p["block_left_x"]),
           "movement_height": up(p["block_front_top_y"]),
           "beam_length": across(p["beam_right_x"] - p["beam_left_x"], dyb),
           "beam_top_above_plate": up(p["beam_top_y"], dyb),
           "beam_end_depth": round((p["beam_end_bottom_y"] - p["beam_top_y"]) / (sv * mag(dyb)), 2),
           "beam_mid_depth": round((p["beam_inner_bottom_y"] - p["beam_top_y"]) / (sv * mag(dyb)), 2),
           "beam_end_center_above_plate": up((p["beam_top_y"] + p["beam_end_bottom_y"]) / 2, dyb),
           "coil_diameter": across(p["coil_right_x"] - p["coil_left_x"], COIL_PROUD),
           "coil_center_above_plate": up(p["coil_center_y"], COIL_PROUD),
           "coil_center_x_from_beam_axis": round(((p["coil_left_x"] + p["coil_right_x"]) / 2
                                                  - (p["wire_left_x"] + p["wire_right_x"]) / 2) / c["s_face"], 2),
           "block_center_x_from_beam_axis": round(((p["block_left_x"] + p["block_right_x"]) / 2
                                                   - (p["wire_left_x"] + p["wire_right_x"]) / 2) / c["s_face"], 2),
           "strip_width": across(p["strip_right_x"] - p["strip_left_x"], dyb),
           "strip_z_above_plate": [up(p["strip_bottom_y"], dyb), up(p["strip_top_y"], dyb)],
           "strip_screws_above_plate": [up(y, dyb) for y in p["strip_screw_y"]],
           "beam_center_x_px": round((p["wire_left_x"] + p["wire_right_x"]) / 2, 2),
           "block_center_x_px": round((p["block_left_x"] + p["block_right_x"]) / 2, 2),
           "uncertainty_mm": "+-0.4 across (+-1 px each edge, the 0.5 % scale and the perspective's +-0.2); heights +-0.6 (P8's "
                             "block height) and +-0.3 for the camera's height",
           "superseded_orthographic": superseded(p),
           "picks_px": p}
    return out


def iou(mesh_dir, sam_dir, M):
    import cv2
    import importlib.util
    spec = importlib.util.spec_from_file_location("mk2m5_build", HERE.parent / "build.py")
    B = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(B)
    D, Hc, sv = M["camera_to_face_mm"], M["camera_above_plate_mm"], M["px_per_mm_vertical_at_face"]
    s_face = M["px_per_mm_at_wires"] * (D - (B.MOVEMENT_YF - YB_P1)) / D
    z = np.load(Path(mesh_dir) / "mk2m5_open.npz")
    # like for like with SAM's P7 prompts (movement, beam, coil, strip): the block, coil, beam and the strip (in "screws");
    # no plate, and no posts: P7's unit has none (the right one would stand clear of the block against the white
    # background), P8's has
    names = sorted({k.split("__")[0] for k in z.files} & {"movement", "coil", "beam", "screws"})
    # the inverse of measure()'s across() and up(): a part dy mm in front of the block's face is magnified D / (D - dy)
    # about the camera's horizon (height H); the face's bottom edge sits on row y0, the beam's axis on column x0
    y_face = B.MOVEMENT_YF
    x0, y0 = M["beam_center_x_px"], PICKS["block_bottom_y"]

    def proj(V):
        dy = y_face - V[:, 1]
        mg = D / (D - dy)
        zz = V[:, 2] - B.T
        u = x0 + s_face * mg * (V[:, 0] - B.XB)
        v = y0 - sv * mg * (zz - Hc * dy / D)
        return np.column_stack([u, v])
    H, W = 417, 519
    m = np.zeros((H, W), np.uint8)
    for n in names:
        V, F = z[f"{n}__v"], z[f"{n}__f"]
        uv = proj(V)
        for t in np.round(uv[F] * 8).astype(np.int32):
            cv2.fillConvexPoly(m, t, 1, shift=3)
    Q = json.loads((HERE / "annotations/sam_prompts.json").read_text())["P7"]
    sm = np.zeros((H, W), np.uint8)
    for part in Q["parts"]:                       # the photo's silhouette: union of the segmented parts
        sm |= np.load(Path(sam_dir) / f"P7_{part}_mask.npy").astype(np.uint8)
    out = {}
    for region, (bx0, by0, bx1, by1) in Q["score_regions"].items():
        a, b = m[by0:by1, bx0:bx1], sm[by0:by1, bx0:bx1]
        out[region] = round(float((a & b).sum() / max(1, (a | b).sum())), 4)
    np.save(Path(sam_dir) / "P7_model_mask.npy", m)
    return out


def main(argv):
    M = measure()
    if len(argv) >= 3 and argv[0] == "--iou":
        M["iou_by_region"] = iou(argv[1], argv[2], M)
    (HERE / "results/p7_movement.json").write_text(json.dumps(M, indent=1))
    print(json.dumps({k: v for k, v in M.items() if k != "picks_px"}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
