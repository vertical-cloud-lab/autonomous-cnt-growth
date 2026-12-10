"""Render the growth cell and exhaust library parts to <folder>/render.png (our reconstruction only).

    xvfb-run -a -s "-screen 0 1920x1080x24" python design/growth/cad/render_cell_exhaust_library.py --all
    ... kurt-j-lesker/C6-0450 agilent/IDP3B01          # or name some

Always draws build("drawing"), the reconstruction from the maker's drawing, never a cached vendor file: Lesker's
STEP is behind a login, and Vaisala's and Agilent's terms forbid publishing their models or renders of them.
The label says what the image is, so a render is never mistaken for a photo. Units: mm.
"""
from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LIB = ROOT / "cad" / "library"
sys.path.insert(0, str(LIB))
sys.path.insert(0, str(LIB / "standards"))
import libcad  # noqa: E402

GROWTH = [
    "kurt-j-lesker/C6-0450", "kurt-j-lesker/F0450XQF40", "kurt-j-lesker/QF40XVC100", "kurt-j-lesker/F0450XQF63",
    "kurt-j-lesker/QF63-SAVR", "kurt-j-lesker/QF-SSC-ALM", "kurt-j-lesker/AGV0250PVIF", "kurt-j-lesker/VPZL-450",
    "kurt-j-lesker/RF450X275", "kurt-j-lesker/FN-0275", "kurt-j-lesker/F0275X000N", "kurt-j-lesker/GA-0450",
    "kurt-j-lesker/GA-0275", "kurt-j-lesker/HBS31224200", "kurt-j-lesker/HSS25028125P-7", "kurt-j-lesker/QF40-150-6X",
    "kurt-j-lesker/KJL275808", "kurt-j-lesker/QF40-150-SB", "kurt-j-lesker/QF40XQF25", "kurt-j-lesker/ASVQF25-24DC",
    "kurt-j-lesker/CV0150SVQF", "kurt-j-lesker/C41411000", "kurt-j-lesker/SE024D3XX", "kurt-j-lesker/MH-QF-B24",
    "kurt-j-lesker/QF25XQF16", "kurt-j-lesker/QF25-100-SRV", "kurt-j-lesker/QF25-100-C", "kurt-j-lesker/QF16-075-SRV",
    "kurt-j-lesker/QF16-075-C", "agilent/IDP3B01", "vaisala/225220SP", "vaisala/DMT153A2AA1A1A0A0N",
    "mks-instruments/AA01A13TGAS3B00000", "mks-instruments/0248D-10000SV",   # options G45, G46 (not placed)
]
COLOR = {"agilent": "#3d5a80", "vaisala": "#8d99ae", "mks-instruments": "#6c757d"}


def render(rel: str, size=(1200, 700)) -> Path:
    import cadquery as cq
    import numpy as np
    import pyvista as pv
    from PIL import Image, ImageDraw, ImageFont
    vendor, pn = rel.split("/", 1)
    m = libcad.load_module(rel)
    wp, used = m.build("drawing")
    tmp = Path(tempfile.mkdtemp(prefix="growthlib-"))
    stl = tmp / "part.stl"
    cq.exporters.export(wp, str(stl), tolerance=0.02, angularTolerance=0.15)
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    pl.add_mesh(pv.read(str(stl)), color=COLOR.get(vendor, "#b8c4ce"), smooth_shading=True, split_sharp_edges=True)
    pl.add_axes(line_width=2)
    pl.view_isometric()
    pl.camera.zoom(1.15)
    pl.enable_anti_aliasing("ssaa")
    img = Image.fromarray(pl.screenshot(return_img=True))
    pl.close()
    dr = ImageDraw.Draw(img)
    f, f2 = ImageFont.load_default(size=22), ImageFont.load_default(size=17)
    dr.text((14, 12), f"{vendor} {pn}: our reconstruction from the maker's drawing", fill=(30, 30, 30), font=f)
    bb = wp.val().BoundingBox() if len(wp.vals()) == 1 else cq.Compound.makeCompound(wp.vals()).BoundingBox()
    dr.text((14, size[1] - 52), "render, not a photo; units mm; dimensions and sources in part.yaml", fill=(40, 40, 40), font=f2)
    dr.text((14, size[1] - 28), f"envelope {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm (x, y, z in the part frame)",
            fill=(40, 40, 40), font=f2)
    out = LIB / vendor / pn / "render.png"
    img.save(out, optimize=True)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("parts", nargs="*")
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    for rel in GROWTH if a.all else a.parts:
        print("wrote", render(rel).relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
