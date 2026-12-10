#!/usr/bin/env python3
"""MTI Corporation TQ25D1000 fused quartz tube, 25 OD x 20.5 ID x 1000 mm (G2 in design/growth/bom.csv).

A reconstruction from MTI's product page (no vendor CAD exists); see part.yaml for every dimension's
source and confidence. Units: mm. Frame: the tube axis is +X, from the inlet end face (x = 0) to the
outlet end face (x = length); Y and Z are radial. The growth module cuts the tube to 750 mm
(shape(length=750.0)).

    build(source="auto", length=...) -> (cadquery.Workplane, "drawing")   # cad/library/libcad.py convention
    shape(length=...)                -> cadquery.Workplane
    DATUMS / datums(length)          -> named mating datums

    python build.py --step /tmp/tq25.step --render render.png       # needs CadQuery 2.8 (Python 3.12)
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent

# Nominal values and MTI's tolerances (product page, read 2026-12-10).
OD = 25.0            # +/- 0.5
ID = 20.5            # +/- 0.75
LENGTH = 1000.0      # as sold
FIRE_POLISH_R = 0.6  # end-edge round after cutting and fire polishing (agent-proposed, cosmetic)
OD_TOL = 0.5
ID_TOL = 0.75


def shape(length: float = LENGTH, od: float = OD, id_: float = ID, fire_polish: bool = True) -> cq.Workplane:
    """The tube as one solid along +X from x = 0 to x = length."""
    if not (0 < id_ < od):
        raise ValueError("need 0 < id < od")
    t = (cq.Workplane("YZ").circle(od / 2).circle(id_ / 2).extrude(length))
    if fire_polish:
        try:
            t = t.faces("<X or >X").edges().fillet(FIRE_POLISH_R)
        except Exception:      # a fillet failure must not stop a render; the tube is still right to 0.6 mm
            pass
    return t


def datums(length: float = LENGTH, od: float = OD, id_: float = ID) -> dict:
    """Named mating datums (mm, tube frame)."""
    return {
        "axis": {"point": (0.0, 0.0, 0.0), "direction": (1.0, 0.0, 0.0)},
        "inlet_end_face": {"point": (0.0, 0.0, 0.0), "normal": (-1.0, 0.0, 0.0)},
        "outlet_end_face": {"point": (length, 0.0, 0.0), "normal": (1.0, 0.0, 0.0)},
        "mid_length": {"point": (length / 2, 0.0, 0.0)},
        "od_nominal": od, "od_min": od - OD_TOL, "od_max": od + OD_TOL,
        "id_nominal": id_, "id_min": id_ - ID_TOL, "id_max": id_ + ID_TOL,
        "wall_nominal": (od - id_) / 2,
    }


def build(source: str = "auto", length: float = LENGTH, od: float = OD, id_: float = ID, fire_polish: bool = True):
    """(workplane, source used), as cad/library/libcad.py expects. MTI publishes no CAD for its tubes, so
    the source is always this reconstruction ("drawing")."""
    if source not in ("auto", "vendor", "drawing"):
        raise ValueError(source)
    if source == "vendor":
        raise FileNotFoundError("MTI publishes no CAD for the TQ25D1000; use the reconstruction")
    return shape(length, od, id_, fire_polish), "drawing"


DATUMS = datums()


def volume_mm3(length: float = LENGTH, od: float = OD, id_: float = ID) -> float:
    return math.pi / 4 * (od ** 2 - id_ ** 2) * length


def render(path: Path, length: float = LENGTH) -> None:
    """Small still: the whole tube plus an end-on close-up (render, not a photo)."""
    import numpy as np
    import pyvista as pv
    from PIL import Image, ImageDraw
    import tempfile
    solid = shape(length)
    with tempfile.TemporaryDirectory() as td:
        stl = Path(td) / "t.stl"
        cq.exporters.export(solid, str(stl), tolerance=0.05, angularTolerance=0.1)
        mesh = pv.read(str(stl))
        imgs = []
        for view in ("whole", "end"):
            pl = pv.Plotter(off_screen=True, window_size=(1200, 520) if view == "whole" else (520, 520))
            pl.set_background("white")
            pl.add_mesh(mesh, color="#cfe8f3", opacity=0.55, smooth_shading=True, specular=0.6)
            edges = mesh.extract_feature_edges(20)
            if edges.n_points:
                pl.add_mesh(edges, color="#5a7d8c", line_width=1)
            if view == "whole":
                pl.camera_position = [(length / 2, -1.25 * length, 0.35 * length), (length / 2, 0, 0), (0, 0, 1)]
                pl.camera.zoom(1.25)
            else:
                pl.camera_position = [(length + 90, -40, 30), (length, 0, 0), (0, 0, 1)]
            pl.enable_anti_aliasing()
            imgs.append(Image.fromarray(pl.screenshot(return_img=True)))
            pl.close()
    W = imgs[0].width + imgs[1].width
    out = Image.new("RGB", (W, 560), "white")
    out.paste(imgs[0], (0, 40)); out.paste(imgs[1], (imgs[0].width, 40))
    d = ImageDraw.Draw(out)
    d.text((12, 10), f"MTI TQ25D1000 fused quartz tube, {OD:g} OD x {ID:g} ID x {length:g} mm "
                     f"(OD +/-{OD_TOL:g}, ID +/-{ID_TOL:g}). Reconstruction from MTI's page; render, not a photo.",
           fill="black")
    out.save(path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--length", type=float, default=LENGTH)
    ap.add_argument("--step", type=Path)
    ap.add_argument("--render", type=Path)
    a = ap.parse_args()
    s = shape(a.length)
    vol = s.val().Volume()
    print(f"volume {vol:.0f} mm3 (analytic {volume_mm3(a.length):.0f}); mass {vol * 2.2e-3:.0f} g at 2.2 g/cm3")
    if a.step:
        cq.exporters.export(s, str(a.step))
    if a.render:
        render(a.render, a.length)
