"""Colored renders and a turntable of the Macurco 6-series reconstruction (our CAD only; no photos).

    xvfb-run -a -s "-screen 0 1920x1080x24" python render_views.py stills          # recon/renders/*.png
    xvfb-run -a -s "-screen 0 1920x1080x24" python render_views.py clip /tmp/out   # turntable + cover-off MP4 and GIF

The detector is shown as mounted on a wall: +Y up, +Z toward the viewer (part frame of GD-6/build.py).
"""
from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
LIB = HERE.parents[1]
sys.path.insert(0, str(LIB))
import libcad as L  # noqa: E402

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def commit() -> str:
    try:
        return subprocess.check_output(["git", "-C", str(HERE), "rev-parse", "--short=7", "HEAD"], text=True).strip()
    except Exception:  # noqa: BLE001
        return "uncommitted"


def meshes(variant="GD-6", with_box=False):
    import cadquery as cq
    import pyvista as pv
    m = L.load_module("macurco/GD-6")
    ps = m.parts(variant, with_graphics=True, with_chassis=True, with_box=with_box)
    out = {}
    for k, wp in ps.items():
        comp = cq.Compound.makeCompound([v for v in wp.vals() if isinstance(v, cq.Shape)])
        tol = 0.02 if k.startswith(("text", "display", "power")) else 0.05
        vs, fs = comp.tessellate(tol, 0.2)
        V = np.array([[v.x, v.y, v.z] for v in vs]); F = np.array(fs)
        faces = np.hstack([np.full((len(F), 1), 3), F]).ravel()
        out[k] = (pv.PolyData(V, faces), m.PART_STYLE.get(k, ("#999999", ""))[0])
    return out


def plotter(size=(1280, 720)):
    import pyvista as pv
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    return pl


def add_all(pl, ms, offsets=None, hide=(), opacity=None):
    acts = {}
    for k, (mesh, color) in ms.items():
        if k in hide:
            continue
        mm = mesh.copy()
        if offsets and k in offsets:
            mm.translate(offsets[k], inplace=True)
        acts[k] = pl.add_mesh(mm, color=color, smooth_shading=False, specular=0.25, specular_power=20,
                              opacity=(opacity or {}).get(k, 1.0))
    return acts


def cam(pl, az_deg, el_deg, dist=330.0, focus=(0.0, 0.0, 28.0)):
    a, e = math.radians(az_deg), math.radians(el_deg)
    pos = (focus[0] + dist * math.sin(a) * math.cos(e), focus[1] + dist * math.sin(e), focus[2] + dist * math.cos(a) * math.cos(e))
    pl.camera_position = [pos, focus, (0, 1, 0)]
    pl.camera.view_angle = 30


def label(img: np.ndarray, title: str, sub: str) -> np.ndarray:
    from PIL import Image, ImageDraw, ImageFont
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    w = im.size[0]
    f1 = ImageFont.truetype(FONT, max(16, w // 48)); f2 = ImageFont.truetype(FONT, max(12, w // 80))
    d.text((16, 12), title, fill=(20, 20, 20), font=f1)
    d.text((16, im.size[1] - 12 - f2.size), sub, fill=(90, 90, 90), font=f2)
    return np.array(im)


VIEWS = {   # name: (azimuth about +Y from +Z, elevation, hide, offsets, title)
    "front_34": (-32, 18, (), None, "front three-quarter"),
    "front": (0, 0, (), None, "front"),
    "rear_34": (148, 22, (), None, "rear three-quarter: 4 in. square raised cover, plugs, keyhole"),
    "cover_off": (-28, 20, ("cover", "window_panel", "cover_screw", "text_model", "text_gas_detector", "text_logo",
                            "power_symbol", "status_led", "display_digits", "text_do_not_paint", "side_print"), None,
                  "cover off: MENU/NEXT and ENTER/TEST buttons, display, LED, sensor"),
    "side": (-90, 0, (), None, "left side"),
}


def stills(out_dir: Path, variant="GD-6"):
    import imageio.v3 as iio
    out_dir.mkdir(parents=True, exist_ok=True)
    ms = meshes(variant)
    c = commit()
    for name, (az, el, hide, offs, title) in VIEWS.items():
        pl = plotter((1280, 900))
        add_all(pl, ms, offs, hide)
        cam(pl, az, el, dist=300)
        img = pl.screenshot(return_img=True); pl.close()
        if name == "side" and "side_print" in ms:
            title += ": printed rating text, CE and ETL marks"
        img = label(img, f"Macurco {variant}: {title}", f"render of the reconstruction at {c} (not a photo, not vendor CAD); mm")
        iio.imwrite(out_dir / f"{variant.lower().replace('-', '')}_{name}.png", img)
        print("wrote", out_dir / f"{variant.lower().replace('-', '')}_{name}.png")


def clip(out_dir: Path, variant="GD-6", fps=30):
    import imageio.v2 as imageio
    out_dir.mkdir(parents=True, exist_ok=True)
    ms = meshes(variant)
    c = commit()
    frames = []
    cover_parts = ("cover", "window_panel", "cover_screw", "text_model", "text_gas_detector", "text_logo", "power_symbol",
                   "status_led", "display_digits", "text_do_not_paint", "side_print")
    pl = plotter((1280, 720))
    acts = add_all(pl, ms)
    base_pts = {k: ms[k][0].points.copy() for k in ms}
    n_turn = 8 * fps
    for i in range(n_turn):                                   # turntable about +Y, one full turn
        cam(pl, -30 + 360.0 * i / n_turn, 16, dist=320)
        pl.render()
        frames.append(label(pl.screenshot(return_img=True), f"Macurco {variant} reconstruction: turntable",
                            f"render of our CAD at {c}; not a photo"))
    n_lift = 3 * fps
    for i in range(n_lift + 2 * fps):                            # cover pulls straight off along +Z (one screw)
        f = min(i, n_lift) / n_lift
        s = 0.5 - 0.5 * math.cos(math.pi * f)
        for k in cover_parts:
            if k not in acts:                                 # the OX-6 has no side print
                continue
            ds = acts[k].mapper.dataset
            ds.points = base_pts[k] + np.array([0.0, 0.0, 75.0 * s])
            ds.Modified()
        cam(pl, -30 - 38 * s, 16 + 12 * s, dist=320 + 110 * s, focus=(0.0, 0.0, 28.0 + 30 * s))
        pl.render()
        frames.append(label(pl.screenshot(return_img=True), f"Macurco {variant}: cover off (one Phillips screw)",
                            f"render of our CAD at {c}; buttons, display, LED and sensor from Macurco's cover-off video"))
    pl.close()
    mp4 = out_dir / f"macurco_{variant.lower().replace('-', '')}_turntable.mp4"
    imageio.mimwrite(mp4, frames, fps=fps, codec="libx264", quality=8, macro_block_size=8)
    small = [f[::2, ::2] for f in frames[::3]]
    gif = out_dir / f"macurco_{variant.lower().replace('-', '')}_turntable.gif"
    imageio.mimwrite(gif, small, duration=100, loop=0)
    print("wrote", mp4, gif, len(frames), "frames")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "stills"
    if what == "stills":
        for v in ("GD-6", "OX-6"):
            stills(HERE / "renders", v)
    else:
        clip(Path(sys.argv[2]) if len(sys.argv) > 2 else Path("/tmp/macurco_clip"))
