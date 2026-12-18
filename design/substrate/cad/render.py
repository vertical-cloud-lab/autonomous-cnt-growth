#!/usr/bin/env python3
"""Concept clip of the catalyst library evaporator (ping I): loading, transfer, indexing and a thickness wedge.

Every part comes from model.py's build(); nothing is drawn here except the vapor plume, the per-coupon thickness
inset (a chart, not geometry) and the text. Frames are 1920 x 1080 with the build-animation engine's layout
(design/build-animations/engine.py): a 176 px title band (64 px text), the 3-D view (1920 x 736) and a 168 px
bottom band (48 px: the parts on screen, then the tag). Before any frame is drawn, the tray's path is replayed
against every fixed part (model.check()'s travel check covers the same path; here a quick bounding-box replay).

    xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/substrate/cad/render.py [--still] [--fps 24]

Writes out/clip/frames, out/clip/evaporator_concept.mp4, out/clip/still_*.png and out/clip/clip.json.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import model as M  # noqa: E402
import cadquery as cq  # noqa: E402

pv.OFF_SCREEN = True
W, H, TOP, BOT = 1920, 1080, 176, 168
VW, VH = W, H - TOP - BOT
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
INK, GRAY, EMPH = (26, 26, 26), (120, 120, 120), (0, 114, 178)
V = M.V
CUT = {"cross", "source_cross", "ext_nipple", "gate_valve", "gv_reducer", "gv_spool", "turbo_reducer", "ext_blank",
       "src_blank_px", "src_blank_nx", "source_flange"}
HIDE = {"view_flange", "top_flange", "src_port_py", "src_viewport"}   # +y and top closures would hide the inside


def commit() -> str:
    return subprocess.run(["git", "-C", str(HERE), "rev-parse", "--short=7", "HEAD"], capture_output=True,
                          text=True).stdout.strip()


def to_mesh(wp) -> pv.PolyData:
    vals = [v for v in wp.vals() if isinstance(v, cq.Shape)]
    shape = vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)
    verts, tris = shape.tessellate(0.25, 0.3)
    pts = np.array([(v.x, v.y, v.z) for v in verts])
    faces = np.hstack([np.full((len(tris), 1), 3), np.array(tris)]).ravel()
    return pv.PolyData(pts, faces).compute_normals(split_vertices=True, auto_orient_normals=False)


def font(px):
    return ImageFont.truetype(FONT, px)


def text_band(img, title, parts_line, tag, inset=None, inset_left=False):
    d = ImageDraw.Draw(img)
    f64, f48 = font(64), font(48)
    # title: wrap to two lines inside 1840 px
    words, lines, cur = title.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f64) <= W - 80:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    lines.append(cur)
    assert len(lines) <= 2, f"title too long: {title}"
    for i, ln in enumerate(lines):
        d.text((40, 18 + i * 76), ln, font=f64, fill=INK)
    for i, (ln, col) in enumerate(((parts_line, INK), (tag, GRAY))):
        assert d.textlength(ln, font=f48) <= W - 80, f"bottom line too long: {ln}"
        d.text((40, H - BOT + 14 + i * 74), ln, font=f48, fill=col)
    if inset is not None:
        x = 40 if inset_left else W - inset.width - 40
        img.paste(inset, (x, TOP + VH - inset.height - 20))


def thickness_inset(values, active, wedge=None):
    """Bar chart of the Fe thickness chosen for each coupon (nm), or the wedge's profile across one coupon."""
    w, h = 900, 360
    im = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(im)
    f48 = font(48)
    d.rectangle((0, 0, w - 1, h - 1), outline=(200, 200, 200), width=3)
    if wedge is None:
        d.text((24, 14), "Fe per coupon (nm); 8th: witness", font=f48, fill=INK)
        vals = [v for v in values if v]
        vmax = 2.0
        bw = (w - 48) / len(vals)
        for i, v in enumerate(vals):
            x0 = 24 + i * bw + 10
            top = h - 24 - (h - 160) * v / vmax
            col = EMPH if i < active else (200, 200, 200)
            d.rectangle((x0, top, x0 + bw - 20, h - 24), fill=col)
            if i < active:
                lab = f"{v:.1f}"
                d.text((x0 + (bw - 20 - d.textlength(lab, font=f48)) / 2, top - 56), lab, font=f48, fill=INK)
    else:
        frac, lo, hi = wedge
        d.text((24, 14), "Fe across carrier 4", font=f48, fill=INK)
        x0, x1, y0, y1 = 24, w - 24, 90, h - 90
        n = 150
        for i in range(n):
            u = i / (n - 1)
            t = frac * (hi - (hi - lo) * u)      # the edge that enters the aperture first gets the most
            shade = t / hi
            col = tuple(int(255 - shade * (255 - e)) for e in EMPH)
            xa = x0 + (x1 - x0) * i / n
            d.rectangle((xa, y0, xa + (x1 - x0) / n + 1, y1), fill=col)
        d.rectangle((x0, y0, x1, y1), outline=(150, 150, 150), width=3)
        d.text((x0, y1 + 14), f"{frac * hi:.1f} nm", font=f48, fill=INK)
        lab = f"{frac * lo:.1f} nm"
        d.text((x1 - d.textlength(lab, font=f48), y1 + 14), lab, font=f48, fill=INK)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--still", action="store_true", help="draw three check stills only")
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--out", type=Path, default=HERE / "out" / "clip")
    a = ap.parse_args()
    out = a.out
    frames = out / "frames"
    if frames.exists():
        shutil.rmtree(frames)
    frames.mkdir(parents=True)
    t0 = time.time()
    load_x, over = M.tray_positions()
    # meshes: fixed parts once (lid open and closed, gate open and closed); movers at tray_x = 0
    p_open = M.build(0.0, lid_open=True, gate_open=True)
    p_shut = M.build(0.0, lid_open=False, gate_open=False)
    meshes, info = {}, {}
    for name, d in p_open.items():
        if name in HIDE or name == "push_rod":
            continue
        m = to_mesh(d["shape"])
        if name in CUT:
            m = m.clip(normal=(0, 1, 0), origin=(0, 0, 0), invert=True)
        meshes[name] = m
        info[name] = d
    meshes["ll_lid_shut"] = to_mesh(p_shut["ll_lid"]["shape"])
    gate_closed = to_mesh(p_shut["gate_valve"]["shape"]).clip(normal=(0, 1, 0), origin=(0, 0, 0), invert=True)
    print(f"tessellated {len(meshes)} parts in {time.time() - t0:.0f} s", flush=True)

    # lid hinge (model.build: rotate about x through (0, w/2 + t, z_in1)) and load-lock geometry
    w_, t_ = V["ll_iw"], V["ll_wall"]
    z_in0 = V["tray_z"] - V["tray_t"] - 22.0
    z_in1 = z_in0 + V["ll_ih"]
    hinge = (0.0, w_ / 2 + t_, z_in1)
    L = V["cross_ff"] / 2
    xa = M.x_loadlock() + V["ll_in"] + 2 * t_
    tray_len = V["n_pockets"] * V["pitch"] + 16
    z_rod = V["tray_z"] - V["tray_t"] / 2
    zc = V["tray_z"] - 0.8
    za = V["tray_z"] - V["tray_t"] - V["aperture_gap"]
    z_cru = M.source_frame()[2] - 2.0

    fe = [0.5, 0.7, 1.0, 1.4, 2.0, 1.0, 1.2, 0]   # example choices; the last pocket is the witness (0 = Si)

    # ---- the time line: (seconds, title, parts line, function of u in [0, 1] -> state)
    def state(**k):
        s = dict(tray_x=load_x, lid=1.0, gate=0.0, drop=None, plume=False, cam="wide", inset=None, k_active=0)
        s.update(k)
        return s

    def lerp(a_, b_, u):
        return a_ + (b_ - a_) * u

    def ease(u):
        return u * u * u * (u * (u * 6 - 15) + 10)

    segs = [
        (4, "Catalyst library evaporator (concept): e-beam, 8 coupons a batch, loaded by the cell's robot",
         "two 10 in. CF crosses, e-beam gun, HiPace 300 turbo, gate valve, load lock",
         lambda u: state(cam=("wide", "wide", u))),
        (7, "1. The robot sets 8 deposition carriers, coupons face down, into the open load lock",
         "6061 deposition carriers (44 x 32 mm, V-notches), 15 mm Si coupons",
         lambda u: state(drop=u, cam=("wide", "lock", ease(min(1, u * 3))))),
        (4, "2. The lid closes; the load lock pumps down; the 4 in. gate valve opens",
         "pneumatic lid hinge, O-ring seal, dry scroll pump, 4 in. gate valve",
         lambda u: state(lid=1 - ease(min(1, u * 2)), gate=ease(max(0, u * 2 - 1)), cam=("lock", "lock", 0))),
        (5, "3. The transfer arm pushes the tray in until carrier 1 sits over the 24 mm aperture",
         "magnetically coupled transfer arm, 36 in. stroke, stepper drive",
         lambda u: state(lid=0, gate=1, tray_x=lerp(load_x, over[0], ease(u)), cam=("lock", "chamber", ease(u)))),
        (10, "4. Al2O3, then Fe: the tray steps carrier by carrier; the crystal monitor sets each thickness",
         "4-pocket e-beam gun, aperture plate, quartz crystal monitor (QCM)",
         lambda u: step_state(u)),
        (7, "5. Or a wedge: carrier 4 crosses the aperture edge at a set speed, 0.5 to 2 nm Fe",
         "aperture edge as the shadow mask; no lithography",
         lambda u: state(lid=0, gate=1, plume=True, cam=("chamber", "chamber", 0),
                         tray_x=lerp(over[3] - 24.0, over[3], u), inset=("wedge", u), k_active=8)),
        (6, "6. Back to the load lock; it vents; the robot flips each coupon into a growth carrier",
         "flipper station (not modeled); growth carrier 44 x 32 x 1.6 mm quartz",
         lambda u: state(lid=ease(max(0, u * 2 - 1)), gate=1 - ease(min(1, u * 2)) if u > 0.5 else 1,
                         tray_x=lerp(over[3], load_x, ease(min(1, u * 1.6))), cam=("chamber", "wide", ease(u)),
                         k_active=8)),
    ]

    def step_state(u):
        n = V["n_pockets"]
        k = min(int(u * n), n - 1)
        f = u * n - k
        x0 = over[k]
        x1 = over[min(k + 1, n - 1)]
        x = x0 if f < 0.7 else lerp(x0, x1, ease((f - 0.7) / 0.3))
        return state(lid=0, gate=1, tray_x=x, plume=f < 0.7, cam=("chamber", "chamber", 0), inset=("bars",),
                     k_active=k + (1 if f >= 0.7 else 0))

    # ---- motion replay before any frame: every tray position inside the range model.check() swept exactly
    # (24 mm steps from pocket 8 over the source to the load position, closest 3.8 mm), the gate fully open
    # whenever the tray overlaps the gate valve, the lid fully open while carriers come in
    xg1 = M.x_loadlock()
    xg0 = xg1 - V["gv_ff"]
    bad = []
    for si_, (dur, *_rest, fn) in enumerate(segs):
        for i in range(int(dur * 24)):
            s = fn(i / (dur * 24))
            if not (min(over) - 1e-6 <= s["tray_x"] <= load_x + 1e-6):
                bad.append(f"segment {si_ + 1}: tray at {s['tray_x']:.1f} outside the checked range")
            t0x, t1x = s["tray_x"] - tray_len / 2, s["tray_x"] + tray_len / 2
            if t1x > xg0 and t0x < xg1 and s["gate"] < 0.999:
                bad.append(f"segment {si_ + 1}: tray in the gate valve with the gate {s['gate']:.2f} open")
            if s["drop"] is not None and s["lid"] < 0.999:
                bad.append(f"segment {si_ + 1}: loading with the lid {s['lid']:.2f} open")
    if bad:
        raise SystemExit("motion replay FAILED: " + "; ".join(sorted(set(bad))[:6]))
    print("motion replay: pass (tray inside the exactly checked range; gate open when crossed; lid open when loading)",
          flush=True)

    def cam(focal, d, dist):
        d = np.array(d, float) / np.linalg.norm(d)
        return dict(focal=tuple(focal), pos=tuple(np.array(focal) + d * dist))

    cams = {
        "wide": cam((560.0, 0.0, -190.0), (0.18, 0.88, 0.45), 2000.0),
        "lock": cam((560.0, 0.0, 0.0), (0.10, 0.62, 0.78), 640.0),
        "chamber": cam((90.0, 90.0, -205.0), (-0.62, 0.72, 0.30), 1300.0),
    }

    pl = pv.Plotter(off_screen=True, window_size=(VW, VH))
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    actors = {}
    for n, m in meshes.items():
        if n == "ll_lid_shut":
            continue
        d = info[n]
        op = 1.0 if n in CUT else d["opacity"]
        if n in ("load_lock", "ll_lid"):
            op = 0.35
        actors[n] = pl.add_mesh(m, color=d["color"], opacity=op, smooth_shading=True, specular=0.3)
    gate_actor = pl.add_mesh(gate_closed, color="#8e9aa5", smooth_shading=True)
    lid_actor = actors.pop("ll_lid")
    pl.remove_actor(lid_actor)
    lid_actor = None
    plume_actor = None
    rod_actor = None
    tag = f"RENDER: concept, agent-proposed; model.py at {commit()}"
    total = sum(s[0] for s in segs)
    fps = a.fps
    n_frames = int(total * fps)
    log = []
    stills = {}
    fi = 0
    for si, (dur, title, parts_line, fn) in enumerate(segs):
        nf = int(dur * fps)
        idx = range(nf) if not a.still else [nf // 2]
        for i in idx:
            u = i / max(nf - 1, 1)
            s = fn(u)
            # movers
            for n in [k for k in actors if info[k]["moving"]]:
                k_num = n[2:] if n.startswith("dc") else n[6:] if n.startswith("coupon") else None
                dz = 0.0
                if s["drop"] is not None and k_num:
                    k = int(k_num) - 1
                    # carriers arrive one by one from 160 mm above, in order
                    f = min(1.0, max(0.0, s["drop"] * 8 - k))
                    dz = 160.0 * (1 - ease(f))
                    actors[n].SetVisibility(bool(s["drop"] * 8 > k))
                elif k_num:
                    actors[n].SetVisibility(True)
                actors[n].SetPosition(s["tray_x"], 0, dz)
            # push rod from the tray's +x end to the arm flange
            if rod_actor is not None:
                pl.remove_actor(rod_actor)
            x0 = s["tray_x"] + tray_len / 2
            rod = pv.Cylinder(center=((x0 + xa) / 2, 0, z_rod), direction=(1, 0, 0), radius=6.0,
                              height=max(xa - x0, 1.0))
            rod_actor = pl.add_mesh(rod, color="#6c7a86", smooth_shading=True)
            # lid: rotate the closed lid about the hinge by -100 deg x lid fraction
            if lid_actor is not None:
                pl.remove_actor(lid_actor)
            lid = meshes["ll_lid_shut"].copy()
            if s["lid"] > 0:
                lid = lid.rotate_vector((1, 0, 0), -100.0 * s["lid"], point=hinge)
            lid_actor = pl.add_mesh(lid, color=M.COLORS["aluminum"], opacity=0.45, smooth_shading=True)
            # gate: the closed gate slides up out of the bore as it opens
            gate_actor.SetPosition(0, 0, 120.0 * s["gate"])
            gate_actor.SetVisibility(s["gate"] < 0.999)
            # plume from the crucible to the aperture opening
            if plume_actor is not None:
                pl.remove_actor(plume_actor)
                plume_actor = None
            if s["plume"]:
                h_ = za - z_cru
                cone = pv.Cone(center=(0, 0, z_cru + h_ / 2), direction=(0, 0, -1), height=h_,
                               radius=V["aperture_x"] / 2 * 1.15, resolution=48)
                plume_actor = pl.add_mesh(cone, color="#0072B2", opacity=0.28)
            # camera
            c0, c1, cu = s["cam"]
            A, B = cams[c0], cams[c1]
            pl.camera_position = [tuple(lerp(np.array(A["pos"]), np.array(B["pos"]), cu)),
                                  tuple(lerp(np.array(A["focal"]), np.array(B["focal"]), cu)), (0.0, 0.0, 1.0)]
            pl.camera.view_angle = 30.0
            pl.renderer.ResetCameraClippingRange()
            pl.render_window.Render()          # without this, screenshot() returned the previous frame's view
            img3 = pl.screenshot(return_img=True)
            frame = Image.new("RGB", (W, H), (255, 255, 255))
            frame.paste(Image.fromarray(img3[:, :, :3]), (0, TOP))
            inset = None
            if s["inset"] and s["inset"][0] == "bars":
                inset = thickness_inset(fe, s["k_active"])
            elif s["inset"] and s["inset"][0] == "wedge":
                inset = thickness_inset(fe, 8, wedge=(s["inset"][1], 0.5, 2.0))
            text_band(frame, title, parts_line, tag, inset, inset_left=True)
            if a.still:
                p = out / f"still_{si + 1}.png"
                frame.save(p)
                stills[si + 1] = str(p.relative_to(HERE))
            else:
                frame.save(frames / f"{fi:05d}.png")
                if i == nf // 2:
                    frame.save(out / f"still_{si + 1}.png")
            fi += 1
        log.append(dict(seg=si + 1, seconds=dur, title=title, parts=parts_line))
        print(f"segment {si + 1} done, {time.time() - t0:.0f} s", flush=True)
    meta = dict(model_commit=commit(), fps=fps, frames=fi, seconds=total, segments=log, tag=tag,
                fe_example_nm=fe, size=[W, H], built_utc=time.strftime("%Y-%m-%d %H:%M", time.gmtime()))
    (out / "clip.json").write_text(json.dumps(meta, indent=1) + "\n")
    if not a.still:
        mp4 = out / "evaporator_concept.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(frames / "%05d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", str(mp4)], check=True)
        print("wrote", mp4, f"{mp4.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
