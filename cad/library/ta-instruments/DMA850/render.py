#!/usr/bin/env python3
"""Renders of the DMA 850 reconstruction (build.py): render.png, orthographic views, clamp close-ups
and a clip (turntable, the hood opening, a foil threaded through the 3-point loop, the film clamp).

    xvfb-run -a -s "-screen 0 1920x1080x24" python render.py --out out            # stills
    xvfb-run -a -s "-screen 0 1920x1080x24" python render.py --out out --video    # also MP4 and GIF
    (comparisons with TA's images: fidelity.py)

Every image says it is a render of a reconstruction, not a photo and not TA's CAD. The motion in the
clip is replayed against the same interference rules as build.py before any frame is drawn.
"""
from __future__ import annotations

import argparse
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build as B  # noqa: E402

METAL = {"STEEL", "ALU", "COPPER"}


def commit() -> str:
    """Short hash of the code that made the image; '+edits' if build.py or render.py differ from it."""
    try:
        h = subprocess.check_output(["git", "-C", str(HERE), "rev-parse", "--short=7", "HEAD"],
                                    text=True).strip()
        dirty = subprocess.check_output(["git", "-C", str(HERE), "status", "--porcelain", "--",
                                         "build.py", "render.py"], text=True).strip()
        return h + ("+edits" if dirty else "")
    except Exception:
        return "uncommitted"


def to_mesh(shape, tol=0.25, ang=0.25) -> pv.PolyData:
    v, t = shape.tessellate(tol, ang)
    pts = np.array([(p.x, p.y, p.z) for p in v], dtype=float)
    faces = np.hstack([[3, *tri] for tri in t]).astype(np.int64) if t else np.array([], dtype=np.int64)
    return pv.PolyData(pts, faces)


def font(size):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"):
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def _wrap(d: ImageDraw.ImageDraw, text: str, f, width: int) -> list:
    """Greedy word wrap to a pixel width."""
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and d.textlength(t, font=f) > width:
            lines.append(cur)
            cur = w
        else:
            cur = t
    return lines + [cur] if cur else lines


