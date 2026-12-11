"""Render the Lesker CF reconstructions (our CadQuery models only, never Lesker's files) and the turntable clip.

    xvfb-run -a -s "-screen 0 1920x1080x24" python cad/library/kurt-j-lesker/render_cf.py          # render.png
    xvfb-run -a -s "-screen 0 1920x1080x24" python cad/library/kurt-j-lesker/render_cf.py --clip /tmp/cf.mp4

Each <PN>/render.png has two panels: the whole part and a quarter section (the x > 0, y < 0 quadrant removed)
that shows the knife edge, recess, sockets and glass. The clip turns each quarter-sectioned part, then closes in
on a made-up DN63CF joint (two fixed flanges, the installed GA-0450 with the copper volume kept, eight
HBS31224200 sets). Colors: stainless gray, copper, glass blue. Units: mm. Needs cadquery, pyvista, Pillow, ffmpeg.
"""
from __future__ import annotations

import argparse
import importlib.util
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import cadquery as cq
import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
LIB = HERE.parent
sys.path.insert(0, str(LIB))
import libcad  # noqa: E402

_spec = importlib.util.spec_from_file_location("_cf", HERE / "_cf.py")
CF = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(CF)

STEEL, STEEL2, HW, COPPER, GLASS = "#b8c4ce", "#9aa7b3", "#8a9199", "#c07a46", "#8fc6e8"
PARTS = {
    "C6-0450": "6-way cross, DN63CF, three rotatable ports (-x, -y, -z)",
    "RF450X275": "zero-length reducer, DN63CF clearance holes to DN40CF tapped 1/4-28",
    "FN-0275": "full nipple, DN40CF fixed and rotatable flanges",
    "F0275X000N": "blank flange, DN40CF",
    "F0450XQF40": "adapter, DN63CF fixed flange to KF40",
    "F0450XQF63": "full nipple adapter, DN63CF to ISO63-K",
    "VPZL-450": "zero-length viewport, Kodial glass, DN63CF",
    "VPZL-275Q": "zero-length viewport, fused silica, DN40CF",
    "GA-0450": "OFHC copper gasket, DN63CF",
    "GA-0275": "OFHC copper gasket, DN40CF",
    "VZCUA38": "annealed copper gasket, DN40CF (viewport side)",
    "HBS31224200": "5/16-24 x 2 in. bolt, nut, two washers (DN63CF)",
    "HBS25028138": "1/4-28 x 1-3/8 in. bolt, nut, two washers (DN40CF)",
    "HSS25028125P-7": "1/4-28 x 1-1/4 in. stud, nut, washer (tapped DN40CF)",
    "HCUU2528-175S4": "1/4-28 x 1-3/4 in. socket set screw used as a stud",
}


def load(pn):
    return libcad.load_module(f"kurt-j-lesker/{pn}")


def pieces(pn) -> list[tuple[cq.Shape, str, float]]:
    """(shape, color, opacity) for each solid group of the part, in the part frame."""
    m = load(pn)
    if pn == "VPZL-450":
        return [(m.reconstruction(part="flange").val(), STEEL, 1.0), (m.reconstruction(part="glass").val(), GLASS, 0.55)]
    if pn == "VPZL-275Q":
        return [(m.flange().val(), STEEL, 1.0), (m.window().val(), GLASS, 0.55)]
    if pn == "FN-0275":
        return [(m.reconstruction(parts="body").val(), STEEL, 1.0), (m.reconstruction(parts="bolt_ring").val(), STEEL2, 1.0)]
    wp = m.reconstruction()
    sh = wp.val() if len(wp.vals()) == 1 else cq.Compound.makeCompound(wp.vals())
    color = COPPER if pn.startswith(("GA-", "VZCU")) else HW if pn.startswith(("HBS", "HSS", "HCUU")) else STEEL
    return [(sh, color, 1.0)]


def joint_pieces() -> list[tuple[cq.Shape, str, float]]:
    """Made-up DN63CF joint (faces touching): fixed flange below (face up), fixed flange above (face down), the
    installed GA-0450 between them and eight HBS31224200 sets (head on top)."""
    lo = CF.fixed("DN63CF").val()
    hi = CF.flip(CF.fixed("DN63CF"), 0.0).val()
    ga = load("GA-0450").reconstruction(installed=True).val()
    hb = load("HBS31224200")
    t = CF.SIZES["DN63CF"]["t"]
    bolt = hb.reconstruction(grip=2 * t).val()            # head bearing at z = washer t, nut below the grip
    sets = [bolt.translate(cq.Vector(x, y, t)) for x, y in CF.hole_points("DN63CF")]
    return [(lo, STEEL, 1.0), (hi, STEEL2, 1.0), (ga, COPPER, 1.0), (cq.Compound.makeCompound(sets), HW, 1.0)]


