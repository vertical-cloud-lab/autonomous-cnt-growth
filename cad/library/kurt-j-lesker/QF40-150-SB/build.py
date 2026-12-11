"""Kurt J. Lesker QF40-150-SB: KF40 blank, 304 stainless, 0.200 in. thick.

Reconstruction 12 (KF and ISO hardware). Measured on Lesker's own CAD (the product page's 3D viewer model, decoded and measured in /tmp; never committed or
rendered) and checked against Lesker's spec table and Lesker's KF note Figure 6C (blank groove ID 1.38 in.).
Every dimension's source, uncertainty and the measured-versus-rule split are in part.yaml and
../kf_recon/measured.yaml; ../RECONSTRUCTION-KF-ISO.md has the method and the fit to Lesker's own models.
Frame: axis z, sealing face at z = 0, body toward -z.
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

VENDOR, PN = "kurt-j-lesker", "QF40-150-SB"

SIZE = "KF40"
T = kf.PLATE_T          # 5.080 (0.200 in.)


def reconstruction() -> cq.Workplane:
    return kf.blank_plate(SIZE)


own = reconstruction
DATUMS = dict(face=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0], note="KF40 face"),
              back=dict(origin=[0, 0, -T], normal=[0, 0, -1], xref=[1, 0, 0], note="back face"))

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
