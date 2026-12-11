"""Kurt J. Lesker QF40-150-6X: KF40 6-way cross, 304 stainless, A = 2.56 in.

Reconstruction 12 (KF and ISO hardware). Measured on Lesker's own CAD (the product page's 3D viewer model, decoded and measured in /tmp; never committed or
rendered) and checked against Lesker's spec table and drawing (A = 2.56 in.).
Every dimension's source, uncertainty and the measured-versus-rule split are in part.yaml and
../kf_recon/measured.yaml; ../RECONSTRUCTION-KF-ISO.md has the method and the fit to Lesker's own models.
Frame: center at the origin, ports on +/-x, +/-y, +/-z at A.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import cadquery as cq

_s = importlib.util.spec_from_file_location("lesker_kf", Path(__file__).resolve().parent.parent / "_kf.py")
kf = importlib.util.module_from_spec(_s)
_s.loader.exec_module(kf)
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import libcad  # noqa: E402

VENDOR, PN = "kurt-j-lesker", "QF40-150-6X"

A = 65.024              # center to face, 2.56 in. (drawing; Lesker's model 65.024)
TUBE_OD, TUBE_ID = 38.100, 34.798    # 1.5 in. x 0.065 in. tube (spec table; model)
AX = {"+x": (1, 0, 0), "-x": (-1, 0, 0), "+y": (0, 1, 0), "-y": (0, -1, 0), "+z": (0, 0, 1), "-z": (0, 0, -1)}
_ROT = {"+x": ((0, 1, 0), 90), "-x": ((0, 1, 0), -90), "+y": ((1, 0, 0), -90), "-y": ((1, 0, 0), 90),
        "+z": None, "-z": ((1, 0, 0), 180)}
DATUMS = {f"port_{k}": dict(origin=[A * a for a in v], normal=list(v),
                            xref=[0, 0, 1] if k[1] != "z" else [1, 0, 0], note="KF40 face") for k, v in AX.items()}


def reconstruction() -> cq.Workplane:
    """Three 1.5 in. tubes through the center, their ends in the sockets of six ring-style KF40 plates."""
    t_end = A - kf.PLATE_T + kf.RING_STYLE["KF40"]["socket_depth"]
    tubes = [kf._tube(TUBE_OD / 2, 0, -t_end, t_end)]
    bores = [kf._tube(TUBE_ID / 2, 0, -t_end - 1, t_end + 1)]
    for ax in ((0, 1, 0), (1, 0, 0)):
        tubes.append(tubes[0].rotate((0, 0, 0), ax, 90))
        bores.append(bores[0].rotate((0, 0, 0), ax, 90))
    body = tubes[0].union(tubes[1]).union(tubes[2])
    for b in bores:
        body = body.cut(b)
    for k, v in AX.items():
        f = kf.ring_style("KF40")
        if _ROT[k]:
            f = f.rotate((0, 0, 0), *_ROT[k])
        body = body.union(f.translate(tuple(A * a for a in v)))
    return body


own = reconstruction

def vendor():
    return None


def build(source: str = "auto", **kw):
    """(workplane, source used), the cad/library/libcad.py convention: Lesker's STEP from cad/vendor-cache/ when
    part.yaml lists it and the hash matches, otherwise the reconstruction ("drawing"). Options (kw) always use the
    reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(sum(s.Volume() for s in build()[0].solids().vals()) / 1000, 3), "cm3")
