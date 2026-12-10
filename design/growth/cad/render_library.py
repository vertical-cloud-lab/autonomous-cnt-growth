#!/usr/bin/env python3
"""render.png for the growth frame and controls library parts (pyvista, headless), and the fidelity table.

    xvfb-run -a -s "-screen 0 1920x1080x24" python design/growth/cad/render_library.py            # render.png in each folder
    python design/growth/cad/render_library.py --fidelity                                            # table only (no display)

Each render is of the committed reconstruction (build("drawing")), never of vendor CAD, and says so in its
caption. --fidelity compares that reconstruction with the vendor file when it is in cad/vendor-cache/
(STEP for AutomationDirect and LabJack, McMaster's 3-D viewer file decoded by cad/library/mcmaster-carr/webc.py)
and prints sorted extents and volume, so the differences reported in each part.yaml can be re-run.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LIB = ROOT / "cad" / "library"
CACHE = ROOT / "cad" / "vendor-cache"
sys.path.insert(0, str(LIB))
import cadquery as cq  # noqa: E402
import libcad  # noqa: E402

PARTS = [
    "mcmaster-carr/5537T902", "mcmaster-carr/5537T536", "mcmaster-carr/5537T67", "mcmaster-carr/5537T983",
    "mcmaster-carr/92095A226", "mcmaster-carr/92095A240", "mcmaster-carr/92095A242", "mcmaster-carr/92095A286",
    "mcmaster-carr/92095A290",
    "automationdirect/SCE-16H1208LP", "automationdirect/SCE-16P12", "automationdirect/DN-R35S1-2",
    "automationdirect/CWBS12-33-30C03", "automationdirect/FAZ-C20-2-NA-L", "automationdirect/FAZ-C6-2-NA-L",
    "automationdirect/DN-G10-10", "automationdirect/DN-EB35MN", "automationdirect/DN-EC1210MN",
    "mean-well/HDR-150-24", "labjack/T7", "omron/E5CC-QX2ASM-800", "tdk-lambda/Z20-10-U",
]
# vendor file per part in cad/vendor-cache/<ref>/ (not committed); McMaster's are the viewer's .WEBC meshes
VENDOR = {
    "mcmaster-carr/5537T902": "5537T902_T-Slotted_Framing.WEBC", "mcmaster-carr/5537T536": "5537T536_T-Slotted_Framing.WEBC",
    "mcmaster-carr/5537T67": "5537T67_T-Slotted_Framing.WEBC", "mcmaster-carr/5537T983": "5537T983_T-Slotted_Framing.WEBC",
    "automationdirect/SCE-16H1208LP": "SCE-16H1208LP.STEP", "automationdirect/SCE-16P12": "SCE-16P12.STEP",
    "automationdirect/CWBS12-33-30C03": "CWBS12-33-30C03.STEP", "automationdirect/FAZ-C20-2-NA-L": "FAZ-C20-2-NA-L.STEP",
    "automationdirect/FAZ-C6-2-NA-L": "FAZ-C6-2-NA-L.STEP", "automationdirect/DN-G10-10": "DN-G10.STEP",
    "automationdirect/DN-EB35MN": "DN-EB35.STEP", "automationdirect/DN-EC1210MN": "DN-EC1210.STEP",
    "labjack/T7": "t7_20200925.STEP", "mean-well/HDR-150-24": "HDR-150.stp",
}


def commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True, check=True,
                              cwd=ROOT).stdout.strip()
    except Exception:
        return "unknown"


def drawing(ref: str) -> cq.Workplane:
    m = libcad.load_module(ref)
    if ref.endswith("5537T902"):
        return cq.Workplane().add(m.solid(304.8))      # the length McMaster's viewer shows (1 ft)
    if hasattr(m, "drawing"):
        try:
            return m.drawing()
        except TypeError:
            pass
    wp, _ = m.build("drawing")
    return wp


def props(shape) -> tuple[list[float], float]:
    bb = shape.BoundingBox()
    return sorted([bb.xlen, bb.ylen, bb.zlen], reverse=True), shape.Volume()


def vendor_props(ref: str):
    name = VENDOR.get(ref)
    if not name:
        return None
    f = CACHE / ref / name
    if not f.exists():
        return None
    if f.suffix.upper() == ".WEBC":
        sys.path.insert(0, str(LIB / "mcmaster-carr"))
        import webc  # noqa: E402
        mesh, _ = webc.load_webc(f)
        ext = sorted((mesh.bounds[1] - mesh.bounds[0]).tolist(), reverse=True)
        return ext, float(abs(mesh.volume)) if mesh.is_watertight else float("nan")
    shp = cq.importers.importStep(str(f)).val()
    return props(shp)


def fidelity() -> None:
    print("| part | reconstruction extents (mm) | vendor extents (mm) | max extent diff | volume diff |")
    print("|---|---|---|---|---|")
    for ref in PARTS:
        wp = drawing(ref)
        shp = cq.Compound.makeCompound([v for v in wp.vals() if isinstance(v, cq.Shape)])
        ext, vol = props(shp)
        v = vendor_props(ref)
        if v is None:
            print(f"| {ref} | {' x '.join(f'{e:.1f}' for e in ext)} | (no vendor file cached) | | |")
            continue
        vext, vvol = v
        dext = max(abs(a - b) / b for a, b in zip(ext, vext)) * 100
        dvol = (vol - vvol) / vvol * 100 if vvol == vvol and vvol > 0 else float("nan")
        print(f"| {ref} | {' x '.join(f'{e:.1f}' for e in ext)} | {' x '.join(f'{e:.1f}' for e in vext)} | {dext:.1f} % | {dvol:+.1f} % |")


def render(refs) -> None:
    import numpy as np
    import pyvista as pv
    from PIL import Image, ImageDraw

    pv.OFF_SCREEN = True
    sha = commit()
    for ref in refs:
        wp = drawing(ref)
        pts, tris, off = [], [], 0
        for sol in wp.vals():
            vs, ts = sol.tessellate(0.05, 0.2)
            pts += [(v.x, v.y, v.z) for v in vs]
            tris += [(3, a + off, b + off, c + off) for a, b, c in ts]
            off += len(vs)
        mesh = pv.PolyData(np.array(pts), np.array(tris).ravel())
        pl = pv.Plotter(off_screen=True, window_size=(900, 700))
        pl.set_background("white")
        pl.add_mesh(mesh, color="#b8bec6", smooth_shading=False, specular=0.3)
        pl.add_mesh(mesh.extract_feature_edges(35), color="#333333", line_width=1)
        pl.camera_position = "iso"
        pl.reset_camera()
        pl.camera.zoom(0.9)
        img = pl.screenshot(return_img=True)
        pl.close()
        im = Image.fromarray(img)
        d = ImageDraw.Draw(im)
        vendor, pn = ref.split("/")
        d.text((12, 10), f"{pn} ({vendor}): render of the reconstruction, build('drawing')", fill=(30, 30, 30))
        d.text((12, 676), f"autonomous-cnt-growth {sha}; not vendor CAD", fill=(90, 90, 90))
        out = LIB / ref / "render.png"
        im.save(out)
        print("wrote", out.relative_to(ROOT))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fidelity", action="store_true")
    ap.add_argument("parts", nargs="*")
    a = ap.parse_args()
    if a.fidelity:
        fidelity()
    else:
        render(a.parts or PARTS)
