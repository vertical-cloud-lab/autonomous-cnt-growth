"""Kurt J. Lesker QF25XQF16: REDUCING NIPPLE, QF25 TO QF16, 304 SS (3/4 in. tube).

Reconstruction 12 (KF and ISO hardware). Measured on Lesker's own CAD (the product page's 3D viewer model, decoded and measured in /tmp; never committed or
rendered) and checked against Lesker's spec table (overall length 1.70 in.).
Every dimension's source, uncertainty and the measured-versus-rule split are in part.yaml and
../kf_recon/measured.yaml; ../RECONSTRUCTION-KF-ISO.md has the method and the fit to Lesker's own models.
Frame: axis z, the KF25 face at z = 0 (body toward -z), the KF16 face at z = -L.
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

VENDOR, PN = "kurt-j-lesker", "QF25XQF16"


def _compound(*wps):
    sol = []
    for w in wps:
        sol += list(w.solids().vals())
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(sol)])

L = 43.18               # overall length 1.70 in. (spec table; Lesker's model 43.180)
LARGE, SMALL = "KF25", "KF16"
TUBE_OD, BORE = 19.05, 15.875


def parts() -> dict:
    """Lesker's two bodies: the KF16 flange with its tube, and the KF25 plate (socket and weld lip)."""
    plate = kf.lip_style(LARGE)                                         # KF25 face at z = 0, body toward -z
    t_end = -(kf.PLATE_T - kf.LIP_SOCKET_DEPTH)                         # tube end on the socket floor (-3.048)
    d = kf.depth(SMALL, TUBE_OD)
    small = kf.flange(SMALL, bore=BORE, tube_od=TUBE_OD).rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, -L))
    small = small.union(kf._tube(TUBE_OD / 2, BORE / 2, -L + d - 0.01, t_end))
    return {"plate_kf25": plate, "flange_kf16_tube": small}


def reconstruction() -> cq.Workplane:
    return _compound(*parts().values())


own = reconstruction
DATUMS = dict(large_face=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0], note="KF25 face"),
              small_face=dict(origin=[0, 0, -L], normal=[0, 0, -1], xref=[1, 0, 0], note="KF16 face"))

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
