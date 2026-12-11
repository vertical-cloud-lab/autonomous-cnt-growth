"""How far the shaft's window sits behind the tip face, from the bore's far wall in P1.

    python recon/window_recess.py            # writes recon/window_recess.json

Through P1's fitted camera the shaft tip is seen from the body's side, so the near wall of the window
bore is hidden and the far wall shows as a crescent between the tip face's bore edge and the window. A
point 1 mm deeper in the bore projects 17.7 px further along the projected shaft axis, so the crescent's
width along that direction, through the bore center, is the recess depth times 17.7 px. The gray level is
sampled along that line from the bore center outward (averaged over +-6 px across it): window, then the dark
wall, then the tip face's annulus, then background. The wall's edges are the 50 % crossings against its
neighbors. The near side, where no wall can show, also has a dark band at the bore's mouth (an edge break
or a reflection), so part of the far band may be that too: the uncertainty is set wide.
"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import armor_check as AC  # noqa: E402  (camera, projection, sampling)
import build as B  # noqa: E402


def profile(g, c0, d, n, s, half=6.0):
    rows = [AC.bilinear(g, c0[0] + n[0] * o + d[0] * s, c0[1] + n[1] * o + d[1] * s) for o in np.linspace(-half, half, 13)]
    return np.nanmean(rows, 0)


def crossing(s, p, i_from, i_to, level):
    step = 1 if i_to > i_from else -1
    for i in range(i_from, i_to, step):
        a, b = p[i], p[i + step]
        if (a - level) * (b - level) <= 0 and a != b:
            return float(s[i] + (s[i + step] - s[i]) * (level - a) / (b - a))
    return None


def main(image="/tmp/views/P1.png"):
    from PIL import Image
    g = np.asarray(Image.open(image).convert("L")).astype(float)
    cam = AC.camera("P1"); L0, rw = B.v("shaft_len"), B.v("shaft_window_d") / 2
    c0 = AC.project(cam, np.array([[0, 0, L0]]))[0]; c1 = AC.project(cam, np.array([[0, 0, L0 - 1.0]]))[0]
    px_per_mm = float(np.linalg.norm(c1 - c0)); u = (c1 - c0) / px_per_mm; n = np.array([-u[1], u[0]])
    th = np.linspace(0, 2 * np.pi, 3600)
    def edge_along(r, sign):
        p = AC.project(cam, np.c_[r * np.cos(th), r * np.sin(th), np.full_like(th, L0)])
        a, b = (p - c0) @ (sign * u), (p - c0) @ n
        return float(a[np.argmin(np.abs(b) + 1e3 * (a < 0))])
    s = np.arange(0.0, 40.0, 0.25)
    far = profile(g, c0, -u, n, s)                      # toward the far wall
    i_wall = int(np.argmin(np.where((s > 8) & (s < 24), far, 1e9)))
    wall = float(far[i_wall])
    i_bg = i_wall + int(np.argmax(far[i_wall:] > 200))           # the tip's outer edge against the background
    face = float(np.median(far[(s > s[i_bg] - 4.5) & (s < s[i_bg] - 1.5)]))   # the annulus just inside it
    win = float(np.max(far[(s > s[i_wall] - 6) & (s < s[i_wall])]))
    outer = crossing(s, far, i_wall, len(s) - 2, 0.5 * (wall + face))
    inner = crossing(s, far, i_wall, 0, 0.5 * (wall + win))
    width = outer - inner
    near = profile(g, c0, u, n, s)
    res = {"px_per_mm_of_depth": round(px_per_mm, 2), "axis_direction_px": [round(float(x), 3) for x in u],
           "model_bore_edge_far_px": round(edge_along(rw, -1), 2), "model_bore_edge_near_px": round(edge_along(rw, +1), 2),
           "model_face_outer_edge_far_px": round(edge_along(B.v("shaft_d") / 2 - B.v("shaft_chamfer"), -1), 2),
           "far_profile_levels": {"window_reflection": round(win, 1), "wall": round(wall, 1), "face": round(face, 1)},
           "tip_outer_edge_far_px": round(float(s[i_bg]), 2),
           "far_wall_band_px": [round(inner, 2), round(outer, 2)], "far_wall_width_px": round(width, 2),
           "recess_mm": round(width / px_per_mm, 3),
           "far_profile": [[round(float(a), 2), round(float(b), 1)] for a, b in zip(s[::2], far[::2])],
           "near_profile": [[round(float(a), 2), round(float(b), 1)] for a, b in zip(s[::2], near[::2])],
           "note": ("the far band's outer edge is the tip face's bore edge; the model's Ø6.2 bore edge projects at "
                    "the far side within about 1 px of it. The near side shows a dark band too, across the bore's "
                    "mouth (an edge break or a reflection), so the band may include more than the wall.")}
    json.dump(res, open(HERE / "window_recess.json", "w"), indent=1)
    print({k: res[k] for k in ("px_per_mm_of_depth", "model_bore_edge_far_px", "tip_outer_edge_far_px", "model_face_outer_edge_far_px", "far_profile_levels", "far_wall_band_px",
                               "far_wall_width_px", "recess_mm")})


if __name__ == "__main__":
    main()
