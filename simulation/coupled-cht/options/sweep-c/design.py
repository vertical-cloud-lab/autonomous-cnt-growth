#!/usr/bin/env python3
"""Design of experiments for the option C sweep. Writes, in doe/:

- c3d_runner.csv: the 3D growth-zone cases run on the GitHub runner (12): the options study's case (BYU recipe A,
  1,200 sccm, growth furnace 750 C, preheat 750 C) rerun as the reproduction check and the starting field, then one
  factor at a time from it (growth set point 700 and 800 C; flow 300 and 2,000 sccm; 60 % Ar or He; C2H4:H2 0.25
  and 4) and two corners (the most and the least gas cooling). Water is left out: a few hundred ppm changes the
  gas's heat transfer by far less than the mesh does.
- runner_1d.csv: the 1D tube model plus CRECK chemistry on the runner: a scrambled Sobol design of 512 cases over
  all six settings, plus four planes through BYU recipe A for the response surfaces (growth set point by flow,
  preheat by flow, C2H4:H2 by dilution with Ar and with He, and growth set point by preheat).
- grid_1d.csv: the full factorial grid of the same settings (the ORC brief's chemistry grid).
- grid_3d.csv: the 3D grid for ORC (growth set point by flow by mixture class by preheat).

    python options/sweep-c/design.py
"""
from __future__ import annotations

import csv
import itertools
import math

import numpy as np

import common as C

COLS = ["name", "Q_sccm", "r", "dil", "inert", "water_ppm", "Tp_C", "Tf_C"]


def case(Q=1200.0, r=1.4, dil=0.0, inert="Ar", water_ppm=0.0, Tp_C=None, Tf_C=750.0, **kw) -> dict:
    c = dict(Q_sccm=float(Q), r=float(r), dil=float(dil), inert=inert, water_ppm=float(water_ppm),
             Tp_C=None if Tp_C is None else float(Tp_C), Tf_C=float(Tf_C))
    c.update(kw)
    c["name"] = kw.get("name") or C.label(c)
    return c


def write(path, rows, cols=COLS):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            r = dict(r)
            r["Tp_C"] = "off" if r["Tp_C"] is None else f"{r['Tp_C']:.1f}"
            w.writerow(r)
    print(path.name, len(rows))


def c3d_runner():
    base = dict(Q=1200, r=1.4, dil=0.0, Tp_C=750.0, Tf_C=750.0)
    specs = [
        dict(base, iters=3000, init_from=""),                       # 0: the options study's c_pre750
        dict(base, Tf_C=700.0), dict(base, Tf_C=800.0),             # 1, 2: growth set point
        dict(base, Q=300, Tp_C=None), dict(base, Q=2000, Tp_C=None),  # 3, 4: flow, preheat off
        dict(base, Q=2000),                                         # 5: flow with preheat
        dict(base, dil=0.6, inert="Ar", Tp_C=None),                 # 6: argon
        dict(base, dil=0.6, inert="He", Tp_C=None),                 # 7: helium
        dict(base, Tf_C=800.0, Q=2000, dil=0.6, inert="He", Tp_C=None),   # 8: most gas cooling
        dict(base, Tf_C=700.0, Q=300, dil=0.6, inert="Ar"),         # 9: least
        dict(base, Q=2000, r=0.25, Tp_C=None),                      # 10: H2-rich
        dict(base, Q=2000, r=4.0, Tp_C=None),                       # 11: C2H4-rich
    ]
    rows = []
    for i, s in enumerate(specs):
        s = dict(s)
        s.setdefault("iters", 2000)
        s.setdefault("init_from", None)
        c = case(**{k: v for k, v in s.items() if k not in ("iters", "init_from")})
        c["name"] = f"c3_{i:02d}_" + C.label(c)
        c["iters"] = s["iters"]
        rows.append(c)
    for c in rows[1:]:
        c["init_from"] = rows[0]["name"]
    rows[0]["init_from"] = ""
    write(C.DOE / "c3d_runner.csv", rows, COLS + ["iters", "init_from"])
    return rows


def sobol_1d(n=512, seed=84):
    from scipy.stats import qmc
    s = qmc.Sobol(d=6, scramble=True, seed=seed).random(n)
    rows = []
    for u in s:
        Q = math.exp(math.log(300) + u[0] * (math.log(2000) - math.log(300)))
        r = math.exp(math.log(0.25) + u[1] * (math.log(4.0) - math.log(0.25)))
        dil = 0.6 * u[2]
        inert = "He" if u[3] >= 0.5 else "Ar"
        # water: a quarter of the cases at none, the rest log-uniform 3 to 300 ppm
        uw = (u[3] * 2.0) % 1.0
        water = 0.0 if uw < 0.25 else math.exp(math.log(3.0) + (uw - 0.25) / 0.75 * (math.log(300.0) - math.log(3.0)))
        # preheat: a quarter off, the rest 400 to 750 C
        tp = None if u[4] < 0.25 else 400.0 + (u[4] - 0.25) / 0.75 * 350.0
        tf = 700.0 + 100.0 * u[5]
        rows.append(case(Q=round(Q, 1), r=round(r, 4), dil=round(dil, 4), inert=inert, water_ppm=round(water, 1),
                         Tp_C=None if tp is None else round(tp, 1), Tf_C=round(tf, 1), plane="sobol"))
    return rows


