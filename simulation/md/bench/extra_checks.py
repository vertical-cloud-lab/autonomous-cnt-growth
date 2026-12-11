#!/usr/bin/env python3
"""Second screening pass for the leading Fe/C/H ReaxFF sets (run 8).

1. C migration in bcc Fe: C pinned at 5 points on the straight octahedral-to-tetrahedral path
   (a symmetry line, so the pinned relaxation follows the minimum-energy path), Fe relaxed.
2. C2H4 lying flat (C=C parallel to the surface) on Fe(110) and Fe(100), several sites.
3. C2H4 and C2H2 on an icosahedral Fe55 cluster, the system of the DFT reference
   (Orban and Holtzl 2024, vdW-DF: -1.72 and -3.58 eV).

    python extra_checks.py --ffield PATH --label NAME --out out/NAME_extra.json
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
from ase.build import add_adsorbate, bcc100, bcc110, bulk, molecule
from ase.cluster import Icosahedron

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lmp_reax import run  # noqa: E402
from screen_ffields import boxed, ffield_elements  # noqa: E402


def flat(name):
    m = molecule(name)
    m.rotate(90, "y")  # C=C along x, molecular plane xy
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ffield", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--a0", type=float, required=True, help="bcc lattice constant from screen_ffields.py")
    a = ap.parse_args()
    t0 = time.time()
    ff = str(Path(a.ffield).resolve())
    els = [e for e in ("C", "H", "Fe") if e in ffield_elements(ff)]
    E = lambda at, **kw: run(at, ff, els, **kw)  # noqa: E731
    res = {}
    a0 = a.a0

    def save():  # write partial results as each section finishes
        Path(a.out).write_text(json.dumps({"label": a.label, "ffield": ff, "a0": a0, "partial": True,
                                           "results": res}, indent=1, default=float) + "\n")
    # graphite reference (same as screen_ffields)
    from ase.spacegroup import crystal
    g = crystal(["C", "C"], basis=[(0, 0, 0.25), (1 / 3, 2 / 3, 0.25)], spacegroup=194,
                cellpar=[2.464, 2.464, 6.711, 90, 90, 120]).repeat((4, 4, 2))
    egr = E(g, relax="aniso")["E"] / len(g)
    perf = bulk("Fe", "bcc", a=a0, cubic=True).repeat((4, 4, 4))
    ep = E(perf, relax="pos")["E"]
    # 1. migration path
    path = []
    for y in (0.5, 0.4375, 0.375, 0.3125, 0.25):
        at = perf.copy()
        at.append("C")
        at.positions[-1] = (np.array([0.5, y, 0.0]) + 1) * a0
        r = E(at, relax="pos", fixed_ids=[len(at)])
        path.append({"y_frac": y, "E_vs_graphite_eV": r["E"] - ep - egr})
    e0 = path[0]["E_vs_graphite_eV"]
    for p in path:
        p["dE_eV"] = p["E_vs_graphite_eV"] - e0
    res["C_migration_path"] = path
    res["C_migration_barrier_eV"] = max(p["dE_eV"] for p in path)
    save()
    # gas molecules
    mol = {n: E(boxed(molecule(n)), relax="pos")["E"] for n in ("C2H4", "C2H2")}
    # 2. flat C2H4 on slabs
    for nm, slab in (("110", bcc110("Fe", size=(3, 4, 6), a=a0, vacuum=10.0, orthogonal=True)),
                     ("100", bcc100("Fe", size=(3, 3, 6), a=a0, vacuum=10.0, orthogonal=True))):
        zl = np.unique(np.round(slab.positions[:, 2], 3))
        fixz = zl[1] + 0.1
        es = E(slab, relax="pos", fix_below=fixz)["E"]
        sites = ("longbridge", "shortbridge", "hollow", "ontop") if nm == "110" else ("bridge", "hollow", "ontop")
        trials = []
        for site in sites:
            for rot in (0, 90):
                m = flat("C2H4")
                m.rotate(rot, "z")
                at = slab.copy()
                add_adsorbate(at, m, 1.9, site)
                r = E(at, relax="pos", fix_below=fixz, return_atoms=True)
                x = r["x"][len(slab):]
                L = np.array(r["box"])
                d = x[0] - x[1]
                d -= L * np.round(d / L)
                trials.append({"site": site, "rot": rot, "E_ads_eV": r["E"] - es - mol["C2H4"],
                               "CC_A": float(np.linalg.norm(d)),
                               "C_height_A": float(np.mean(x[:2, 2]) - zl[-1])})
        res[f"C2H4_flat_Fe{nm}_trials"] = trials
        res[f"C2H4_flat_Fe{nm}_min_eV"] = min(t["E_ads_eV"] for t in trials)
        save()
    # 3. Fe55 icosahedron
    cl = boxed(Icosahedron("Fe", noshells=3, latticeconstant=a0 * np.sqrt(2)))
    rc = E(cl, relax="pos", return_atoms=True)
    res["Fe55_E_eV"] = rc["E"]
    cl.positions = rc["x"]
    com = cl.positions.mean(axis=0)
    rr = np.linalg.norm(cl.positions - com, axis=1)
    surf = np.argsort(rr)[-12:]  # outer vertices
    for name in ("C2H4", "C2H2"):
        best = None
        for k in surf[:4]:
            p = cl.positions[k]
            n = (p - com) / np.linalg.norm(p - com)
            for off in (1.8, 2.2):
                m = flat(name)
                # orient: molecular normal along n
                from ase.geometry import find_mic  # noqa: F401
                z = np.array([0, 0, 1.0])
                v = np.cross(z, n)
                s = np.linalg.norm(v)
                if s > 1e-8:
                    ang = np.degrees(np.arcsin(min(1.0, s)))
                    if np.dot(z, n) < 0:
                        ang = 180 - ang
                    m.rotate(ang, v)
                m.translate(p + off * n - m.positions[:2].mean(axis=0))
                at = cl.copy()
                at.extend(m)
                r = E(at, relax="pos", return_atoms=True)
                ead = r["E"] - rc["E"] - mol[name]
                x = r["x"][len(cl):]
                cc = float(np.linalg.norm(x[0] - x[1]))
                rec = {"vertex": int(k), "off": off, "E_ads_eV": ead, "CC_A": cc}
                res.setdefault(f"{name}_Fe55_trials", []).append(rec)
                if cc < 1.75 and (best is None or ead < best["E_ads_eV"]):
                    best = rec
        res[f"{name}_Fe55_best"] = best
        save()
    res["wall_s"] = round(time.time() - t0, 1)
    Path(a.out).write_text(json.dumps({"label": a.label, "ffield": ff, "a0": a0, "partial": False,
                                       "results": res}, indent=1, default=float) + "\n")
    print(a.label, "barrier", round(res["C_migration_barrier_eV"], 3),
          "C2H4 flat 110/100", round(res["C2H4_flat_Fe110_min_eV"], 3), round(res["C2H4_flat_Fe100_min_eV"], 3),
          "Fe55 C2H4/C2H2", res["C2H4_Fe55_best"] and round(res["C2H4_Fe55_best"]["E_ads_eV"], 3),
          res["C2H2_Fe55_best"] and round(res["C2H2_Fe55_best"]["E_ads_eV"], 3), "wall", res["wall_s"])


if __name__ == "__main__":
    main()
