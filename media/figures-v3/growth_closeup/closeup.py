#!/usr/bin/env python3
"""Close-up animation of one growth run, phase by phase, each phase beside the figure about it.

Left: a render of the growth cell's CAD model (design/growth/cad/model.py, cut away at the forest) and, for
the last phase, of the at-line indenter (design/mechanical/cad/model.py). Right: the figure for that phase,
drawing itself on the same clock as the render. Nine phases: coupon on the heater, heat-up, gas on, nucleation
and growth, height imaging, termination, cool-down, robot pickup, indentation.

    # once: tessellate the CAD into a mesh cache (about 2 min)
    CNT_VENDOR_CAD=off xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python closeup.py --cache-only
    # keyframes (one still per phase) to check before rendering every frame
    CNT_VENDOR_CAD=off xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python closeup.py --stills
    # every frame: one MP4 per phase and the joined MP4
    CNT_VENDOR_CAD=off xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python closeup.py --video

Numbers and where they come from are in DATA and in out/closeup.json; the forest is drawn 5 times taller
than its modeled height so that a 1.5 mm forest reads on a 20 mm coupon.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FIGS = HERE.parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(FIGS))
import style as S  # noqa: E402  (sets matplotlib to Agg and the fonts)
from sources import MAIN, SIM  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

W, H = 1920, 1080
TITLE_BAND = 175          # title: 64 px, up to two lines
TAG_BAND = 85             # tags: 48 px
LEFT_W = 1060             # render panel width
PANEL_H = H - TITLE_BAND - TAG_BAND
RIGHT_W = W - LEFT_W
FPS = 25
FOREST_X = 5.0            # forest height drawn 5x
CACHE = Path("/tmp/closeup_cache")
OUT = HERE / "out"
FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
FONT_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(px: int, bold: bool = False):
    return ImageFont.truetype(FONT_B if bold else FONT, px)


# ------------------------------------------------------------------------------------------------ data
def git_json(commit: str, path: str):
    return json.loads(S.git_show(commit, path))


def load_data() -> dict:
    """Every number the animation shows, read from its source at a pinned commit."""
    hu = git_json(SIM, "simulation/thermal-fea/out/cell/coarse/heatup_950_dt10.json")
    amp = hu["inputs"]["amplitude"]                     # heater set point ramp, K
    t_ramp = amp[1][0]
    t_set_c = hu["inputs"]["T_set_C"]
    heat = [(0.0, amp[0][1] - 273.15)] + [(r["t_s"], r["substrate"]["center"]) for r in hu["history"]]
    cd = git_json(SIM, "simulation/thermal-fea/out/cell/coarse/cooldown_950_ar_dt30.json")
    st = git_json(SIM, "simulation/thermal-fea/out/cell/coarse/h2ar60_950_bare.json")
    T0 = st["result"]["substrate"]["center"]            # coupon center at steady state, 950 C set point
    cool = [(0.0, T0)] + [(r["t_s"], r["substrate"]["center"]) for r in cd["history"]]
    tc, Tc = np.array(cool).T
    pick_T = 129.0                                      # integration README T1 (checked against the row below)
    i = int(np.argmax(Tc < pick_T))
    pick_t = tc[i - 1] + (pick_T - Tc[i - 1]) * (tc[i] - tc[i - 1]) / (Tc[i] - Tc[i - 1])
    # growth: the in-situ design's illustrative model, substrate 1 (design/in-situ/cad/animate.py SUBS[0])
    beta, tau, t0 = 8.0, 200.0, 30.0
    t_gas_off = 600.0
    h_end = beta * tau * (1 - math.exp(-(t_gas_off - t0) / tau))
    # residence (CFD summary, as figs/preheat_residence.py)
    res = {}
    for line in S.git_show(SIM, "simulation/cfd/tube/out/summary.md").decode().splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) > 5 and c[0] == "byuA" and c[3] == "medium, chart 0.5":
            res.setdefault(float(c[2]), []).append((float(c[1]), float(c[5].split()[0])))
    s8 = []
    in_s8 = False
    for line in S.git_show(MAIN, "design/growth/analysis/out/sizing.md").decode().splitlines():
        if line.startswith("## S8"):
            in_s8 = True
            continue
        if in_s8 and line.startswith("## "):
            break
        if in_s8 and line.startswith("|") and not line.startswith("|---") and "Minutes" not in line:
            c = [x.strip().strip("*") for x in line.strip().strip("|").split("|")]
            s8.append((c[0], float(c[1])))
    # minutes per run against the pick temperature (integration README, cross-check T1)
    import re
    t1 = [ln for ln in S.git_show(SIM, "simulation/integration/README.md").decode().splitlines()
          if ln.startswith("| T1 |")][0]
    m = re.search(r"against ([\d.]+) \(pick at (\d+) C\) to ([\d.]+) min \((\d+) C\); (\d+) min needs a pick at "
                  r"about (\d+) C", t1)
    run_min = {float(m.group(2)): float(m.group(1)), float(m.group(4)): float(m.group(3)),
               float(m.group(6)): float(m.group(5))}
    pick_T = float(m.group(6))
    return dict(
        run_min=run_min, t1_row=t1,
        t_ramp_s=t_ramp, t_set_c=t_set_c, heat=heat, coupon_steady_c=T0, offset_c=t_set_c - T0, cool=cool,
        pick_T_c=pick_T, pick_t_min=pick_t / 60.0, growth=dict(beta_um_s=beta, tau_s=tau, t0_s=t0),
        t_gas_off_s=t_gas_off, h_end_um=h_end, residence=res, s8=s8,
        sources=[
            dict(commit=SIM, path="simulation/thermal-fea/out/cell/coarse/heatup_950_dt10.json",
                 what="heater ramp and coupon center, 950 C set point, 60/40 H2/Ar"),
            dict(commit=SIM, path="simulation/thermal-fea/out/cell/coarse/h2ar60_950_bare.json",
                 what="coupon center at steady state, 950 C set point, 60/40 H2/Ar"),
            dict(commit=SIM, path="simulation/thermal-fea/out/cell/coarse/cooldown_950_ar_dt30.json",
                 what="coupon center after the heater turns off, Ar"),
            dict(commit=SIM, path="simulation/integration/README.md", what="T1: 45 min needs a pick at about 129 C"),
            dict(commit=MAIN, path="design/in-situ/cad/animate.py",
                 what="illustrative growth model, substrate 1: beta 8 um/s, tau 200 s, t0 30 s"),
            dict(commit=SIM, path="simulation/cfd/tube/out/summary.md", what="time within 25 K of the set point"),
            dict(commit=MAIN, path="design/growth/analysis/out/sizing.md", what="S8, minutes per run"),
            dict(commit=SIM, path="requirements/requirements.yaml", what="REQ-302, REQ-310, REQ-401"),
        ])


def height_um(D, t_s):
    g = D["growth"]
    te = min(t_s, D["t_gas_off_s"])
    if te <= g["t0_s"]:
        return 0.0
    return g["beta_um_s"] * g["tau_s"] * (1 - math.exp(-(te - g["t0_s"]) / g["tau_s"]))


def active_fraction(D, t_s):
    g = D["growth"]
    if t_s <= g["t0_s"]:
        return 1.0
    return math.exp(-(min(t_s, D["t_gas_off_s"]) - g["t0_s"]) / g["tau_s"])


def interp(series, t):
    a = np.array(series)
    return float(np.interp(t, a[:, 0], a[:, 1]))


def heater_c(D, t_s):
    """Heater thermocouple: the FEA's ramp (22 C to the set point in t_ramp), then the set point."""
    return D["heat"][0][1] + (D["t_set_c"] - D["heat"][0][1]) * min(1.0, t_s / D["t_ramp_s"])


