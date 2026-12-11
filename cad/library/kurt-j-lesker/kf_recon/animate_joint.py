"""KF40 joint assembly animation from the reconstructions (reconstruction 12, stage S4). Our geometry only.

QF40-150-6X cross, QF40-150-SRV centering ring (O-ring installed), QF40-150-SB blank and QF40-150-C clamp: the ring
drops onto the cross's +z port, the blank onto the ring, the open clamp slides over both flanges, its halves close
about their hinge pins (riding out on the link, see SWING), and the swing bolt swings into the slot; then the camera
turns once round the joint.
Before any frame is drawn, every sampled pose is checked with exact OpenCascade booleans: no clamp piece may overlap
the cross, the ring or the blank, and the parts may not overlap each other (limit 0.01 mm3 per pair).

    xvfb-run -a -s "-screen 0 1920x1080x24" python animate_joint.py --out /tmp/kf40_joint.mp4 --commit <hash>
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad  # noqa: E402

FPS = 24
SWING = 8.0                                      # mm toward the hinge per unit sin(theta) while the halves are open
THETA0, PHI0, SLIDE = 45.0, 75.0, 90.0          # open angle of each half, bolt swing, slide-in distance (mm)
T = dict(ring=(0.3, 1.3), blank=(1.3, 2.4), slide=(2.6, 3.8), close=(3.9, 5.1), bolt=(5.2, 6.2), hold=(6.2, 6.8),
         orbit=(6.8, 12.8), end=13.4)


def ease(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


def scene():
    cross_m = libcad.load_module("kurt-j-lesker/QF40-150-6X")
    ring_m = libcad.load_module("kurt-j-lesker/QF40-150-SRV")
    blank_m = libcad.load_module("kurt-j-lesker/QF40-150-SB")
    clamp_m = libcad.load_module("kurt-j-lesker/QF40-150-C")
    kf = clamp_m.kf
    A, gap = cross_m.A, kf.JOINT_GAP
    zm = A + gap / 2
    metal, oring = ring_m.own_parts(installed=True)
    blank = blank_m.reconstruction().rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, A + gap))
    parts = dict(cross=cross_m.reconstruction(), ring=metal.translate((0, 0, zm)), oring=oring.translate((0, 0, zm)),
                 blank=blank)
    cp = {k: w.translate((0, 0, zm)) for k, w in kf.clamp_parts("KF40", kf.SEAT_GAP).items()}
    c = kf.CLAMP["KF40"]
    hx, hy = c["hinge"]["x"], c["hinge"]["y"]
    px, py = c["pivot"]
    pins = dict(nut=(hy, -hx), piv=(-hy, -hx), bolt=(py, -px))      # Lesker frame (x, y) -> ours (y, -x)
    return parts, cp, pins, zm


def rot_z(deg, about):
    a = math.radians(deg)
    M = np.eye(4)
    M[:2, :2] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
    p = np.array([about[0], about[1], 0.0])
    M[:3, 3] = p - M[:3, :3] @ p
    return M


def trans(x=0.0, y=0.0, z=0.0):
    M = np.eye(4)
    M[:3, 3] = (x, y, z)
    return M


GROUPS = dict(half_ring_nut_side="nut", half_ring_pivot_side="piv", swing_bolt="bolt", washer="bolt",
              wing_nut="bolt", pivot_pin="piv", hinge_link="link", hinge_pin_a="link", hinge_pin_b="link")


def pose(t, pins):
    """4x4 transforms of every moving thing at time t (s)."""
    up_ring = 45.0 * (1 - ease(t, *T["ring"]))
    up_blank = 90.0 * (1 - ease(t, *T["blank"]))
    slide = -SLIDE * (1 - ease(t, *T["slide"]))
    th = THETA0 * (1 - ease(t, *T["close"]))
    ph = PHI0 * (1 - ease(t, *T["bolt"]))
    # The pins sit 6.54 mm either side of the split plane, so near the hinge an opening half's lip swings inward
    # (toward the flange rims). On the real clamp the link swings and the halves ride outward on it; here the whole
    # clamp moves toward its hinge by SWING * sin(theta) while it closes.
    S = trans(y=slide - SWING * math.sin(math.radians(th)))
    Mnut = S @ rot_z(-th, pins["nut"])
    Mpiv = S @ rot_z(th, pins["piv"])
    out = dict(cross=np.eye(4), ring=trans(z=up_ring), oring=trans(z=up_ring), blank=trans(z=up_blank),
               nut=Mnut, piv=Mpiv, bolt=Mpiv @ rot_z(ph, pins["bolt"]), link=S)
    return out


def check(parts, cp, pins, times, limit=0.01):
    """Exact overlap of every pair at the sampled times; returns the worst (volume, t, a, b)."""
    from OCP.gp import gp_Trsf

    def moved(w, M):
        tr = gp_Trsf()
        tr.SetValues(*M[0, :4], *M[1, :4], *M[2, :4])
        return w.val().moved(cq.Location(tr))

    worst = (0.0, None, None, None)
    for t in times:
        P = pose(t, pins)
        shapes = {k: moved(w, P[k]) for k, w in parts.items()}
        shapes.update({k: moved(w, P[GROUPS[k]]) for k, w in cp.items()})
        names = list(shapes)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                if a in cp and b in cp:
                    continue                              # pieces of the clamp: checked statically in _kf tests
                sa, sb = shapes[a], shapes[b]
                ba, bb = sa.BoundingBox(), sb.BoundingBox()
                if (ba.xmax < bb.xmin or bb.xmax < ba.xmin or ba.ymax < bb.ymin or bb.ymax < ba.ymin
                        or ba.zmax < bb.zmin or bb.zmax < ba.zmin):
                    continue
                v = sa.intersect(sb).Volume()
                if v > worst[0]:
                    worst = (v, t, a, b)
    return worst


def render(parts, cp, pins, zm, out: Path, commit: str):
    import imageio.v2 as imageio
    import pyvista as pv
    from PIL import Image, ImageDraw, ImageFont

    col = dict(cross="#a9b6c2", ring="#c4ccd4", oring="#2b2b2b", blank="#8fa0ae", nut="#9fb0bf", piv="#9fb0bf",
               bolt="#6f7c88", link="#7f8c99")
    W, H = 1280, 720
    pl = pv.Plotter(off_screen=True, window_size=(W, H))
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    actors = {}
    for k, w in list(parts.items()) + list(cp.items()):
        v, tr = w.val().tessellate(0.02, 0.15)
        pts = np.array([(p.x, p.y, p.z) for p in v])
        faces = np.hstack([np.full((len(tr), 1), 3), np.array(tr)]).ravel()
        g = GROUPS.get(k, k)
        actors[k] = (pl.add_mesh(pv.PolyData(pts, faces), color=col.get(g, "#9fb0bf"), smooth_shading=True,
                                 specular=0.3), g)
    font = ImageFont.truetype("DejaVuSans.ttf", 22)
    small = ImageFont.truetype("DejaVuSans.ttf", 15)
    steps = [("ring", "1  centering ring QF40-150-SRV onto the cross's KF40 port"),
             ("blank", "2  blank QF40-150-SB onto the ring"),
             ("slide", "3  clamp QF40-150-C, open, slides over both flanges"),
             ("close", "4  halves close about their hinge pins"),
             ("bolt", "5  swing bolt into the slot (wing nut: hand tight)"),
             ("orbit", "KF40 joint, 4.0 mm face gap, clamp bearing on both tapers")]
    pl.show(auto_close=False, interactive=False)
    n = int(T["end"] * FPS)
    writer = imageio.get_writer(str(out), fps=FPS, codec="libx264", quality=8, macro_block_size=8)
    frames = []
    for i in range(n):
        t = i / FPS
        P = pose(t, pins)
        for k, (a, g) in actors.items():
            a.user_matrix = P[g]
        u = ease(t, *T["orbit"]) * 360.0
        az = math.radians(-60 + u)
        r = 300.0
        pl.camera.position = (r * math.cos(az), r * math.sin(az), zm + 190)
        pl.camera.focal_point = (0, -8, zm + 4)
        pl.camera.up = (0, 0, 1)
        pl.camera.view_angle = 30
        pl.render()
        img = Image.fromarray(pl.screenshot(return_img=True))
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle((0, 0, W, 84), fill=(255, 255, 255, 215))
        d.rectangle((0, H - 38, W, H), fill=(255, 255, 255, 215))
        label = next((s for k, s in steps[::-1] if t >= T[k][0] - 0.2), steps[0][1])
        d.text((24, 20), "Kurt J. Lesker KF40 joint: reconstructions from Lesker's drawings and CAD", fill="black",
               font=font)
        d.text((24, 52), label, fill="#333333", font=font)
        d.text((24, H - 30), f"render of the reconstruction (not a photo, not vendor CAD); cad/library/kurt-j-lesker "
               f"at {commit}", fill="#555555", font=small)
        writer.append_data(np.asarray(img))
        if i % 3 == 0:
            frames.append(img.resize((640, 360), Image.LANCZOS))
    writer.close()
    pl.close()
    gif = out.with_suffix(".gif")
    frames[0].save(gif, save_all=True, append_images=frames[1:], duration=int(3000 / FPS), loop=0, optimize=True)
    frames[int(T["hold"][0] * FPS / 3)].save(out.with_suffix(".png"))
    return gif


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--commit", default="working tree")
    ap.add_argument("--check-only", action="store_true")
    a = ap.parse_args()
    parts, cp, pins, zm = scene()
    times = sorted(set([x / FPS for x in range(0, int(T["hold"][1] * FPS) + 1, 4)]
                       + [x / FPS for x in range(int(T["close"][0] * FPS), int(T["close"][1] * FPS) + 1)]))
    v, t, pa, pb = check(parts, cp, pins, times)
    print(f"motion check: {len(times)} poses, worst overlap {v:.4f} mm3" + (f" ({pa}/{pb} at {t:.2f} s)" if pa else ""))
    if v > 0.01:
        sys.exit(1)
    if not a.check_only:
        print("wrote", render(parts, cp, pins, zm, a.out, a.commit))
