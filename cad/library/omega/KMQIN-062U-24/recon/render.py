#!/usr/bin/env python3
"""Renders of our KMQIN-062U-24 reconstruction (our CAD only, never a photo or vendor file).

    xvfb-run -a -s "-screen 0 1920x1080x24" python recon/render.py --out . [--clip /tmp/kmqin_clip.mp4]

Writes plug_closeup.png (three views of the molded plug), mated.png (plug on the SMPW-K-F jack, cut
open), turntable.gif (plug end turning, then the jack sliding on) and, with --clip, a 1280 x 720 MP4 of
the same sequence for the unlisted YouTube upload.
"""
from __future__ import annotations

import argparse
import importlib.util
import math
import tempfile
from pathlib import Path

import cadquery as cq
import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("kmqin_build", HERE.parent / "build.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)

YELLOW, JACK_Y, PIN, SHEATH, SCREW = "#e2be12", "#efd24d", "#cfcfcf", "#a19c94", "#8d8d8d"
STUB = 30.0                                   # sheath shown behind the plug in close-ups (mm)


def mesh(wp, tol=0.01):
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "m.stl"
        cq.exporters.export(wp, str(f), tolerance=tol, angularTolerance=0.1)
        return pv.read(str(f))


def font(size):
    try:
        return ImageFont.truetype("DejaVuSans.ttf", size)
    except OSError:
        return ImageFont.load_default()


def label(img, title, sub, foot):
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    s = max(0.8, im.width / 1280)
    d.text((int(18 * s), int(12 * s)), title, fill=(20, 20, 20), font=font(int(26 * s)))
    d.text((int(18 * s), int(46 * s)), sub, fill=(70, 70, 70), font=font(int(17 * s)))
    d.text((int(18 * s), im.height - int(30 * s)), foot, fill=(90, 90, 90), font=font(int(16 * s)))
    return im


def scene_meshes(cut_jack=False):
    body, pins = B.plug()
    sheath = cq.Workplane("XY").add(B._sheath([("line", (0, 0, -STUB), (0, 0, 0.6))]))
    jack = B.jack()
    if cut_jack:                              # open the jack on its x-z midplane to show the pins seated
        jack = jack.cut(cq.Workplane("XY").box(40, 10, 60, centered=(True, False, False)).translate((0, B.PIN_Y, 0)))
    return {"body": mesh(body), "pins": mesh(pins), "sheath": mesh(sheath, 0.005), "jack": mesh(jack)}


def plotter(size):
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    return pl


def add(pl, m, color, **kw):
    pl.add_mesh(m, color=color, smooth_shading=True, split_sharp_edges=True, specular=kw.pop("specular", 0.25), **kw)


def closeups(out: Path):
    M = scene_meshes()
    shots = []
    c = np.array([0.0, 0.0, B.PLUG_L * 0.45])
    for v, up in (((0.55, 0.85, 0.45), (0, 1, 0)), ((-0.6, 0.6, -0.75), (0, 1, 0)), ((0.0, 0.0001, 1.0), (0, 1, 0))):
        pl = plotter((900, 760))
        add(pl, M["body"], YELLOW)
        add(pl, M["pins"], PIN, specular=0.7)
        add(pl, M["sheath"], SHEATH, specular=0.5)
        v = np.array(v) / np.linalg.norm(v)
        d = 70.0 if v[2] < 0.99 else 55.0
        pl.camera_position = [tuple(c + d * v), tuple(c if v[2] < 0.99 else (0, 0, B.PLUG_FACE_Z)), up]
        pl.camera.view_angle = 30.0
        shots.append(pl.screenshot(return_img=True))
        pl.close()
    img = np.hstack(shots)
    im = label(img, "Omega KMQIN-062U-24: molded miniature plug (reconstruction)",
               f"body {B.BODY_W:.2f} x {B.BODY_T:.2f} x {B.BODY_L:.1f} mm, boss {B.BOSS_D} x {B.BOSS_L} mm, pins "
               f"{B.PIN_W_POS}/{B.PIN_W_NEG} x {B.PIN_T} x {B.PIN_L} mm at {B.PIN_PITCH} mm; sheath {B.SHEATH_D:.3f} mm",
               "render of our CAD (not a photo, not vendor CAD); left: marking face, middle: back and boss, right: mating face")
    im.save(out / "plug_closeup.png")
    # the SMPW-K-M option (style="smpw"), same views
    body, pins = B.plug("smpw")
    MS = {"body": mesh(body), "pins": mesh(pins)}
    shots = []
    for v, up in (((0.55, 0.85, 0.45), (0, 1, 0)), ((-0.6, 0.6, -0.75), (0, 1, 0))):
        pl = plotter((900, 760))
        add(pl, MS["body"], YELLOW)
        add(pl, MS["pins"], PIN, specular=0.7)
        add(pl, M["sheath"], SHEATH, specular=0.5)
        v = np.array(v) / np.linalg.norm(v)
        pl.camera_position = [tuple(c + 70.0 * v), tuple(c), up]
        pl.camera.view_angle = 30.0
        shots.append(pl.screenshot(return_img=True))
        pl.close()
    im = label(np.hstack(shots), "Option: SMPW-K-M field-installable plug (style=\"smpw\")",
               f"{B.SMPW_W} x {B.SMPW_T} x {B.SMPW_L} mm with screw cap, rib grooves, clip hole, wire hole "
               f"{B.SMPW_WIRE_D} mm; same pins",
               "render of our CAD (not a photo, not vendor CAD); from Omega's SMPW drawing; checked against V1 frames")
    im.save(out / "plug_smpw.png")
    # mated with the SMPW-K-F jack, cut open
    M2 = scene_meshes(cut_jack=True)
    pl = plotter((1400, 800))
    add(pl, M2["body"], YELLOW)
    add(pl, M2["pins"], PIN, specular=0.7)
    add(pl, M2["sheath"], SHEATH, specular=0.5)
    add(pl, M2["jack"], JACK_Y, opacity=1.0)
    pl.view_vector((0.15, 1.0, 0.25), viewup=(1, 0, 0))
    pl.reset_camera()
    pl.camera.focal_point = (0, 0, B.PLUG_FACE_Z + 4)
    pl.camera.zoom(2.4)
    im = label(pl.screenshot(return_img=True), "KMQIN-062U-24 mated to an SMPW-K-F jack (jack cut open)",
               f"pins seat {B.PIN_L} mm deep; clip holes {B.HOLE_Z + B.JACK_HOLE_Z:.2f} mm apart; plug + jack "
               f"{B.PLUG_FACE_Z + B.JACK_L:.1f} mm long, {B.RIB_W:.2f} mm wide",
               "render of our CAD (not a photo, not vendor CAD); jack from Omega's SMPW drawing, sockets assumed")
    pl.close()
    im.save(out / "mated.png")


def frames(size, n_turn, n_mate, n_hold):
    """Yield frames: the plug end turning a full revolution, then the jack sliding onto the pins."""
    M = scene_meshes()
    tilt = math.radians(28)
    total = n_turn + n_mate + n_hold
    for i in range(total):
        pl = plotter(size)
        if i < n_turn:
            a = 2 * math.pi * i / n_turn
            gap = None
        else:
            a = 2 * math.pi * 0.0
            k = min(1.0, (i - n_turn) / max(1, n_mate - 1))
            gap = (1 - (0.5 - 0.5 * math.cos(math.pi * k))) * 30.0
        add(pl, M["body"], YELLOW)
        add(pl, M["pins"], PIN, specular=0.7)
        add(pl, M["sheath"], SHEATH, specular=0.5)
        if gap is not None:
            add(pl, M["jack"].translate((0, 0, gap), inplace=False), JACK_Y)
        # camera circles the plug's axis (vertical on screen, pins up), 25 degrees above the plug's face
        el = math.radians(25.0)
        r = 120.0
        c = np.array([0.0, 0.0, B.PLUG_FACE_Z + (14.0 if gap is not None else -3.0)])
        pos = c + r * np.array([math.cos(el) * math.sin(a + 0.5), math.cos(el) * math.cos(a + 0.5), math.sin(el)])
        pl.camera_position = [tuple(pos), tuple(c), (0, 0, 1)]
        pl.camera.view_angle = 23.0 if gap is None else 34.0
        img = pl.screenshot(return_img=True)
        pl.close()
        t = "turning" if gap is None else ("SMPW-K-F jack sliding on" if gap > 0.05 else "mated")
        yield label(img, "Omega KMQIN-062U-24 thermocouple probe: reconstruction",
                    f"molded miniature plug on the 1/16 in. Inconel sheath ({t})",
                    "render of our CAD (not a photo, not vendor CAD); dimensions and sources in part.yaml")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=HERE.parent)
    ap.add_argument("--clip", type=Path, default=None)
    ap.add_argument("--skip-stills", action="store_true")
    a = ap.parse_args()
    if not a.skip_stills:
        closeups(a.out)
    gif = [im.convert("P", palette=Image.ADAPTIVE, colors=128) for im in frames((640, 400), 48, 18, 8)]
    gif[0].save(a.out / "turntable.gif", save_all=True, append_images=gif[1:], duration=80, loop=0, optimize=True)
    if a.clip:
        import imageio.v2 as iio
        w = iio.get_writer(str(a.clip), fps=30, codec="libx264", quality=8, macro_block_size=8)
        for im in frames((1280, 720), 240, 75, 45):
            w.append_data(np.asarray(im.convert("RGB")))
        w.close()


if __name__ == "__main__":
    main()
