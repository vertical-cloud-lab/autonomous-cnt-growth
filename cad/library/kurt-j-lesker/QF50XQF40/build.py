"""Kurt J. Lesker QF50XQF40: full reducing nipple, KF50 to KF40, 304L, 1.5 in. tube.

Reconstruction 12 (KF and ISO hardware). Measured on Lesker's own CAD (the product page's 3D viewer model, decoded and measured in /tmp; never committed or
rendered) and checked against Lesker's spec table and drawing (https://www.lesker.com/part/api/QF50XQF40.svg).
The plates are Lesker's; the length and tube wall follow the drawing, which disagrees with the 3D model.
Every dimension's source, uncertainty and the measured-versus-rule split are in part.yaml and
../kf_recon/measured.yaml; ../RECONSTRUCTION-KF-ISO.md has the method and the fit to Lesker's own models.
Frame: axis z, the KF50 face at z = 0 (body toward +z), the KF40 face at z = L.
The module attribute `kf` is the shared ISO-KF module (the mechanical model uses kf.flange).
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

VENDOR, PN = "kurt-j-lesker", "QF50XQF40"


def _compound(*wps):
    sol = []
    for w in wps:
        sol += list(w.solids().vals())
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(sol)])

L = 43.18               # overall length 1.70 in. (spec table and drawing; Lesker's 3D model is 39.878 long: flagged)
BORE, TUBE_OD = 33.909, 38.1   # 1.5 in. x 0.083 in. tube per the drawing (the 3D model has 0.065 in. wall)
# Lesker's 3D model instead: 39.878 long (1.570 in.) with a 1.5 x 0.065 in. tube. reconstruction(**CAD_TRUE) builds
# that version (the face_kf40 datum is then at z = 39.878, not L); which one ships is open (see part.yaml).
CAD_TRUE = dict(length=39.878, bore=34.798)


def parts(length: float = L, bore: float = BORE) -> dict:
    """The KF50 plate (socket and weld lip), the tube, and the KF40 ring-style plate (P0001506)."""
    kf50 = kf.lip_style("KF50").rotate((0, 0, 0), (1, 0, 0), 180)             # face at z = 0, body toward +z
    kf40 = kf.ring_style("KF40").translate((0, 0, length))                   # face at z = length, body toward -z
    z0 = kf.PLATE_T - kf.LIP_SOCKET_DEPTH                                    # KF50 socket floor (3.048)
    z1 = length - kf.PLATE_T + kf.RING_STYLE["KF40"]["socket_depth"]         # KF40 socket floor (length - 3.81)
    return {"plate_kf50": kf50, "tube": kf._tube(TUBE_OD / 2, bore / 2, z0, z1), "plate_kf40": kf40}


def reconstruction(length: float = L, bore: float = BORE) -> cq.Workplane:
    return _compound(*parts(length, bore).values())


own = reconstruction
DATUMS = {
    "face_kf50": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, -1)),
    "face_kf40": dict(origin=(0.0, 0.0, L), normal=(0, 0, 1)),
}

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
