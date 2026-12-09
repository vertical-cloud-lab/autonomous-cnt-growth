#!/usr/bin/env python3
"""3D animation of one simulated run, drawn from its run record.

It shows:
  - the tube furnace (cut away), colored by its recorded temperature;
  - the three gas lines, drawn thicker as their recorded flows rise;
  - the forest growing as the in-situ height sensor read it, drawn 100x taller than life;
  - the arm and its telescoping fork moving the sample through the recipe's stations, with the
    end cap sliding aside for each tube transfer;
  - the balance, and the indenter tip following each site's recorded depth-time curve.

Overlays give the state, the readings, the safety-chain outputs, any fault, and a plot panel.
Every number drawn comes from the run's documents.jsonl(.gz) and arrays/. The geometry is
schematic, not the instrument's CAD: the furnace, handling and indenter designs belong to other
tasks, and the transfer is drawn as an arm with a telescoping fork only to show where the sample is.

The indenter's curves start when its step starts in the record, because the simulated indenter
returns at once. The tip is drawn moving 4 s later, inside the 10 s the supervisor waits between
sites, so that it doesn't descend while the arm is leaving.

Before any frame is drawn, the motion is replayed every 0.1 s and checked against a 1.5 mm
threshold:
  - the sample and fork stay inside the tube bore;
  - the arm, fork and sample clear the furnace, flanges, end cap, exhaust line, stations,
    indenter tip, table and the arm's own pedestal.
The table goes to <out>/<name>-motion-check.csv. --plant-fault raises the boat 12 mm to show the
check failing.

Exit codes: 0 rendered (or checked only), 1 motion check failed, 2 bad input.

    xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/vizvenv/bin/python control/viz/animate_run.py \\
        control/examples/runs/cnt01-20261209t080000z-001 --out control/viz/out
"""
from __future__ import annotations

import argparse
import csv
import gzip
import io
import json
import math
import subprocess
from pathlib import Path

import numpy as np

# ---- schematic geometry (mm); the furnace axis runs along x at y = 0, z = AXIS_Z -------------------
AXIS_Z = 150.0
TUBE_R, TUBE_WALL, TUBE_HALF = 25.0, 2.5, 450.0
FURNACE_R, FURNACE_HALF, LINING_R = 105.0, 250.0, 34.0
FLANGE_R = 36.0
CAP_R, CAP_X, CAP_SLIDE = 40.0, TUBE_HALF + 15.0, 110.0
X_MOUTH = TUBE_HALF + 80.0          # where the fork sets the carrier on the tube axis
Z_LIFT = 260.0                      # carrier bottom while traveling between stations
CARRIER_W, CARRIER_H = 24.0, 8.0
FOREST_W = 22.0
FORK, FORK_R, FORK_DZ = 110.0, 2.5, 5.0
SHOULDER = np.array([300.0, -200.0, 200.0])
L1, L2, R1, R2 = 430.0, 430.0, 28.0, 22.0
HOME = np.array([560.0, -230.0, 330.0])
FOREST_SCALE = 0.1                  # mm drawn per um of forest: 100x taller than life
THRESHOLD = 1.5                     # mm, as DAL's motion checks
APP = 5.0                           # s for the arm to come in before a move and leave after it
TIP_R, TIP_TOP, TIP_PARK = 5.0, 400.0, 330.0
TIP_DELAY, TIP_MOVE = 4.0, 2.0      # s after the indent step starts; s to descend or retract

GAS_COLORS = {"ar": "#257de0", "h2": "#f47230", "c2h4": "#00b894"}   # dataviz palette slots 1-3
GAS_LABELS = {"ar": "Ar", "h2": "H2", "c2h4": "C2H4"}
INK, INK2, NEUTRAL = "#1b1b1b", "#5f6368", "#c4c7c5"

STATIONS: dict[str, tuple[float, float, float]] = {}
BOXES = {   # (xmin, xmax, ymin, ymax, zmin, zmax)
    "magazine-in": (560, 740, -440, -320, 0, 55),
    "magazine-out": (560, 740, -210, -90, 0, 55),
    "balance": (180, 320, -490, -350, 0, 70),
    "balance-pan": (215, 285, -455, -385, 70, 76),
    "indenter-stage": (-230, -70, -500, -340, 0, 60),
    "indenter-column": (-235, -205, -500, -470, 60, 430),
    "indenter-head": (-235, -140, -440, -400, TIP_TOP, 430),
    "mfc-panel": (-730, -710, -130, 130, 0, 320),
}
ANNULI = {  # axisymmetric parts about the furnace axis: (x0, x1, r0, r1)
    "tube-wall": (-TUBE_HALF, TUBE_HALF, TUBE_R, TUBE_R + TUBE_WALL),
    "furnace": (-FURNACE_HALF, FURNACE_HALF, TUBE_R + TUBE_WALL, FURNACE_R),
    "flange-left": (-TUBE_HALF - 10, -TUBE_HALF + 10, TUBE_R, FLANGE_R),
    "flange-right": (TUBE_HALF - 10, TUBE_HALF + 10, TUBE_R, FLANGE_R),
}
CAPSULES = {  # (a, b, radius)
    "exhaust": ((TUBE_HALF, 0.0, AXIS_Z + FLANGE_R), (TUBE_HALF, 0.0, 430.0), 8.0),
    "pedestal": ((SHOULDER[0], SHOULDER[1], 0.0), (SHOULDER[0], SHOULDER[1], SHOULDER[2] - 40.0), 70.0),
    "furnace-leg-left": ((-190.0, 0.0, 0.0), (-190.0, 0.0, AXIS_Z - FURNACE_R), 45.0),
    "furnace-leg-right": ((190.0, 0.0, 0.0), (190.0, 0.0, AXIS_Z - FURNACE_R), 45.0),
}
EXEMPT = {("link1", "pedestal")}    # the arm stands on its pedestal


