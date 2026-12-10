#!/usr/bin/env python3
"""Render render.png for library parts from their committed reconstruction, build("drawing").

    xvfb-run -a -s "-screen 0 1920x1080x24" python cad/library/render_library.py edmund-optics/62-932 thorlabs/TR6
    xvfb-run -a ... render_library.py edmund-optics/62-932 --vendor /tmp/cmp   # side by side with the cached vendor file

Each render.png is labeled as a render of the reconstruction (not a photo, not vendor CAD), with the part's
bounding box. --vendor also renders the cached vendor file at the same view and writes a side-by-side
<vendor>_<part>_compare.png into that folder for checking by eye; those are renders of the maker's CAD, so
keep them out of the repo (fidelity task rules).
"""
from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import libcad as L  # noqa: E402

SIZE = (900, 700)
VIEW = (1.0, -1.3, 0.8)


def _solids(wp):
    import cadquery as cq
    shapes = [v for v in wp.vals() if isinstance(v, cq.Shape)]
    solids = [s for sh in shapes for s in sh.Solids()] or shapes
    keep = [s for s in solids if max(s.BoundingBox().xlen, s.BoundingBox().ylen, s.BoundingBox().zlen) < 1e5]
    return cq.Workplane().newObject([cq.Compound.makeCompound(keep or solids)])


def _image(wp, color: str):
    import cadquery as cq
    import pyvista as pv
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "p.stl"
        cq.exporters.export(_solids(wp), str(f), tolerance=0.02, angularTolerance=0.15)
        mesh = pv.read(str(f))
    pl = pv.Plotter(off_screen=True, window_size=SIZE)
    pl.set_background("white")
    pl.add_mesh(mesh, color=color, smooth_shading=True, split_sharp_edges=True, specular=0.3)
    pl.view_vector(VIEW, viewup=(0, 0, 1))
    pl.reset_camera()
    pl.camera.zoom(0.85)
    pl.enable_anti_aliasing("ssaa")
    img = pl.screenshot(return_img=True)
    pl.close()
    return img


def _label(img, title: str, sub: str, foot: str):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    try:
        big = ImageFont.truetype("DejaVuSans.ttf", 22)
        small = ImageFont.truetype("DejaVuSans.ttf", 14)
    except OSError:
        big = small = ImageFont.load_default()
    d.text((14, 10), title, fill=(20, 20, 20), font=big)
    d.text((14, 40), sub, fill=(70, 70, 70), font=small)
    d.text((14, im.height - 26), foot, fill=(90, 90, 90), font=small)
    return im


def render(ref: str, vendor_dir: Path | None = None) -> Path:
    mod = L.load_module(ref)
    part_dir = Path(mod.__file__).resolve().parent
    meta = L.info(part_dir)
    res = mod.build("drawing")
    wp = res[0] if isinstance(res, tuple) else res
    x, y, z = L.bbox_dims(_solids(wp))
    name = f"{meta.get('vendor', '')} {meta.get('part_number', part_dir.name)}".strip()
    desc = str(meta.get("description", ""))[:110]
    im = _label(_image(wp, "#b9c2ca"), name, desc,
                f"render of the reconstruction (not a photo, not vendor CAD); box {x:.1f} x {y:.1f} x {z:.1f} mm")
    out = part_dir / "render.png"
    im.save(out)
    if vendor_dir is not None:
        v = L.vendor_shape(part_dir)
        if v is not None:
            from PIL import Image
            vend = _label(_image(v, "#d9b38c"), f"{name}: maker's CAD", "cached vendor file (do not commit this image)",
                          "same view as the reconstruction")
            both = Image.new("RGB", (SIZE[0] * 2, SIZE[1]), "white")
            both.paste(im, (0, 0))
            both.paste(vend, (SIZE[0], 0))
            vendor_dir.mkdir(parents=True, exist_ok=True)
            both.save(vendor_dir / f"{ref_slug(part_dir)}_compare.png")
    return out


def ref_slug(part_dir: Path) -> str:
    return f"{part_dir.parent.name}_{part_dir.name}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("refs", nargs="+", help="library refs (vendor/part) or folders with a build.py")
    ap.add_argument("--vendor", type=Path, help="also write side-by-side comparisons here (outside the repo)")
    a = ap.parse_args()
    bad = 0
    for ref in a.refs:
        try:
            print("wrote", render(ref, a.vendor))
        except Exception as e:  # noqa: BLE001
            bad += 1
            print(f"error {ref}: {type(e).__name__}: {e}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