def quarter(sh: cq.Shape, big=400.0) -> cq.Shape:
    box = cq.Solid.makeBox(big, big, 2 * big, cq.Vector(0, -big, -big))
    return sh.cut(box)


def mesh(sh: cq.Shape, tol=0.02) -> pv.PolyData:
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "p.stl"
        cq.exporters.export(cq.Workplane("XY").newObject([sh]), str(f), tolerance=tol, angularTolerance=0.1)
        return pv.read(str(f))


def bbox(shapes):
    b = cq.Compound.makeCompound(shapes).BoundingBox()
    return np.array([b.xmin, b.ymin, b.zmin]), np.array([b.xmax, b.ymax, b.zmax])


def plotter(size):
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    pl.enable_lightkit()
    return pl


def place_camera(pl, lo, hi, az=-45.0, el=28.0, zoom=1.0, focus=None, dist=None):
    """Look at the box center (or `focus`) from azimuth az and elevation el (degrees), at the distance that fits
    the box's projected outline in the window with a margin, divided by `zoom`."""
    c = (lo + hi) / 2 if focus is None else np.asarray(focus, float)
    a, e = math.radians(az), math.radians(el)
    back = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    right = np.cross(-back, [0.0, 0.0, 1.0])
    right /= np.linalg.norm(right)
    up = np.cross(right, -back)
    corners = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]) - (lo + hi) / 2
    w, h = pl.window_size
    half = 1.12 * max(np.abs(corners @ up).max(), np.abs(corners @ right).max() * h / w)
    d = (dist if dist is not None else half / math.tan(math.radians(15.0)) + np.abs(corners @ back).max()) / zoom
    pl.camera_position = [tuple(c + d * back), tuple(c), (0, 0, 1)]
    pl.camera.view_angle = 30.0
    pl.reset_camera_clipping_range()
    pl.render()
    return d * zoom


def font(n):
    return ImageFont.load_default(size=n)


def text(dr, xy, t, size, fill):
    """Text on a white box, so it stays readable over the model."""
    b = dr.textbbox(xy, t, font=font(size))
    dr.rectangle((b[0] - 6, b[1] - 4, b[2] + 6, b[3] + 4), fill="white")
    dr.text(xy, t, fill=fill, font=font(size))


def render(pn: str, size=(1600, 760)) -> Path:
    ps = pieces(pn)
    lo, hi = bbox([p[0] for p in ps])
    w = size[0] // 2
    panels = []
    for cut in (False, True):
        pl = plotter((w, size[1]))
        for sh, color, op in ps:
            pl.add_mesh(mesh(quarter(sh) if cut else sh), color=color, opacity=op, smooth_shading=True,
                        split_sharp_edges=True, specular=0.3)
        place_camera(pl, lo, hi, az=-50 if cut else 35, el=28)
        pl.enable_anti_aliasing("ssaa")
        panels.append(Image.fromarray(pl.screenshot(return_img=True)))
        pl.close()
    img = Image.new("RGB", size, "white")
    img.paste(panels[0], (0, 0))
    img.paste(panels[1], (w, 0))
    dr = ImageDraw.Draw(img)
    text(dr, (14, 12), f"Kurt J. Lesker {pn}: our CadQuery reconstruction ({PARTS[pn]})", 22, (30, 30, 30))
    dr.text((14, size[1] - 52), "render of our model, not a photo and not Lesker's model; left whole part, right quarter "
            "section; units mm; sources in part.yaml", fill=(40, 40, 40), font=font(17))
    e = hi - lo
    dr.text((14, size[1] - 28), f"envelope {e[0]:.2f} x {e[1]:.2f} x {e[2]:.2f} mm (x, y, z in the part frame)",
            fill=(40, 40, 40), font=font(17))
    out = HERE / pn / "render.png"
    img.save(out, optimize=True)
    return out