def configure(plant_fault: bool) -> None:
    z_boat = AXIS_Z - 18.0 + (12.0 if plant_fault else 0.0)
    STATIONS.update({"magazine-in": (650.0, -380.0, 55.0), "magazine-out": (650.0, -150.0, 55.0),
                     "balance": (250.0, -420.0, 76.0), "indenter": (-150.0, -420.0, 60.0),
                     "furnace-boat": (0.0, 0.0, z_boat)})


# ---- the record ---------------------------------------------------------------------------------
def load(run_dir: Path):
    p = run_dir / "documents.jsonl"
    text = p.read_text() if p.exists() else gzip.open(str(p) + ".gz", "rt").read()
    docs = [json.loads(x) for x in text.splitlines()]
    start, stop = docs[0][1], docs[-1][1]
    desc = {d["uid"]: d["name"] for n, d in docs if n == "descriptor"}
    st: dict[str, list] = {}
    for n, d in docs:
        if n == "event":
            st.setdefault(desc[d["descriptor"]], []).append((d["time"] - start["time"], d["data"]))
    return start, stop, st


def last_before(series, t):
    best = None
    for tt, d in series:
        if tt > t:
            break
        best = d
    return best


def interp_poly(pts: np.ndarray, u: float) -> np.ndarray:
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    if seg.sum() == 0:
        return pts[-1].copy()
    s = min(max(u, 0.0), 1.0) * seg.sum()
    for i, L in enumerate(seg):
        if s <= L or i == len(seg) - 1:
            return pts[i] + (pts[i + 1] - pts[i]) * (min(s, L) / L if L else 0.0)
        s -= L
    return pts[-1].copy()


def smooth(u: float) -> float:
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def path_points(a: str, b: str) -> np.ndarray:
    def out(s):
        x, y, z = STATIONS[s]
        if s == "furnace-boat":
            return [np.array([x, y, z]), np.array([X_MOUTH, 0.0, z]), np.array([X_MOUTH, 0.0, Z_LIFT])]
        return [np.array([x, y, z]), np.array([x, y, Z_LIFT])]
    return np.array(out(a) + out(b)[::-1])


def in_tube(p: np.ndarray) -> bool:
    return p[0] < X_MOUTH - 1e-6 and abs(p[1]) < 1e-6


def wrist_for(p: np.ndarray) -> np.ndarray:
    """The arm's wrist for a carrier whose bottom center is p; inside the tube the fork telescopes."""
    if in_tube(p):
        return np.array([X_MOUTH + CARRIER_W / 2 + FORK, 0.0, p[2] + FORK_DZ])
    return np.array([p[0] + CARRIER_W / 2 + FORK, p[1], p[2] + FORK_DZ])


def ik(w: np.ndarray) -> np.ndarray:
    """Elbow of a two-link arm reaching w, bent upward in the vertical plane through the shoulder."""
    v = w - SHOULDER
    d = float(np.linalg.norm(v))
    if d > L1 + L2 - 1e-6:
        raise ValueError(f"wrist {w.round(1)} out of reach ({d:.0f} mm)")
    b = v / d
    up = np.array([0.0, 0.0, 1.0]) - b[2] * b
    up /= np.linalg.norm(up)
    a = (L1 ** 2 - L2 ** 2 + d ** 2) / (2 * d)
    return SHOULDER + b * a + up * math.sqrt(max(L1 ** 2 - a ** 2, 0.0))