# ------------------------------------------------------------------------------------------------ CAD cache
def load_module(path: Path, key: str):
    spec = importlib.util.spec_from_file_location(key, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[key] = mod
    spec.loader.exec_module(mod)
    return mod


CLIP_KEYS = ("cross", "adapter", "flange", "viewport", "top_", "hw_", "coil", "stand", "gate", "exhaust",
             "inlet", "seal", "preheat_tube")


def build_cache():
    import cadquery as cq
    import pyvista as pv
    CACHE.mkdir(parents=True, exist_ok=True)
    meta = {}
    t = time.time()
    gm = load_module(ROOT / "design/growth/cad/model.py", "growth_model")
    p = gm.Params()
    P = gm.build(p, envelopes=True, config="run")
    print(f"growth model {time.time() - t:.0f} s, {len(P)} parts")
    box = (-175, 175, -130, 360, -150, 140)
    for n, d in P.items():
        bb = d["shape"].val().BoundingBox()
        if bb.xmax < box[0] or bb.xmin > box[1] or bb.ymax < box[2] or bb.ymin > box[3] or bb.zmax < box[4] \
                or bb.zmin > box[5] or n in ("probe_envelope",):
            continue
        f = CACHE / f"g_{n}.stl"
        tol = 0.02 if n in ("substrate", "carrier", "forest", "heater_element", "heater_tc") else 0.08
        cq.exporters.export(d["shape"], str(f), tolerance=tol, angularTolerance=0.2)
        meta[f"g_{n}"] = dict(color=d.get("color") or "#888888", opacity=d.get("opacity", 1.0),
                              bom=d.get("bom"), material=d.get("material"))
    # the robot fork, as the growth model draws it in its 'load' configuration (fork_envelope)
    hy = p.carrier_wy / 2
    zc0 = p.z_platen
    fork = None
    for sg in (1, -1):
        x0, x1 = sorted((sg * p.tine_x0, sg * (p.tine_x0 + p.tine_w)))
        t_ = gm.box(x0, x1, -hy - 2, hy - 2, zc0 - p.tine_t, zc0)
        fork = t_ if fork is None else fork.fuse(t_)
    fork = fork.fuse(gm.box(-(p.tine_x0 + p.tine_w), p.tine_x0 + p.tine_w, -hy - 2 - 250, -hy - 2,
                            zc0 - p.tine_t, zc0))
    cq.exporters.export(fork, str(CACHE / "g_fork.stl"), tolerance=0.05, angularTolerance=0.2)
    meta["g_fork"] = dict(color="#59a14f", opacity=1.0, bom="robot fork (growth model's fork envelope)")
    params = dict(lift=p.lift, drop=p.drop, load_travel=gm.LOAD_TRAVEL, z_platen=p.z_platen,
                  carrier_t=p.carrier_t, sub_t=p.sub_t, forest_w=p.forest_w, forest_h=p.forest_h,
                  sub_w=p.sub_w)
    # at-line station
    t = time.time()
    sys.path.insert(0, str(ROOT / "design/mechanical/cad"))
    mm = load_module(ROOT / "design/mechanical/cad/model.py", "mech_model")
    mp = mm.Params()
    A = mm.build_atline(mp, "retracted")
    print(f"at-line station {time.time() - t:.0f} s")
    for n, d in A.items():
        if not isinstance(d, dict):
            continue
        bb = d["shape"].val().BoundingBox()
        if bb.xmin > 60 or bb.ymin > 130 or bb.zmax < -15 or bb.xmax < -300:
            continue
        f = CACHE / f"a_{n}.stl"
        tol = 0.01 if n in ("atline_punch", "forest_atline", "substrate_atline") else 0.06
        cq.exporters.export(d["shape"], str(f), tolerance=tol, angularTolerance=0.2)
        meta[f"a_{n}"] = dict(color=d.get("color") or "#888888", opacity=d.get("opacity", 1.0),
                              bom=d.get("bom"), material=d.get("material"), moves=d.get("moves"))
    params.update(atline_gap=mp.atline_gap, atline_squash=mp.atline_squash, punch_d=mp.punch_d,
                  pillar=mp.pillar, pillar_h=mp.pillar_h)
    for k in meta:
        m = pv.read(str(CACHE / f"{k}.stl"))
        m.save(str(CACHE / f"{k}.vtp"))
    (CACHE / "meta.json").write_text(json.dumps(dict(parts=meta, params=params), indent=1))
    print(f"cached {len(meta)} meshes in {CACHE}")


def load_cache():
    import pyvista as pv
    meta = json.loads((CACHE / "meta.json").read_text())
    meshes = {k: pv.read(str(CACHE / f"{k}.vtp")) for k in meta["parts"]}
    return meshes, meta["parts"], meta["params"]


# ------------------------------------------------------------------------------------------------ render
def glow(T_c: float, base: str) -> tuple:
    """Color of a hot part: its own color below 450 C, then dark red to orange to yellow-orange at 1000 C."""
    def rgb(h):
        h = h.lstrip("#")
        return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    stops = [(450, rgb(base)), (600, rgb("#9c1c00")), (800, rgb("#ff5a00")), (1000, rgb("#ffb347"))]
    if T_c <= stops[0][0]:
        return tuple(stops[0][1])
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if T_c <= t1:
            f = (T_c - t0) / (t1 - t0)
            return tuple(c0 + f * (c1 - c0))
    return tuple(stops[-1][1])


class Scene:
    """One PyVista plotter for a phase: static parts once, moving parts updated per frame."""

    def __init__(self, meshes, meta, prm, which: str, size=(LEFT_W, PANEL_H)):
        import pyvista as pv
        self.pv = pv
        self.meshes, self.meta, self.prm, self.which = meshes, meta, prm, which
        pl = pv.Plotter(off_screen=True, window_size=size)
        pl.set_background("white")
        pl.enable_anti_aliasing("ssaa")
        self.pl = pl
        self.actors = {}
        if which == "cell":
            for k, m in meshes.items():
                if not k.startswith("g_") or k in ("g_forest", "g_fork", "g_carrier", "g_substrate",
                                                   "g_heater_body", "g_heater_element", "g_camera_envelope"):
                    continue
                name = k[2:]
                if any(s in name for s in CLIP_KEYS):
                    m = m.clip(normal=(0, -1, 0), origin=(0, -0.5, 0), invert=True)
                    if m.n_points == 0:
                        continue
                d = meta[k]
                pl.add_mesh(m, color=d["color"], opacity=d["opacity"], smooth_shading=True,
                            split_sharp_edges=True)
            # the heater body, whole, colored by its temperature each frame (its thermocouple is inside it)
            self.actors["heater"] = pl.add_mesh(meshes["g_heater_body"], color=meta["g_heater_body"]["color"],
                                                smooth_shading=True, split_sharp_edges=True)
            self.actors["element"] = pl.add_mesh(meshes["g_heater_element"], color="#b0b0b0")
            cam = meshes["g_camera_envelope"]
            self.actors["camera"] = pl.add_mesh(cam, color="#3d3d3d", smooth_shading=True)
            self.base = {k: meshes[k].copy() for k in ("g_carrier", "g_substrate", "g_fork")}
            self.actors["carrier"] = pl.add_mesh(self.base["g_carrier"], color="#dfeff6", opacity=0.55,
                                                 smooth_shading=True, name="carrier")
            self.actors["substrate"] = pl.add_mesh(self.base["g_substrate"], color="#4a5a9a", name="substrate")
        else:
            self.moving = []
            for k, m in meshes.items():
                if not k.startswith("a_"):
                    continue
                d = meta[k]
                if k in ("a_forest_atline",):
                    continue
                a = pl.add_mesh(m, color=d["color"], opacity=d["opacity"], smooth_shading=True,
                                split_sharp_edges=True)
                if d.get("moves") == "atline":
                    self.moving.append((a, np.array(a.position)))
            self.forest0 = meshes["a_forest_atline"]

    def camera(self, pos, focal, up=(0, 0, 1), view_angle=30.0):
        self.pl.camera_position = [pos, focal, up]
        self.pl.camera.view_angle = view_angle

    # ---- cell state
    def set_cell(self, heater_T, coupon_T, forest_um, nucleation, carrier_dy=0.0, carrier_dz=0.0,
                 fork=None, gas=None, beam=None):
        pv, pl = self.pv, self.pl
        self.actors["heater"].prop.color = glow(heater_T, "#f4f1ea")
        self.actors["element"].prop.color = glow(heater_T + 30, "#b0b0b0")
        off = np.array([0.0, carrier_dy, carrier_dz])
        car = self.base["g_carrier"].translate(off, inplace=False)
        sub = self.base["g_substrate"].translate(off, inplace=False)
        pl.add_mesh(car, color="#dfeff6", opacity=0.55, smooth_shading=True, name="carrier")
        pl.add_mesh(sub, color=glow(coupon_T, "#4a5a9a"), name="substrate")
        z0 = self.prm["z_platen"] + self.prm["carrier_t"] + self.prm["sub_t"]
        hw = self.prm["forest_w"] / 2
        h = max(0.04, FOREST_X * forest_um / 1000.0)
        dark = np.array([0.11, 0.11, 0.11])
        cat = np.array([0.36, 0.40, 0.55])
        col = tuple(cat + (dark - cat) * min(1.0, nucleation))
        if forest_um > 0 or nucleation > 0:
            fo = pv.Box(bounds=(-hw, hw, 4 - hw, 4 + hw, z0, z0 + h)).translate(off, inplace=False)
            pl.add_mesh(fo, color=col, smooth_shading=False, name="forest")
        else:
            pl.remove_actor("forest")
        if fork is not None:
            pl.add_mesh(self.base["g_fork"].translate(fork, inplace=False), color="#59a14f",
                        smooth_shading=True, name="fork")
        else:
            pl.remove_actor("fork")
        if gas is not None and len(gas[0]):
            pts, color = gas
            n = len(pts)
            tail = pts - np.array([4.5, 0.0, 0.0])
            verts = np.vstack([tail, pts])
            lines = np.hstack([[2, i, i + n] for i in range(n)])
            pl.add_mesh(pv.PolyData(verts, lines=lines), color=color, line_width=7, render_lines_as_tubes=True,
                        name="gas")
        else:
            pl.remove_actor("gas")
        if beam is not None:
            pl.add_mesh(pv.Box(bounds=beam), color="#56B4E9", opacity=0.40, name="beam")
        else:
            pl.remove_actor("beam")

    # ---- at-line state
    def set_atline(self, punch_dz, squash):
        pv, pl = self.pv, self.pl
        for a, p0 in self.moving:
            a.position = tuple(p0 + np.array([0.0, 0.0, punch_dz]))
        b = list(self.forest0.bounds)
        b[5] = b[5] - squash
        pl.add_mesh(pv.Box(bounds=b), color="#1d1d1d", name="pillar")
        # folds: the forest buckles from its base as it is squashed (drawn as lighter bands)
        n = int(squash / 0.12)
        for i in range(6):
            nm = f"fold{i}"
            if i < n:
                z = b[4] + 0.1 + i * 0.13
                pl.add_mesh(pv.Box(bounds=(b[0] - 0.03, b[1] + 0.03, b[2] - 0.03, b[3] + 0.03, z, z + 0.04)),
                            color="#6b6b6b", name=nm)
            else:
                pl.remove_actor(nm)

    def project(self, xyz):
        """World point to pixel (x right, y down) in this panel, from the camera's own projection."""
        w, h = self.pl.window_size
        m = self.pl.camera.GetCompositeProjectionTransformMatrix(w / h, -1, 1)
        v = [sum(m.GetElement(i, j) * c for j, c in enumerate((*xyz, 1.0))) for i in range(4)]
        x, y = v[0] / v[3], v[1] / v[3]
        return (x + 1) / 2 * w, (1 - (y + 1) / 2) * h

    def shot(self):
        self.pl.render()  # without this, screenshot() returns the first frame's view again
        return self.pl.screenshot(return_img=True)

    def close(self):
        self.pl.close()


def gas_points(t_anim: float, n: int, rng_seed: int, tube_x=-32.0, exit_x=104.0, forest_top=-8.0,
               speed=55.0, r_tube=9.5):
    """Illustrative gas parcels: out of the preheat tube, over the coupon, to the exhaust (not the CFD field)."""
    rng = np.random.default_rng(rng_seed)
    phase = rng.uniform(0, 1, n)
    a = rng.uniform(0, 2 * np.pi, n)
    r = np.sqrt(rng.uniform(0, 1, n))
    start = tube_x - 30.0
    span = exit_x - start
    x = start + ((t_anim * speed / span + phase) % 1.0) * span
    grow = 1 + np.clip((x - tube_x) / 45.0, 0, 1.2)
    y = np.abs(r * np.cos(a)) * r_tube * grow + 0.8
    z = r * np.sin(a) * r_tube * grow * 0.8
    over = np.abs(x) < 24
    z = np.where(over, np.maximum(z, forest_top + 1.0 + (z + r_tube) * 0.25), z)
    return np.c_[x, y, z]


# ------------------------------------------------------------------------------------------------ plots
class Panel:
    """The right-hand figure for a phase, at its display size (860 x 820 px), with 48 px text."""

    def __init__(self):
        self.fig = plt.figure(figsize=(RIGHT_W / S.DPI, PANEL_H / S.DPI), dpi=S.DPI)
        self.ax = self.fig.add_axes([0.25, 0.20, 0.68, 0.70])
        S.style_axes(self.ax)

    def image(self):
        self.fig.canvas.draw()
        return np.asarray(self.fig.canvas.buffer_rgba())[:, :, :3].copy()

    def close(self):
        plt.close(self.fig)


def text_px(ax, x, y, s, **kw):
    kw.setdefault("fontsize", S.TEXT)
    return ax.text(x, y, s, **kw)


# ------------------------------------------------------------------------------------------------ phases
def indent_title():
    """Title from the indentation figure's recount (figs/indent_lu2012.py writes out/indent_lu2012.json)."""
    f = FIGS / "out" / "indent_lu2012.json"
    if not f.exists():
        return "At-line test: the alumina punch squashes the forest while the load cell reads the force"
    n = json.loads(f.read_text())["numbers"]
    lo, _, hi = n["published_plateau_MPa"]
    return (f"At-line test: the punch squashes the forest; the model predicts {n['model_G_x1_at_0p10_MPa']:.2f} MPa, "
            f"Lu 2012 measured {lo:.2f} to {hi:.2f}")


def phases(D):
    """Each phase: name, seconds on screen, title, the tags of its two panels, and its state function."""
    g = D["growth"]
    h_end_mm = D["h_end_um"] / 1000
    t_ramp_min = D["t_ramp_s"] / 60
    return [
        dict(key="1_coupon", secs=6.0,
             title="A 20 mm silicon coupon, coated with catalyst, sits on a quartz carrier over the heater",
             tag_left="RENDER of the growth cell CAD, cut away", tag_right=None),
        dict(key="2_heatup", secs=9.0,
             title=f"Heat-up: the heater reaches {D['t_set_c']:.0f} °C in {t_ramp_min:.1f} min; "
                   f"the coupon settles {D['offset_c']:.0f} °C cooler",
             tag_left="RENDER, CAD cut away", tag_right="SIMULATED, thermal FEA"),
        dict(key="3_gas", secs=7.0,
             title="Gas on: at 1200 sccm the gas spends 0.66 s near 750 °C in the preheater, short of 1 s",
             tag_left="RENDER; gas parcels illustrative", tag_right="SIMULATED, CFD run 2"),
        dict(key="4_growth", secs=10.0,
             title="Growth: nanotubes start on the catalyst and the forest rises about 1 mm in 4 min",
             tag_left="RENDER; height drawn ×5", tag_right="SIMULATED, illustrative model"),
        dict(key="5_imaging", secs=8.0,
             title="The side camera reads the forest's height from its silhouette; REQ-401 asks for 2 µm",
             tag_left="RENDER; height drawn ×5", tag_right="SIMULATED, illustrative model"),
        dict(key="6_termination", secs=7.0,
             title=f"Growth slows as catalyst particles die; the gas goes off at 10 min, at {h_end_mm:.2f} mm",
             tag_left="RENDER; height drawn ×5", tag_right="SIMULATED, illustrative model"),
        dict(key="7_cooldown", secs=9.0,
             title=f"Cool-down in argon: the coupon falls to {D['pick_T_c']:.0f} °C in "
                   f"{D['pick_t_min']:.1f} min, when the robot may pick it",
             tag_left="RENDER, CAD cut away", tag_right="SIMULATED, thermal FEA"),
        dict(key="8_pickup", secs=9.0,
             title=f"The robot's fork lifts the carrier out; picking at {D['pick_T_c']:.0f} °C keeps a run "
                   f"to {D['run_min'][D['pick_T_c']]:.0f} min",
             tag_left="RENDER; front of cell cut away", tag_right="SIMULATED, FEA plus sizing S8"),
        dict(key="9_indent", secs=10.0,
             title=indent_title(),
             tag_left="RENDER of the at-line station CAD", tag_right="SIMULATED vs. Lu 2012 data"),
    ]


# ------------------------------------------------------------------------------------------------ per-phase state
def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return tuple(np.array(a) + (np.array(b) - np.array(a)) * u)


CAM_WIDE = ((165, -335, 150), (-15, 10, -8))
CAM_CLOSE = ((30, -64, 22), (-2, 3, -13))
CAM_GAS = ((-6, -105, 34), (-10, 6, -6))
CAM_GROW = ((26, -52, 16), (0, 3, -8))
CAM_IMAGE = ((150, -170, 120), (0, 60, -5))
CAM_PICK = ((150, -300, 115), (0, -85, -10))


def state(ph, u, D, prm):
    """Everything that changes in a phase, at fraction u of the phase."""
    k = ph["key"]
    T_set, T_cpl = D["t_set_c"], D["coupon_steady_c"]
    s = dict(heater_T=22.0, coupon_T=22.0, forest_um=0.0, nucleation=0.0, gas=None, carrier_dy=0.0,
             carrier_dz=0.0, fork=None, beam=None, t=0.0, cam=CAM_CLOSE, labels=[], inset=None)
    if k == "1_coupon":
        s["cam"] = lerp(CAM_WIDE[0], CAM_CLOSE[0], smooth(u)), lerp(CAM_WIDE[1], CAM_CLOSE[1], smooth(u))
        s["labels"] = [("HeatWave 1 in. heater", (9.0, -9.0, -15.5), (1030, 600), "right"),
                       ("thermocouple inside it", (-9.0, -9.0, -16.5), (40, 640), "left"),
                       ("quartz carrier", (21, -15, -10.4), (1030, 120), "right"),
                       ("Si coupon, catalyst", (-9, 12, -9.9), (40, 120), "left")]
    elif k == "2_heatup":
        t = 720.0 * u
        s.update(t=t, heater_T=heater_c(D, t), coupon_T=interp(D["heat"], t))
        s["labels"] = [(f"heater {s['heater_T']:.0f} °C", (9.0, -9.0, -15.5), (1030, 600), "right"),
                       (f"coupon {s['coupon_T']:.0f} °C", (-9, 12, -9.9), (40, 120), "left")]
    elif k in ("3_gas", "4_growth", "5_imaging", "6_termination"):
        s.update(heater_T=T_set, coupon_T=T_cpl)
        if k == "3_gas":
            s["t"] = 0.0
            s["cam"] = lerp(CAM_CLOSE[0], CAM_GAS[0], smooth(u * 1.5)), lerp(CAM_CLOSE[1], CAM_GAS[1], smooth(u * 1.5))
            s["gas"] = (u * ph["secs"], S.EMPH)
            s["labels"] = [("from the preheater", (-40, 2, 12.5), (40, 40), "left"),
                           ("C₂H₄ + H₂ from Alicat MFCs", (-28, 0, -2), (40, 690), "left"),
                           ("to the pump", (104, 10, 20), (1030, 120), "right")]
        elif k == "4_growth":
            t = 300.0 * u
            s.update(t=t, forest_um=height_um(D, t), nucleation=min(1.0, t / D["growth"]["t0_s"]))
            s["cam"] = lerp(CAM_GAS[0], CAM_GROW[0], smooth(u * 2)), lerp(CAM_GAS[1], CAM_GROW[1], smooth(u * 2))
            s["gas"] = (ph["secs"] * (1 + u), S.EMPH)
            s["inset"] = t
            s["labels"] = [("forest, height ×5", (8, 10, -9.9 + FOREST_X * s["forest_um"] / 1000), (1030, 690),
                            "right")]
        elif k == "5_imaging":
            t = 300.0 + 180.0 * u
            s.update(t=t, forest_um=height_um(D, t), nucleation=1.0)
            s["cam"] = lerp(CAM_GROW[0], CAM_IMAGE[0], smooth(u * 2.5)), lerp(CAM_GROW[1], CAM_IMAGE[1], smooth(u * 2.5))
            s["gas"] = (ph["secs"] * (2 + u), S.EMPH)
            z0 = prm["z_platen"] + prm["carrier_t"] + prm["sub_t"]
            s["beam"] = (-7.1, 7.1, 12.0, 109.0, z0 - 1.0, z0 + 9.7)
            s["labels"] = [("Alvium camera", (0, 250, 35), (1030, 120), "right"),
                           ("0.5× telecentric lens", (0, 170, 30), (1030, 200), "right"),
                           ("viewport", (-25, 111, -25), (40, 690), "left")]
        else:
            t = 480.0 + 240.0 * u
            s.update(t=t, forest_um=height_um(D, t), nucleation=1.0)
            s["cam"] = CAM_GROW
            if t < D["t_gas_off_s"]:
                s["gas"] = (ph["secs"] * (3 + u), S.EMPH)
            s["inset"] = t
            s["labels"] = [("C₂H₄ off at 10 min" if t >= D["t_gas_off_s"] else "C₂H₄ on, 700 sccm",
                            None, (40, 690), "left")]
    elif k == "7_cooldown":
        tmin = 20.0 * u
        Tc = interp(D["cool"], tmin * 60)
        s.update(t=tmin, heater_T=Tc + D["offset_c"] * max(0.0, (Tc - 22) / (T_cpl - 22)), coupon_T=Tc,
                 forest_um=D["h_end_um"], nucleation=1.0)
        s["gas"] = (u * ph["secs"], S.GRAY)
        s["cam"] = CAM_CLOSE
        s["labels"] = [(f"coupon {Tc:.0f} °C", (-9, 12, -9.9), (40, 120), "left"),
                       ("argon purge, heater off", None, (40, 690), "left")]
    elif k == "8_pickup":
        s.update(heater_T=D["pick_T_c"] + 40, coupon_T=D["pick_T_c"], forest_um=D["h_end_um"], nucleation=1.0)
        L, lift, drop = min(prm["load_travel"], 160.0), prm["lift"], prm["drop"]
        # empty fork in under the carrier (u 0 to 0.35), up to touch (to 0.45), lift (to 0.55), out (to 1)
        if u < 0.35:
            fy, fz, cy, cz = -L * (1 - smooth(u / 0.35)), -drop, 0.0, 0.0
        elif u < 0.45:
            fy, fz, cy, cz = 0.0, -drop * (1 - smooth((u - 0.35) / 0.1)), 0.0, 0.0
        elif u < 0.55:
            z = lift * smooth((u - 0.45) / 0.1)
            fy, fz, cy, cz = 0.0, z, 0.0, z
        else:
            y = -L * smooth((u - 0.55) / 0.45)
            fy, fz, cy, cz = y, lift, y, lift
        s.update(fork=(0.0, fy, fz), carrier_dy=cy, carrier_dz=cz)
        s["cam"] = lerp(CAM_CLOSE[0], CAM_PICK[0], smooth(u * 3)), lerp(CAM_CLOSE[1], CAM_PICK[1], smooth(u * 3))
        s["labels"] = [("robot fork", (0, -60 + fy * 0.5, prm["z_platen"] + fz - 3), (40, 690), "left")]
    elif k == "9_indent":
        gap, sq = prm["atline_gap"], prm["atline_squash"]
        if u < 0.4:
            dz, squash = -gap * smooth(u / 0.4), 0.0
        elif u < 0.8:
            squash = sq * smooth((u - 0.4) / 0.4)
            dz = -gap - squash
        else:
            squash = sq
            dz = -gap - sq
        s.update(punch_dz=dz, squash=squash, t=squash)
        f = smooth(u / 0.45)
        s["cam"] = lerp(ATLINE_CAM[0], ATLINE_NEAR[0], f), lerp(ATLINE_CAM[1], ATLINE_NEAR[1], f)
        s["labels"] = [("MTS25 stage", (-66, 30, 185), (40, 40), "left"),
                       ("PAS005 piezo", (-87.5, -32, 140 + dz), (1030, 120), "right"),
                       ("GSO-100 load cell", (-80, -20, 83 + dz), (1030, 420), "right"),
                       ("alumina punch", (-86.5, -37.5, 64 + dz), (1030, 560), "right"),
                       ("forest", (-86.8, -37.5, 60.0 - squash / 2), (1030, 680), "right"),
                       ("laser sensor", (-160, -37, 150), (40, 560), "left")]
    return s


ATLINE_CAM = ((60, -300, 230), (-100, -30, 130))
ATLINE_NEAR = ((-78, -60, 67), (-87.5, -37.5, 60.6))


def draw_inset(img: Image.Image, D, t_s: float, box=(24, 24, 344, 344)):
    """Magnified schematic: catalyst particles on the coupon, nanotubes growing from them; a dead particle's tube
    stops lengthening and is lifted off it by the rest of the forest (tube lengths follow the growth model)."""
    sc = 2
    x0, y0, x1, y1 = box
    w, h = (x1 - x0) * sc, (y1 - y0) * sc
    im = Image.new("RGBA", (w, h), (255, 255, 255, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, w - 1, h - 1), fill=(255, 255, 255, 255), outline=(140, 140, 140, 255), width=6)
    base = int(h * 0.80)
    d.rectangle((0, base, w, h), fill=(150, 160, 190, 255))
    n = 11
    g = D["growth"]
    q = (np.arange(n) + 0.5) / n
    life = -g["tau_s"] * np.log(1 - q)
    life = life[np.array([3, 8, 0, 6, 10, 2, 5, 9, 1, 7, 4])]
    scale = (base - h * 0.14) / max(1.0, D["h_end_um"] * 1.15)
    Ht = height_um(D, t_s)
    xs = np.linspace(w * 0.16, w * 0.84, n)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).ellipse((6, 6, w - 7, h - 7), fill=255)
    for i, x in enumerate(xs):
        dead = t_s > g["t0_s"] + life[i]
        if t_s > g["t0_s"] * 0.3:
            r = 9 * sc
            d.ellipse((x - r, base - r, x + r, base + r), fill=(170, 170, 170, 255) if dead else (60, 40, 30, 255))
        if Ht > 0:
            t_death = g["t0_s"] + life[i]
            gap = (Ht - height_um(D, t_death)) * scale if dead else 0.0
            top = base - Ht * scale
            bot = base - gap - 8 * sc
            if bot - top > 2:
                yy = np.linspace(top, bot, 40)
                xx = x + 7 * sc * np.sin(yy / (18 * sc) + i)
                d.line(list(zip(xx, yy)), fill=(30, 30, 30, 255), width=4 * sc, joint="curve")
    im.putalpha(Image.composite(im.getchannel("A"), Image.new("L", (w, h), 0), mask))
    im = im.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    img.paste(im, (x0, y0), im)
    ImageDraw.Draw(img).ellipse(box, outline=(140, 140, 140), width=3)
    return img


