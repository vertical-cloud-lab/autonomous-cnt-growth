"""Render the thickness station (imports build() from station.py) into a Doumont-style frame.

    xvfb-run -a /tmp/cadvenv/bin/python metrology/cad/render.py

Writes out/station_render.png (the 3-D view, no text) and ../figures/station.png plus .json through the shared
figure checks in media/figures-v3/style.py (title, 48 px labels, gray plus one emphasis color, a RENDER tag).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pyvista as pv
import vtk

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "media/figures-v3"))
import station as ST  # noqa: E402
import style as S  # noqa: E402

S.HERE = ROOT  # save() prints paths relative to S.HERE; this figure lives outside media/figures-v3

W3, H3 = 1840, 820  # 3-D view in pixels, placed 1:1 inside the 1920 x 1080 frame


def mesh(shape) -> pv.PolyData:
    verts, tris = shape.val().tessellate(0.2, 0.3)
    pts = np.array([[v.x, v.y, v.z] for v in verts])
    faces = np.hstack([[3, *t] for t in tris])
    return pv.PolyData(pts, faces)


def main() -> None:
    sp = ST.scan_positions()
    c_meas = sp[len(sp) // 2][1]
    parts = build_view(c_meas)
    ghost = ST.build(ST.C_MIN, ST.V["z_nominal"])
    pl = pv.Plotter(off_screen=True, window_size=(W3, H3))
    pl.set_background("white")
    for n, p in parts.items():
        if n == "cover":
            continue
        color = S.EMPH if n == "catalyst_window" else p["color"]
        pl.add_mesh(mesh(p["shape"]), color=color, smooth_shading=False, specular=0.1)
    for n in ("nest", "nest_pins", "carrier", "coupon"):
        pl.add_mesh(mesh(ghost[n]["shape"]), color="#bdbdbd", opacity=0.35)
    m = np.array([ST.X_M, 0.0, ST.Z_M])
    for side in (-1, 1):
        u = np.array(ST.head_axis(side))
        pl.add_mesh(pv.Line(m, m + ST.V["wd"] * u), color=S.EMPH, line_width=6)
    pl.camera_position = [(-760.0, -420.0, 560.0), (-10.0, 0.0, 40.0), (0.0, 0.0, 1.0)]
    pl.camera.zoom(1.12)
    pl.render()

    def to_px(p):
        c = vtk.vtkCoordinate()
        c.SetCoordinateSystemToWorld()
        c.SetValue(*p)
        x, y = c.GetComputedDoubleDisplayValue(pl.renderer)
        return x, H3 - y  # image rows from the top

    anchors = {
        "arms": to_px(m + (ST.V["wd"] + 85.0) * np.array(ST.head_axis(+1))),
        "beam": to_px(m + 25.0 * np.array(ST.head_axis(+1))),
        "xstage": to_px((ST.V["xs_x0"] - 80.0, -ST.V["xs_w"] / 2, ST.V["xs_h"] / 2)),
        "zstage": to_px((c_meas - 30.0, -30.0, ST.levels(ST.V["z_nominal"])["adapter_top"] + 20.0)),
        "load": to_px((ST.C_MIN, -16.0, ST.levels(ST.V["z_nominal"])["carrier_top"])),
    }
    img = pl.screenshot(return_img=True)
    pl.close()
    ST.OUT.mkdir(parents=True, exist_ok=True)
    from PIL import Image
    Image.fromarray(img).save(ST.OUT / "station_render.png")

    title = "The robot sets each coupon down in the open; the stage scans its wedge under the 65° beams"
    fig, ax = S.frame(title, tag="RENDER, concept sketch from envelopes; cover not shown", size="full",
                      rect=(40 / 1920, 120 / 1080, W3 / 1920, H3 / 1080))
    ax.imshow(img, extent=(0, W3, H3, 0))
    ax.set_xlim(0, W3)
    ax.set_ylim(H3, 0)
    ax.axis("off")
    lab = dict(fontsize=S.TEXT, color=S.INK)
    arrow = dict(arrowstyle="-", color=S.GRAY, lw=2)
    def label(text, key, xy_text, color=S.INK, ha="left"):
        ax.annotate(text, xy=anchors[key], xytext=xy_text, ha=ha, va="center", fontsize=S.TEXT, color=color,
                    arrowprops=dict(arrowstyle="-", color=S.EMPH if color == S.EMPH else S.GRAY, lw=2))

    label("Film Sense FS-8 arms", "arms", (40, 90))
    label("Beam at 65°, across the wedge", "beam", (1010, 90), color=S.EMPH, ha="center")
    label("Robot hand-off", "load", (40, 430))
    label("Zaber X-LSM100A, 102 mm", "xstage", (40, 760))
    label("X-VSR20A height stage", "zstage", (40, 600))
    S.save(fig, "station", out=ROOT / "metrology/figures",
           sources=[{"commit": "file", "path": "metrology/cad/station.py", "what": "build() and the checks"}],
           numbers={"aoi_deg": ST.V["aoi"], "travel_mm": ST.V["xs_travel"]})


def build_view(c):
    return ST.build(c, ST.V["z_nominal"])


if __name__ == "__main__":
    main()