class Timeline:
    """Where everything is at record time t (s from the run start)."""

    def __init__(self, st, run_dir: Path):
        self.proc = st["process"]
        self.ins = st.get("insitu", [])
        self.states = st.get("states", [])
        self.faults = st.get("faults", [])
        self.moves = [(t - d["duration_s"], t, d["from_station"], d["to_station"]) for t, d in st.get("robot", [])]
        self.indents = []
        for t, d in st.get("indentation", []):
            c = np.loadtxt(run_dir / d["curve_file"], delimiter=",", skiprows=1)
            t0 = t + TIP_DELAY + TIP_MOVE
            self.indents.append({"site": d["site"], "t_down": t + TIP_DELAY, "t0": t0, "t1": t0 + c[-1, 0],
                                 "t_up": t0 + c[-1, 0] + TIP_MOVE, "curve": c})
        # the arm comes in before each move and leaves after it, never while the indenter works and
        # never overlapping the neighboring move's own approach or departure
        busy = [(i["t_down"], i["t_up"]) for i in self.indents]
        self.windows = []
        for k, (ta, tb, a, b) in enumerate(self.moves):
            prev = [e for s, e in busy if e <= ta]
            gap_prev = ta - max(prev) if prev else math.inf
            if k:
                gap_prev = min(gap_prev, (ta - self.moves[k - 1][1]) / 2)
            nxt = [s for s, e in busy if s >= tb]
            gap_next = min(nxt) - tb if nxt else math.inf
            if k + 1 < len(self.moves):
                gap_next = min(gap_next, (self.moves[k + 1][0] - tb) / 2)
            before = min(APP, gap_prev, ta)
            self.windows.append((ta - before, tb + min(APP, gap_next)))
        self.t_end = max([self.proc[-1][0]] + [t for t, _ in self.states] + [w[1] for w in self.windows])

    def proc_at(self, t):
        return last_before(self.proc, t) or self.proc[0][1]

    def height_um(self, t) -> float:
        d = last_before(self.ins, t)
        return 0.0 if d is None else max(float(d["height_um"]), 0.0)

    def state(self, t) -> str:
        d = last_before(self.states, t)
        return "IDLE" if d is None else d["to_state"]

    def fault(self, t):
        return last_before(self.faults, t)

    def sample(self, t) -> np.ndarray:
        loc = self.moves[0][2] if self.moves else "magazine-in"
        for ta, tb, a, b in self.moves:
            if t < ta:
                break
            if t <= tb:
                return interp_poly(path_points(a, b), (t - ta) / max(tb - ta, 1e-9))
            loc = b
        return np.array(STATIONS[loc])

    def cap_open(self, t) -> float:
        for (ta, tb, a, b), (wa, wb) in zip(self.moves, self.windows):
            if "furnace-boat" in (a, b) and wa - 1.5 <= t <= wb + 1.5:
                return smooth(min(t - (wa - 1.5), (wb + 1.5) - t) / 1.5)
        return 0.0

    def arm(self, t):
        """(wrist, fork tip, holding) at time t."""
        for (ta, tb, a, b), (wa, wb) in zip(self.moves, self.windows):
            if not wa <= t <= wb:
                continue
            if ta <= t <= tb:
                p = self.sample(t)
                return wrist_for(p), p + np.array([CARRIER_W / 2, 0.0, FORK_DZ]), True
            arriving = t < ta
            p = self.sample(ta if arriving else tb)
            w = wrist_for(p)
            route = np.array([HOME, w + [60.0, 0.0, 60.0], w + [60.0, 0.0, 0.0], w])
            span = max((ta - wa) if arriving else (wb - tb), 1e-9)
            u = (t - wa) / span if arriving else 1.0 - (t - tb) / span
            reach = p + np.array([CARRIER_W / 2, 0.0, FORK_DZ])
            if in_tube(p):          # travel for 60% of the window, telescope for the rest
                wr = interp_poly(route, smooth(u / 0.6))
                ext = smooth((u - 0.6) / 0.4)
                tip = wr - np.array([FORK + ext * (wr[0] - FORK - reach[0]), 0.0, 0.0])
                return wr, tip, False
            wr = interp_poly(route, smooth(u))
            return wr, wr - np.array([FORK, 0.0, 0.0]), False
        return HOME.copy(), HOME - np.array([FORK, 0.0, 0.0]), False

    def tip_z(self, t) -> float:
        x, y, z = STATIONS["indenter"]
        top = z + CARRIER_H + self.height_um(t) * FOREST_SCALE
        for i in self.indents:
            if i["t_down"] <= t < i["t0"]:
                return TIP_PARK + (top - TIP_PARK) * smooth((t - i["t_down"]) / TIP_MOVE)
            if i["t0"] <= t <= i["t1"]:
                return top - float(np.interp(t - i["t0"], i["curve"][:, 0], i["curve"][:, 1])) * FOREST_SCALE
            if i["t1"] < t <= i["t_up"]:
                return top + (TIP_PARK - top) * smooth((t - i["t1"]) / TIP_MOVE)
        return TIP_PARK

    def indent_now(self, t):
        for i in self.indents:
            if i["t_down"] - 2 <= t <= i["t_up"] + 4:
                return i
        return None