# ------------------------------------------------------------------------------------------------ figures
class Figure:
    """Right-hand figure of a phase; draw(t) updates it to sim time t (the render's clock)."""

    def __init__(self, ph, D, extra):
        self.ph, self.D, self.extra = ph, D, extra
        self.p = Panel()
        ax = self.p.ax
        k = ph["key"]
        self.k = k
        if k == "2_heatup":
            a = np.array(D["heat"])
            self.tt = np.linspace(0, 720, 145)
            self.hh = np.array([heater_c(D, t) for t in self.tt])
            self.cc = np.interp(self.tt, a[:, 0], a[:, 1])
            ax.set_xlim(0, 12)
            ax.set_ylim(0, 1050)
            ax.set_xticks([0, 4, 8, 12])
            ax.set_yticks([0, 500, 1000])
            ax.set_xlabel("time (min)")
            ax.set_ylabel("temperature (°C)")
            (self.l1,) = ax.plot([], [], color=S.GRAY, lw=S.LW)
            (self.l2,) = ax.plot([], [], color=S.EMPH, lw=S.LW)
            self.t1 = ax.text(0, 0, "", color=S.GRAY, fontsize=S.TEXT, ha="right", va="bottom")
            self.t2 = ax.text(0, 0, "", color=S.EMPH, fontsize=S.TEXT, ha="right", va="top")
        elif k == "3_gas":
            r = sorted(D["residence"][750.0])
            q = np.array([x[0] for x in r])
            w = np.array([x[1] for x in r])
            qq = np.linspace(q.min(), q.max(), 200)
            ww = 1.0 / np.interp(qq, q, 1.0 / w)
            ax.set_xlim(150, 1300)
            ax.set_ylim(0, 5.2)
            ax.plot(qq, ww, color=S.EMPH, lw=S.LW)
            ax.plot(q, w, "o", color=S.EMPH, ms=14)
            S.ref_line(ax, 1.0, "", axis="y")
            ax.text(160, 0.88, "REQ-302: 1 s", ha="left", va="top", fontsize=S.TEXT, color=S.DARK)
            w12 = dict(zip(q, w))[1200.0]
            ax.plot([1200], [w12], "o", ms=30, mfc="none", mec=S.EMPH, mew=4)
            ax.text(1180, 2.3, f"{w12:.2f} s at\n1200 sccm", ha="right", va="bottom", fontsize=S.TEXT,
                    color=S.EMPH)
            ax.set_xticks([200, 600, 1000])
            ax.set_yticks([0, 1, 2, 3, 4, 5])
            ax.set_xlabel("gas flow (sccm)")
            ax.set_ylabel("time near 750 °C (s)")
        elif k in ("4_growth", "5_imaging", "6_termination"):
            self.tt = np.linspace(0, 720, 721)
            self.hh = np.array([height_um(D, t) / 1000 for t in self.tt])
            ax.set_xlim(0, 12)
            ax.set_ylim(0, 1.75)
            ax.set_xticks([0, 4, 8, 12])
            ax.set_yticks([0, 0.5, 1.0, 1.5])
            ax.set_xlabel("growth time (min)")
            ax.set_ylabel("forest height (mm)")
            if k == "6_termination":
                g = D["growth"]
                tl = np.linspace(g["t0_s"], g["t0_s"] + 1400.0 / g["beta_um_s"], 50)
                ax.plot(tl / 60, g["beta_um_s"] * (tl - g["t0_s"]) / 1000, color=S.GRAY, lw=S.LW_REF,
                        ls=(0, (6, 4)))
                ax.text(3.6, 1.50, "starting rate", color=S.GRAY, fontsize=S.TEXT, ha="left", va="bottom")
                self.off = ax.axvline(D["t_gas_off_s"] / 60, color=S.DARK, lw=S.LW_REF, ls=(0, (6, 4)))
                self.off_t = ax.text(D["t_gas_off_s"] / 60 - 0.2, 0.25, "gas off", fontsize=S.TEXT,
                                     color=S.DARK, ha="right")
                self.off.set_visible(False)
                self.off_t.set_visible(False)
            (self.l1,) = ax.plot([], [], color=S.EMPH, lw=S.LW)
            (self.dots,) = ax.plot([], [], "o", color=S.EMPH, ms=10, mfc="white", mew=3)
            self.t1 = ax.text(0, 0, "", color=S.EMPH, fontsize=S.TEXT, ha="left", va="bottom")
        elif k == "7_cooldown":
            a = np.array(D["cool"])
            self.tt = np.linspace(0, 20, 201)
            self.cc = np.interp(self.tt * 60, a[:, 0], a[:, 1])
            ax.set_xlim(0, 20)
            ax.set_ylim(0, 850)
            ax.set_xticks([0, 5, 10, 15, 20])
            ax.set_yticks([0, 400, 800])
            ax.set_xlabel("time after heater off (min)")
            ax.set_ylabel("coupon (°C)")
            S.ref_line(ax, D["pick_T_c"], "", axis="y")
            ax.text(0.4, D["pick_T_c"] - 25, f"pick at {D['pick_T_c']:.0f} °C", ha="left", va="top",
                    fontsize=S.TEXT, color=S.DARK)
            (self.l1,) = ax.plot([], [], color=S.EMPH, lw=S.LW)
            (self.pt,) = ax.plot([], [], "o", ms=24, color=S.EMPH)
            self.t1 = ax.text(0, 0, "", color=S.EMPH, fontsize=S.TEXT, ha="left", va="top")
        elif k == "8_pickup":
            rm = sorted(D["run_min"].items())
            x = np.array([a for a, _ in rm])
            y = np.array([b for _, b in rm])
            ax.set_xlim(30, 150)
            ax.set_ylim(0, 85)
            ax.plot(x, y, color=S.LIGHT, lw=S.LW)
            ax.plot(x, y, "o", color=S.GRAY, ms=18)
            pk = D["pick_T_c"]
            ax.plot([pk], [D["run_min"][pk]], "o", color=S.EMPH, ms=26)
            S.ref_line(ax, 45.0, "", axis="y")
            ax.text(32, 42, "REQ-310: 45 min", ha="left", va="top", fontsize=S.TEXT, color=S.DARK)
            for a, b in rm:
                if a != pk:
                    ax.text(a + 5, b + 2, f"{b:.0f} min", fontsize=S.TEXT, color=S.GRAY, ha="left", va="bottom")
            ax.set_xticks([50, 100, 150])
            ax.set_yticks([0, 20, 40, 60, 80])
            ax.set_xlabel("pick temperature (°C)")
            ax.set_ylabel("minutes per run")
        elif k == "9_indent":
            c = extra.get("indent")
            ax.set_xlabel("depth / punch diameter")
            ax.set_ylabel("pressure (MPa)")
            ax.set_ylim(0, 0.8)
            ax.set_yticks([0, 0.4, 0.8])
            if c is not None:
                self.dd, self.pp = c
                ax.set_xlim(0, float(self.dd.max()) * 1.05)
                ax.axhspan(0.50, 0.60, color=S.FAINT, zorder=0)
                ax.text(float(self.dd.max()) * 1.03, 0.47, "Lu 2012:\n0.50 to 0.60", fontsize=S.TEXT, color=S.DARK,
                        ha="right", va="top")
            (self.l1,) = ax.plot([], [], color=S.EMPH, lw=S.LW)

    def draw(self, s):
        k = self.k
        if k == "2_heatup":
            m = self.tt <= s["t"] + 1e-6
            self.l1.set_data(self.tt[m] / 60, self.hh[m])
            self.l2.set_data(self.tt[m] / 60, self.cc[m])
            x = s["t"] / 60
            self.t1.set_position((max(x, 4.0) - 0.3, s["heater_T"] + 60))
            self.t1.set_text("heater")
            self.t2.set_position((max(x, 4.0) + (0.3 if x < 7.5 else -0.3), s["coupon_T"] - 120))
            self.t2.set_ha("left" if x < 7.5 else "right")
            self.t2.set_text("coupon")
        elif k in ("4_growth", "5_imaging", "6_termination"):
            m = self.tt <= s["t"] + 1e-6
            self.l1.set_data(self.tt[m] / 60, self.hh[m])
            if k == "5_imaging":
                ts = np.arange(300, s["t"] + 1e-6, 10.0)
                self.dots.set_data(ts / 60, [height_um(self.D, t) / 1000 for t in ts])
            h = height_um(self.D, s["t"]) / 1000
            if k == "6_termination":
                self.t1.set_position((5.7, 1.20))
                self.t1.set_va("top")
            else:
                self.t1.set_position((min(s["t"] / 60, 7.2) + 0.25, min(h, 1.45) + 0.06))
            self.t1.set_text(f"{h:.2f} mm")
            if k == "6_termination" and s["t"] >= self.D["t_gas_off_s"]:
                self.off.set_visible(True)
                self.off_t.set_visible(True)
        elif k == "7_cooldown":
            m = self.tt <= s["t"] + 1e-6
            self.l1.set_data(self.tt[m], self.cc[m])
            if s["t"] >= self.D["pick_t_min"]:
                self.pt.set_data([self.D["pick_t_min"]], [self.D["pick_T_c"]])
                self.t1.set_position((self.D["pick_t_min"] - 2.0, self.D["pick_T_c"] - 25))
                self.t1.set_text(f"{self.D['pick_t_min']:.1f} min")
        elif k == "9_indent" and hasattr(self, "dd"):
            frac = s["t"] / max(1e-9, self.extra["squash_max"])
            n = int(round(frac * (len(self.dd) - 1)))
            self.l1.set_data(self.dd[: n + 1], self.pp[: n + 1])
        return self.p.image()

    def close(self):
        self.p.close()