def planes():
    rows = []
    Qs = [300, 400, 550, 750, 1000, 1200, 1500, 2000]
    Tfs = [700, 712.5, 725, 737.5, 750, 762.5, 775, 787.5, 800]
    for tp in (None, 750.0):
        for Q, tf in itertools.product(Qs, Tfs):
            rows.append(case(Q=Q, Tf_C=tf, Tp_C=tp, plane="Tf_Q_pre" + ("off" if tp is None else "750")))
    for Q, tp in itertools.product(Qs, [None, 400, 500, 600, 650, 700, 725, 750]):
        rows.append(case(Q=Q, Tp_C=tp, plane="Tp_Q"))
    rs = [0.25, 0.4, 0.6, 1.0, 1.4, 2.0, 3.0, 4.0]
    for inert in ("Ar", "He"):
        for r, d in itertools.product(rs, [0.0, 0.15, 0.3, 0.45, 0.6]):
            if d == 0.0 and inert == "He":
                continue
            rows.append(case(r=r, dil=d, inert=inert, Tp_C=None, plane=f"r_dil_{inert}"))
            rows.append(case(r=r, dil=d, inert=inert, Tp_C=750.0, plane=f"r_dil_{inert}_pre750"))
    for tf, tp in itertools.product(Tfs, [None, 600, 650, 700, 725, 750]):
        rows.append(case(Tf_C=tf, Tp_C=tp, plane="Tf_Tp"))
    # water: the gas phase barely notices it; a line at the recipe to show that
    for w in (0, 10, 30, 100, 300):
        rows.append(case(water_ppm=w, Tp_C=None, plane="water"))
        rows.append(case(water_ppm=w, Tp_C=750.0, plane="water_pre750"))
    return rows


def dedupe(rows):
    seen, out = set(), []
    for r in rows:
        if r["name"] in seen:
            continue
        seen.add(r["name"])
        out.append(r)
    return out


def grid_1d():
    rows = []
    for Q, tf, tp, r, (d, inert), w in itertools.product(
            [300, 500, 800, 1200, 1600, 2000], [700, 725, 750, 775, 800], [None, 600, 700, 750],
            [0.25, 0.5, 1.0, 1.4, 2.0, 4.0], [(0.0, "Ar"), (0.3, "Ar"), (0.6, "Ar"), (0.3, "He"), (0.6, "He")],
            [0, 30, 300]):
        rows.append(case(Q=Q, Tf_C=tf, Tp_C=tp, r=r, dil=d, inert=inert, water_ppm=w))
    return rows


def grid_3d():
    rows = []
    for Q, tf, tp, (r, d, inert) in itertools.product(
            [300, 500, 800, 1200, 1600, 2000], [700, 725, 750, 775, 800], [None, 750],
            [(1.4, 0.0, "Ar"), (0.25, 0.0, "Ar"), (4.0, 0.0, "Ar"), (1.4, 0.6, "Ar"), (1.4, 0.6, "He")]):
        rows.append(case(Q=Q, Tf_C=tf, Tp_C=tp, r=r, dil=d, inert=inert))
    return rows


def byu_1d():
    """BYU's own hot-wall recipe (311 sccm H2, 338 sccm C2H4; Kane, Fagergren, Sypherd) run through option C, for the
    comparison with BYU's growth history: the growth furnace 700 to 800 C, preheat off and at 750 C, dry and with
    the 10 ppm water the twin assumes for BYU's runs."""
    rows = []
    for tf, tp, w in itertools.product([700, 725, 750, 775, 800], [None, 750.0], [0.0, 10.0]):
        rows.append(case(Q=649.0, r=round(338.0 / 311.0, 4), Tf_C=tf, Tp_C=tp, water_ppm=w, plane="byu"))
    return rows


if __name__ == "__main__":
    write(C.DOE / "byu_1d.csv", byu_1d(), COLS + ["plane"])
    c3d_runner()
    r1 = dedupe(planes() + sobol_1d())
    write(C.DOE / "runner_1d.csv", r1, COLS + ["plane"])
    write(C.DOE / "grid_1d.csv", grid_1d())
    write(C.DOE / "grid_3d.csv", grid_3d())