# ---- the motion check ---------------------------------------------------------------------------
def d_segment(P, a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    ab = b - a
    L = float(ab @ ab)
    u = np.zeros(len(P)) if L == 0 else np.clip((P - a) @ ab / L, 0.0, 1.0)
    return np.linalg.norm(P - (a + u[:, None] * ab), axis=1)


def d_box(P, bx):
    lo, hi = np.array(bx[0::2], float), np.array(bx[1::2], float)
    out = np.linalg.norm(np.maximum(np.maximum(lo - P, 0.0), P - hi), axis=1)
    inside = np.all((P > lo) & (P < hi), axis=1)
    out[inside] = -np.min(np.minimum(P[inside] - lo, hi - P[inside]), axis=1)
    return out


def d_annulus(P, an):
    x0, x1, r0, r1 = an
    x, r = P[:, 0], np.hypot(P[:, 1], P[:, 2] - AXIS_Z)
    dx = np.maximum(np.maximum(x0 - x, 0.0), x - x1)
    dr = np.maximum(np.maximum(r0 - r, 0.0), r - r1)
    out = np.hypot(dx, dr)
    inside = (dx == 0) & (dr == 0)
    out[inside] = -np.minimum(np.minimum(x[inside] - x0, x1 - x[inside]), np.minimum(r[inside] - r0, r1 - r[inside]))
    return out


def seg_points(a, b, step=5.0):
    n = max(int(np.linalg.norm(np.asarray(b) - np.asarray(a)) / step), 1) + 1
    return np.linspace(a, b, n)


def parts_at(tl: Timeline, t: float, moving_sample: bool):
    wr, tip, _ = tl.arm(t)
    el = ik(wr)
    parts = [("link1", seg_points(SHOULDER, el), R1), ("link2", seg_points(el, wr), R2),
             ("fork", seg_points(wr, tip, 4.0), FORK_R)]
    if moving_sample:
        p = tl.sample(t)
        h = tl.height_um(t) * FOREST_SCALE
        c, f = CARRIER_W / 2, FOREST_W / 2
        pts = [p + [sx * c, sy * c, z] for sx in (-1, 0, 1) for sy in (-1, 0, 1) for z in (0.0, CARRIER_H)]
        pts += [p + [sx * f, sy * f, CARRIER_H + h] for sx in (-1, 0, 1) for sy in (-1, 0, 1)]
        parts.append(("sample", np.array(pts), 0.0))
    return parts


def obstacles_at(tl: Timeline, t: float):
    obs = [(k, (lambda P, an=an: d_annulus(P, an))) for k, an in ANNULI.items()]
    obs += [(k, (lambda P, bx=bx: d_box(P, bx))) for k, bx in BOXES.items()]
    obs += [(k, (lambda P, a=a, b=b, r=r: d_segment(P, a, b) - r)) for k, (a, b, r) in CAPSULES.items()]
    obs.append(("table", lambda P: P[:, 2]))
    if tl.cap_open(t) < 1.0:
        obs.append(("end-cap (closed or sliding)", lambda P: d_annulus(P, (CAP_X - 5, CAP_X + 5, 0.0, CAP_R))))
    else:
        obs.append(("end-cap (open)", lambda P: d_box(P, (CAP_X - 5, CAP_X + 5, CAP_SLIDE - CAP_R, CAP_SLIDE + CAP_R,
                                                          AXIS_Z - CAP_R, AXIS_Z + CAP_R))))
    x, y, _ = STATIONS["indenter"]
    zt = tl.tip_z(t)
    obs.append(("indenter-tip", lambda P: d_segment(P, (x, y, zt), (x, y, TIP_TOP)) - TIP_R))
    return obs


def motion_check(tl: Timeline, out_csv: Path) -> list[str]:
    rows, bad = [], []
    for (ta, tb, a, b), (wa, wb) in zip(tl.moves, tl.windows):
        worst = (math.inf, "", "", 0.0)
        for t in np.arange(wa, wb + 1e-9, 0.1):
            moving = ta + 0.02 * (tb - ta) <= t <= tb - 0.02 * (tb - ta)
            try:
                parts = parts_at(tl, float(t), moving)
            except ValueError as e:
                bad.append(f"{a} -> {b} at t = {t:.1f} s: {e}")
                break
            for oname, fn in obstacles_at(tl, float(t)):
                for pname, P, r in parts:
                    if (pname, oname) in EXEMPT:
                        continue
                    c = float(np.min(fn(P))) - r
                    if c < worst[0]:
                        worst = (c, pname, oname, float(t))
        rows.append({"move": f"{a} -> {b}", "t_start_s": round(wa, 1), "t_end_s": round(wb, 1),
                     "min_clearance_mm": round(worst[0], 2), "part": worst[1], "obstacle": worst[2],
                     "at_t_s": round(worst[3], 1), "threshold_mm": THRESHOLD,
                     "result": "pass" if worst[0] >= THRESHOLD else "FAIL"})
        if worst[0] < THRESHOLD:
            bad.append(f"{a} -> {b}: {worst[1]} is {worst[0]:.2f} mm from {worst[2]} at t = {worst[3]:.1f} s")
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["move"])
        w.writeheader()
        w.writerows(rows)
    return bad


# ---- frames -------------------------------------------------------------------------------------
DENSITY = {"PURGE": 0.05, "HEAT": 0.026, "STABILIZE": 0.18, "REDUCE": 0.1, "GROW": 0.22, "COOL_PURGE": 0.02,
           "MEASURE": 0.05, "SAFE_STOP": 1.2, "STOPPED": 1.0}


