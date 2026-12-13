"""A 34 s clip of ping G's threads and makers' marks for the v4 video: the six parts of the still (marks_still.py), each
turning slowly for 5 s under a one-sentence title, then the still itself for 4 s. Same parts, options, cut and
framing as the still; vendor CAD is never loaded (CNT_VENDOR_CAD=off and source "drawing").

    CNT_VENDOR_CAD=off xvfb-run -n 177 -s "-screen 0 1920x1080x24" $PY media/parts-kit/marks_clip.py

Writes out/marks/marks_clip.mp4 (not committed), out/marks/contact_sheet.jpg and out/marks/steps.json (every line on
screen, its frames and the checks). Checks: every frame 1920 x 1080; a whole part never touches the view's edge;
titles at most two lines at 64 px, the other text 48 px; the view is never blank.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.environ.setdefault("CNT_VENDOR_CAD", "off")
import marks_still as M  # noqa: E402  (parts, options, cut, framing)
import kit_render as R  # noqa: E402  (bands, writer, margins, contact sheet)

E, W, H, TOP, BOT, FPS = R.E, R.W, R.H, R.TOP, R.BOT, R.FPS
VH = H - TOP - BOT
OUT = HERE / "out" / "marks"
SECONDS, SWEEP, STILL_S = 5.0, 24.0, 4.0        # per part; total turn in degrees; the closing still
SOURCE = M.SOURCE
TEXT = {  # ref: (title, body under the view)
    "mcmaster-carr/91292A125": ("The M5 socket screw now has its real thread.",
                                "McMaster-Carr 91292A125: M5 x 0.8 mm, 12 mm long"),
    "kurt-j-lesker/HBS25028138": ("The ConFlat bolts carry their 1/4-28 thread.",
                                  "Kurt J. Lesker HBS25028138: bolt, nut and two washers"),
    "swagelok/SS-400-3": ("Cut open, the Swagelok nut shows its 7/16-20 thread.",
                          "Swagelok SS-400-3 union tee, cut on its center plane"),
    "alicat/MC-1SLPM-D-DB9M": ("The flow controllers carry Alicat's mark.",
                               "Alicat MC-1SLPM-D-DB9M face plate, from a product photo"),
    "mobile-industrial-robots/mir-charge-48v": ("The charger carries MiR's wordmark.",
                                                "MiR Charge 48V front, from MiR's product render"),
    "mti/OTF-1200X-S": ("The tube furnace carries MTI's labels.",
                        "MTI OTF-1200X-S: DANGER and WARNING labels, badge, model letters"),
}


def rotate(v, axis, deg):
    """v turned by deg about axis (Rodrigues)."""
    v, k = np.asarray(v, float), np.asarray(axis, float) / np.linalg.norm(axis)
    a = math.radians(deg)
    return v * math.cos(a) + np.cross(k, v) * math.sin(a) + k * np.dot(k, v) * (1 - math.cos(a))


def dist_for(pts, c, v, up, aspect, margin):
    """Camera distance from c along v that shows every point (view angle E.VIEW_ANGLE, vertical)."""
    v = np.asarray(v, float) / np.linalg.norm(v)
    right = np.cross(-v, np.asarray(up, float))
    right /= np.linalg.norm(right)
    upv = np.cross(right, -v)
    P = pts - c
    x, y, z = P @ right, P @ upv, P @ v
    tv = math.tan(math.radians(E.VIEW_ANGLE / 2))
    return max(np.max(np.abs(x) * margin / (tv * aspect) + z), np.max(np.abs(y) * margin / tv + z), 1.0)


def shot(pl, w, ref, frame, v, extras, n):
    """Yield n views (VH x W) of one part turning SWEEP degrees about the screen's up axis, and the shot's record."""
    parts, opts = M.solids(ref)
    if "cut" in extras:
        parts = [(nm, M._cut(sh, *extras["cut"]), c) for nm, sh, c in parts]
    pl.clear_actors()
    pl.window_size = [W, VH]
    all_pts, focus, n_tri = [], [], 0
    for nm, sh, c in parts:
        m = M.mesh(sh)
        if m is None:
            continue
        n_tri += m.n_cells
        all_pts.append(m.points)
        if isinstance(frame, tuple) and any(k in nm for k in frame[0]):
            focus.append(m.points)
        pl.add_mesh(m, color=c, smooth_shading=True, split_sharp_edges=True, feature_angle=35, specular=0.25,
                    specular_power=20, diffuse=0.85, ambient=0.18)
    pts = np.vstack(focus if focus else all_pts)
    if "window" in extras:
        lo, hi = pts.min(0), pts.max(0)
        fr = np.asarray(extras["window"], float)
        pts = pts[np.all((pts >= lo + (hi - lo) * fr[:, 0]) & (pts <= lo + (hi - lo) * fr[:, 1]), axis=1)]
    margin = 1.15 if frame in ("all", "window") else frame[1]
    up = np.asarray(extras.get("up", (0.0, 0.0, 1.0)), float)
    aspect = W / VH
    c, _, _ = M.camera_for(pts, v, aspect, margin, up)
    angles = [-SWEEP / 2 + SWEEP * (0.5 - 0.5 * math.cos(math.pi * i / max(n - 1, 1))) for i in range(n)]
    d = max(dist_for(pts, c, rotate(v, up, a), up, aspect, margin) for a in np.linspace(-SWEEP / 2, SWEEP / 2, 9))
    whole = frame == "all"
    edge_frames = 0
    for a in angles:
        va = rotate(v, up, a)
        va = va / np.linalg.norm(va)
        pl.camera.focal_point = tuple(c)
        pl.camera.position = tuple(c + va * d)
        pl.camera.up = tuple(up)
        pl.camera.view_angle = E.VIEW_ANGLE
        pl.camera.clipping_range = (max(0.05, d * 0.02), d * 8 + 3000)
        pl.render()
        img = np.asarray(pl.screenshot(return_img=True))[:, :, :3]
        if whole and not R.margin_ok(img):
            edge_frames += 1
        yield img
    w.update({"ref": ref, "options": sorted(opts), "solids": len(parts), "triangles": int(n_tri),
              "framed": "whole part" if whole else ("window of the part's box" if frame == "window" else "the marks"),
              "turn_deg": SWEEP, "whole_part_frames_touching_edge": edge_frames if whole else None})


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    keys = OUT / "keys"
    keys.mkdir(exist_ok=True)
    for k in keys.glob("*.jpg"):
        k.unlink()
    pl = E.Clip._plotter((W, VH), "white", "ssaa")
    wr = R.Writer(OUT / "marks_clip.mp4")
    n = int(SECONDS * FPS)
    steps, ok = [], True
    for i, (ref, _label, fr, v, kind, extras) in enumerate(M.PANELS):
        title, body = TEXT[ref]
        top, bot = R.bands(title, body, SOURCE)
        assert len(E.wrap(title, E.font(E.TITLE_PX, True), W - 2 * E.MARGIN)) <= 2, title
        rec = {"start_frame": wr.n, "title": title, "body": body, "tag": f"RENDER: {SOURCE}", "kind": kind}
        blank = 0
        for j, img in enumerate(shot(pl, rec, ref, fr, v, extras, n)):
            if (img.min(axis=2) >= 245).mean() > 0.985:
                blank += 1
            frame = np.vstack([top, img, bot])
            wr.write(frame)
            if j == n // 2:
                Image.fromarray(frame).save(keys / f"{i:02d}.jpg", quality=88)
        rec.update({"frames": n, "blank_frames": blank})
        good = blank == 0 and not rec.get("whole_part_frames_touching_edge")
        ok &= good
        steps.append(rec)
        print(f"{ref}: {n} frames, blank {blank}, edge {rec.get('whole_part_frames_touching_edge')}", flush=True)
    still = np.asarray(Image.open(OUT / "marks_still.png").convert("RGB"))
    assert still.shape == (H, W, 3), still.shape
    steps.append({"start_frame": wr.n, "still": "out/marks/marks_still.png", "frames": int(STILL_S * FPS)})
    wr.write(still, int(STILL_S * FPS))
    Image.fromarray(still).save(keys / f"{len(M.PANELS):02d}.jpg", quality=88)
    wr.close()
    R.contact_sheet(OUT, cols=4, w=480)
    commit = subprocess.run(["git", "-C", str(M.ROOT), "log", "-1", "--format=%h"], capture_output=True,
                            text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", str(M.ROOT), "status", "--porcelain", "--", "cad/library"],
                           capture_output=True, text=True).stdout.strip()
    rec = {"file": "out/marks/marks_clip.mp4 (not committed)", "size": [W, H], "fps": FPS, "frames": wr.n,
           "seconds": round(wr.n / FPS, 2), "commit": commit, "library_clean": not dirty,
           "vendor_cad": os.environ.get("CNT_VENDOR_CAD"), "steps": steps, "all_checks_pass": bool(ok)}
    (OUT / "steps.json").write_text(json.dumps(rec, indent=1) + "\n")
    print(f"wrote {OUT / 'marks_clip.mp4'}: {wr.n} frames, {wr.n / FPS:.1f} s; checks {'pass' if ok else 'FAIL'}",
          flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
