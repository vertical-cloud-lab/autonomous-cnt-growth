"""Render library parts to <folder>/render.png: our reconstruction, and the cached vendor STEP beside it.

    xvfb-run -a -s "-screen 0 1920x1080x24" python design/mechanical/cad/render_library.py \
        thorlabs/MTS25_M-Z8 transducer-techniques/GSO-100 ...
    ... --all                 every folder this module uses (library.py users in model.py)

The label says what each view is (our reconstruction or the vendor's STEP), so a render is never
mistaken for a photo.
"""
from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import library as L  # noqa: E402

MECH = [
    "transducer-techniques/GSO-100", "transducer-techniques/GSO-1K",
    "accu-glass/112056", "accu-glass/100201", "accu-glass/100791", "accu-glass/100330", "accu-glass/101040",
    "kurt-j-lesker/QF40-150-C", "kurt-j-lesker/QF40-150-SRV", "kurt-j-lesker/QF50-200-T",
    "kurt-j-lesker/QF50-200-C", "kurt-j-lesker/QF50-200-SRV", "kurt-j-lesker/QF50XQF40",
    "omega/KMQIN-062U-24",
    "thorlabs/MTS25_M-Z8", "thorlabs/DRV225", "thorlabs/PAS005", "thorlabs/KB25_M", "thorlabs/MB3030_M", "thorlabs/MB3060_M",
    "thorlabs/AV4_M", "thorlabs/CS165MU_M", "thorlabs/M530L4", "thorlabs/SM2F32-A",
    "edmund-optics/63-729", "panasonic/HL-G103-S-J",
    "mcmaster-carr/92196A146", "mcmaster-carr/92196A148", "mcmaster-carr/92196A151", "mcmaster-carr/91292A113",
    "thorlabs/SH4MS06", "thorlabs/SH4MS10", "thorlabs/SH4MS16", "thorlabs/SH4MS30", "thorlabs/SH4MS40",
    "thorlabs/SH6MS16", "thorlabs/SH6MS20",
]


def mesh(wp, tmp: Path, name: str):
    import cadquery as cq
    import pyvista as pv
    f = tmp / f"{name}.stl"
    cq.exporters.export(wp, str(f), tolerance=0.02, angularTolerance=0.15)
    return pv.read(str(f))


def render(rel: str, size=(1200, 700)) -> Path:
    import numpy as np
    import pyvista as pv
    from PIL import Image, ImageDraw, ImageFont
    vendor, pn = rel.split("/", 1)
    m = L.module(vendor, pn)
    tmp = Path(tempfile.mkdtemp(prefix="librender-"))
    if hasattr(m, "own"):
        views = [("our reconstruction", m.own())]
        v = m.vendor()
    else:                                    # cad/library/libcad.py convention: build(source) -> (wp, used)
        views = [("our reconstruction", m.build("drawing")[0])]
        try:
            v, used = m.build("vendor")
            v = v if used == "vendor" else None
        except (FileNotFoundError, ValueError):
            v = None
    if v is not None:
        views.append(("vendor STEP (cached, not committed)", v))
    w = size[0] // len(views)
    tiles = []
    for label, wp in views:
        pl = pv.Plotter(off_screen=True, window_size=(w, size[1]))
        pl.set_background("white")
        pl.add_mesh(mesh(wp, tmp, label.split()[0]), color="#b8c4ce", smooth_shading=True,
                    split_sharp_edges=True, show_edges=False)
        pl.add_axes(line_width=2, labels_off=False)
        pl.view_isometric()
        pl.camera.zoom(1.2)
        pl.enable_anti_aliasing("ssaa")
        tiles.append((label, pl.screenshot(return_img=True)))
        pl.close()
    img = Image.fromarray(np.hstack([t for _, t in tiles]))
    dr = ImageDraw.Draw(img)
    f = ImageFont.load_default(size=22)
    f2 = ImageFont.load_default(size=17)
    for i, (label, _) in enumerate(tiles):
        dr.text((i * w + 14, 12), label, fill=(30, 30, 30), font=f)
    bb = views[0][1].val().BoundingBox()
    dr.text((14, size[1] - 52), f"{vendor} {pn.replace('_', '/')}: render, not a photo; units mm", fill=(40, 40, 40), font=f2)
    dr.text((14, size[1] - 28), f"reconstruction envelope {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm",
            fill=(40, 40, 40), font=f2)
    out = L.folder(vendor, pn) / "render.png"
    img.save(out, optimize=True)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("parts", nargs="*")
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    todo = MECH if a.all else a.parts
    for rel in todo:
        if not (L.LIB / rel / "build.py").exists():
            print("skip (no build.py)", rel)
            continue
        print("wrote", render(rel).relative_to(L.ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
