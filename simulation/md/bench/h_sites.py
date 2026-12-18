#!/usr/bin/env python3
"""H binding on Fe(100) and Fe(110) by site and coverage: the test case of Zou et al. 2012, Fig. 4
(QM from Jiang and Carter 2004; Zou's own ReaxFF values digitized by run 10 in
simulation/validation-data/md-mesoscale/zou2012_reaxff_fech_figs_bars.csv). Run 8.

E_bind = E(slab + H) - E(slab) - E(H2)/2, with each set's own H2. The H atom keeps its site: its x
and y are held (fix setforce 0 0 NULL) and its height relaxes; the bottom two Fe layers are fixed.
Coverage: one H per 3x3 (11 %), 2x2 (25 %) or 1x1 (100 %) surface cell, as in the paper.

    python h_sites.py --ffield PATH --label NAME --a0 A --out out/NAME_h_sites.json
"""
import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np
from ase import Atoms
from ase.build import add_adsorbate, bcc100, bcc110

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lmp_reax import run  # noqa: E402
from screen_ffields import ffield_elements  # noqa: E402

ZOU = Path(__file__).resolve().parents[2] / "validation-data" / "md-mesoscale" / "zou2012_reaxff_fech_figs_bars.csv"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ffield", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--a0", type=float, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    ff = str(Path(a.ffield).resolve())
    els = [e for e in ("C", "H", "Fe") if e in ffield_elements(ff)]
    E = lambda at, **kw: run(at, ff, els, **kw)  # noqa: E731
    h2 = Atoms("H2", positions=[[0, 0, 0], [0.74, 0, 0]], cell=[30, 30, 30], pbc=True)
    h2.center()
    eh2 = E(h2, relax="pos")["E"]
    ref = {}
    if ZOU.exists():
        for r in csv.DictReader(l for l in open(ZOU) if not l.startswith("#")):
            if r["figure"].startswith("Fig. 4"):
                ref[(r["figure"][5:7], r["category"])] = (float(r["qm"]), float(r["reaxff"]))
    cases = [("4a", "100", "ontop", "Top", 3), ("4a", "100", "bridge", "Bridge", 3), ("4a", "100", "hollow", "Hollow", 3),
             ("4a", "100", "ontop", "Top", 2), ("4a", "100", "bridge", "Bridge", 2), ("4a", "100", "hollow", "Hollow", 2),
             ("4a", "100", "bridge", "Bridge", 1), ("4a", "100", "hollow", "Hollow", 1),
             ("4b", "110", "ontop", "Top", 2), ("4b", "110", "shortbridge", "Short bridge", 2),
             ("4b", "110", "longbridge", "Long bridge", 2), ("4b", "110", "hollow", "3-fold", 2)]
    cov = {3: "11%", 2: "25%", 1: "100%"}
    out = {"label": a.label, "ffield": ff, "rows": []}
    slabs = {}
    for fig, face, site, name, n in cases:
        key = (face, n)
        if key not in slabs:
            # 1x1 cells are too small for the 10 A cutoff in plane only via periodic images, which LAMMPS handles;
            # use a 2x2 slab with 4 H for the 100 % case instead, which is the same coverage
            m = 2 if n == 1 else n
            s = (bcc100 if face == "100" else bcc110)("Fe", size=(m, m, 6), a=a.a0, vacuum=10.0, orthogonal=(face == "100"))
            zl = np.unique(np.round(s.positions[:, 2], 3))
            es = E(s, relax="pos", fix_below=zl[1] + 0.1)["E"]
            slabs[key] = (s, zl, es)
        s, zl, es = slabs[key]
        at = s.copy()
        nh = 4 if n == 1 else 1
        if n == 1:
            for ox in (0, 1):
                for oy in (0, 1):
                    add_adsorbate(at, "H", 1.0 if site != "ontop" else 1.6, site, offset=(ox, oy))
        else:
            add_adsorbate(at, "H", 1.0 if site != "ontop" else 1.6, site)
        ids = " ".join(str(i) for i in range(len(at) - nh + 1, len(at) + 1))
        r = E(at, relax="pos", fix_below=zl[1] + 0.1, return_atoms=True,
              extra=[f"group hh id {ids}", "fix lat hh setforce 0.0 0.0 NULL"])
        eb = (r["E"] - es - nh * eh2 / 2) / nh
        qm, rx = ref.get((fig, f"{name} {cov[n]}"), (None, None))
        row = {"face": face, "site": name, "coverage": cov[n], "E_bind_eV": eb, "zou2012_qm_eV": qm,
               "zou2012_reaxff_eV": rx, "H_height_A": float(r["x"][-1, 2] - zl[-1])}
        out["rows"].append(row)
        print(row, flush=True)
        Path(a.out).write_text(json.dumps(out, indent=1) + "\n")
    d = [(r["E_bind_eV"] - r["zou2012_qm_eV"]) for r in out["rows"] if r["zou2012_qm_eV"] is not None]
    dz = [(r["E_bind_eV"] - r["zou2012_reaxff_eV"]) for r in out["rows"] if r["zou2012_reaxff_eV"] is not None]
    out["mae_vs_qm_eV"] = float(np.mean(np.abs(d))) if d else None
    out["mae_vs_zou_reaxff_eV"] = float(np.mean(np.abs(dz))) if dz else None
    nontop = [(r["E_bind_eV"] - r["zou2012_qm_eV"]) for r in out["rows"] if r["zou2012_qm_eV"] is not None and r["site"] != "Top"]
    out["mae_vs_qm_without_top_eV"] = float(np.mean(np.abs(nontop))) if nontop else None
    Path(a.out).write_text(json.dumps(out, indent=1) + "\n")
    print("MAE vs QM", out["mae_vs_qm_eV"], "without top", out["mae_vs_qm_without_top_eV"], "vs Zou ReaxFF", out["mae_vs_zou_reaxff_eV"])


if __name__ == "__main__":
    main()
