"""Renders of the MK2-M5 reconstruction (our geometry only): stills, a turntable GIF and a YouTube clip.

    xvfb-run -a -s "-screen 0 1920x1080x24" python recon/render.py stills .            # render.png, render_open.png, render_underside.png
    xvfb-run -a -s "-screen 0 1920x1080x24" python recon/render.py gif turntable.gif
    xvfb-run -a -s "-screen 0 1920x1080x24" python recon/render.py clip /tmp/mk2m5_clip.mp4

Every frame is a render of build.py's model (not a photo, not vendor CAD); captions are drawn with PIL."""
from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("mk2m5_build", HERE.parent / "build.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)

METAL = {"plate", "cover", "ring", "blocks", "screws", "fittings", "dogs", "nw10", "movement", "connectors"}
TITLE = "CI Precision MK2-M5 recording microbalance head (BOM C20 option)"
NOTE = "Render, not a photo. Geometry fitted to CI's photos (no drawing or CAD is published); see part.yaml for what is guessed."


def tess(wp, tol=0.05):
    V, F, off = [], [], 0
    for shp in wp.vals():
        if not hasattr(shp, "tessellate"):
            continue
        v, f = shp.tessellate(tol, 0.2)
        V += [(p.x, p.y, p.z) for p in v]
        F += [(a + off, b + off, c + off) for a, b, c in f]
        off += len(v)
    return np.array(V, float), np.array(F, int)


def meshes(state="covered", lift=None):
    out = {}
    for name, (wp, color) in B.parts(state).items():
        V, F = tess(wp)
        if lift is not None and name in ("cover", "ring", "gasket"):
            V = V + [0, 0, lift - (70.0 if state == "open" else 0.0)]
        out[name] = (V, F, color)
    return out


def scene(ms, size):
    pl = pv.Plotter(off_screen=True, window_size=size, lighting="none")
    pl.set_background("white")
    pl.add_light(pv.Light(position=(-300, -400, 600), focal_point=(0, 0, 0), intensity=0.75, light_type="scene light"))
    pl.add_light(pv.Light(position=(400, -200, 300), focal_point=(0, 0, 0), intensity=0.35, light_type="scene light"))
    pl.add_light(pv.Light(position=(0, 400, -300), focal_point=(0, 0, 0), intensity=0.25, light_type="scene light"))
    actors = {}
    for name, (V, F, color) in ms.items():
        if len(F) == 0:
            continue
        faces = np.hstack([np.full((len(F), 1), 3), F]).ravel()
        m = pv.PolyData(V, faces)
        metal = name in METAL
        actors[name] = pl.add_mesh(m, color=color, smooth_shading=True, split_sharp_edges=True,
                                   specular=0.6 if metal else 0.2, specular_power=30 if metal else 10,
                                   ambient=0.3, diffuse=0.75)
    pl.enable_anti_aliasing("ssaa")
    return pl, actors


def look(pl, az_deg, el_deg, center=(0, 0, 10), dist=620.0, angle=30.0):
    a, e = np.radians(az_deg), np.radians(el_deg)
    d = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    c = np.asarray(center, float)
    pl.camera.position = tuple(c + d * dist)
    pl.camera.focal_point = tuple(c)
    pl.camera.up = (0, 0, 1)
    pl.camera.view_angle = angle
    pl.reset_camera_clipping_range()
    pl.render()


def commit():
    try:
        return subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], cwd=str(HERE), capture_output=True,
                              text=True, check=True).stdout.strip()
    except Exception:  # noqa: BLE001
        return "uncommitted"


def font(size):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"):
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def caption(img, title, sub, note=NOTE):
    im = Image.fromarray(np.asarray(img)[..., :3])
    d = ImageDraw.Draw(im)
    W, H = im.size
    k = W / 1600
    d.text((int(30 * k), int(22 * k)), title, fill=(20, 20, 20), font=font(int(36 * k)))
    if sub:
        d.text((int(30 * k), int(70 * k)), sub, fill=(70, 70, 70), font=font(int(24 * k)))
    if note:
        d.text((int(30 * k), H - int(44 * k)), note, fill=(90, 90, 90), font=font(int(19 * k)))
    return im


