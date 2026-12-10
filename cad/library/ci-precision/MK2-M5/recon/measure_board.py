"""The yellow board behind the movement block, from P8 (P1's camera) and P7 (vision env: OpenCV, SciPy).

Both cover-off photos show a yellow sliver above the block's back-top edge. It is 3.9 P8 px tall in P8, which looks
down about 25 deg from the front left, and 3.4 P7 px in P7, which looks down 11 deg face-on. A board standing on the
block's back face would show about 10 px in P7, so it stands further back. Three readings say where:

* the sliver's height above the block's back-top edge, in P8 and in P7. These are rows measured from that edge, so
  the block fit's own error cancels, and the board is placed relative to the model's block;
* its ends. P7 is face-on, so their X barely depends on depth. P1's camera looks from the left, so in P8 the ends
  slide with depth. The two agree for only one depth, an independent check on the rows.

A weighted least-squares fit over the six readings gives the board top's offset behind and below the block's
back-top edge, and its two ends. Edges are half-maximum crossings of the yellowness (Lab b*). Only the sliver is
seen. The 1.6 mm thickness (a circuit board's) and everything below the sliver are guessed: the board is modeled
standing on the plate. The fit assumes that P7's unit, which lacks the posts, carries the same board in the same
place. The rows and the ends agree to within their noise, which supports that.

    python measure_board.py SRC_ROOT      # writes results/board.json"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measure_p1 as M  # noqa: E402
import measure_p7 as P7m  # noqa: E402
import measure_p8 as P8m  # noqa: E402

P7_FILE = "live/img/2018_05_MK2-M5-microbalance.jpg"
SD = {"p8_rows": 0.3, "p7_rows": 0.4, "p8_ends": 0.5, "p7_ends": 0.7}   # px: half-max crossings on JPEG/PNG chroma
THICK = 1.6        # guessed (a circuit board)


def yellowness(path: Path) -> np.ndarray:
    return cv2.cvtColor(cv2.imread(str(path)), cv2.COLOR_BGR2LAB).astype(float)[..., 2] - 128.0


def crossing(prof, level):
    for i in range(len(prof) - 1):
        if (prof[i] - level) * (prof[i + 1] - level) <= 0 and prof[i] != prof[i + 1]:
            return i + (level - prof[i]) / (prof[i + 1] - prof[i])
    return None


def p8_sliver(src: Path) -> dict:
    b = yellowness(P8m.find_p1_file(src, P8m.P8_FILE))
    tops, bots = [], []
    for x in range(170, 230):
        col = b[28:56, x]
        i = int(col.argmax())
        if col[i] < 25:
            continue
        t, u = crossing(col[:i + 1], col[i] / 2), crossing(col[i:], col[i] / 2)
        if t is not None and u is not None:
            tops.append((x, 28 + t))
            bots.append((x, 28 + i + u))
    tops, bots = np.array(tops), np.array(bots)
    pt, pb = np.polyfit(tops[:, 0], tops[:, 1], 1), np.polyfit(bots[:, 0], bots[:, 1], 1)
    ends = []
    for xs in (range(160, 176), range(224, 240)):
        prof = np.array([np.interp(0.5 * (np.polyval(pt, x) + np.polyval(pb, x)), np.arange(28, 56), b[28:56, x])
                         for x in xs])
        ends.append(list(xs)[0] + crossing(prof, np.percentile(prof, 90) / 2))
    return {"top_line": pt.tolist(), "edge_line": pb.tolist(), "ends_x": ends,
            "top_rms_px": float(np.std(tops[:, 1] - np.polyval(pt, tops[:, 0])))}


def p7_sliver(src: Path) -> dict:
    p = P7m.PICKS
    b = yellowness(P8m.find_p1_file(src, P7_FILE))
    rows = np.arange(98, 113)
    prof = b[98:113, 180:356].mean(axis=1)
    i = int(prof.argmax())
    peak = rows[i] + 0.5 * (prof[i - 1] - prof[i + 1]) / (prof[i - 1] - 2 * prof[i] + prof[i + 1])
    top = 2 * peak - p["block_back_top_y"]          # the band runs from its top down to the block's edge
    lin = b[104:108, 140:400].mean(axis=0)
    lv = np.percentile(lin, 80) / 2
    idx = np.nonzero(lin > lv)[0]
    left = 140 + idx[0] - 1 + (lv - lin[idx[0] - 1]) / (lin[idx[0]] - lin[idx[0] - 1])
    right = 140 + idx[-1] + (lv - lin[idx[-1]]) / (lin[idx[-1] + 1] - lin[idx[-1]])
    return {"band_center_row": float(peak), "top_row": float(top), "rows_above_edge": float(p["block_back_top_y"] - top),
            "ends_x": [float(left), float(right)]}


def fit(src: Path) -> dict:
    reg = json.loads((HERE / "results/p8_interior.json").read_text())
    cam, T = P8m.P8Cam(reg["registration_p8_to_p1"]["S"]), M.T
    blk = reg["block"]
    c7 = P7m.camera(P7m.PICKS)
    D, H, sv, yf, d, h = c7["D"], c7["H"], c7["sv"], c7["yf"], c7["d"], c7["h"]
    zb = P7m.PICKS["block_bottom_y"]
    p7m = json.loads((HERE / "results/p7_movement.json").read_text())
    s_face = p7m["px_per_mm_at_wires"] * (D - (yf - P7m.YB_P1)) / D
    xc7 = (P7m.PICKS["block_left_x"] + P7m.PICKS["block_right_x"]) / 2         # P7 column of the block's center
    Yb, Zb = yf + d, T + h                                                     # the model's block back-top edge
    s8, s7 = p8_sliver(src), p7_sliver(src)

    def row7(y, z):
        dy = yf - y
        return zb - sv * D / (D - dy) * (z - T - H * dy / D)

    def res(q):
        dY, dZ, XL, XR = q
        Xm = 0.5 * (XL + XR)
        e8 = cam.project([Xm, Yb, Zb])[0]
        t8 = cam.project([Xm, Yb + dY, Zb + dZ])[0]
        r8 = e8[1] - t8[1]                                                   # rows above the block's edge, model
        r8_seen = np.polyval(s8["edge_line"], t8[0]) - np.polyval(s8["top_line"], t8[0])
        ends8 = [cam.project([X, Yb + dY, Zb + dZ])[0][0] for X in (XL, XR)]
        r7 = row7(Yb, Zb) - row7(Yb + dY, Zb + dZ)
        mag = D / (D + (Yb + dY - yf))
        ends7 = [xc7 + (X - blk["x_center"]) * s_face * mag for X in (XL, XR)]
        return np.array([(r8 - r8_seen) / SD["p8_rows"],
                         (r7 - s7["rows_above_edge"]) / SD["p7_rows"],
                         (ends8[0] - s8["ends_x"][0]) / SD["p8_ends"], (ends8[1] - s8["ends_x"][1]) / SD["p8_ends"],
                         (ends7[0] - s7["ends_x"][0]) / SD["p7_ends"], (ends7[1] - s7["ends_x"][1]) / SD["p7_ends"]])
    sol = least_squares(res, [10.0, -1.0, -21.0, 20.0])
    # the alternative: a board on the block's back face (dY = 0), its top set by P8's rows alone
    alt = least_squares(lambda q: res([0.0, q[0], q[1], q[2]])[[0, 2, 3]], [2.0, -27.0, 13.0])
    dZ0, XL0, XR0 = alt.x
    r7_0 = row7(Yb, Zb) - row7(Yb, Zb + dZ0)
    p7_ends_0 = [blk["x_center"] + (x - xc7) / (s_face * D / (D + (Yb - yf))) for x in s7["ends_x"]]
    J = sol.jac
    cov = np.linalg.inv(J.T @ J)
    dof = len(sol.fun) - len(sol.x)
    chi2 = float((sol.fun ** 2).sum())
    sd = np.sqrt(np.diag(cov) * max(1.0, chi2 / dof))
    dY, dZ, XL, XR = sol.x
    # the readings alone: rows only (2 x 2), and ends only for depth
    out = {"behind_block_back_face_mm": round(float(dY), 2), "behind_sd": round(float(sd[0]), 2),
           "top_below_block_top_mm": round(float(-dZ), 2), "top_sd": round(float(sd[1]), 2),
           "x_left": round(float(XL), 2), "x_left_sd": round(float(sd[2]), 2),
           "x_right": round(float(XR), 2), "x_right_sd": round(float(sd[3]), 2),
           "width": round(float(XR - XL), 2),
           "front_face_y": round(float(Yb + dY), 2), "top_z_above_plate_top": round(float(Zb + dZ - T), 2),
           "thickness_guessed": THICK,
           "normalized_residuals": [round(float(v), 2) for v in sol.fun], "chi2": round(chi2, 2), "dof": dof,
           "on_back_face_check": f"a board on the block's back face, matching P8's rows, would sit {r7_0:.1f} px above "
                                 f"the edge in P7 (seen: {s7['rows_above_edge']:.1f}), and its ends would be at X "
                                 f"{XL0:.1f} and {XR0:.1f} in P8 but {p7_ends_0[0]:.1f} and {p7_ends_0[1]:.1f} in P7",
           "p8": s8, "p7": s7,
           "anchored_to": {"block_back_top_edge_y": round(Yb, 2), "block_top_z_above_plate": h}}
    return out


def main(argv):
    out = fit(Path(argv[0]))
    (HERE / "results/board.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k not in ("p8", "p7")}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
