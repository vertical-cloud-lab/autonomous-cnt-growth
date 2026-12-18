"""View-factor diagnostics for the cell's cavity: reads CalculiX's binary .vwf and reports, per part, how far
each face's view factors fall short of 1 (the share CalculiX sends to the sink).

The .vwf is a Fortran unformatted sequential file written by writeview.f (CalculiX 2.21):
    record 1: version (80 characters)
    record 2: adview(ntr)            diagonal (self) view factors
    record 3: auview(2*nzsrad)       off-diagonal view factors
    record 4: fenv(ntr)              1 - sum of the face's view factors after postview.f
Cavity faces are numbered as CalculiX stores distributed loads: by element number, then by label.

Usage:  python3 simulation/thermal-fea/cell/vf_diag.py --level coarse --vwf <file.vwf> [--json out.json]
"""
from __future__ import annotations

import argparse
import json
import math
import struct
from pathlib import Path

import numpy as np

import geometry as G
from run import Model


def read_fenv(path: Path) -> np.ndarray:
    with open(path, "rb") as fh:
        def record():
            (n,) = struct.unpack("<i", fh.read(4))
            data = fh.read(n)
            (m,) = struct.unpack("<i", fh.read(4))
            assert m == n, "record markers differ"
            return data
        record()                                      # version
        ad = np.frombuffer(record(), dtype="<f8")
        ntr = ad.size
        fh.seek(8 * ntr * (ntr - 1) + 8, 1)           # skip auview (one record of 2*nzsrad doubles)
        fenv = np.frombuffer(record(), dtype="<f8")
    assert fenv.size == ntr
    return fenv


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--level", default="coarse")
    ap.add_argument("--vwf", required=True)
    ap.add_argument("--json")
    a = ap.parse_args()
    fenv = read_fenv(Path(a.vwf))
    m = Model(a.level)
    faces = sorted(m.cav, key=lambda t: (t[0], t[1]))
    assert len(faces) == fenv.size, (len(faces), fenv.size)
    rows = []
    for (eid, f, part), fe in zip(faces, fenv):
        area, corner, _ = m.face_geom(eid, f)
        cm = np.mean([m.xyz[n] for n in corner], axis=0)
        rows.append((part, area, fe, cm))
    tot_a = sum(r[1] for r in rows)
    out = {"faces": len(rows), "area_mm2": round(tot_a * 1e6, 0),
           "area_weighted_deficit": round(sum(r[1] * r[2] for r in rows) / tot_a, 4),
           "deficit_percentiles": {p: round(float(np.percentile(fenv, p)), 4) for p in (5, 25, 50, 75, 95, 99)},
           "faces_sum_above_1": int(np.sum(fenv < -1e-9)), "parts": {}}
    for part in sorted({r[0] for r in rows}):
        rr = [r for r in rows if r[0] == part]
        a_p = sum(r[1] for r in rr)
        out["parts"][part] = dict(faces=len(rr), area_mm2=round(a_p * 1e6, 0),
                                  mean_deficit=round(sum(r[1] * r[2] for r in rr) / a_p, 4),
                                  max_deficit=round(max(r[2] for r in rr), 4))
    # deficit against distance to the nearest channel opening (x = -C, x = +C, z = C + TF)
    bins = {}
    for part, area, fe, cm in rows:
        d = min(abs(cm[0] + G.C), abs(cm[0] - G.C), abs(cm[2] - (G.C + G.TF)))
        b = int(min(d, 99.9) // 20) * 20
        s = bins.setdefault(b, [0.0, 0.0])
        s[0] += area
        s[1] += area * fe
    out["deficit_by_distance_to_opening_mm"] = {f"{b}-{b + 20}": round(s[1] / s[0], 4) for b, s in sorted(bins.items())}
    print(json.dumps(out, indent=1))
    if a.json:
        Path(a.json).write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