def clip(out: Path, fps=30, seconds_per_part=2.5, size=(1280, 720)):
    frames = Path(tempfile.mkdtemp(prefix="cfclip-"))
    k = 0

    def save(img):
        nonlocal k
        img.save(frames / f"f{k:05d}.png")
        k += 1

    def card(lines, n):
        img = Image.new("RGB", size, "white")
        dr = ImageDraw.Draw(img)
        y = size[1] // 2 - 30 * len(lines)
        for i, (t, s) in enumerate(lines):
            dr.text((60, y), t, fill=(30, 30, 30), font=font(s))
            y += s + 22
        for _ in range(n):
            save(img)

    card([("Kurt J. Lesker CF hardware and viewports", 40),
          ("Parametric CadQuery reconstructions for the autonomous CNT growth instrument (preliminary)", 24),
          ("Renders of our models only: quarter sections show knife edges, recesses, sockets and glass", 22)], 2 * fps)
    n = int(seconds_per_part * fps)
    for pn, desc in PARTS.items():
        ps = pieces(pn)
        lo, hi = bbox([p[0] for p in ps])
        pl = plotter(size)
        for sh, color, op in ps:
            pl.add_mesh(mesh(quarter(sh)), color=color, opacity=op, smooth_shading=True, split_sharp_edges=True,
                        specular=0.3)
        d0 = max(place_camera(pl, lo, hi, az=a, el=28) for a in range(-50, 310, 30))
        for i in range(n):
            place_camera(pl, lo, hi, az=-50 + 360 * i / n, el=28, zoom=1.1, dist=d0)
            img = Image.fromarray(pl.screenshot(return_img=True))
            dr = ImageDraw.Draw(img)
            text(dr, (24, 18), f"{pn}", 34, (20, 20, 20))
            text(dr, (24, 62), desc, 22, (50, 50, 50))
            text(dr, (24, size[1] - 34), "our CadQuery model (quarter section), not a photo; mm", 18, (80, 80, 80))
            save(img)
        pl.close()
        print("clip:", pn, flush=True)
    # the made-up DN63CF joint: whole view, then close in on the knife edges in the section
    ps = joint_pieces()
    lo, hi = bbox([p[0] for p in ps])
    pl = plotter(size)
    for sh, color, op in ps:
        pl.add_mesh(mesh(quarter(sh), tol=0.01), color=color, opacity=op, smooth_shading=True, split_sharp_edges=True,
                    specular=0.3)
    tip_r = CF.SIZES["DN63CF"]["tip_d"] / 2
    knife = np.array([0.0, -(tip_r + 2.5), 0.0])           # knife edges and gasket in the x = 0 section face
    d0 = place_camera(pl, lo, hi, az=-50, el=20)
    n = 6 * fps
    for i in range(n):
        s = min(1.0, i / (0.7 * n))
        s = s * s * (3 - 2 * s)
        focus = (1 - s) * (lo + hi) / 2 + s * knife
        place_camera(pl, lo, hi, az=-50 + 42 * s, el=20 - 14 * s, zoom=1.0 + 13.0 * s, focus=focus, dist=d0)
        img = Image.fromarray(pl.screenshot(return_img=True))
        dr = ImageDraw.Draw(img)
        text(dr, (24, 18), "Made-up DN63CF joint", 34, (20, 20, 20))
        text(dr, (24, 62), "faces meet; each knife sits 0.356 mm into the 2.03 mm copper gasket, 1.32 mm of copper "
             "left between the tips", 20, (50, 50, 50))
        text(dr, (24, size[1] - 34), "our CadQuery model (quarter section), not a photo; numbers from CF-JOINTS.md", 18,
             (80, 80, 80))
        save(img)
    pl.close()
    card([("Checks: CF-JOINTS.md (crush, copper left, bolt protrusion, thread engagement)", 24),
          ("Sources and fitted dimensions with uncertainty: each part's part.yaml and RECONSTRUCTION.md", 24)], 2 * fps)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(frames / "f%05d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", str(out)], check=True)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("parts", nargs="*")
    ap.add_argument("--clip", type=Path)
    a = ap.parse_args()
    if a.clip:
        print("wrote", clip(a.clip))
        return 0
    for pn in a.parts or PARTS:
        print("wrote", render(pn).relative_to(LIB.parent.parent))
    return 0


if __name__ == "__main__":
    sys.exit(main())
