#!/usr/bin/env python3
"""Modal analysis of the growth bench (Run 4): frequencies, effective masses, what moves, and convergence.

    /tmp/sv/bin/python simulation/structural/modes.py              # nominal model, mesh convergence, writes out/modes.*
    /tmp/sv/bin/python simulation/structural/modes.py --quick      # nominal model only

Mode identification: the modal kinetic energy is split by part (node diagonal blocks of the mass matrix), and the
effective modal mass in X, Y and Z (rigid-body influence vectors) says which way it moves.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "fe"))
import core  # noqa: E402
from bench_model import build, BenchParams  # noqa: E402

N_MODES = 30


def node_groups(m, info):
    """node -> group name, from beam tags, shell tags and point-mass tags."""
    g = {}
    for (a, b, mat, sec, v, tag) in m.beams:
        name = {"leg": "frame", "stem": "frame", "top_x": "frame", "top_y": "frame", "shelf_x": "frame",
                "shelf_y": "frame", "hanger": "frame", "brace": "frame", "gas_post": "gas panel", "stand": "cell",
                "ph6": "camera", "tr6": "camera"}.get(tag, tag)
        g.setdefault(a, name)
        g.setdefault(b, name)
    for sh in m.shells:
        name = {"deck": "deck", "shelf": "shelf", "gas_panel": "gas panel", "camera_shelf": "camera"}.get(sh[6], sh[6])
        for n in sh[:4]:
            g[n] = name
    for (n, mm, I, tag) in m.masses:
        g[n] = {"gas_item": "gas panel", "lens": "camera", "ba2": "camera", "heater_supply": "shelf"}.get(tag, tag)
    return g


def analyze(m, info, n=N_MODES):
    f, Phi, (K, M, T, Kr, Mr, V) = m.modes(n=n)
    eff, mtot = core.modal_participation(Phi, M)
    grp = node_groups(m, info)
    names = sorted(set(grp.values()))
    Md = M.tocsr()
    rows = []
    for k in range(len(f)):
        ph = Phi[:, k]
        e = {}
        for nd in range(m.nn):
            sl = slice(6 * nd, 6 * nd + 6)
            blk = Md[sl, sl].toarray()
            v = ph[sl]
            ke = float(v @ blk @ v)
            e[grp.get(nd, "other")] = e.get(grp.get(nd, "other"), 0.0) + ke
        tot = sum(e.values())
        e = {kk: vv / tot for kk, vv in e.items()}
        top = sorted(e.items(), key=lambda kv: -kv[1])[:3]
        d = ["X", "Y", "Z"][int(np.argmax(eff[k]))]
        rows.append(dict(mode=k + 1, f_hz=float(f[k]), eff_x=float(eff[k, 0]), eff_y=float(eff[k, 1]), eff_z=float(eff[k, 2]),
                         energy=dict(top), main=top[0][0], direction=d))
    return f, Phi, rows, mtot


def describe(r):
    parts = ", ".join(f"{k} {v * 100:.0f} %" for k, v in r["energy"].items())
    return parts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    t0 = time.time()
    p = BenchParams()
    m, info = build(p)
    f, Phi, rows, mtot = analyze(m, info)
    out = HERE / "out"
    res = dict(params=asdict(p), model=dict(nodes=m.nn, shells=len(m.shells), beams=len(m.beams), mass_kg=mtot,
                                            bodies=info["bodies"], connections=info["connections"]), modes=rows)
    np.save(out / "modes_phi_nominal.npy", Phi[:, :12].astype(np.float32)) if False else None
    if not a.quick:
        conv = []
        for h in (60.0, 45.0, 30.0, 20.0, 15.0):
            mm, ii = build(replace(p, h=h))
            ff, _, _ = mm.modes(n=12)
            conv.append(dict(h_mm=h, nodes=mm.nn, f=[float(v) for v in ff[:12]]))
            print(f"h = {h} mm: {mm.nn} nodes, f = {np.round(ff[:8], 2)}")
        ref = np.asarray(conv[-1]["f"])
        for c in conv:
            c["max_change_vs_finest_pct"] = float(np.max(np.abs(np.asarray(c["f"]) - ref) / ref * 100))
        res["convergence"] = conv
    res["run_s"] = round(time.time() - t0, 1)
    (out / "modes.json").write_text(json.dumps(res, indent=1))
    lines = ["# Modes of the growth bench (modes.py, nominal parameters)", "",
             f"Simulation, not measured. Model: {m.nn} nodes, {len(m.shells)} shells, {len(m.beams)} beams, "
             f"{mtot:.1f} kg in total. Parameters: `BenchParams()` in bench_model.py (bracket joint "
             f"{p.k_joint:g} N m/rad, pad {p.k_pad_v:g} N/m vertical and {p.k_pad_h:g} N/m horizontal, swivel {p.swivel}, "
             f"plates on rails: {p.conn}).", "",
             "| Mode | f (Hz) | Effective mass X / Y / Z (%) | Kinetic energy by part |", "|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['mode']} | {r['f_hz']:.2f} | {r['eff_x'] * 100:.0f} / {r['eff_y'] * 100:.0f} / {r['eff_z'] * 100:.0f} | {describe(r)} |")
    if "convergence" in res:
        lines += ["", "Mesh convergence (plate size h; the rails take the plate's grid lines):", "",
                  "| h (mm) | Nodes | Modes 1 to 8 (Hz) | Largest change vs the finest, modes 1 to 12 (%) |", "|---|---|---|---|"]
        for c in res["convergence"]:
            lines.append(f"| {c['h_mm']:g} | {c['nodes']} | {', '.join(f'{v:.2f}' for v in c['f'][:8])} | {c['max_change_vs_finest_pct']:.2f} |")
    (out / "modes.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
