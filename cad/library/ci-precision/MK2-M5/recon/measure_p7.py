"""Movement and beam from the cover-off front view P7 (CI's MK2-M5 product photo, 519 x 417 px).

The view is close to orthographic (the movement block's back top edge is only 2 px narrower than its front edge),
so it is treated as a scaled orthographic camera tilted down by the elevation seen on the block's top face. The
scale comes from the two hang-down wires, 80 mm apart (published arm radius 40 mm). Picks are P7 pixels (x, y),
made on 5x and 6x zooms; the wire positions are sub-pixel minima of rows 310 and 320. Writes results/p7_movement.json.

With --iou MESH_DIR SAM_DIR (run in the CadQuery env, which reads build.py) it also projects build.py's open-state model (cover and ring left out, as in P7) through
this camera and scores it against SAM 2.1's masks of the movement block and beam (validate_views.py style)."""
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
BLOCK_DEPTH = 34.4      # from the beam's Y (P1 fit) and the cover axis; only used for the elevation angle


def measure():
    p = PICKS
    s = (p["wire_right_x"] - p["wire_left_x"]) / S_HANG              # px per mm at the wires
    el = np.degrees(np.arcsin((p["block_front_top_y"] - p["block_back_top_y"]) / (BLOCK_DEPTH * s)))
    c = np.cos(np.radians(el))
    zb = p["block_bottom_y"]                                         # plate top (Z = T) at the block's front face

    def up(y):
        return (zb - y) / s / c
    out = {"px_per_mm": round(s, 4), "elevation_deg": round(el, 2),
           "movement_width": round((p["block_right_x"] - p["block_left_x"]) / s, 2),
           "movement_height": round(up(p["block_front_top_y"]), 2),
           "beam_length": round((p["beam_right_x"] - p["beam_left_x"]) / s, 2),
           "beam_top_above_plate": round(up(p["beam_top_y"]), 2),
           "beam_end_depth": round((p["beam_end_bottom_y"] - p["beam_top_y"]) / s / c, 2),
           "beam_mid_depth": round((p["beam_inner_bottom_y"] - p["beam_top_y"]) / s / c, 2),
           "beam_end_center_above_plate": round(up((p["beam_top_y"] + p["beam_end_bottom_y"]) / 2), 2),
           "coil_diameter": round((p["coil_right_x"] - p["coil_left_x"]) / s, 2),
           "coil_center_above_plate": round(up(p["coil_center_y"]), 2),
           "strip_width": round((p["strip_right_x"] - p["strip_left_x"]) / s, 2),
           "strip_z_above_plate": [round(up(p["strip_bottom_y"]), 2), round(up(p["strip_top_y"]), 2)],
           "strip_screws_above_plate": [round(up(y), 2) for y in p["strip_screw_y"]],
           "beam_center_x_px": round((p["wire_left_x"] + p["wire_right_x"]) / 2, 2),
           "block_center_x_px": round((p["block_left_x"] + p["block_right_x"]) / 2, 2),
           "uncertainty_mm": "+-0.4 for widths (+-1 px each edge plus the 0.5 % scale), +-0.5 for heights",
           "picks_px": p}
    return out


def iou(mesh_dir, sam_dir, M):
    import cv2
    import importlib.util
    spec = importlib.util.spec_from_file_location("mk2m5_build", HERE.parent / "build.py")
    B = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(B)
    s, el = M["px_per_mm"], np.radians(M["elevation_deg"])
    z = np.load(Path(mesh_dir) / "mk2m5_open.npz")
    names = sorted({k.split("__")[0] for k in z.files} - {"cover", "ring", "gasket"})
    # scaled orthographic camera: looks along +Y, tilted down by el; image x = s * (X - XB) + x0,
    # image y = y0 - s * ((Z - T) cos el - (Y - y_front) sin el)
    y_front = B.YC - B.MOVEMENT[1] / 2
    x0, y0 = M["beam_center_x_px"], PICKS["block_bottom_y"]

    def proj(V):
        u = s * (V[:, 0] - B.XB) + x0
        v = y0 - s * ((V[:, 2] - B.T) * np.cos(el) + (V[:, 1] - y_front) * np.sin(el))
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