def frame_times(tl: Timeline) -> list[float]:
    marks = [(t, d["to_state"]) for t, d in tl.states] + [(tl.t_end, "END")]
    ts = []
    for (ta, s), (tb, _) in zip(marks, marks[1:]):
        n = max(int((tb - ta) * DENSITY.get(s, 1.0)), 4 if tb > ta else 0)
        ts += list(np.linspace(ta, tb, n, endpoint=False))
    for wa, wb in tl.windows:
        ts += list(np.arange(wa, wb, 0.6))
    for i in tl.indents:
        ts += list(np.linspace(i["t_down"], i["t_up"], 40))
    for t, _ in tl.faults:
        ts += list(np.arange(t - 4, min(t + 30, tl.t_end), 0.5))
    ts = sorted(t for t in ts if 0 <= t <= tl.t_end)
    out = []
    for t in ts:
        if not out or t - out[-1] > 0.05:
            out.append(float(t))
    return out + [tl.t_end] * 30


CAMERAS = {  # position, focal point
    "overview": ((1190.0, -1760.0, 2060.0), (190.0, -230.0, 110.0)),
    "furnace": ((-40.0, -500.0, 290.0), (10.0, 0.0, 150.0)),
    "indenter": ((120.0, -820.0, 300.0), (-150.0, -420.0, 100.0)),
}


def camera_key(tl: Timeline, t: float) -> str:
    if tl.indent_now(t) is not None:
        return "indenter"
    if tl.state(t) in ("HEAT", "STABILIZE", "REDUCE", "GROW", "COOL_PURGE", "SAFE_STOP", "STOPPED"):
        return "furnace"
    return "overview"


