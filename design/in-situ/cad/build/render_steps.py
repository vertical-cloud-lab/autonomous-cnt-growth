#!/usr/bin/env python3
"""One picture per assembly step from the CAD replay (render, not a photo).

    xvfb-run -a -s "-screen 0 1920x1080x24" python design/in-situ/cad/build/render_steps.py

Reads steps.json beside this file and the cold-wall model (`model.py`, run it first so the STL meshes in
`out_stl/` are current), and writes img/stepNN.png: parts fitted in earlier steps in light gray, the
step's own parts in their colors, pulled back 40 % of the way along their insertion direction (up to
40 mm) with a line to where they seat.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CAD = HERE.parent
sys.path.insert(0, str(CAD))
import model as M  # noqa: E402
import render as R  # noqa: E402


def main() -> int:
    import pyvista as pv

    doc = json.loads((HERE / "steps.json").read_text())
    parts, _meta = M.build_coldwall(M.Params())
    out = CAD / "out"
    ms = R.meshes(parts, out, "coldwall")
    commit = R._commit()
    (HERE / "img").mkdir(exist_ok=True)
    fitted: list[str] = []
    for s in doc["steps"]:
        new = []
        for p in s["parts"]:
            names = p.get("cad_parts") or doc["callouts"][p["callout"]].get("cad_parts", [])
            d = p.get("insert") or doc["callouts"][p["callout"]].get("insert")
            new += [(n, d) for n in names if n in parts]
        pl = pv.Plotter(off_screen=True, window_size=(1280, 800))
        pl.set_background("white")
        for n in fitted:
            pl.add_mesh(ms[n], color="#d4d8dc", opacity=min(parts[n]["opacity"], 0.6), smooth_shading=True)
        pts = []
        for n, d in new:
            m = ms[n].copy()
            if d:
                off = -np.array(d, float) * 40.0
                m = m.translate(off, inplace=False)
                c = np.array(ms[n].center)
                pl.add_mesh(pv.Line(c + off, c), color="#e07b39", line_width=3)
            pl.add_mesh(m, color=parts[n]["color"], opacity=parts[n]["opacity"], smooth_shading=True,
                        split_sharp_edges=True)
            pts.append(m.bounds)
        b = np.array(pts)
        lo = np.array([b[:, 0].min(), b[:, 2].min(), b[:, 4].min()])
        hi = np.array([b[:, 1].max(), b[:, 3].max(), b[:, 5].max()])
        c, r = (lo + hi) / 2, max(float(np.linalg.norm(hi - lo)) / 2, 30.0)
        dist = 3.2 * r + 60.0
        pl.camera_position = [tuple(c + dist * np.array([-0.55, -0.7, 0.45])), tuple(c), (0, 0, 1)]
        pl.enable_anti_aliasing("ssaa")
        img = pl.screenshot(return_img=True)
        pl.close()
        img = R.caption(img, f"Step {s['n']}: {s['title']}",
                        f"Render of the checked model at {commit}; new parts in color, pulled back along their path; not a photo")
        from PIL import Image
        Image.fromarray(img).save(HERE / s["render"])
        fitted += [n for n, _ in new]
        print("wrote", s["render"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