# ------------------------------------------------------------------------------------------------ compose
def compose(ph, render, panel, s, D, scene=None):
    img = Image.new("RGB", (W, H), "white")
    if panel is None:
        r = Image.fromarray(render).resize((W, PANEL_H), Image.LANCZOS) if render.shape[1] != W else \
            Image.fromarray(render)
        img.paste(r, (0, TITLE_BAND))
    else:
        img.paste(Image.fromarray(render), (0, TITLE_BAND))
        img.paste(Image.fromarray(panel), (LEFT_W, TITLE_BAND))
    d = ImageDraw.Draw(img)
    f64, f48 = font(64), font(48)
    words = ph["title"].split()
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if d.textlength(trial, font=f64) > W - 80:
            lines.append(cur)
            cur = w_
        else:
            cur = trial
    lines.append(cur)
    for i, ln in enumerate(lines):
        d.text((40, 22 + i * 76), ln, font=f64, fill=S.INK)
    d.text((40, H - 70), ph["tag_left"], font=f48, fill=S.GRAY)
    if ph.get("tag_right"):
        d.text((LEFT_W + 40, H - 70), ph["tag_right"], font=f48, fill=S.GRAY)
    if s.get("inset") is not None:
        sub = img.crop((0, TITLE_BAND, LEFT_W, TITLE_BAND + PANEL_H))
        draw_inset(sub, D, s["inset"], box=(30, 30, 360, 360))
        dd = ImageDraw.Draw(sub)
        cw = dd.textlength("magnified sketch", font=f48)
        dd.rectangle((24, 364, 36 + cw, 424), fill=(255, 255, 255))
        dd.text((30, 368), "magnified sketch", font=f48, fill=S.DARK)
        img.paste(sub, (0, TITLE_BAND))
    if scene is not None:
        # leaders first (from the box center, so the box hides the part under it), then boxes and text on top:
        # a leader never crosses its own label
        boxes = []
        for txt, xyz, (lx, ly), side in s["labels"]:
            tw = d.textlength(txt, font=f48)
            pw = scene.pl.window_size[0]
            x0 = pw - 30 - tw if side == "right" else lx
            y0 = TITLE_BAND + ly
            if xyz is not None:  # None: a status box with no leader
                ax_, ay_ = scene.project(xyz)
                if not (0 <= ax_ <= scene.pl.window_size[0] and 0 <= ay_ <= scene.pl.window_size[1]):
                    continue
                d.line((x0 + tw / 2, y0 + 26, ax_, TITLE_BAND + ay_), fill=S.DARK, width=3)
                d.ellipse((ax_ - 6, TITLE_BAND + ay_ - 6, ax_ + 6, TITLE_BAND + ay_ + 6), fill=S.DARK)
            boxes.append((txt, x0, y0, tw))
        for txt, x0, y0, tw in boxes:
            d.rectangle((x0 - 6, y0 - 4, x0 + tw + 6, y0 + 56), fill=(255, 255, 255))
            d.text((x0, y0), txt, font=f48, fill=S.INK)
    return img