def panel(tl: Timeline, t: float):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image
    plt.rcParams.update({"font.size": 8, "axes.edgecolor": NEUTRAL, "axes.labelcolor": INK2,
                         "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False,
                         "axes.spines.right": False})
    ind = tl.indent_now(t)
    if ind is not None:
        fig, ax = plt.subplots(figsize=(3.6, 2.4), dpi=100)
        for i in tl.indents:
            if i["t0"] > t:
                continue
            c = i["curve"]
            cur = i is ind
            n = int(np.searchsorted(c[:, 0], t - i["t0"], side="right")) if cur else len(c)
            ax.plot(c[:n, 1], c[:n, 2], color=GAS_COLORS["ar"] if cur else NEUTRAL, lw=2 if cur else 1.5)
            if n:
                k = int(np.argmax(c[:n, 1]))
                ax.annotate(f"site {i['site']}", (c[k, 1], c[k, 2]), fontsize=7, color=INK if cur else INK2,
                            xytext=(4, 0), textcoords="offset points")
        fmax = max(float(i["curve"][:, 2].max()) for i in tl.indents)
        ax.set_xlim(0, max(float(i["curve"][:, 1].max()) for i in tl.indents) * 1.3)
        ax.set_ylim(min(0.0, -0.05 * fmax), fmax * 1.15)
        ax.set_xlabel("depth (µm)")
        ax.set_ylabel("force (mN)")
        ax.set_title("flat-punch indentation, recorded curves", fontsize=8, color=INK, loc="left")
        ax.grid(axis="y", color="#e7e7e7", lw=0.6)
    else:
        fig, (a1, a2) = plt.subplots(2, 1, figsize=(3.6, 2.4), dpi=100, sharex=True)
        tp = np.array([x for x, _ in tl.proc if x <= t] or [0.0]) / 60
        T = np.array([d["furnace_T_C"] for x, d in tl.proc if x <= t] or [tl.proc[0][1]["furnace_T_C"]])
        a1.plot(tp, T, color=GAS_COLORS["ar"], lw=1.5)
        a1.set_ylim(0, 900)
        a1.set_title("furnace temperature (°C)", fontsize=8, color=INK, loc="left")
        th = np.array([x for x, _ in tl.ins if x <= t] or [0.0]) / 60
        hh = np.array([max(d["height_um"], 0.0) for x, d in tl.ins if x <= t] or [0.0])
        a2.plot(th, hh, color=GAS_COLORS["ar"], lw=1.5)
        hmax = max([d["height_um"] for _, d in tl.ins] or [1.0])
        a2.set_ylim(0, hmax * 1.15)
        a2.set_title("forest height, in-situ sensor (µm)", fontsize=8, color=INK, loc="left")
        a2.set_xlim(0, tl.t_end / 60)
        a2.set_xlabel("time (min)")
        for ax in (a1, a2):
            ax.grid(axis="y", color="#e7e7e7", lw=0.6)
    fig.tight_layout(pad=0.6)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", facecolor="white")
    plt.close(fig)
    buf.seek(0)
    return Image.open(buf).convert("RGB")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("--out", type=Path, default=Path("control/viz/out"))
    ap.add_argument("--name", default="run", help="output file stem")
    ap.add_argument("--size", default="1280x720")
    ap.add_argument("--fps", type=int, default=25)
    ap.add_argument("--aa", choices=("ssaa", "fxaa"), default="ssaa",
                    help="anti-aliasing; ssaa took 2.5 s a frame at 720p on the 2-vCPU runner, fxaa is faster")
    ap.add_argument("--still-at", default="GROW+600", help="STATE+seconds for the still")
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--still-only", action="store_true")
    ap.add_argument("--contact-sheet", action="store_true", help="also write a 3x2 sheet of stills from each phase")
    ap.add_argument("--plant-fault", action="store_true", help="raise the boat 12 mm; the check must fail")
    a = ap.parse_args()
    if not (a.run_dir / "documents.jsonl").exists() and not (a.run_dir / "documents.jsonl.gz").exists():
        print(f"no run record in {a.run_dir}")
        return 2
    configure(a.plant_fault)
    start, stop, st = load(a.run_dir)
    tl = Timeline(st, a.run_dir)
    problems = motion_check(tl, a.out / f"{a.name}-motion-check.csv")
    if problems:
        print("MOTION CHECK FAILED:\n  " + "\n  ".join(problems))
        return 1
    print(f"motion check passed: {len(tl.moves)} moves replayed every 0.1 s, every clearance >= {THRESHOLD} mm "
          f"({a.out / (a.name + '-motion-check.csv')})")
    if a.check_only:
        return 0

    import imageio.v2 as imageio
    import matplotlib
    import pyvista as pv
    from PIL import Image, ImageDraw, ImageFont
    W, H = (int(x) for x in a.size.split("x"))
    commit = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True).stdout.strip()
    fdir = Path("/usr/share/fonts/truetype/dejavu")
    font = lambda n, b=False: ImageFont.truetype(str(fdir / ("DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf")), n)
    s = H / 720
    f_title, f_text, f_small = font(int(24 * s), True), font(int(16 * s)), font(int(13 * s))
    cmap = matplotlib.colormaps["inferno"]

    if stop.get("exit_status") == "success":
        headline = "one recipe end to end on simulated devices"
    elif tl.faults:
        f0 = tl.faults[0][1]
        headline = f"fault {f0['code']} {f0['name']}: the hardware acts, then the supervisor stops"
    else:
        headline = f"run ended early: {stop.get('reason', 'unknown')}"
    pl = pv.Plotter(off_screen=True, window_size=(W, H))
    pl.set_background("white")
    pl.enable_anti_aliasing(a.aa)
    pl.enable_depth_peeling()
    pl.add_mesh(pv.Box((-760, 820, -620, 300, -12, 0)), color="#ececec")
    pl.add_mesh(pv.Cylinder(center=(0, 0, AXIS_Z), direction=(1, 0, 0), radius=TUBE_R + TUBE_WALL, height=2 * TUBE_HALF, capping=False),
                color="#d6eaf8", opacity=0.30)
    for x in (-TUBE_HALF, TUBE_HALF):
        pl.add_mesh(pv.Cylinder(center=(x, 0, AXIS_Z), direction=(1, 0, 0), radius=FLANGE_R, height=20), color="#8d8d8d")
    for k in ("furnace-leg-left", "furnace-leg-right", "exhaust"):
        a_, b_, r_ = CAPSULES[k]
        pl.add_mesh(pv.Tube(a_, b_, radius=r_), color="#6b6b6b" if "leg" in k else "#a6a6a6")
    a_, b_, r_ = CAPSULES["pedestal"]
    pl.add_mesh(pv.Cylinder(center=(a_[0], a_[1], b_[2] / 2), direction=(0, 0, 1), radius=r_, height=b_[2]), color="#3c4a5a")
    pl.add_mesh(pv.Sphere(36, SHOULDER), color="#3c4a5a")
    for k, bx in BOXES.items():
        col = {"balance-pan": "#d9d9d9", "mfc-panel": "#9aa0a6"}.get(k, "#7d8790" if "magazine" in k else "#8e9499")
        pl.add_mesh(pv.Box(bx), color=col)
    for i, g in enumerate(("ar", "h2", "c2h4")):
        y0 = -70.0 + 70.0 * i
        pl.add_mesh(pv.Box((-710, -660, y0 - 20, y0 + 20, 160, 210)), color="#5f6b78")
    pl.add_mesh(pv.Tube((-560, 0, AXIS_Z), (-TUBE_HALF - 10, 0, AXIS_Z), radius=5), color="#a6a6a6")
    body = pv.CylinderStructured(center=(0, 0, AXIS_Z), direction=(1, 0, 0), radius=np.linspace(LINING_R, FURNACE_R, 3),
                                 height=2 * FURNACE_HALF, theta_resolution=90, z_resolution=2)
    pl.add_mesh(body.clip("y", origin=(0, 0, 0), invert=False).extract_surface(), color="#e6dccb", smooth_shading=False)
    lining = pv.Cylinder(center=(0, 0, AXIS_Z), direction=(1, 0, 0), radius=LINING_R - 0.5,
                         height=2 * FURNACE_HALF - 2, resolution=90, capping=False).clip("y", origin=(0, 0, 0), invert=False)
    labels = {"magazine in": (650, -380, 110), "balance": (250, -420, 130), "indenter": (-185, -470, 470),
              "magazine out": (650, -150, 110), "tube furnace (cut away)": (-150, 60, 290), "end cap": (CAP_X, 40, 230),
              "exhaust": (TUBE_HALF, 0, 455), "arm": (SHOULDER[0] + 150, SHOULDER[1] - 170, 10),
              "Ar  H2  C2H4 flow controllers": (-690, 0, 260)}
    pl.add_point_labels(np.array(list(labels.values()), float), list(labels), font_size=int(13 * s),
                        text_color=INK, shape=None, show_points=False, always_visible=True)

    def frame(t: float, cam):
        d = tl.proc_at(t)
        T = float(d["furnace_T_C"])
        col = cmap(0.12 + 0.83 * min(max((T - 25) / 850, 0), 1))[:3] if T > 60 else (0.62, 0.64, 0.66)
        pl.add_mesh(lining, color=col, name="lining", smooth_shading=True)
        for i, g in enumerate(("ar", "h2", "c2h4")):
            y0 = -70.0 + 70.0 * i
            flow = float(d[f"{g}_sccm"])
            full = {"ar": 2000.0, "h2": 500.0, "c2h4": 300.0}[g]
            r = 2.0 + 6.0 * min(flow / full * 2.0, 1.0)
            line = pv.MultipleLines([(-660, y0, 185), (-600, y0, 185), (-560, 0, AXIS_Z)]).tube(radius=r)
            pl.add_mesh(line, color=GAS_COLORS[g] if flow > 2 else NEUTRAL, name=f"gas-{g}")
        slide = tl.cap_open(t) * CAP_SLIDE
        pl.add_mesh(pv.Cylinder(center=(CAP_X, slide, AXIS_Z), direction=(1, 0, 0), radius=CAP_R, height=10), color="#6f7a85", name="cap")
        p = tl.sample(t)
        h = tl.height_um(t) * FOREST_SCALE
        c = CARRIER_W / 2
        pl.add_mesh(pv.Box((p[0] - c, p[0] + c, p[1] - c, p[1] + c, p[2], p[2] + CARRIER_H)), color="#b9c4ce", name="carrier")
        if h > 0.05:
            f = FOREST_W / 2
            z0 = p[2] + CARRIER_H
            pl.add_mesh(pv.Box((p[0] - f, p[0] + f, p[1] - f, p[1] + f, z0, z0 + h)), color="#1c1c1c", name="forest")
        else:
            pl.remove_actor("forest")
        wr, tip, _ = tl.arm(t)
        el = ik(wr)
        pl.add_mesh(pv.Tube(tuple(SHOULDER), tuple(el), radius=R1), color="#2f6fb3", name="link1")
        pl.add_mesh(pv.Sphere(R1 + 4, el), color="#25588f", name="elbow")
        pl.add_mesh(pv.Tube(tuple(el), tuple(wr), radius=R2), color="#2f6fb3", name="link2")
        pl.add_mesh(pv.Sphere(R2 + 2, wr), color="#25588f", name="wrist")
        pl.add_mesh(pv.Tube(tuple(wr), tuple(tip), radius=FORK_R), color="#1b3a5c", name="fork")
        x, y, _ = STATIONS["indenter"]
        zt = tl.tip_z(t)
        pl.add_mesh(pv.Cylinder(center=(x, y, (zt + TIP_TOP) / 2), direction=(0, 0, 1), radius=TIP_R, height=TIP_TOP - zt), color="#8c2f1f", name="tip")
        pl.camera_position = [tuple(cam[0]), tuple(cam[1]), (0, 0, 1)]
        pl.render()                     # without it the screenshot shows the previous frame's camera
        img = Image.fromarray(pl.screenshot(return_img=True)).convert("RGBA")
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        dr.rectangle((0, 0, W, int(84 * s)), fill=(255, 255, 255, 225))
        dr.text((int(18 * s), int(8 * s)), f"SIMULATION  ·  {headline}", font=f_title, fill=INK)
        dr.text((int(18 * s), int(42 * s)),
                f"run {start['run_id']}  ·  recipe {start['recipe_name']}  ·  cntctl at {commit}  ·  "
                "schematic geometry, not CAD  ·  forest drawn 100× taller", font=f_small, fill=INK2)
        dr.text((int(18 * s), int(61 * s)), "time-lapse at variable speed: robot moves and indents run slower than heating",
                font=f_small, fill=INK2)
        state = tl.state(t)
        ec = start.get("envelope_check") or {}
        nviol = len(ec.get("violations", [])) if isinstance(ec, dict) else 0
        rows = [(f"t = {t / 60:5.1f} min    state {state}", f_text, INK),
                (f"furnace {T:5.0f} °C   (setpoint {float(d['furnace_sp_C']):.0f} °C)", f_text, INK),
                ("gases", f_text, INK),
                (f"in-situ height {tl.height_um(t):5.1f} µm", f_text, INK),
                (f"purged {float(d.get('tube_purged_volumes', 0.0)):4.1f} tube volumes since the tube was last opened",
                 f_small, INK2),
                (f"hardware chain:  heater {'ON' if d['heater_enable'] else 'off'}  ·  flammable valves "
                 f"{'OPEN' if d['flammable_enable'] else 'closed'}  ·  inert purge {'open' if d['purge_open'] else 'closed'}",
                 f_small, INK),
                (f"envelope check before the run: {'passed' if nviol == 0 else str(nviol) + ' violations'}", f_small, INK2)]
        step = {f_text: int(23 * s), f_small: int(20 * s)}
        box_h = sum(step[f] for _, f, _ in rows) + int(14 * s)
        bx0, by0 = int(18 * s), H - int(14 * s) - box_h
        dr.rectangle((bx0 - int(10 * s), by0 - int(6 * s), bx0 + int(486 * s), H - int(14 * s)), fill=(255, 255, 255, 228))
        yy = by0
        for txt, f, colr in rows:
            if txt == "gases":
                xx = bx0
                for g in ("ar", "h2", "c2h4"):
                    flow = float(d[f"{g}_sccm"])
                    dr.rectangle((xx, yy + int(5 * s), xx + int(12 * s), yy + int(17 * s)),
                                 fill=GAS_COLORS[g] if flow > 2 else NEUTRAL)
                    lab = f"{GAS_LABELS[g]} {flow:4.0f}"
                    dr.text((xx + int(17 * s), yy), lab, font=f_text, fill=INK)
                    xx += int(17 * s) + int(dr.textlength(lab, font=f_text)) + int(16 * s)
                dr.text((xx, yy), "sccm", font=f_text, fill=INK2)
            else:
                dr.text((bx0, yy), txt, font=f, fill=colr)
            yy += step[f]
        flt = tl.fault(t)
        if flt is not None:
            fh = int(78 * s)
            fy = by0 - int(16 * s) - fh
            dr.rectangle((0, fy, int(W * 0.66), fy + fh), fill=(180, 35, 24, 238))
            msgs = (f"FAULT {flt['code']} {flt['name']}  ·  {flt['detected_by']}",
                    f"hardware: {flt['hardware_action']}"[:120],
                    "supervisor: safe stop; nothing resumes until a person acknowledges")
            for k2, m in enumerate(msgs):
                dr.text((int(18 * s), fy + int(7 * s) + k2 * int(23 * s)), m, font=f_text if k2 == 0 else f_small, fill="white")
        img = Image.alpha_composite(img, ov).convert("RGB")
        pn = panel(tl, t)
        if s != 1:
            pn = pn.resize((int(pn.width * s), int(pn.height * s)))
        img.paste(pn, (W - pn.width - int(14 * s), int(96 * s)))
        return img

    a.out.mkdir(parents=True, exist_ok=True)
    stt, _, off = a.still_at.partition("+")
    t_still = next((x for x, dd in tl.states if dd["to_state"] == stt), tl.t_end / 2) + float(off or 0)
    k_still = camera_key(tl, t_still)
    frame(t_still, CAMERAS[k_still]).save(a.out / f"{a.name}-still.png")
    print(f"still written at t = {t_still / 60:.1f} min ({k_still} camera)")
    if a.contact_sheet:
        picks = [x + 0.5 * (y - x) for x, y, *_ in tl.moves[:1]]
        picks += [next((x for x, dd in tl.states if dd["to_state"] == k), None) for k in ("PURGE",)]
        picks += [next((x for x, dd in tl.states if dd["to_state"] == "GROW"), 0.0) + 600.0]
        picks += [x + 0.3 * (y - x) for x, y, *_ in tl.moves[1:2]]
        picks += [i["t0"] + 0.4 * (i["t1"] - i["t0"]) for i in tl.indents[:1]]
        picks += [x + 0.5 * (y - x) for x, y, *_ in tl.moves[-1:]] if len(tl.moves) > 2 else [tl.fault(tl.t_end) and tl.t_end]
        picks = [t for t in picks if t is not None][:6]
        tiles = [frame(t, CAMERAS[camera_key(tl, t)]).resize((W // 2, H // 2), Image.LANCZOS) for t in picks]
        sheet = Image.new("RGB", (W, (H // 2) * ((len(tiles) + 1) // 2)), "white")
        for k, im in enumerate(tiles):
            sheet.paste(im, ((k % 2) * (W // 2), (k // 2) * (H // 2)))
        sheet.save(a.out / f"{a.name}-contact.png")
        print(f"contact sheet: {len(tiles)} stills at t = " + ", ".join(f"{t / 60:.1f}" for t in picks) + " min")
    if a.still_only:
        return 0
    times = frame_times(tl)
    cam = np.array(CAMERAS[camera_key(tl, times[0])], float)
    w = imageio.get_writer(a.out / f"{a.name}-animation.mp4", fps=a.fps, codec="libx264", quality=8,
                           pixelformat="yuv420p", macro_block_size=8)
    gif = []
    for k, t in enumerate(times):
        cam += 0.07 * (np.array(CAMERAS[camera_key(tl, t)], float) - cam)
        im = frame(t, cam)
        w.append_data(np.asarray(im))
        if k % 4 == 0:
            gif.append(im.resize((560, 315), Image.LANCZOS))
        if k % 100 == 0:
            print(f"  frame {k}/{len(times)}", flush=True)
    w.close()
    gif[0].save(a.out / f"{a.name}-animation.gif", save_all=True, append_images=gif[1:], duration=160, loop=0)
    print(f"{len(times)} frames, {len(times) / a.fps:.0f} s of video")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
