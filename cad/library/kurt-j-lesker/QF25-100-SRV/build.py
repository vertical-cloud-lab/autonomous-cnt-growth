"""Kurt J. Lesker QF25-100-SRV: CENTERING RING, SS, QF25, VITON O-RING (O-V320).

Reconstruction 12 (KF and ISO hardware). Measured on Lesker's own CAD (the product page's 3D viewer model, decoded and measured in /tmp; never committed or
rendered) and checked against Lesker's spec table (Dim A, B).
The metal ring is a lip (8.0 long) and a web (3.937 thick) with an O-ring groove in its OD; the AS568 O-ring sits on the groove bottom.
Every dimension's source, uncertainty and the measured-versus-rule split are in part.yaml and
../kf_recon/measured.yaml; ../RECONSTRUCTION-KF-ISO.md has the method and the fit to Lesker's own models.
Frame: joint axis z, joint plane z = 0.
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

VENDOR, PN = "kurt-j-lesker", "QF25-100-SRV"

SIZE = "KF25"
WEB = kf.GAP            # 3.937 (0.155 in.): the closed joint's face-to-face gap


def own_parts(installed: bool = True):
    """(metal ring, O-ring). installed=True: the O-ring squeezed between faces (assemblies); False: as sold."""
    return kf.ring(SIZE, installed)


def reconstruction(installed: bool = True, oring_free_id: bool = False, fused: bool = False) -> cq.Workplane:
    """installed: the O-ring squeezed (assemblies); False: as sold; oring_free_id: as sold at its free ID, the way
    Lesker's STEPs of the QF16, QF40 and QF50 rings draw it; fused: ring and O-ring as one solid, as the QF16 and
    QF40 STEPs have them (comparison only)."""
    metal, oring = kf.ring(SIZE, installed, oring_free_id)
    if fused:
        return metal.union(oring)
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(metal.solids().vals() + oring.solids().vals())])


own = reconstruction
DATUMS = {
    "mid_plane": dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0], note="joint plane"),
    "joint_plane": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, 1)),
    "face_a": dict(origin=(0.0, 0.0, -kf.JOINT_GAP / 2), normal=(0, 0, -1),
                   note="flange face; kf.JOINT_GAP is the closed joint's 3.937 web (4.0 until the PR 40 integration pass)"),
    "face_b": dict(origin=(0.0, 0.0, kf.JOINT_GAP / 2), normal=(0, 0, 1)),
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
