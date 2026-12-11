"""Kurt J. Lesker QF50-200-T: KF50 tee, 304L, 2 in. OD x 0.065 in. tube, A = 2.76 in. (70.104 mm).

Reconstruction 12 (KF and ISO hardware). Measured on Lesker's own CAD (the product page's 3D viewer model, decoded and measured in /tmp; never committed or
rendered) and checked against Lesker's spec table and drawing (A = 2.76 in.).
Every dimension's source, uncertainty and the measured-versus-rule split are in part.yaml and
../kf_recon/measured.yaml; ../RECONSTRUCTION-KF-ISO.md has the method and the fit to Lesker's own models.
Frame: center at the origin, run along z (faces at +/-A), branch along -y.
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

VENDOR, PN = "kurt-j-lesker", "QF50-200-T"

A, TUBE_OD, TUBE_ID = 70.104, 50.8, 47.498    # 2.76 in.; 2 in. x 0.065 in. tube (drawing, spec table, model)


def reconstruction() -> cq.Workplane:
    """Run along z, branch along -y; the tube ends sit in the sockets of three ring-style KF50 plates (P0001514)."""
    return kf.tee("KF50", A, TUBE_OD, TUBE_ID)


own = reconstruction
DATUMS = {
    "face_run_pos": dict(origin=(0.0, 0.0, A), normal=(0, 0, 1)),
    "face_run_neg": dict(origin=(0.0, 0.0, -A), normal=(0, 0, -1)),
    "face_branch": dict(origin=(0.0, -A, 0.0), normal=(0, -1, 0)),
    "center": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, 1)),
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