def run_phase(ph, D, extra, frames, out_mp4=None, stills=None):
    meshes, meta, prm = load_cache()
    cell = ph["key"] != "9_indent"
    full = ph.get("tag_right") is None
    size = (W, PANEL_H) if full else (LEFT_W, PANEL_H)
    sc = Scene(meshes, meta, prm, "cell" if cell else "atline", size=size)
    fig = None if full else Figure(ph, D, extra)
    writer = None
    if out_mp4:
        import imageio.v2 as imageio
        writer = imageio.get_writer(out_mp4, fps=FPS, codec="libx264", quality=None,
                                    ffmpeg_params=["-crf", "22", "-preset", "medium", "-pix_fmt", "yuv420p"],
                                    macro_block_size=8)
    t0 = time.time()
    for i, u in enumerate(frames):
        s = state(ph, u, D, prm)
        if cell:
            gas = None
            if s["gas"] is not None:
                z0 = prm["z_platen"] + prm["carrier_t"] + prm["sub_t"]
                pts = gas_points(s["gas"][0], 260, 7, forest_top=z0 + FOREST_X * s["forest_um"] / 1000)
                gas = (pts, s["gas"][1])
            sc.set_cell(s["heater_T"], s["coupon_T"], s["forest_um"], s["nucleation"], s["carrier_dy"],
                        s["carrier_dz"], s["fork"], gas, s["beam"])
            pos, foc = s["cam"]
            sc.camera(pos, foc)
        else:
            sc.set_atline(s["punch_dz"], s["squash"])
            sc.camera(*s["cam"])
        render = sc.shot()
        panel = fig.draw(s) if fig else None
        img = compose(ph, render, panel, s, D, scene=sc)
        if writer:
            writer.append_data(np.asarray(img))
        if stills is not None:
            img.save(stills / f"{ph['key']}_{i:02d}.png")
    if writer:
        writer.close()
    sc.close()
    if fig:
        fig.close()
    return time.time() - t0