def stills(out_dir):
    out, sha = Path(out_dir), commit()
    size = (1600, 1000)
    pl, _ = scene(meshes("covered"), size)
    look(pl, -125, 28, center=(0, 0, 8), dist=500)
    caption(pl.screenshot(return_img=True), TITLE,
            f"Plate 169.7 x 125.8 x 18.9 mm; cover 118.9 mm across, top 79.9 mm above the mounting face ({sha})"
            ).save(out / "render.png")
    pl.close()
    pl, _ = scene(meshes("open"), size)
    look(pl, -100, 18, center=(0, 0, 45), dist=560)
    caption(pl.screenshot(return_img=True), "MK2-M5 head, cover and base ring lifted 70 mm",
            "Movement plate 62.6 x 10.5 x 50.5 mm with coil and two posts, gold lattice beam; wires 80 mm apart (published)"
            ).save(out / "render_open.png")
    pl.close()
    pl, _ = scene(meshes("covered"), size)
    look(pl, -120, -32, center=(0, 0, -15), dist=500)
    caption(pl.screenshot(return_img=True), "MK2-M5 head from below",
            "S35 O-ring fittings with clamp dogs, NW10 (KF10) port, M6 mounting holes; connectors on the -X face"
            ).save(out / "render_underside.png")
    pl.close()


def turntable_frames(pl, n, el, center, dist, az0=-125.0):
    for i in range(n):
        look(pl, az0 + 360.0 * i / n, el, center=center, dist=dist)
        yield pl.screenshot(return_img=True)


def gif(out):
    """Turntable, covered then with the cover and base ring lifted 70 mm."""
    frames = []
    for state, el, center, dist in (("covered", 26, (0, 0, 8), 560), ("open", 20, (0, 0, 40), 660)):
        pl, _ = scene(meshes(state), (560, 360))
        frames += [Image.fromarray(f[..., :3]).quantize(colors=96, method=Image.Quantize.MEDIANCUT)
                   for f in turntable_frames(pl, 48, el, center, dist)]
        pl.close()
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=70, loop=0, optimize=True)


def clip(out):
    import imageio.v2 as imageio
    sha = commit()
    size = (1280, 720)
    w = imageio.get_writer(out, fps=30, quality=8, macro_block_size=8)
    sub = f"Reconstruction from CI's photos, commit {sha}"
    pl, _ = scene(meshes("covered"), size)
    for f in turntable_frames(pl, 150, 26, (0, 0, 8), 430):
        w.append_data(np.asarray(caption(f, TITLE, sub)))
    pl.close()
    # cover and ring lift off (actors moved, not re-tessellated)
    pl, actors = scene(meshes("open"), size)
    for i in range(75):
        lift = 70.0 * (0.5 - 0.5 * np.cos(np.pi * min(1.0, i / 60)))
        for name in ("cover", "ring", "gasket"):
            actors[name].position = (0.0, 0.0, lift - 70.0)
        look(pl, -125, 24, center=(0, 0, 38), dist=540)
        w.append_data(np.asarray(caption(pl.screenshot(return_img=True), "Cover and base ring lift off",
                                         "Four clamp blocks hold the ring's flange; the movement stays on the plate")))
    for f in turntable_frames(pl, 150, 18, (0, 0, 52), 600, az0=-125.0):
        w.append_data(np.asarray(caption(f, "Movement and balance beam (cover off)",
                                         "Measured on CI's cover-off photo; hang-down wires 80 mm apart (published arm radius 40 mm)")))
    pl.close()
    pl, _ = scene(meshes("covered"), size)
    for i in range(90):
        look(pl, -125 + 40 * i / 89, 26 - 58 * i / 89, center=(0, 0, -12), dist=440)
        w.append_data(np.asarray(caption(pl.screenshot(return_img=True), "Underside: S35 O-ring fittings and NW10 port",
                                         "S35 socket seats on the O-ring; NW10 flange 30 mm OD (published sizes)")))
    for _ in range(45):
        w.append_data(np.asarray(caption(pl.screenshot(return_img=True), "Underside: S35 O-ring fittings and NW10 port",
                                         "S35 socket seats on the O-ring; NW10 flange 30 mm OD (published sizes)")))
    pl.close()
    w.close()


if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]
    {"stills": stills, "gif": gif, "clip": clip}[mode](out)