def label(img: Image.Image, title: str, sub: str = "", corner: str = "") -> Image.Image:
    W, H = img.size
    s = max(14, W // 60)
    probe = ImageDraw.Draw(img)
    lines = _wrap(probe, sub, font(s), W - 32) if sub else []
    foot = corner or f"Render of a reconstruction, not a photo and not TA's CAD. Commit {commit()}."
    # translucent white bands behind the text so it reads over dark parts
    band = Image.new("RGBA", img.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    top_h = 16 + s + 8 + len(lines) * (s + 6) + 6
    bd.rectangle([0, 0, W, top_h], fill=(255, 255, 255, 215))
    bd.rectangle([0, H - s - 22, W, H], fill=(255, 255, 255, 215))
    img.paste(Image.alpha_composite(img.convert("RGBA"), band).convert("RGB"))
    d = ImageDraw.Draw(img)
    d.text((16, 12), title, fill=(20, 20, 20), font=font(s + 4))
    y = 16 + s + 8
    for line in lines:
        d.text((16, y), line, fill=(60, 60, 60), font=font(s))
        y += s + 6
    d.text((16, H - s - 14), foot, fill=(80, 80, 80), font=font(s - 2))
    return img


def furnace_matrix(p: B.P, lift: float, theta: float) -> np.ndarray:
    """4x4 for the hood: lifted by `lift` on the guide, then tilted back by theta degrees about the pivot axis
    (x direction), which rides up with the carriage. Same motion as build.pose_furnace."""
    a = math.radians(-theta)
    c, s = math.cos(a), math.sin(a)
    R = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    o = np.array([0.0, p.pivot_y, p.pivot_z + lift])
    M = np.eye(4)
    M[:3, :3] = R
    M[:3, 3] = o - R @ o + np.array([0.0, 0.0, lift])
    return M


class Scene:
    """Parts tessellated once in the closed pose; moving parts get a user matrix per frame."""

    def __init__(self, p: B.P, clamp="3pb", size=(1600, 900), specimen=True):
        self.p = p
        self.parts = B.build_parts(p, "closed", clamp, specimen=specimen)
        self.pl = pv.Plotter(off_screen=True, window_size=size, lighting="three lights")
        self.pl.set_background("white")
        try:
            self.pl.enable_anti_aliasing("ssaa")
        except Exception:
            pass
        self.actors = {}
        for k, v in self.parts.items():
            if k.startswith("_"):
                continue
            m = to_mesh(v.shape, tol=0.08 if v.group in ("clamp", "sample", "stack", "drive") else 0.3)
            metallic = v.color in (B.STEEL, B.ALU, B.COPPER)
            self.actors[k] = self.pl.add_mesh(m, color=v.color, smooth_shading=True,
                                              specular=0.5 if metallic else 0.15,
                                              specular_power=30 if metallic else 10)

    def pose(self, theta=0.0, drive_dz=0.0, foil_xyz=None, lift=None):
        if lift is None:
            lift = self.p.furnace_lift if theta else 0.0
        Mh = furnace_matrix(self.p, lift, theta)
        Mc = np.eye(4)
        Mc[2, 3] = lift
        for k, v in self.parts.items():
            if k.startswith("_") or k not in self.actors:
                continue
            if v.moves == "furnace":
                self.actors[k].user_matrix = Mh
            elif v.moves == "carriage":
                self.actors[k].user_matrix = Mc
            elif v.moves == "drive":
                M = np.eye(4)
                M[2, 3] = drive_dz
                self.actors[k].user_matrix = M
            elif k == "foil_specimen" and foil_xyz is not None:
                M = np.eye(4)
                zs = B.sample_plane_z(self.p)
                M[:3, 3] = [foil_xyz[0], foil_xyz[1] - self.p.axis_y, foil_xyz[2] - zs]
                self.actors[k].user_matrix = M

    def camera(self, pos, focal, up=(0, 0, 1), parallel=None):
        # Set the projection first: pyvista moves the camera when the projection mode changes.
        self.pl.camera.parallel_projection = bool(parallel)
        self.pl.camera_position = [pos, focal, up]
        if parallel:
            self.pl.camera.parallel_scale = parallel
        self.pl.reset_camera_clipping_range()

    def shot(self) -> Image.Image:
        # screenshot() reuses the last frame unless told to render; actor matrices changed since then
        self.pl.render()
        return Image.fromarray(self.pl.screenshot(return_img=True))


def cam_orbit(az_deg, el_deg, dist, focal):
    a, e = math.radians(az_deg), math.radians(el_deg)
    # az measured from the front (-y) toward the right (+x)
    x = focal[0] + dist * math.cos(e) * math.sin(a)
    y = focal[1] - dist * math.cos(e) * math.cos(a)
    z = focal[2] + dist * math.sin(e)
    return (x, y, z)


def stills(out: Path, p: B.P) -> list:
    out.mkdir(parents=True, exist_ok=True)
    made = []
    focal = (0, 235, 300)
    th = B.OPEN_DEG
    # render.png: closed (left) and open with the 3-point clamp and a foil (right)
    sc = Scene(p, "3pb", size=(900, 1000))
    sc.pose(0.0)
    sc.camera(cam_orbit(28, 16, 1900, (0, 235, 335)), (0, 235, 335))   # same scale as the right panel
    left = sc.shot()
    sc.pose(th)
    sc.camera(cam_orbit(28, 16, 1900, (0, 235, 335)), (0, 235, 335))   # room for the open hood under the caption
    right = sc.shot()
    sc.pl.close()
    img = Image.new("RGB", (1800, 1000), "white")
    img.paste(left, (0, 0))
    img.paste(right, (900, 0))
    label(img, "TA Instruments Discovery DMA 850 (BOM M91): reconstruction",
          f"Left: furnace closed (535 mm tall). Right: hood lifted {p.furnace_lift:g} mm on its guide, then tilted back "
          f"{th:.1f} deg (685 mm, TA's figure); 3-point bending clamp at 20 mm span with a foil specimen.")
    img.save(HERE / "render.png")
    made.append(HERE / "render.png")
    # orthographic views
    for tag, theta, pos, up, scale in (
            ("front", 0.0, (0, -3000, 300), (0, 0, 1), 300),
            ("right", 0.0, (3000, 235, 300), (0, 0, 1), 300),
            ("right_open", th, (3000, 235, 340), (0, 0, 1), 370),
            ("top", 0.0, (0, 235, 3000), (0, 1, 0), 270)):
        sc = Scene(p, "3pb", size=(1000, 1000))
        sc.pose(theta)
        f = (0, 235, 300 if tag != "right_open" else 340)
        if tag == "top":
            f = (0, 235, 300)
        sc.camera(pos, f, up, parallel=scale)
        im = sc.shot()
        sc.pl.close()
        label(im, f"DMA 850 reconstruction: {tag.replace('_', ' ')} (orthographic)")
        fn = out / f"view_{tag}.png"
        im.save(fn)
        made.append(fn)
    # clamp close-ups (furnace open)
    zs = B.sample_plane_z(p)
    for tag, clamp in (("clamp_3pb", "3pb"), ("clamp_film", "film")):
        sc = Scene(p, clamp, size=(1200, 900))
        sc.pose(th)
        f = (0, p.axis_y, zs - 10)
        sc.camera(cam_orbit(32, 22, 260, f), f)
        im = sc.shot()
        sc.pl.close()
        sub = ("3-point bend, 20 mm span: specimen rides on two rollers and passes through the moving loop"
               if clamp == "3pb" else "Film tension: U frame with the fixed grip, moving grip on the drive shaft")
        label(im, f"DMA 850 reconstruction: {clamp} clamp, furnace open", sub)
        fn = out / f"{tag}.png"
        im.save(fn)
        made.append(fn)
    return made


def video(out: Path, p: B.P, fps=24) -> list:
    """Turntable (closed), the hood opening, the foil threaded through the loop, the loop pulling
    down, the hood closing. Motion is checked first (build.py rules); frames only if it passes."""
    th = B.OPEN_DEG
    zs = B.sample_plane_z(p)
    wp = B.DATUMS["loading_path_3pb"]["waypoints"]
    seg = []
    n_turn, n_open, n_move, n_press, n_close = 6 * fps, 3 * fps, 5 * fps, 2 * fps, 3 * fps
    for i in range(n_turn):
        seg.append(("turn", dict(az=28 + 360 * i / n_turn, theta=0.0, drive=0.0, foil=None)))
    for i in range(n_open):
        f = 0.5 - 0.5 * math.cos(math.pi * i / (n_open - 1))
        lf, t = B.furnace_path(p, f, th)
        seg.append(("open", dict(az=28, theta=t, lift=lf, drive=0.0, foil=(wp[0][0], wp[0][1], wp[0][2]))))
    pts = np.array(wp, dtype=float)
    lens = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(lens)])
    for i in range(n_move):
        s = cum[-1] * (0.5 - 0.5 * math.cos(math.pi * i / (n_move - 1)))
        k = min(int(np.searchsorted(cum, s, side="right")) - 1, len(lens) - 1)
        f = (s - cum[k]) / lens[k]
        xyz = pts[k] + f * (pts[k + 1] - pts[k])
        seg.append(("load", dict(az=40, theta=th, drive=0.0, foil=tuple(xyz))))
    press = -(p.window_h - 1.0 - 0.05 - p.foil_t)       # nose onto the foil top
    for i in range(n_press):
        f = i / (n_press - 1)
        seg.append(("press", dict(az=40, theta=th, drive=press * f, foil=tuple(pts[-1]))))
    for i in range(n_close):
        f = 0.5 + 0.5 * math.cos(math.pi * i / (n_close - 1))
        lf, t = B.furnace_path(p, f, th)
        seg.append(("close", dict(az=28, theta=t, lift=lf, drive=press, foil=tuple(pts[-1]))))
    # Motion check: the hood (lift, tilt) and the carriage (lift) at the rendered poses against the fixed parts,
    # and the hood against the carriage it tilts round (build.py sweeps every 5 mm and 1 degree; here the frames).
    furn = B.furnace_parts(p)
    carr = B.carriage_parts(p)
    fixed = B.build_parts(p, "closed", "3pb", specimen=False)
    fixed = {k: v for k, v in fixed.items() if not k.startswith("_") and v.moves not in ("furnace", "carriage")}
    hits = []
    poses = sorted({(round(s[1].get("lift", p.furnace_lift if s[1]["theta"] else 0.0), 1), round(s[1]["theta"], 1))
                    for s in seg})
    angles = poses[:: max(1, len(poses) // 40)]
    for lf, t in angles:
        car = {k: v.shape.translate(B.cq.Vector(0, 0, lf)) for k, v in carr.items()}
        others = dict({k: v.shape for k, v in fixed.items()}, **car)
        for fk, fv in furn.items():
            sh = B.pose_furnace(fv.shape, p, lf, t)
            for k, v in others.items():
                if frozenset({fk, k}) in B.ALLOWED:
                    continue
                vol = B._vol_common(sh, v)
                if vol != vol or vol > 0.5:
                    hits.append((lf, t, fk, k, vol))
        for ck, cv in car.items():
            for k, v in fixed.items():
                if frozenset({ck, k}) in B.ALLOWED:
                    continue
                vol = B._vol_common(cv, v.shape)
                if vol != vol or vol > 0.5:
                    hits.append((lf, t, ck, k, vol))
    report = out / "motion_check.txt"
    report.write_text(f"hood poses (lift, tilt) checked: {len(angles)} of {len(poses)}; "
                      f"hits: {len(hits)}\n" + "\n".join(str(h) for h in hits[:20]) + "\n")
    if hits:
        print("motion check failed; no frames rendered:", hits[:3])
        return [report]
    frames_dir = out / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    sc = Scene(p, "3pb", size=(1280, 720))
    imgs = []
    for i, (kind, s) in enumerate(seg):
        sc.pose(s["theta"], s["drive"], s["foil"], s.get("lift"))
        if kind in ("turn", "open", "close"):
            f = (0, 235, 375)                       # high enough to keep the open hood (709 mm peak) in frame
            sc.camera(cam_orbit(s["az"], 16, 1750, f), f)
        else:
            f = (-25, p.axis_y, zs)
            sc.camera(cam_orbit(s["az"], 24, 330, f), f)
        im = sc.shot()
        cap = {"turn": "DMA 850 (BOM M91), reconstructed from TA's site guide, images and videos",
               "open": "Unlock, lift the hood on its guide, tilt it back (TA videos); 685 mm open",
               "load": "3-point bend: the foil is threaded through the moving loop along its length",
               "press": "The drive pulls the loop's nose down onto the foil (25 mm travel)",
               "close": "Tilt forward, slide down, lock: 535 mm closed"}[kind]
        label(im, cap, corner=f"Render of a reconstruction, not a photo and not TA's CAD. Commit {commit()}.")
        fn = frames_dir / f"f{i:04d}.png"
        im.save(fn)
        imgs.append(fn)
    sc.pl.close()
    mp4 = out / "dma850_reconstruction.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(fps), "-i", str(frames_dir / "f%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22", str(mp4)], check=True)
    gif = out / "dma850_reconstruction.gif"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(mp4), "-vf",
                    "fps=8,scale=640:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse",
                    str(gif)], check=True)
    try:
        subprocess.run(["gifsicle", "-O3", "--lossy=60", "-b", str(gif)], check=True)
    except Exception:
        pass
    return [mp4, gif, report]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--video", action="store_true")
    ap.add_argument("--no-stills", action="store_true")
    a = ap.parse_args(argv)
    p = B.P()
    if not a.no_stills:
        for f in stills(a.out, p):
            print("wrote", f)
    if a.video:
        for f in video(a.out, p):
            print("wrote", f)
    return 0


if __name__ == "__main__":
    sys.exit(main())