def load_extra(D, prm):
    """Series another script wrote (media/figures-v3/data), if present."""
    extra = dict(squash_max=prm.get("atline_squash", 0.5))
    p = FIGS / "data" / "indent_lu2012.csv"
    if p.exists():
        import csv
        rows = list(csv.DictReader(p.open()))
        kd = [k for k in rows[0] if "depth" in k][0]
        kp = [k for k in rows[0] if "pressure" in k.lower()][0]
        dd = np.array([float(r[kd]) for r in rows])
        pp = np.array([float(r[kp]) for r in rows])
        extra["indent"] = (dd, pp)
        extra["indent_src"] = str(p.relative_to(ROOT))
    return extra


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache-only", action="store_true")
    ap.add_argument("--stills", action="store_true", help="one frame per phase at u = 0.1, 0.5, 0.95")
    ap.add_argument("--video", action="store_true")
    ap.add_argument("--only", default="", help="comma-separated phase keys")
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    if a.cache_only or not (CACHE / "meta.json").exists():
        build_cache()
        if a.cache_only:
            return
    D = load_data()
    _, _, prm = load_cache()
    extra = load_extra(D, prm)
    P = phases(D)
    if a.only:
        P = [p for p in P if p["key"] in a.only.split(",")]
    OUT.mkdir(parents=True, exist_ok=True)
    if a.stills:
        st = OUT / "stills"
        st.mkdir(exist_ok=True)
        for ph in P:
            dt = run_phase(ph, D, extra, [0.1, 0.5, 0.97], stills=st)
            print(f"{ph['key']}: 3 stills in {dt:.1f} s")
    if a.video:
        from concurrent.futures import ProcessPoolExecutor
        jobs = []
        with ProcessPoolExecutor(max_workers=a.workers) as ex:
            for ph in P:
                n = int(round(ph["secs"] * FPS))
                frames = [(i + 0.5) / n for i in range(n)]
                jobs.append((ph, ex.submit(run_phase, ph, D, extra, frames, str(OUT / f"closeup_{ph['key']}.mp4"))))
            for ph, j in jobs:
                print(f"{ph['key']}: {j.result():.0f} s")
        if not a.only:
            lst = OUT / "concat.txt"
            lst.write_text("".join(f"file 'closeup_{ph['key']}.mp4'\n" for ph in P))
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                            "-c", "copy", str(OUT / "closeup_all.mp4")], check=True)
            lst.unlink()
    meta = dict(phases=[{k: v for k, v in ph.items()} for ph in phases(D)], fps=FPS, forest_drawn_x=FOREST_X,
                numbers={k: v for k, v in D.items() if k not in ("sources", "t1_row", "residence", "heat", "cool")},
                heat_series=D["heat"], cool_series=D["cool"], sources=D["sources"],
                indent_series=extra.get("indent_src"), built_at_commit=S.git_rev())
    (OUT / "closeup.json").write_text(json.dumps(meta, indent=1, default=float, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
