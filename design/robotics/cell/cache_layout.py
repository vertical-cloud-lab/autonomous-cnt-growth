#!/usr/bin/env python3
"""Build the integrated cell once (design/integrated/animate_assembly.py Layout, about 3 min) and cache its geometry
for the robot-cell scripts: every environment mesh in room coordinates (mm), with its owner, color and opacity, the
at-line station's parts in their own frame with M2R, and the stations. Writes build/layout.pkl (ignored)."""
from __future__ import annotations

import importlib.util
import pickle
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def load_aa():
    if "aa_integrated" in sys.modules:
        return sys.modules["aa_integrated"]
    spec = importlib.util.spec_from_file_location("aa_integrated", ROOT / "design/integrated/animate_assembly.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules["aa_integrated"] = m
    spec.loader.exec_module(m)
    return m


def hexrgb(c):
    try:
        import matplotlib.colors as mc
        return tuple(float(x) for x in mc.to_rgb(c))
    except Exception:
        c = str(c).lstrip("#")
        return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)) if len(c) == 6 else (0.7, 0.7, 0.7)


def main() -> int:
    t0 = time.time()
    aa = load_aa()
    rob = aa.rob
    L = aa.Layout()
    print(f"layout built ({time.time() - t0:.0f} s)")
    env = {}   # name -> dict(mesh, owner, rgb, opacity, group)

    def add(name, mesh, owner, color, opacity=1.0, group="cell"):
        env[name] = dict(mesh=mesh, owner=owner, rgb=hexrgb(color), opacity=float(opacity), group=group)

    for s in L.sts.values():
        for b in s.boxes:
            if b.collide:
                add(b.name, rob.box_mesh(b), b.owner, b.color, b.opacity, "station:" + s.name)
    for b in L.extra + [L.enclosure, L.riser]:
        add(b.name, rob.box_mesh(b), b.owner, b.color, b.opacity if b.name != "growth_enclosure" else 0.15,
            "room" if b.name not in ("growth_enclosure", "atline_riser") else ("station:growth" if b.name == "growth_enclosure" else "station:mechanical"))
        if not b.collide:
            env[b.name]["collide"] = False
    for n, d in L.gparts.items():
        add("growth:" + n, aa.tm_of(d["shape"], L.G2R), "growth", d.get("color", "#b0b0b0"), d.get("opacity", 1.0), "growth")
    if L.shelf:
        add("insitu:optics_shelf", aa.tm_of(L.shelf["shape"], L.G2R), "in-situ", L.shelf["color"], 1.0, "insitu")
    for n, d in L.opt.items():
        add("insitu:" + n, aa.tm_of(d["shape"], L.O2R), "in-situ", d.get("color", "#606060"), d.get("opacity", 1.0), "insitu")
    mech_local = {}
    for n, d in L.mparts.items():
        mech_local[n] = dict(mesh=aa.tm_of(d["shape"]), rgb=hexrgb(d.get("color", "#909090")), moves=d.get("moves"))
    items = {}
    for it, d in L.items.items():
        if d.get("where") != "room":
            continue
        for k, v in d["parts"].items():
            add(f"{it}:{k}", aa.tm_of(v["shape"], d["M"], tol=1.0), d["kind"], v.get("color", "#909090"),
                v.get("opacity", 1.0), it)
        items[it] = dict(label=d["label"], short=d["short"], kind=d["kind"])
    # hotel plate and its other carriers, VL-markers (robotics parts)
    parts_tm = L.parts_tm
    plate, cars = rob.hotel_meshes(parts_tm, skip=None)
    add("hotel_rack", plate, "robotics", "#9aa4ad", 1.0, "station:hotel")
    for k, m in rob.vl_meshes(L.sts, parts_tm).items():
        add(k, m, "robotics", "#e6b422", 1.0, "room")
    cache = dict(env=env, mech_local=mech_local, M2R=L.M2R, sts=L.sts, items=items, P=L.P,
                 riser=(L.riser.lo, L.riser.hi), room_y=L.room_y, wall_h=L.wall_h,
                 hotel_cars=cars, parts_tm={k: v for k, v in parts_tm.items()})
    out = HERE / "build" / "layout.pkl"
    out.parent.mkdir(exist_ok=True)
    with open(out, "wb") as f:
        pickle.dump(cache, f)
    nf = sum(len(e["mesh"].faces) for e in env.values())
    print(f"cached {len(env)} environment meshes ({nf / 1e6:.2f} M faces), {len(mech_local)} at-line parts -> {out} "
          f"({out.stat().st_size / 1e6:.0f} MB, {time.time() - t0:.0f} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
