"""Render the model from a calibrated view's camera and put it next to the reference image.

    xvfb-run -a python recon/sidebyside.py P1 [V2_6.5 ...] [--markings label]

Output goes to /tmp/fit-orp/<view>_sidebyside.png only: the left half is Ocean's photo or video frame,
which is not ours to publish (RECONSTRUCTION.md: side-by-sides stay out of the repo). The camera is the
pinhole from recon/fit_report.json (principal point at the image center).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pyvista as pv
import yaml
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import camfit as C  # noqa: E402
from mesh import load_build, meshes  # noqa: E402
from render import scene  # noqa: E402


def render_view(ms, rep, W, H):
    R = C.rodrigues(rep["rvec"])
    t = np.array(rep["t"])
    c = -R.T @ t
    fwd = R.T @ np.array([0, 0, 1.0])
    up = -(R.T @ np.array([0, 1.0, 0]))
    pl = scene(ms, size=(W, H))
    pl.camera.position = c.tolist()
    pl.camera.focal_point = (c + 100 * fwd).tolist()
    pl.camera.up = up.tolist()
    pl.camera.view_angle = float(np.degrees(2 * np.arctan(H / 2 / rep["f"])))
    pl.camera.clipping_range = (5, 2000)
    img = pl.screenshot(return_img=True)
    pl.close()
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("views", nargs="+")
    ap.add_argument("--markings", default="auto")
    a = ap.parse_args()
    cfgs = yaml.safe_load(open(HERE / "views.yaml"))["views"]
    rep = json.load(open(HERE / "fit_report.json"))
    b = load_build()
    for v in a.views:
        cfg, r = cfgs[v], rep[v]
        W, H = r["size"]
        mk = a.markings if a.markings != "auto" else ("label" if v.startswith("V") else True)
        ms = meshes(barrel=cfg.get("barrel", "standard"), fibers=True, markings=mk, stub=60.0, tol=0.02, ang=0.2, build=b)
        ren = render_view(ms, r, W, H)
        photo = np.array(Image.open(cfg["image"]).convert("RGB"))
        out = Image.new("RGB", (2 * W, H + 40), "white")
        out.paste(Image.fromarray(photo), (0, 40))
        out.paste(Image.fromarray(ren[..., :3]), (W, 40))
        d = ImageDraw.Draw(out)
        d.text((10, 10), f"{v}: reference (Ocean; not for publication)", fill=(0, 0, 0))
        d.text((W + 10, 10), f"{v}: our model from the fitted camera, f = {r['f']:.0f} px, IoU {r['iou']:.3f} (render, not a photo)", fill=(0, 0, 0))
        out.save(f"/tmp/fit-orp/{v}_sidebyside.png")
        print(v, "ok")


if __name__ == "__main__":
    main()
